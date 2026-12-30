import base64
import copy
import datetime as dt
import json
import os
from pathlib import Path
import tempfile
from unittest import TestCase, mock
from urllib.error import HTTPError

import daily
import novelty as n


def doc(kind='castle'):
    return dict(daily=dict(kind=kind, date='2026-12-29'),
                clicks=[dict(item='stone', chapter=1, place=[x,y,z])
                        for x in range(4) for y in range(3) for z in range(2)],
                shots=[dict(chapter=1, phase='shell', guide='Build the wall from the left corner.')])


def entry(kind='castle', run='2'):
    return dict(n.signature(doc(kind)), run_id=run, date='2026-12-29', status='planned')


class NoveltyTests(TestCase):
    def test_palette_position_rotation_reflection_and_name_do_not_hide_copy(self):
        original = doc()
        data = dict(version=1, builds=[entry()])
        for mirror in (-1, 1):
            changed = doc('villa')
            for c in changed['clicks']:
                x,y,z = c['place']
                c.update(item='gold', place=[z+100,y+4,mirror*x-70])
            with self.assertRaises(n.Repeated): n.check(n.signature(changed), data)
        changed = doc()
        changed['clicks'] = [dict(item='stone',place=[x,0,0]) for x in range(50)]
        with self.assertRaisesRegex(n.Repeated, 'topic'): n.check(n.signature(changed), data)

    def test_small_edits_and_repeated_lessons_are_rejected(self):
        candidate = n.signature(doc('villa'))
        candidate['cells'].append([8,8,8])
        candidate['lessons'] = ['a different lesson']
        with self.assertRaises(n.Repeated): n.check(candidate, dict(version=1, builds=[entry()]))
        candidate['cells'] = [[x,0,0] for x in range(90)]
        candidate['lessons'] = entry()['lessons']
        with self.assertRaises(n.Repeated): n.check(candidate, dict(version=1, builds=[entry()]))
        candidate['lessons'] = ['teach a completely different technique']
        self.assertEqual(n.check(candidate, dict(version=1, builds=[entry()]))['compared'], 1)

    def test_missing_or_corrupt_history_never_resets(self):
        with mock.patch.dict(os.environ, GITHUB_EVENT_NAME='schedule'):
            with self.assertRaises(ValueError): n.history()
        with mock.patch.object(n, 'request', side_effect=TimeoutError()):
            with self.assertRaises(TimeoutError): n.history('token')
        for data in ({}, dict(version=1, builds=[{}]), dict(version=2, builds=[]),
                     dict(version=1, builds=[dict(entry(),kind='changed')])):
            with self.assertRaises(ValueError): n.validate(data)

    def test_conflict_reloads_and_preserves_new_records(self):
        first = dict(version=1, builds=[])
        other = entry('inn', '3')
        second = dict(version=1, builds=[other])
        def change(data):
            data['builds'].append(entry())
            return data
        conflict = HTTPError(n.URL, 409, 'conflict', {}, None)
        with mock.patch.object(n, 'history', side_effect=[(first,'one'),(second,'two')]), \
             mock.patch.object(n, 'request', side_effect=[conflict, {}]) as request:
            n.save('token', change)
        payload = request.call_args.args[1]
        saved = json.loads(base64.b64decode(payload['content']))
        self.assertEqual(payload['sha'], 'two')
        self.assertEqual([r['run_id'] for r in saved['builds']], ['3','2'])
        self.assertNotIn('token', json.dumps(saved))

    def test_reservation_is_idempotent_but_same_day_new_run_is_blocked(self):
        data = dict(version=1, builds=[entry()])
        with mock.patch.object(n, 'save', side_effect=lambda token, fn: fn(copy.deepcopy(data))), \
             mock.patch.dict(os.environ, GITHUB_RUN_ID='2'):
            n.reserve(doc(), 'test')
            with self.assertRaises(n.Repeated): n.reserve(doc('villa'), 'test')
            os.environ['GITHUB_RUN_ID'] = '3'
            with self.assertRaises(n.Repeated): n.reserve(doc('villa'), 'test')

    def test_exhausted_catalogue_still_compiles_fresh_plan_and_both_cameras(self):
        from contextlib import chdir
        data = dict(version=1, builds=[entry(kind,str(i+1)) for i,kind in enumerate(daily.KINDS)])
        with tempfile.TemporaryDirectory() as folder, chdir(folder), mock.patch.object(n, 'history', return_value=(data,None)), \
             mock.patch.dict(os.environ, GITHUB_EVENT_NAME='push', COARENA_API_KEY='', DAILY_RESEARCH='off'):
            Path('Blueprint.json').write_text('stale')
            daily.plan(dt.date(2026,12,30))
            doc=json.loads(Path('Blueprint.json').read_text())
            self.assertIn('composition',doc['daily'])
            self.assertEqual(doc['novelty']['compared'],len(data['builds']))
            self.assertTrue(800 <= len(doc['clicks']) <= 2200)
            self.assertGreaterEqual(len(doc['shots']),30)
            self.assertEqual(daily.build(doc['daily']),json.loads(Path('DailyPlan.json').read_text()))

    def test_archive_rollover_is_lossless_and_missing_page_fails_closed(self):
        data = dict(version=1, builds=[entry('castle',str(i)) for i in range(12)])
        store = {}
        def api(token, payload=None, *, url=n.URL):
            if payload:
                store[url] = payload
            return store[url]
        with mock.patch.object(n,'request',side_effect=api), mock.patch.object(n,'PAGE_BYTES',1500):
            store[n.URL] = dict(sha='index',content=base64.b64encode(n.pack(data,'test')))
            saved,sha = n.history('test')
            self.assertEqual(sha,'index')
            self.assertEqual(saved['builds'],json.loads(json.dumps(data['builds'])))
            self.assertGreater(len(saved['pages']),1)
            self.assertEqual(n.pack(saved,'test'),base64.b64decode(store[n.URL]['content']))
            store[n.page_url(saved['pages'][0])]['content'] = base64.b64encode(b'[]')
            with self.assertRaisesRegex(ValueError,'mismatch'):
                n.history('test')

    def test_composition_cannot_be_recycled_with_a_new_lead(self):
        row = dict(entry(),composition='arbor+crane+rocket')
        candidate = dict(n.signature(doc('rocket')),composition=row['composition'],
                         cells=[[x,0,0] for x in range(100)], lessons=['other'])
        with self.assertRaisesRegex(n.Repeated,'combination'):
            n.check(candidate,dict(builds=[row]))
        candidate.update(kind='castle',composition='castle+robot+rocket')
        self.assertEqual(n.check(candidate,dict(builds=[row]))['compared'],1)

    def test_publisher_requires_live_matching_receipt(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            with self.assertRaises(ValueError): n.verify(root, doc(), '')
            for name in ('Short.mp4','Tutorial.mp4','Thumbnail.jpg'):
                (root/name).write_bytes(name.encode())
            row = dict(entry(),status='ready',files=n.files(root))
            report = dict(run_id='2',fingerprint=row['fingerprint'],files=row['files'],status='ready')
            (root/'Novelty.json').write_text(json.dumps(report))
            with mock.patch.dict(os.environ,GITHUB_RUN_ID='2'), mock.patch.object(n,'history',return_value=(dict(version=1,builds=[row]),'sha')):
                n.verify(root,doc(),'test')
                (root/'Thumbnail.jpg').write_bytes(b'wrong episode')
                with self.assertRaises(ValueError): n.verify(root,doc(),'test')

    def test_failed_candidate_tries_another_unused_family(self):
        design = dict(doc(),title='Test design')
        design['clicks'] *= 40
        design['shots'] *= 30
        spec = dict(kind='castle',wall='oak',roof='blue',yard='garden',shape=[5,4,0,2,4])
        with tempfile.TemporaryDirectory() as folder, mock.patch.dict(os.environ,GITHUB_EVENT_NAME='push',DAILY_RESEARCH='off'), \
             mock.patch.object(n,'history',return_value=(dict(version=1,builds=[]),None)), \
             mock.patch.object(daily,'brief',return_value=spec), mock.patch.object(daily,'build',return_value={'title':'Synthetic camera test'}), \
             mock.patch.object(daily,'compile_plan',return_value=design), mock.patch.object(daily,'compare'), mock.patch.object(daily,'camera_check'), \
             mock.patch.object(n,'check',side_effect=[n.Repeated('similar'),dict(compared=0)]) as check:
            cwd=os.getcwd()
            try:
                os.chdir(folder)
                daily.plan(dt.date(2026,12,29))
                saved=json.loads(Path('Blueprint.json').read_text())
                self.assertNotEqual(saved['daily']['kind'],'castle')
                self.assertEqual(check.call_count,2)
            finally: os.chdir(cwd)

    def test_ready_rejects_reused_decoded_frames(self):
        candidate = doc('villa')
        candidate['clicks'] = [dict(item='stone',place=[x,0,0]) for x in range(90)]
        candidate['shots'][0]['guide'] = 'Teach a completely different technique.'
        row = dict(n.signature(candidate),date='2026-12-30',run_id='3',status='planned')
        old = dict(entry(),visuals={'Short.mp4':'same-frames'})
        data = dict(version=1,builds=[old,row])
        with tempfile.TemporaryDirectory() as folder, mock.patch.dict(os.environ,GITHUB_RUN_ID='3',GITHUB_SHA='test'), \
             mock.patch('delivery.validate_files',return_value=(candidate,{})), \
             mock.patch.object(n,'save',side_effect=lambda token, fn: fn(copy.deepcopy(data))):
            root=Path(folder)
            for name in ('Short.mp4','Tutorial.mp4','Thumbnail.jpg'):
                (root/name).write_bytes(name.encode())
            (root/'Recording.json').write_text(json.dumps(dict(visuals={'Short.mp4':'same-frames'})))
            with self.assertRaisesRegex(n.Repeated,'Decoded'): n.ready(root,'test')
            self.assertFalse((root/'Novelty.json').exists())

    def test_later_timer_skips_every_reserved_state_before_research(self):
        day = dt.date(2026, 12, 29)
        with tempfile.TemporaryDirectory() as folder, \
             mock.patch.dict(os.environ, GITHUB_EVENT_NAME='schedule', GITHUB_RUN_ID='4',
                             HISTORY_TOKEN='test', DAILY_RESEARCH='on',
                             GITHUB_OUTPUT=str(Path(folder) / 'outputs'), GITHUB_STEP_SUMMARY=''), \
             mock.patch('trends.research') as research, mock.patch.object(n, 'reserve') as reserve:
            from contextlib import chdir
            with chdir(folder):
                for status in ('planned', 'ready', 'published'):
                    with self.subTest(status=status):
                        row = dict(entry(), status=status)
                        archive = dict(version=1, builds=[row])
                        Path('outputs').write_text('')
                        for filename in ('Blueprint.json', 'DailyPlan.json'):
                            Path(filename).write_text('stale')
                        with mock.patch.object(n, 'history', return_value=(archive, 'sha')) as read:
                            daily.plan(day)
                        read.assert_called_once_with('test')
                        self.assertEqual(Path('outputs').read_text(), 'skip=true\n')
                        self.assertFalse(Path('Blueprint.json').exists())
                        self.assertFalse(Path('DailyPlan.json').exists())
            research.assert_not_called()
            reserve.assert_not_called()
