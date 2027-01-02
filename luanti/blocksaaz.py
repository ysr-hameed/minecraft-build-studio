"""Owner-operated publishing for the scheduled BlockSaaz series."""
import datetime as dt
import json
import os
from series_trigger import series_event, release_slot
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import time
import uuid
from urllib.error import HTTPError, URLError
from http.client import IncompleteRead, RemoteDisconnected
from urllib.parse import urlencode, urlsplit
from urllib.request import build_opener, HTTPRedirectHandler, Request

from delivery import validate_files
from media import attribution

REPO='ysr-hameed/minecraft-build-studio'
HANDLE='blocksaaz'
GRAPH='https://graph.facebook.com/v27.0/'
ZERNIO='https://api.zernio.com/v2/'
YT='https://www.googleapis.com/youtube/v3/'
UPLOAD='https://www.googleapis.com/upload/youtube/v3/videos'
FILES={'youtube_short':'Short.mp4','youtube_tutorial':'Tutorial.mp4','instagram_reel':'Short.mp4'}


class Stop(Exception):
    """Only fixed, non-sensitive messages may reach public Actions logs."""


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self,*args):
        return None


def ensure(ok,message):
    if not ok:raise Stop(message)


def secret(name):
    value=os.environ.get(name,'').strip()
    ensure(value,'Missing '+name+' in Actions secrets')
    return value


def api(url,token='',*,form=None,body=None,file=None,method=None,headers=None,location=False,empty=False):
    h={'Accept':'application/json','User-Agent':'BlockSaaz-GitHub'}
    if token:h['Authorization']='Bearer '+token
    data=None
    if form is not None:
        data=urlencode(form).encode()
        h['Content-Type']='application/x-www-form-urlencoded'
    if body is not None:
        data=json.dumps(body).encode()
        h['Content-Type']='application/json'
    if file is not None:
        data=file.open('rb')
        h.update({'Content-Type':'video/mp4','Content-Length':str(file.stat().st_size)})
    try:
        req=Request(url,data=data,headers={**h,**(headers or {})},method=method)
        read_only=req.get_method()=='GET' and data is None
        for attempt in range(3):
            try:
                with build_opener(NoRedirect).open(req,timeout=45 if read_only else 240) as reply:
                    if empty:return
                    if location:return reply.headers.get('Location','')
                    return json.loads(reply.read(1000000))
            except HTTPError as err:
                if not read_only or attempt==2 or err.code not in (502,503,504):
                    raise
                err.close()
            except (URLError,RemoteDisconnected,IncompleteRead,TimeoutError,ConnectionError):
                if not read_only or attempt==2:
                    raise
            print('Temporary read error. Retrying verification on',urlsplit(url).hostname,flush=True)
            time.sleep(2**(attempt+1))
    except HTTPError as e:
        if url.startswith(ZERNIO) and e.code==402:
            raise Stop('Zernio blocked this workspace on billing. Check the free allowance. No paid retry.') from None
        raise Stop(f'{urlsplit(url).hostname} returned HTTP {e.code}. Check permissions and limits.') from None
    finally:
        if file is not None:data.close()


def youtube():
    auth=api('https://oauth2.googleapis.com/token',form={
        'client_id':secret('BLOCKSAAZ_YT_CLIENT_ID'),
        'client_secret':secret('BLOCKSAAZ_YT_CLIENT_SECRET'),
        'refresh_token':secret('BLOCKSAAZ_YT_REFRESH_TOKEN'),
        'grant_type':'refresh_token'})
    token=auth['access_token']
    if 'scope' in auth:
        ensure('https://www.googleapis.com/auth/youtube.upload' in auth['scope'].split(),
               'Authorize youtube.upload with the channel owner')
    mine=api(YT+'channels?part=id&mine=true',token)['items']
    expected=api(YT+'channels?part=id&forHandle='+HANDLE,token)['items']
    ensure(len(mine)==len(expected)==1 and mine[0]['id'] and mine[0]['id']==expected[0]['id'],
           'YouTube account mismatch. Select @blocksaaz during Google authorization.')
    return token,mine[0]['id']


def instagram():
    token=secret('BLOCKSAAZ_IG_PAGE_TOKEN')
    page=api(GRAPH+'me?fields=instagram_business_account',token)
    account=page.get('instagram_business_account',{}).get('id','')
    ensure(re.fullmatch('[0-9]+',account),'Use a Page token linked to a professional Instagram account')
    profile=api(GRAPH+account+'?fields=id,username',token)
    ensure(profile['id']==account and profile['username'].lower()==HANDLE,
           'Instagram account mismatch. Select the Page linked to @blocksaaz.')
    return token,account


def send_youtube(file,copy,auth,synthetic):
    token,channel=auth
    privacy=os.getenv('BLOCKSAAZ_YT_VISIBILITY') or 'public'
    ensure(privacy in ('public','unlisted','private'),'Invalid YouTube visibility')
    status={'privacyStatus':privacy}
    if synthetic:status['containsSyntheticMedia']=True
    audience=os.getenv('BLOCKSAAZ_YT_KIDS','')
    if audience:
        ensure(audience in ('yes','no'),'Set the YouTube audience to yes or no')
        status['selfDeclaredMadeForKids']=audience=='yes'
    snippet={k:copy[k] for k in ('title','description','tags')}
    snippet.update(categoryId='20',defaultLanguage='en')
    session=api(UPLOAD+'?uploadType=resumable&part=snippet,status',token,
                body={'snippet':snippet,'status':status},location=True,
                headers={'X-Upload-Content-Type':'video/mp4','X-Upload-Content-Length':str(file.stat().st_size)})
    addr=urlsplit(session)
    ensure(addr.scheme=='https' and addr.netloc in ('www.googleapis.com','youtube.googleapis.com')
           and addr.path=='/upload/youtube/v3/videos','Unexpected YouTube upload address')
    result=api(session,token,file=file,method='PUT')
    ensure(result.get('id') and result['snippet']['channelId']==channel,'Check the uploaded video in Studio')
    ensure(result['status']['privacyStatus']==privacy,'Uploaded with different visibility. Check YouTube Studio.')
    if file.name == 'Tutorial.mp4':
        api('https://www.googleapis.com/upload/youtube/v3/thumbnails/set?videoId='+result['id'],
            token, file=file.parent/'Thumbnail.jpg', method='POST', headers={'Content-Type':'image/jpeg'})
    return 'https://www.youtube.com/watch?v='+result['id'] if privacy=='public' else ''


def send_reel(file,copy,auth,synthetic):
    token,account=auth
    with tempfile.TemporaryDirectory() as folder:
        reel=Path(folder)/'Reel.mp4'
        # Meta expects a front index and no edit lists. Copy both streams losslessly.
        subprocess.run(['ffmpeg','-v','error','-nostdin','-i',file,'-map','0:v:0','-map','0:a:0',
                        '-c','copy','-use_editlist','0','-movflags','+faststart',reel],check=True)
        form={'media_type':'REELS','upload_type':'resumable','caption':copy['caption']}
        if synthetic:form['is_ai_generated']='true'
        container=api(GRAPH+account+'/media',token,form=form)['id']
        ensure(re.fullmatch('[0-9]+',container),'Invalid Instagram upload container')
        outcome=api('https://rupload.facebook.com/ig-api-upload/v27.0/'+container,
                    file=reel,headers={'Authorization':'OAuth '+token,'offset':'0',
                                       'file_size':str(reel.stat().st_size),'Content-Type':'application/octet-stream'})
        ensure(outcome.get('success') is True,'Instagram rejected the Reel upload')
    for attempt in range(6):
        if attempt:time.sleep(60)
        state=api(GRAPH+container+'?fields=status_code',token)['status_code']
        if state=='FINISHED':
            post=api(GRAPH+account+'/media_publish',token,form={'creation_id':container})
            ensure(post.get('id'),'Check Instagram for a publication receipt')
            return
        ensure(state=='IN_PROGRESS','Check the Reel processing status on Instagram')
    raise Stop('Instagram processing took over five minutes. No publish call was sent.')


def scheduled():
    ensure(os.getenv('GITHUB_REPOSITORY')==REPO and os.getenv('GITHUB_REF')=='refs/heads/main'
           and series_event(),'Only the scheduled main workflow can publish')


def package(root,kind):
    scheduled()
    result = verify_recording(root,kind,os.environ['GITHUB_RUN_ID'],os.environ['GITHUB_SHA'])
    from novelty import verify
    doc = json.loads((root/'Plan.json').read_text())
    ensure(doc['daily'].get('slot','daily') == release_slot(),'Wrong release slot')
    verify(root, doc, secret('GH_TOKEN'))
    return result


def youtube_id(link):
    match=re.fullmatch(r'https://(?:(?:www[.])?youtube[.]com/(?:watch[?]v=|shorts/)|youtu[.]be/)([A-Za-z0-9_-]{11})',link)
    ensure(match,'Missing or invalid YouTube tutorial link')
    return match[1]


def with_link(copy,kind,link,title):
    url='https://youtu.be/'+youtube_id(link)
    field='caption' if kind=='instagram_reel' else 'description'
    lead=f'Full tutorial on YouTube @blocksaaz\n{url}\n{title}'
    text=lead+'\n\n'+copy[field]
    ensure(len(text.encode())<=5000 and (field!='caption' or len(text)<=2200),'Caption too long')
    result=dict(copy,**{field:text})
    if kind=='youtube_short':
        from channel import first_comment
        result['firstComment']=first_comment(title,url)
    return result


def verify_recording(root,kind,run,sha):
    day=dt.datetime.now(dt.timezone(dt.timedelta(hours=5,minutes=30))).date().isoformat()
    doc,_=validate_files(lambda name:(root/name).read_bytes(),run,sha,
                         'daily:'+day,'Daily '+run)
    ensure(doc['daily']['date']==day,'Stale daily video')
    drafts=json.loads((root/'Social.json').read_text())
    copy=drafts[kind]
    ensure(drafts['run_id']==run and copy['file']==FILES[kind],'Draft and video do not match')
    ig=kind=='instagram_reel'
    link=os.getenv('TUTORIAL_LINK','')
    if kind!='youtube_tutorial' and os.getenv('BLOCKSAAZ_PUBLISH')!='instagram' and (
            os.getenv('BLOCKSAAZ_YT_VISIBILITY') or 'public')=='public' and os.getenv('REQUIRE_TUTORIAL')=='yes':
        copy=with_link(copy,kind,link,drafts['youtube_tutorial']['title'])
    text=copy['caption' if ig else 'description']
    ensure(attribution(doc,kind=='youtube_tutorial') in text and len(text.encode())<=5000
           and (len(text)<=2200 if ig else 0<len(copy['title'])<=100),'Check caption and credits')
    # Keep the existing date check. Namespace both the claim and the provider
    # idempotency key by the slot bound into the verified recording.
    key=day+'-extra' if doc['daily'].get('slot')=='extra' else day
    return key,root/FILES[kind],copy,bool((doc['media'].get('track') or {}).get('ai'))


def reserve(day,kind):
    # The workflow serializes each destination and saves this marker BEFORE
    # sending bytes. A timeout after publication must not cause a second post.
    name=f'blocksaaz-{day}-{kind}'
    entries=api(f'https://api.github.com/repos/{REPO}/actions/artifacts?name='+name,secret('GH_TOKEN'))
    ensure(entries['total_count']==0,'An upload already started today. Check the account before retrying.')
    Path('claim.txt').write_text(name+'\n')
    with open(os.environ['GITHUB_OUTPUT'],'a') as out:print('claim='+name,file=out)


def zernio_account(platform):
    key=secret('ZERNIO_API_KEY')
    response=api(ZERNIO+'accounts?platform='+platform+'&limit=10',key)
    rows=response['data']
    ensure(len(rows)==1 and not (response.get('pagination') or {}).get('hasMore'),
           'Connect exactly one '+platform+' account in the BlockSaaz Zernio profile.')
    row=rows[0]
    ensure(row.get('platform')==platform and
           (row.get('username') or '').strip().removeprefix('@').lower()==HANDLE,
           'Zernio username mismatch. Check @blocksaaz in Connections.')
    ensure(row.get('isActive') is not False and not row.get('isParked') and
           not row.get('isDisconnected') and row.get('status') not in ('inactive','parked','disconnected'),
           'Reconnect or unpark @blocksaaz in Zernio.')
    ensure(re.fullmatch(r'[a-zA-Z0-9_-]+',row['id']),'Missing Zernio account ID')
    return key,row['id']


def zernio_post(file,copy,auth,day,kind,synthetic,*,draft=False):
    key,account=auth
    ig=kind=='instagram_reel'
    platform='instagram' if ig else 'youtube'
    options={}
    target=dict(platform=platform,accountId=account,platformOptions=options)
    body=dict(content=copy['caption' if ig else 'description'],platforms=[target])
    body['isDraft' if draft else 'publishNow']=True
    if ig:
        options['shareToFeed']=True
        if synthetic:options['isAiGenerated']=True
    else:
        visibility=os.getenv('BLOCKSAAZ_YT_VISIBILITY') or 'public'
        audience=os.getenv('BLOCKSAAZ_YT_KIDS','')
        ensure(visibility in ('public','private','unlisted') and audience in ('','yes','no'),
               'Check YouTube visibility and audience settings')
        options.update(title=copy['title'],visibility=visibility,categoryId='20')
        if (not draft and kind=='youtube_short' and visibility=='public'
                and audience!='yes' and copy.get('firstComment')):
            options['firstComment']=copy['firstComment']
        if audience:options['madeForKids']=audience=='yes'
        if synthetic:options['containsSyntheticMedia']=True
        body['tags']=copy['tags']
    # A repeat for the same day and destination must not create another post.
    def write(path,label,payload=None):
        if draft:label='draft-'+label
        request_id=uuid.uuid5(uuid.NAMESPACE_URL,f'{REPO}/{day}/{kind}/{label}')
        return api(ZERNIO+path,key,method='POST',body=payload,
                   headers={'Idempotency-Key':str(request_id)})

    def transfer(asset, content_type, prefix=''):
        size=asset.stat().st_size
        limit=2000000 if prefix else (300000000 if ig else 5000000000)
        ensure(0<size<=limit,'Check media size for Zernio')
        upload=write('media/uploads',prefix+'open',dict(filename=asset.name,contentType=content_type,size=size))
        uid=upload['id']
        addr=urlsplit(upload['uploadUrl'])
        ensure(re.fullmatch(r'[A-Za-z0-9_-]+=*',uid) and addr.scheme=='https' and
               re.fullmatch(r'[a-zA-Z0-9.-]+[.]r2[.]cloudflarestorage[.]com',addr.netloc),
               'Unexpected Zernio storage address')
        # Only the signed storage URL authenticates this PUT.
        extra={'headers':{'Content-Type':content_type}} if prefix else {}
        api(upload['uploadUrl'],file=asset,method='PUT',empty=True,**extra)
        done=write('media/uploads/'+uid+'/complete',prefix+'complete')
        ensure(done.get('status')=='completed' and done.get('url')==upload.get('url')
               and urlsplit(done['url']).scheme=='https','Zernio did not confirm the media')
        return done['url']

    media=dict(type='video',url=transfer(file,'video/mp4'))
    if kind=='youtube_tutorial':
        media['thumbnail']=transfer(file.parent/'Thumbnail.jpg','image/jpeg','thumbnail-')
    body['mediaItems']=[media]
    print('Video received. Saving draft.' if draft else 'Video received. Submitting post.')
    post=write('posts','publish',body)
    pid=post['id']
    ensure(re.fullmatch(r'[a-zA-Z0-9_-]+',pid),'Missing Zernio post ID')
    if draft:
        saved=api(ZERNIO+'posts/'+pid,key)
        ensure(saved.get('status')=='draft' and len(saved['platforms'])==1
               and saved['platforms'][0]['platform']==platform
               and saved['platforms'][0].get('accountId',account)==account,'Unexpected draft destination')
        ensure(len(saved['mediaItems'])==1 and saved['mediaItems'][0].get('type')=='video'
               and saved['mediaItems'][0].get('url'),'Missing video in draft')
        print('Verified unpublished draft for',kind)
        return
    for _ in range(40):
        if post['status']=='published':
            destinations=post['platforms']
            ensure(len(destinations)==1 and destinations[0].get('platform')==platform
                   and destinations[0].get('accountId',account)==account
                   and destinations[0].get('status')=='published',
                   'Check the Zernio post destination')
            print('Zernio confirmed publication for',kind)
            if options.get('firstComment'):
                print('Paired first comment requested. Verify in the comment thread.')
            link=destinations[0].get('platformPostUrl') or ''
            if (ig or options['visibility']=='public') and re.fullmatch(
                    r'https://(?:www[.])?(?:youtube[.]com|instagram[.]com|youtu[.]be)/[a-zA-Z0-9_/?=-]+',link):
                print('Published video',link)
            return link
        ensure(post['status'] in ('scheduled','publishing','pending','processing','uploading'),
               'Zernio did not publish. Check the post in the Zernio dashboard.')
        time.sleep(15)
        post=api(ZERNIO+'posts/'+pid,key)
    raise Stop('Zernio delivery unconfirmed. Check its dashboard before retrying.')


def main(action,kind):
    ensure(kind in FILES,'Unknown destination')
    ig=kind=='instagram_reel'
    platform='instagram' if ig else 'youtube'
    use_zernio=(os.getenv('BLOCKSAAZ_PUBLISH')=='zernio' if action!='check'
                else os.getenv('CHECK_PROVIDER')=='zernio')
    if action!='check':
        ensure(action in ('prepare','post') and os.getenv('BLOCKSAAZ_PUBLISH') in ('both',platform,'zernio'),
               'Publishing is disabled')
        day,file,copy,synthetic=package(Path('Studio'),kind)
    auth=zernio_account(platform) if use_zernio else (instagram() if ig else youtube())
    print('Verified @blocksaaz on',platform)
    if action=='check':return
    if action=='prepare':
        reserve(day,kind)
        return
    ensure(Path('claim.txt').read_text().strip()==f'blocksaaz-{day}-{kind}','Missing upload reservation')
    if use_zernio:
        link=zernio_post(file,copy,auth,day,kind,synthetic)
    else:
        link=(send_reel if ig else send_youtube)(file,copy,auth,synthetic)
    if kind=='youtube_tutorial' and (os.getenv('BLOCKSAAZ_YT_VISIBILITY') or 'public')=='public':
        video=youtube_id(link or '')
        with open(os.environ['GITHUB_OUTPUT'],'a') as out:
            print('tutorial=https://youtu.be/'+video,file=out)
    print('Upload accepted for @blocksaaz',kind)


if __name__=='__main__':
    try:main(*sys.argv[1:])
    except Stop as e:sys.exit(str(e))
    except Exception as e:
        # Network exceptions can contain signed URLs and request headers.
        sys.exit('BlockSaaz check or upload failed ('+type(e).__name__+'). See BLOCKSAAZ.md.')
