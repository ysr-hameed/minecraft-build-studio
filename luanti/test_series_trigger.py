import datetime as dt
import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import series_trigger as gate


class ReleaseTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.event = Path(tmp.name) / 'event.json'
        self.date = Path(tmp.name) / 'date.txt'
        self.day = dt.datetime.now(gate.IST).date().isoformat()
        self.date.write_text(self.day+'\n')
        self.enterContext(patch.object(gate, 'REQUEST', self.date))
        self.enterContext(patch.dict(os.environ, dict(
            GITHUB_EVENT_NAME='push', GITHUB_SHA='a'*40, GITHUB_REF='refs/heads/main',
            GITHUB_WORKFLOW_REF=gate.REPO+'/.github/workflows/juniper.yml@refs/heads/main',
            GITHUB_REPOSITORY=gate.REPO, GITHUB_EVENT_PATH=str(self.event)), clear=True))
        self.payload = dict(after='a'*40, head_commit=dict(message=gate.PREFIX+self.day))

    def approved(self, **changes):
        self.event.write_text(json.dumps(dict(self.payload, **changes)))
        return gate.series_event()

    def test_explicit_push_only(self):
        self.assertTrue(self.approved())
        self.assertFalse(self.approved(after='b'*40))
        self.assertFalse(self.approved(head_commit=dict(message='New render')))
        self.date.write_text('2000-01-01')
        self.assertFalse(self.approved())

    def test_extra_requires_dated_main_push(self):
        self.assertTrue(self.approved(head_commit={'message':gate.PREFIX+self.day+' extra'}))
        self.assertEqual(gate.release_slot(),'extra')
        self.assertFalse(self.approved(head_commit={'message':gate.PREFIX+self.day+' extra again'}))
        self.assertTrue(self.approved())
        self.assertEqual(gate.release_slot(),'daily')
        os.environ['GITHUB_EVENT_NAME']='schedule'
        self.assertEqual(gate.release_slot(),'daily')

    def test_extra_reservation_requires_earlier_publication_and_is_unique(self):
        import novelty
        os.environ['GITHUB_RUN_ID']='12'
        self.assertTrue(self.approved(head_commit={'message':gate.PREFIX+self.day+' extra'}))
        doc=dict(daily=dict(kind='smithy',date=self.day,slot='extra'),
                 clicks=[dict(chapter=0,place=[1,1,1],item='stone')],shots=[])
        base=dict(date=self.day,status='ready',run_id='11')
        archive=dict(builds=[base])
        with patch.object(novelty,'save',side_effect=lambda token,fn:fn(archive)), patch.object(novelty,'check') as check:
            with self.assertRaises(ValueError):novelty.reserve(doc,'test')
            base['status']='published'
            novelty.reserve(doc,'test')
            novelty.reserve(doc,'test')
            check.assert_called_once()
            self.assertEqual(len(archive['builds']),2)
            self.assertEqual(archive['builds'][1]['slot'],'extra')
            os.environ['GITHUB_RUN_ID']='13'
            with self.assertRaises(novelty.Repeated):novelty.reserve(doc,'test')
            os.environ['GITHUB_EVENT_NAME']='schedule'
            with self.assertRaises(ValueError):novelty.reserve(doc,'test')

    def test_wrong_context(self):
        for key in ['GITHUB_REF', 'GITHUB_REPOSITORY', 'GITHUB_WORKFLOW_REF']:
            with patch.dict(os.environ, {key: 'other'}):
                self.assertFalse(self.approved())

    def test_daily_dispatch_is_files_only_without_current_date(self):
        os.environ['GITHUB_EVENT_NAME'] = 'workflow_dispatch'
        self.assertFalse(self.approved(inputs=dict(build='daily')))
        self.assertFalse(self.approved(inputs=dict(build='daily', publish_date='2000-01-01')))
        self.assertFalse(self.approved(inputs=dict(build='other', publish_date=self.day)))
        self.assertTrue(self.approved(inputs=dict(build='daily', publish_date=self.day)))


class BackupTests(unittest.TestCase):
    def setUp(self):
        import recovery
        self.now = dt.datetime(2026, 12, 31, 7, 37, tzinfo=gate.IST)
        self.items = self.enterContext(patch.object(recovery,'items',return_value=[]))
        self.api = self.enterContext(patch.object(recovery,'api'))
        self.recover = recovery.recover_missing

    def test_missing_starts_one_dated_dispatch(self):
        self.recover(self.now)
        self.api.assert_called_once_with('/actions/workflows/juniper.yml/dispatches','POST',
            {'ref':'main','inputs':{'build':'daily','publish_date':'2026-12-31'}})

    def test_active_and_early_are_ignored(self):
        self.recover(self.now.replace(hour=5))
        self.items.assert_not_called()
        self.items.return_value = [dict(id=12, status='queued')]
        self.recover(self.now)
        self.api.assert_not_called()

    def test_claim_and_listing_errors_block_dispatch(self):
        self.items.side_effect = [[], [], [{'name':'blocksaaz-2026-12-31-youtube_short'}]]
        with self.assertRaisesRegex(ValueError, 'reserved'):
            self.recover(self.now)
        self.items.side_effect = ConnectionError
        with self.assertRaises(ConnectionError):
            self.recover(self.now)
        self.api.assert_not_called()

    def test_reserved_push_can_only_retry_same_day_before_upload(self):
        from recovery import decision
        run = dict(id=12,event='push',head_branch='main',path='.github/workflows/juniper.yml',
                   repository=dict(full_name=gate.REPO),created_at='2026-12-31T01:48:00Z',
                   status='completed',conclusion='failure')
        history = dict(builds=[dict(run_id='12',date='2026-12-31')])
        for mode in ('push','workflow_dispatch'):
            run['event'] = mode
            self.assertTrue(decision(run,[],[],self.now.date(),history)[0])
            self.assertFalse(decision(run,[],[],self.now.date(),dict(builds=[]))[0])
            self.assertFalse(decision(run,[],[dict(name='blocksaaz-claim')],self.now.date(),history)[0])

    def test_published_only_on_matching_verified_record(self):
        import novelty
        row = dict(run_id='12',status='planned',files={'Short.mp4':'test'})
        with patch.dict(os.environ,GITHUB_EVENT_NAME='schedule',GITHUB_RUN_ID='12'), \
             patch.object(novelty,'save',side_effect=lambda token, change:change(dict(builds=[row]))):
            with self.assertRaises(ValueError):
                novelty.published('test')
            row['status']='ready'
            novelty.published('test')
            self.assertEqual(row['status'],'published')
            row['run_id']='13'
            with self.assertRaises(ValueError):
                novelty.published('test')


class RecoveryRouting(unittest.TestCase):
    def setUp(self):
        import recovery
        self.main = recovery.main
        self.day = dt.datetime.now(gate.IST).date().isoformat()
        self.archive = {'builds': []}
        self.enterContext(patch.dict(os.environ, GITHUB_EVENT_PATH='event', GH_TOKEN='test',
                                     GITHUB_EVENT_NAME='schedule'))
        self.enterContext(patch('novelty.history',return_value=(self.archive,None)))
        self.payload = self.enterContext(patch.object(Path,'read_text',return_value='{}'))
        self.dispatch = self.enterContext(patch.object(recovery,'recover_missing'))
        self.api = self.enterContext(patch.object(recovery,'api'))
        self.enterContext(patch.object(recovery,'items',return_value=[]))

    def test_only_timers_can_request_missing_recording(self):
        self.main()
        self.dispatch.assert_called_once()
        self.dispatch.reset_mock()
        os.environ['GITHUB_EVENT_NAME']='workflow_dispatch'
        self.main()
        self.dispatch.assert_not_called()
        self.api.assert_not_called()

    def test_success_and_ordinary_failure_cannot_loop(self):
        os.environ['GITHUB_EVENT_NAME']='workflow_run'
        for outcome in ('success','failure'):
            self.payload.return_value=json.dumps(dict(workflow_run=dict(id=8,event='push',conclusion=outcome)))
            self.main()
        self.dispatch.assert_not_called()
        self.api.assert_not_called()

    def test_regular_timer_keeps_published_episode(self):
        self.archive['builds']=[dict(run_id='8',date=self.day,status='published'),
                                dict(run_id='9',date=self.day,status='planned',slot='extra')]
        self.main()
        self.dispatch.assert_not_called()
        self.api.assert_not_called()

    def test_existing_reservation_never_starts_new_episode(self):
        self.archive['builds']=[dict(run_id='8',date=self.day,status='planned')]
        self.api.return_value=dict(id=8,event='push',head_branch='main',path='.github/workflows/juniper.yml',
            repository=dict(full_name=gate.REPO),created_at=self.day+'T02:00:00Z',
            status='completed',conclusion='failure')
        self.main()
        self.api.assert_called_with('/actions/runs/8/rerun-failed-jobs','POST')
        self.api.reset_mock()
        self.archive['builds'][0]['status']='published'
        self.main()
        self.dispatch.assert_not_called()
        self.api.assert_not_called()

    def test_only_one_alternate_before_packaging(self):
        import recovery
        day = dt.date.fromisoformat(self.day)
        row = dict(run_id='8', date=self.day, status='planned')
        self.archive['builds'] = [row]
        self.api.return_value = dict(id=8, event='push', head_branch='main',
            path='.github/workflows/juniper.yml', repository=dict(full_name=gate.REPO),
            created_at=self.day+'T02:00:00Z', status='completed', conclusion='failure')
        jobs = [dict(name='capture (portrait, 0)', conclusion='failure',
                     steps=[dict(name='Record Mineclonia and verify this layout', conclusion='failure')])]
        claims = []
        recovery.items.side_effect = lambda path,key: jobs if key=='jobs' else claims
        self.main()
        self.api.assert_called_with('/actions/workflows/juniper.yml/dispatches','POST',
            {'ref':'main','inputs':{'build':'daily','publish_date':self.day}})
        for change in [dict(slot='extra'),dict(replaces={}),dict(status='ready'),dict(status='published')]:
            self.assertFalse(recovery.failed_capture(row | change, day))
        jobs.append(dict(name='capture (landscape, 0)',conclusion='success',steps=[]))
        self.assertFalse(recovery.failed_capture(row, day))
        self.api.return_value['run_attempt']=2
        self.assertTrue(recovery.failed_capture(row, day))
        self.assertFalse(recovery.failed_capture(row | dict(replaces={'run_id':'2'},camera_revision=3), day))
        jobs.pop()
        jobs.append(dict(name='package',conclusion='success'))
        self.assertFalse(recovery.failed_capture(row, day))
        jobs.pop()
        claims.append(dict(name='blocksaaz-'+self.day+'-youtube_short'))
        self.assertFalse(recovery.failed_capture(row, day))


class RecoveryNetwork(unittest.TestCase):
    def test_only_transient_reads_retry(self):
        import recovery
        from http.client import RemoteDisconnected
        from unittest.mock import MagicMock
        with patch.dict(os.environ, GH_TOKEN='test'), patch.object(recovery, 'build_opener') as opener, \
                patch.object(recovery.time, 'sleep') as sleep:
            request=opener.return_value.open
            reply=MagicMock()
            reply.__enter__.return_value.read.return_value=b'{"total_count": 0}'
            request.side_effect=[RemoteDisconnected(), reply]
            self.assertEqual(recovery.api('/actions/artifacts'),{'total_count':0})
            self.assertEqual(request.call_count,2)
            sleep.assert_called_once_with(2)
            request.reset_mock()
            request.side_effect=RemoteDisconnected()
            with self.assertRaises(RemoteDisconnected):
                recovery.api('/actions/workflows/juniper.yml/dispatches','POST')
            self.assertEqual(request.call_count,1)
            request.reset_mock()
            with self.assertRaises(RemoteDisconnected):
                recovery.api('/actions/artifacts')
            self.assertEqual(request.call_count,3)
