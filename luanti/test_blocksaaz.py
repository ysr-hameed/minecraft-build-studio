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
        output=print
        quiet=mock.patch('builtins.print',side_effect=lambda *a,**kw:output(*a,**kw) if 'file' in kw else None)
        quiet.start()
        self.addCleanup(quiet.stop)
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
        (self.root/'Thumbnail.jpg').write_bytes(b'test-thumbnail')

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
        with mock.patch('novelty.verify') as gate:
            self.assertEqual(app.package(self.root,'instagram_reel')[1],self.movie)
            gate.assert_called_once()
        os.environ['GITHUB_RUN_ID']='23'
        with self.assertRaises(ValueError):app.package(self.root,'instagram_reel')
        os.environ['GITHUB_RUN_ID']='22'
        self.movie.write_bytes(b'changed')
        with self.assertRaises(ValueError):app.package(self.root,'instagram_reel')

    def test_zernio_connection_check_is_read_only(self):
        os.environ.update(CHECK_PROVIDER='zernio',ZERNIO_API_KEY='test')
        row=dict(id='account',platform='youtube',username='@BlockSaaz',isActive=True)
        self.api.return_value=dict(data=[row])
        app.main('check','youtube_short')
        self.api.assert_called_once_with(app.ZERNIO+'accounts?platform=youtube&limit=10','test')
        for rows in ([],[row,row],[dict(row,username='other')],[dict(row,platform='instagram')],
                     [dict(row,isActive=False)],[dict(row,isParked=True)]):
            self.api.return_value=dict(data=rows)
            with self.assertRaises(app.Stop):app.main('check','youtube_short')
        self.assertTrue(all(not c.kwargs for c in self.api.call_args_list))

    @mock.patch('blocksaaz.time.sleep')
    def test_zernio_three_destinations(self,sleep):
        os.environ.update(BLOCKSAAZ_YT_VISIBILITY='private',BLOCKSAAZ_YT_KIDS='no')
        keys=set()
        for kind in app.FILES:
            platform=kind.split('_')[0]
            self.api.reset_mock()
            url='https://media.zernio.com/temp/video.mp4'
            signed='https://demo.r2.cloudflarestorage.com/temp/movie?signature=test'
            thumbnail=[]
            if kind=='youtube_tutorial':
                (self.root/'Thumbnail.jpg').write_bytes(b'jpeg-test')
                thumbnail=[dict(id='thumb',uploadUrl=signed,url='https://media.zernio.com/thumb.jpg'),None,dict(status='completed',url='https://media.zernio.com/thumb.jpg')]
            self.api.side_effect=[dict(id='abc',uploadUrl=signed,url=url),None,dict(status='completed',url=url),*thumbnail,
                                  dict(id='post',status='scheduled'),dict(id='post',status='published',
                                  platforms=[dict(platform=platform,status='published')])]
            draft=dict(caption='Reel',title='Test',description='Tutorial',tags=['Luanti'])
            app.zernio_post(self.movie,draft,('test','account'),'2026-12-29',kind,False)
            start,put,finish=self.api.call_args_list[:3]
            create,poll=self.api.call_args_list[-2:]
            self.assertEqual(put.args,(signed,))
            self.assertEqual(put.kwargs,dict(file=self.movie,method='PUT',empty=True))
            self.assertEqual(poll.args,(app.ZERNIO+'posts/post','test'))
            keys.add(create.kwargs['headers']['Idempotency-Key'])
            data=create.kwargs['body']
            self.assertTrue(data['publishNow'])
            expected=dict(type='video',url=url)
            if kind=='youtube_tutorial':
                expected['thumbnail']='https://media.zernio.com/thumb.jpg'
                self.assertEqual(self.api.call_args_list[4].kwargs['headers'],{'Content-Type':'image/jpeg'})
            self.assertEqual(data['mediaItems'],[expected])
            dest=data['platforms'][0]
            self.assertEqual(dest['platform'],platform)
            self.assertEqual(dest['accountId'],'account')
            if platform=='youtube':
                self.assertEqual(dest['platformOptions']['visibility'],'private')
                self.assertFalse(dest['platformOptions']['madeForKids'])
                self.assertEqual(data['tags'],draft['tags'])
            else:
                self.assertEqual(data['content'],'Reel')
                self.assertNotIn('tags',data)
        self.assertEqual(len(keys),3)

    def test_zernio_fails_closed(self):
        os.environ['BLOCKSAAZ_PUBLISH']='zernio'
        with self.assertRaisesRegex(app.Stop,'Missing ZERNIO_API_KEY'):app.zernio_account('youtube')
        args=(self.movie,dict(caption='Reel'),('test','account'),'2026-12-29','instagram_reel',False)
        self.api.return_value=dict(id='abc',uploadUrl='https://example.org/storage')
        with self.assertRaisesRegex(app.Stop,'storage address'):app.zernio_post(*args)
        self.assertEqual(self.api.call_count,1)
        url='https://media.zernio.com/temp/video.mp4'
        self.api.side_effect=[dict(id='abc',uploadUrl='https://demo.r2.cloudflarestorage.com/video',url=url),
                              None,dict(url=url,status='completed'),dict(id='post',status='failed')]
        with self.assertRaisesRegex(app.Stop,'did not publish'):app.zernio_post(*args)
        os.environ['GITHUB_EVENT_NAME']='workflow_dispatch'
        with self.assertRaisesRegex(app.Stop,'scheduled main'):app.main('post','instagram_reel')

    def test_draft_readback_never_publishes(self):
        url='https://media.zernio.com/temp/video.mp4'
        self.api.side_effect=[dict(id='abc',uploadUrl='https://demo.r2.cloudflarestorage.com/video',url=url),
                              None,dict(url=url,status='completed'),dict(id='post',status='draft'),
                              dict(id='post',status='draft',platforms=[dict(platform='instagram',accountId='account')],
                                   mediaItems=[dict(type='video',url=url)])]
        app.zernio_post(self.movie,dict(caption='Reel'),('test','account'),'2026-12-29',
                        'instagram_reel',False,draft=True)
        data=self.api.call_args_list[-2].kwargs['body']
        self.assertTrue(data['isDraft'])
        self.assertNotIn('publishNow',data)
        self.assertNotIn('scheduledFor',data)

    def test_public_tutorial_link(self):
        link='https://www.youtube.com/watch?v=abcdefghijk'
        for field,kind in [('caption','instagram_reel'),('description','youtube_short')]:
            data=app.with_link({field:'Credits'},kind,link,'Test Tutorial')
            self.assertIn('https://youtu.be/abcdefghijk',data[field])
            self.assertIn('Test Tutorial',data[field])
        for bad in ('https://youtube.com.example.org/watch?v=abcdefghijk','',link+'\nother','https://youtu.be/short'):
            with self.assertRaises(app.Stop):app.youtube_id(bad)

    def test_comment_whitelist(self):
        import community as c
        link='https://youtu.be/abcdefghijk'
        for question,expected in [('Where is the full tutorial?',link),('Is this Minecraft?','Luanti'),
                                   ('How many blocks did you use?','1,125')]:
            self.assertIn(expected,c.answer(question,link,1125))
        for text in ('tutorial is bad','video','how many blocks of gold?', 'like my channel','nice','what game? https://example.org'):
            self.assertIsNone(c.answer(text,link,1125))
        row={'platform':'youtube','canReply':True,'from':dict(id='user',isOwner=False),'id':'one'}
        self.assertTrue(c.eligible(row,'youtube'))
        for change in ({'from':dict(id='user',isOwner=True)},dict(replyCount=1),dict(parentId='p'),
                       dict(repliesHasMore=True),dict(isHidden=True),dict(canReply=False)):
            self.assertFalse(c.eligible({**row,**change},'youtube'))

    def test_comment_pipeline(self):
        import community as c
        os.environ.update(ZERNIO_API_KEY='fake',REPLIES='on')
        def account(p):return dict(data=[dict(id=p,platform=p,username='blocksaaz')])
        def post(p,url,caption):
            return dict(id=p,status='published',content=caption+'\nScripted Luanti gameplay in Minetest Game.',
                        platforms=[dict(platform=p,accountId=p,status='published',platformPostUrl=url)])
        posts=dict(data=[post('youtube','https://youtu.be/abcdefghijk','1,101 placements in 32 steps.\n00:00  Finished build and materials'),
                         post('instagram','https://www.instagram.com/reel/abc/','Full tutorial\nhttps://youtu.be/abcdefghijk\n')])
        row={'platform':'instagram','canReply':True,'from':dict(id='viewer',isOwner=False),'id':'one','message':'tutorial link?'}
        for live in (False,True):
            self.api.reset_mock()
            self.api.side_effect=[account('youtube'),account('instagram'),posts,dict(data=[]),dict(data=[row,row]),dict(id='reply')]
            c.scan(live)
            writes=[call for call in self.api.call_args_list if 'body' in call.kwargs]
            self.assertEqual(len(writes),int(live))
            if live:self.assertIn('https://youtu.be/abcdefghijk',writes[0].kwargs['body']['text'])
        os.environ['GITHUB_EVENT_NAME']='push'
        with self.assertRaises(app.Stop):c.scan(True)

    def test_tutorial_output_to_both_vertical_posts(self):
        from social import drafts
        from score import manifest
        day=dt.datetime.now(dt.timezone(dt.timedelta(hours=5,minutes=30))).date().isoformat()
        doc=dict(title='Red Inn',clicks=[],shots=[],daily=dict(date=day,kind='inn',shape=[5,4,0,2,5]))
        doc['media']=dict(track=manifest(doc))
        info=doc['recording']=recording(doc,'daily:'+day,'Daily 22','22','test')
        (self.root/'Plan.json').write_text(json.dumps(doc))
        for i,(layout,name) in enumerate((('World','Tutorial.mp4'),('Portrait','Short.mp4'))):
            (self.root/layout).mkdir()
            movie=(marker(info)+layout).encode()
            (self.root/name).write_bytes(movie)
            receipt=dict(recording=info,file=name,sha256=digest(movie),visual=str(i)*64)
            (self.root/layout/'Export.json').write_text(json.dumps(receipt))
        data=drafts(doc,[],[dict(frames=1225)])
        (self.root/'Social.json').write_text(json.dumps(data))
        os.environ.update(BLOCKSAAZ_PUBLISH='zernio',ZERNIO_API_KEY='fake',GITHUB_OUTPUT=str(self.root/'out'))
        old=Path.cwd()
        os.chdir(self.root)
        self.addCleanup(os.chdir,old)
        with mock.patch.object(app,'package',side_effect=lambda root,k:app.verify_recording(self.root,k,'22','test')):
            for kind in ('youtube_tutorial','youtube_short','instagram_reel'):
                platform=kind.split('_')[0]
                (self.root/'claim.txt').write_text('blocksaaz-'+day+'-'+kind)
                url='https://media.zernio.com/temp/movie.mp4'
                dest=dict(platform=platform,accountId='owner',status='published',
                          platformPostUrl='https://www.youtube.com/watch?v=abcdefghijk')
                thumbnail=[]
                if kind=='youtube_tutorial':
                    thumbnail=[dict(id='thumb',uploadUrl='https://demo.r2.cloudflarestorage.com/thumbnail',url='https://media.zernio.com/thumb.jpg'),
                               None,dict(url='https://media.zernio.com/thumb.jpg',status='completed')]
                self.api.side_effect=[dict(data=[dict(id='owner',platform=platform,username='blocksaaz')]),
                    dict(id='upload',uploadUrl='https://demo.r2.cloudflarestorage.com/video',url=url),
                    None,dict(url=url,status='completed'),*thumbnail,dict(id='receipt',status='published',platforms=[dest])]
                app.main('post',kind)
                text=self.api.call_args.kwargs['body']['content']
                if kind=='youtube_tutorial':
                    key,link=(self.root/'out').read_text().strip().split('=',1)
                    self.assertEqual((key,link),('tutorial','https://youtu.be/abcdefghijk'))
                    os.environ.update(TUTORIAL_LINK=link,REQUIRE_TUTORIAL='yes')
                else:
                    self.assertIn(link,text)
                    self.assertIn(data['youtube_tutorial']['title'],text)
                    self.assertIn(attribution(doc),text)
        os.environ['TUTORIAL_LINK']=''
        with self.assertRaises(app.Stop):app.verify_recording(self.root,'instagram_reel','22','test')
        os.environ.update(BLOCKSAAZ_YT_VISIBILITY='unlisted',TUTORIAL_LINK=link)
        self.assertNotIn(link,app.verify_recording(self.root,'instagram_reel','22','test')[2]['caption'])


class SeriesLinks(TestCase):
    def test_current_game_and_matching_not_related_video(self):
        import community as c
        from channel import description,EMAIL,INSTAGRAM
        def post(pid,url,text):
            return dict(id=pid,status='published',content=description(text+
                    '\nRecorded in Mineclonia on Luanti\nhttps://github.com/mineclonia-mirror/mineclonia'),
                    platforms=[dict(platform='youtube',accountId='verified',status='published',platformPostUrl=url)])
        base='https://youtu.be/'
        long=post('long',base+'a1b2c3d4e5f','802 placements in 24 steps.\n00:00  Finished build / 1. Start\n65 × Glass')
        short=post('short',base+'aabbccddee1','#Shorts')
        short['content']=app.with_link(dict(description=short['content']),'youtube_short',base+'a1b2c3d4e5f','Spruce House')['description']
        unrelated=post('other',base+'bcdefghijkl','#Shorts')
        rows=list(c.episodes([short,unrelated,long],{'youtube':'verified'}))
        self.assertEqual([row[1] for row in rows],['short','long'])
        self.assertEqual(rows[0][2],base+'a1b2c3d4e5f')
        for question,expected in [('bhai game ka naam?','Mineclonia'),('tutorial link plz',rows[0][2]),
                                  ('how much glass?', '65 × glass'),('how many blocks?', '802')]:
            self.assertIn(expected,c.answer(question,*rows[0][2:]))
        self.assertIsNone(c.answer('how much wood?',*rows[0][2:]))
        self.assertIn(EMAIL,short['content'])
        self.assertIn(INSTAGRAM,long['content'])
        self.assertEqual(description(long['content']),long['content'])

    def test_first_comment_only_for_public_short(self):
        link='https://youtu.be/abcdefghijk'
        draft=app.with_link(dict(title='Short',description='Body',tags=[]),'youtube_short',link,'Build a cabin | Tutorial')
        self.assertIn(link,draft['firstComment'])
        self.assertIn('Build a cabin',draft['firstComment'])
        self.assertNotIn('firstComment',app.with_link(dict(caption='Body'),'instagram_reel',link,'Build a cabin'))
        for visibility,kids,enabled in [('public','no',True),('private','no',False),('public','yes',False)]:
            signed='https://upload.r2.cloudflarestorage.com/movie'
            url='https://media.zernio.com/clip'
            replies=[dict(id='upload',uploadUrl=signed,url=url),None,dict(status='completed',url=url),
                     dict(id='post',status='published',platforms=[dict(platform='youtube',status='published')])]
            with tempfile.TemporaryDirectory() as tmp,mock.patch.object(app,'api',side_effect=replies) as api, \
                 mock.patch.dict(os.environ,dict(BLOCKSAAZ_YT_VISIBILITY=visibility,BLOCKSAAZ_YT_KIDS=kids)):
                file=Path(tmp)/'Short.mp4'
                file.write_bytes(b'test')
                app.zernio_post(file,draft,('test','account'),'test','youtube_short',False)
                options=api.call_args.kwargs['body']['platforms'][0]['platformOptions']
                self.assertEqual('firstComment' in options,enabled)

    def test_archive_edit_preserves_old_text_and_checks_destination(self):
        import channel_update as archive
        text='Scripted Luanti gameplay in Minetest Game.\n00:00 Start'
        row=dict(id='owned',content=text,status='published',platforms=[dict(platform='youtube',
            accountId='account',status='published',platformPostUrl='https://youtu.be/abcdefghijk')])
        with mock.patch.object(app,'api',side_effect=[row,dict(status='completed')]) as api:
            archive.edit('key','account',row,'abcdefghijk')
            body=api.call_args.kwargs['body']
            self.assertEqual(set(body),{'accountId','platform','content'})
            self.assertTrue(body['content'].startswith(text))
        with mock.patch.object(app,'api',return_value=row) as api,self.assertRaises(app.Stop):
            archive.edit('key','other',row,'abcdefghijk')
        self.assertEqual(api.call_count,1)
