import copy
import datetime as dt
import os
import unittest
from unittest.mock import patch
from recovery import decision, REPO
import portrait


class RecoveryTests(unittest.TestCase):
    def setUp(self):
        self.run=dict(id=42,event='schedule',head_branch='main',path='.github/workflows/juniper.yml',
                      repository={'full_name':REPO},created_at='2026-12-30T01:45:00Z',status='completed',
                      conclusion='failure',run_attempt=1)
        self.today=dt.date(2026,12,30)
        self.jobs=[dict(name='capture (portrait, 0)',conclusion='failure',steps=[])]
        self.history={'builds':[{'run_id':'42'}]}
    def check(self,run=None,jobs=None,artifacts=None,day=None):
        return decision(run or self.run,self.jobs if jobs is None else jobs,
                        artifacts or [],day or self.today,self.history)[0]
    def test_safe_failure_retries_same_run(self): self.assertTrue(self.check())
    def test_upload_claim_blocks_even_expired(self):
        self.assertFalse(self.check(artifacts=[dict(name='blocksaaz-2026-12-30-youtube_tutorial',expired=True)]))
    def test_uncertain_publish_blocks(self):
        for name in ('Publish to @blocksaaz','Reserve this daily upload before contacting the platform'):
            self.assertFalse(self.check(jobs=[dict(name='tutorial',steps=[dict(name=name,status='completed',conclusion='failure')])]))
    def test_skipped_upload_allows_preupload_retry(self):
        self.assertTrue(self.check(jobs=[dict(name='tutorial',steps=[dict(name='Publish to @blocksaaz',status='completed',conclusion='skipped')])]))
    def test_attempts_date_event_owner_and_branch(self):
        for field,value in [('run_attempt',3),('event','push'),('head_branch','feature'),
                            ('repository',{'full_name':'someone/else'}),('status','in_progress'),('conclusion','success')]:
            self.assertFalse(self.check(run=dict(self.run,**{field:value})),field)
        self.assertFalse(self.check(day=dt.date(2026,12,31)))
    def test_reserved_plan_cannot_be_replaced(self):
        self.assertFalse(self.check(jobs=[dict(name='plan',conclusion='failure',steps=[])]))


class VisibilitySafetyTests(unittest.TestCase):
    def test_no_silent_missing_chapter_when_all_views_fail(self):
        shot=dict(first=1,last=2,chapter=1,label='Shell',guide='Build wall',weight=1)
        doc={'direction':{'shots':[shot]},'clicks':[]}
        with patch.object(portrait,'_direct',side_effect=portrait.HiddenHighlight(shot)):
            with self.assertRaisesRegex(ValueError,'No clear Short coverage for chapter 1'):
                portrait.direct(doc,[shot])
    def test_blocked_passage_can_only_reselect_same_chapter(self):
        from route import highlights
        first=dict(first=1,last=5,chapter=1,label='Shell',guide='Build wall',weight=1,short_excluded=True)
        second=dict(first=6,last=10,chapter=1,label='Shell',guide='Build wall',weight=1)
        result=highlights([first,second])
        self.assertEqual(result,[second])


    def test_reselection_pins_the_original_short_chapters_for_edit(self):
        from route import highlights
        chapters=[dict(first=i*10,last=i*10+7,chapter=i,label='Shell',guide='Build wall',weight=10)
                  for i in range(1,40)]
        alternative=dict(chapters[0],first=18,last=19,weight=1)
        work=[chapters[0],alternative,*chapters[1:]]
        selected=highlights(work)
        original={s['chapter'] for s in selected}
        with patch.object(portrait,'_direct',side_effect=[portrait.HiddenHighlight(chapters[0]),None]), \
             patch.object(portrait,'scenes',return_value=[]):
            portrait.direct({'direction':{'shots':work}},selected)
        self.assertIn(alternative,selected)
        self.assertEqual({s['chapter'] for s in highlights(work)},original)

class ReadinessTests(unittest.TestCase):
    def test_never_reserves_and_restores_environment(self):
        import readiness
        from pathlib import Path
        def plan(day):
            self.assertEqual(os.environ['GITHUB_EVENT_NAME'],'readiness')
            self.assertNotIn('COARENA_API_KEY',os.environ)
            Path('Blueprint.json').write_text('{"title":"Test","daily":{"kind":"castle"},"clicks":[]}')
        with patch.dict(os.environ,{'GITHUB_EVENT_NAME':'schedule','COARENA_API_KEY':'test-only'},clear=True):
            with patch.object(readiness,'history',return_value=({'builds':[]},None)),patch.object(readiness.daily,'plan',side_effect=plan),patch.object(readiness,'frame') as frame:
                readiness.check(dt.date(2026,12,30));self.assertEqual(frame.call_count,2)
            self.assertEqual(os.environ['GITHUB_EVENT_NAME'],'schedule')
            self.assertEqual(os.environ['COARENA_API_KEY'],'test-only')

class ReservationCameraTests(unittest.TestCase):
    def test_occluded_candidate_never_reserves_date(self):
        import daily,novelty,tempfile,json
        from pathlib import Path
        from contextlib import ExitStack,chdir
        spec=dict(kind='castle',wall='oak',roof='blue',yard='garden',shape=[5,4,0,2,4])
        design=dict(title='Test',clicks=[{}]*960,shots=[{}]*32)
        with tempfile.TemporaryDirectory() as tmp, chdir(tmp), ExitStack() as stack:
            stack.enter_context(patch.dict(os.environ,{'GITHUB_EVENT_NAME':'schedule','HISTORY_TOKEN':'test'},clear=True))
            stack.enter_context(patch.object(novelty,'history',return_value=({'builds':[]},None)))
            stack.enter_context(patch.object(daily,'brief',return_value=spec))
            stack.enter_context(patch.object(daily,'build',return_value={'title':'Synthetic camera test'}))
            stack.enter_context(patch.object(daily,'compile_plan',side_effect=[copy.deepcopy(design),copy.deepcopy(design)]))
            stack.enter_context(patch.object(daily,'compare'))
            stack.enter_context(patch.object(novelty,'signature',return_value={}))
            stack.enter_context(patch.object(novelty,'check',return_value={}))
            cameras=stack.enter_context(patch.object(daily,'camera_check',side_effect=[ValueError('hidden work'),None]))
            reserve=stack.enter_context(patch.object(novelty,'reserve'))
            daily.plan(dt.date(2026,12,30))
            self.assertEqual(cameras.call_count,2)
            reserve.assert_called_once()
            self.assertIn(reserve.call_args.args[0]['daily']['kind'],daily.CATEGORY)
            self.assertEqual(json.loads(Path('Blueprint.json').read_text())['daily']['kind'],reserve.call_args.args[0]['daily']['kind'])
