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
