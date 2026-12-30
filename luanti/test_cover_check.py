import hashlib
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from PIL import Image
import cover_check as cover


class CoverTest(unittest.TestCase):
    def setUp(self):
        folder=self.enterContext(tempfile.TemporaryDirectory())
        self.file=Path(folder)/'Thumbnail.jpg'
        Image.new('RGB',(1280,720),'teal').save(self.file)
        self.args=('abcdefghijk',self.file,hashlib.sha256(self.file.read_bytes()).hexdigest())
        self.enterContext(patch.dict(os.environ,BLOCKSAAZ_PUBLISH='zernio'))
        self.enterContext(patch.object(cover.time,'sleep'))
        self.check=self.enterContext(patch.object(cover,'check'))
        self.repair=self.enterContext(patch.object(cover,'repair'))

    def test_match_unavailable_uncertain_and_stale_do_not_edit(self):
        self.check.return_value=1
        cover.main(*self.args)
        for score in (None,18):
            self.check.return_value=score
            with self.assertRaises(cover.b.Stop):cover.main(*self.args)
        with self.assertRaises(cover.b.Stop):cover.main(*self.args[:2],'wrong')
        self.repair.assert_not_called()

    def test_wait_for_cache_before_correcting(self):
        self.check.side_effect=[78,73,6]
        cover.main(*self.args)
        self.repair.assert_not_called()
        self.check.side_effect=[78,70,70,6]
        cover.main(*self.args)
        self.repair.assert_called_once_with(self.args[0],self.file.read_bytes())


class EditTest(unittest.TestCase):
    def setUp(self):
        self.enterContext(patch.object(cover.b,'zernio_account',return_value=('test','verified')))
        self.api=self.enterContext(patch.object(cover.b,'api'))
        self.dest=dict(status='published',platform='youtube',accountId='verified',
                       platformPostUrl='https://youtu.be/abcdefghijk')
        self.row=dict(id='post',status='published',platforms=[self.dest],
                      mediaItems=[dict(type='video',thumbnail='https://example.org/cover.jpg')])

    def test_refuse_wrong_account_or_video(self):
        for change in (dict(accountId='other'),dict(platformPostUrl='https://youtu.be/zyxwvutsrqp')):
            self.api.side_effect=[dict(data=[self.row]),dict(self.row,platforms=[dict(self.dest,**change)])]
            with self.assertRaises(cover.b.Stop):cover.repair('abcdefghijk',b'jpeg')
        self.assertTrue(all(not c.kwargs for c in self.api.call_args_list))

    def test_only_edit_thumbnail_when_permission_denied(self):
        self.api.side_effect=[dict(data=[self.row]),self.row,
                              dict(id='job',status='failed',errors=[dict(code='forbidden')])]
        with self.assertRaisesRegex(cover.b.Stop,'permission denied'):cover.repair('abcdefghijk',b'jpeg')
        self.assertEqual(self.api.call_count,3)
        call=self.api.call_args_list[-1]
        self.assertEqual(call.args[0],cover.b.ZERNIO+'posts/post/edits')
        self.assertEqual(call.kwargs['body'],dict(platform='youtube',accountId='verified',
            platformOptions=dict(thumbnailUrl='https://example.org/cover.jpg')))
