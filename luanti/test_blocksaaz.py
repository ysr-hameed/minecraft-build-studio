"""No credentials, live calls or posts. Exercise the scheduled publisher."""
from pathlib import Path
import datetime as dt
import json
import os
import tempfile
from unittest import TestCase, mock

import blocksaaz as app
from delivery import digest, marker, recording
from media import attribution


class Publishing(TestCase):
    def setUp(self):
        env=mock.patch.dict(os.environ,dict(GITHUB_RUN_ID='22',GITHUB_SHA='test',
            GITHUB_REPOSITORY=app.REPO,GITHUB_REF='refs/heads/main',GITHUB_EVENT_NAME='schedule',
            BLOCKSAAZ_PUBLISH='both',BLOCKSAAZ_YT_CLIENT_ID='client',BLOCKSAAZ_YT_CLIENT_SECRET='secret',
            BLOCKSAAZ_YT_REFRESH_TOKEN='refresh',BLOCKSAAZ_IG_PAGE_TOKEN='page',GH_TOKEN='github'),clear=True)
        env.start()
        self.addCleanup(env.stop)
        api=mock.patch.object(app,'api')
        self.api=api.start()
        self.addCleanup(api.stop)
        directory=tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root=Path(directory.name)
        self.movie=self.root/'Short.mp4'
        self.movie.write_bytes(b'test')

    def test_reject_wrong_accounts(self):
        self.api.side_effect=[dict(access_token='o'),dict(items=[dict(id='other')]),
                              dict(items=[dict(id='wanted')]),dict(instagram_business_account=dict(id='12')),
                              dict(id='12',username='other')]
        for fn in (app.youtube,app.instagram):
            with self.assertRaisesRegex(app.Stop,'mismatch'):fn()
        self.assertFalse(any('file' in c.kwargs for c in self.api.call_args_list))

    def test_manual_runs_and_retries(self):
        os.environ['GITHUB_EVENT_NAME']='workflow_dispatch'
        with self.assertRaises(app.Stop):app.main('post','instagram_reel')
        self.api.assert_not_called()
        self.api.return_value={'total_count':1}
        with self.assertRaisesRegex(app.Stop,'already started'):app.reserve('2026-12-28','youtube_short')

    def test_youtube(self):
        identity=dict(items=[dict(id='channel')])
        self.api.side_effect=[dict(access_token='o'),identity,identity,app.UPLOAD+'?upload_id=sample',
                              dict(id='ok',snippet=dict(channelId='channel'),status=dict(privacyStatus='private'))]
        os.environ['BLOCKSAAZ_YT_VISIBILITY']='private'
        copy=dict(title='Example',description='Example description',tags=['Luanti'])
        app.send_youtube(self.movie,copy,app.youtube(),False)
        self.assertEqual(self.api.call_args.kwargs['method'],'PUT')
        self.assertEqual(self.api.call_args_list[-2].kwargs['body']['status'],{'privacyStatus':'private'})
        self.api.side_effect=['https://example.com/upload/youtube/v3/videos']
        with self.assertRaises(app.Stop):app.send_youtube(self.movie,copy,('o','channel'),False)

    @mock.patch('blocksaaz.subprocess.run')
    @mock.patch('blocksaaz.time.sleep')
    def test_instagram(self,sleep,ffmpeg):
        ffmpeg.side_effect=lambda cmd,**kw:Path(cmd[-1]).write_bytes(b'reel')
        self.api.side_effect=[dict(instagram_business_account=dict(id='12')),dict(id='12',username='BlockSaaz'),
                              dict(id='33'),dict(success=True),dict(status_code='IN_PROGRESS'),
                              dict(status_code='FINISHED'),dict(id='44')]
        app.send_reel(self.movie,dict(caption='Test'),app.instagram(),False)
        sleep.assert_called_once_with(60)
        self.assertEqual(self.api.call_args.args[0],app.GRAPH+'12/media_publish')
        self.assertEqual(self.api.call_args.kwargs['form'],{'creation_id':'33'})
        self.api.side_effect=[dict(id='33'),dict(success=True),dict(status_code='ERROR')]
        with self.assertRaises(app.Stop):app.send_reel(self.movie,dict(caption='Test'),('o','12'),False)
        self.assertIn('status_code',self.api.call_args.args[0])

    def test_current_recording_only(self):
        day=dt.datetime.now(dt.timezone(dt.timedelta(hours=5,minutes=30))).date().isoformat()
        doc=dict(title='Test',clicks=[],daily=dict(date=day),media={})
        info=doc['recording']=recording(doc,'daily:'+day,'Daily 22','22','test')
        (self.root/'Plan.json').write_text(json.dumps(doc))
        for i,(layout,name) in enumerate((('World','Tutorial.mp4'),('Portrait','Short.mp4'))):
            (self.root/layout).mkdir()
            movie=(marker(info)+layout).encode()
            (self.root/name).write_bytes(movie)
            receipt=dict(recording=info,file=name,sha256=digest(movie),visual=str(i)*64)
            (self.root/layout/'Export.json').write_text(json.dumps(receipt))
        social=dict(run_id='22',instagram_reel=dict(file='Short.mp4',caption=attribution(doc)))
        (self.root/'Social.json').write_text(json.dumps(social))
        self.assertEqual(app.package(self.root,'instagram_reel')[1],self.movie)
        os.environ['GITHUB_RUN_ID']='23'
        with self.assertRaises(ValueError):app.package(self.root,'instagram_reel')
        os.environ['GITHUB_RUN_ID']='22'
        self.movie.write_bytes(b'changed')
        with self.assertRaises(ValueError):app.package(self.root,'instagram_reel')
