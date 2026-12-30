"""Compare the exact release artwork with YouTube's public 16:9 image."""
import hashlib
import io
import json
import re
import sys
import time
import uuid
from pathlib import Path
from urllib.request import urlopen
from urllib.parse import urlsplit
from PIL import Image, ImageChops, ImageStat
import blocksaaz as b


def difference(ref, actual):
    def normal(image):
        return image.convert('RGB').resize((160,90), Image.Resampling.LANCZOS)
    return sum(ImageStat.Stat(ImageChops.difference(normal(ref), normal(actual))).mean)/3


def check(vid, ref):
    b.ensure(re.fullmatch('[a-zA-Z0-9_-]{11}',vid),'Invalid YouTube ID')
    for size in ['maxresdefault','hqdefault']:
        try:
            with urlopen('https://i.ytimg.com/vi/'+vid+'/'+size+'.jpg',timeout=12) as f:
                remote=Image.open(io.BytesIO(f.read(5_000_000)))
                if remote.width < 320: continue
                if remote.width*3==remote.height*4:
                    pad=remote.height//8
                    remote=remote.crop((0,pad,remote.width,remote.height-pad))
                score=difference(ref,remote)
                print('YouTube cover',size,'mean channel difference',round(score,2))
                return score
        except Exception as exc:
            print(size,'unavailable',type(exc).__name__,getattr(exc,'code',''))
    return None


def repair(vid, image):
    key,account=b.zernio_account('youtube')
    rows=b.api(b.ZERNIO+'posts?status=published&limit=30',key)['data']
    matches=[]
    for row in rows:
        ds=row.get('platforms',[])
        if len(ds)!=1 or row.get('status')!='published':continue
        d=ds[0]
        if d.get('accountId')!=account or d.get('platform')!='youtube' or d.get('status')!='published':continue
        try: target=b.youtube_id(d.get('platformPostUrl') or '')
        except b.Stop:continue
        if target==vid: matches.append(row)
    b.ensure(len(matches)==1,'Could not identify one owned post')
    pid=matches[0]['id']
    b.ensure(re.fullmatch('[a-zA-Z0-9_-]+',pid),'Invalid post reference')
    post=b.api(b.ZERNIO+'posts/'+pid,key)
    media=post.get('mediaItems') or []
    b.ensure(len(media)==1 and media[0].get('type')=='video','Unexpected media')
    url=media[0].get('thumbnail') or ''
    b.ensure(urlsplit(url).scheme=='https','Thumbnail absent from saved Zernio post')
    print('Verified the published destination and saved thumbnail field.')
    # No video, caption or other metadata is sent. Use the original post's own image.
    request_id=str(uuid.uuid5(uuid.NAMESPACE_URL,'BlockSaaz-cover/'+vid+'/'+hashlib.sha256(image).hexdigest()))
    job=b.api(b.ZERNIO+'posts/'+pid+'/edits',key,method='POST',
        headers={'Idempotency-Key':request_id},body=dict(platform='youtube',accountId=account,
        platformOptions=dict(thumbnailUrl=url)))
    jid=job['id']
    b.ensure(re.fullmatch('[a-zA-Z0-9_-]+',jid),'Invalid edit reference')
    for _ in range(20):
        if job.get('status') in ('completed','succeeded','success'):
            print('YouTube cover edit accepted.')
            return
        if job.get('status')=='failed':
            reason=str(job.get('error','')).lower()
            reason=re.sub(r'https?://[^\s]+|[a-zA-Z0-9_=-]{18,}|[\w.-]+@[\w.-]+','[redacted]',reason)
            print('Edit diagnostic',re.sub('[^a-z0-9 .,:_-]',' ',reason)[:350])
            if any(k in reason for k in ('verif','eligible','permission','forbidden','authorized','custom thumbnail')):
                raise b.Stop('YouTube declined custom thumbnail access. Check channel eligibility.')
            raise b.Stop('Zernio thumbnail edit failed. Inspect the post edit in Zernio.')
        time.sleep(5)
        job=b.api(b.ZERNIO+'jobs/'+jid,key)
    raise b.Stop('Thumbnail edit still pending.')


def main(vid,path,digest):
    raw=Path(path).read_bytes()
    b.ensure(hashlib.sha256(raw).hexdigest()==digest,'Incorrect tutorial artwork')
    ref=Image.open(io.BytesIO(raw))
    b.ensure(ref.size==(1280,720),'Unexpected thumbnail dimensions')
    for wait in (0,15):
        time.sleep(wait)
        score=check(vid,ref)
        if score is not None and score<13:
            print('Confirmed public tutorial artwork',vid)
            return
    b.ensure(score is not None and score>23,'Public cover could not be verified; no edit attempted')
    repair(vid,raw)
    for wait in (10,25,45):
        time.sleep(wait)
        score=check(vid,ref)
        if score is not None and score<13:
            print('Confirmed repaired tutorial artwork',vid)
            return
    raise b.Stop('Cover edit accepted but public image has not refreshed.')


if __name__=='__main__':
    try:main(*sys.argv[1:])
    except b.Stop as exc:sys.exit(str(exc))
    except Exception as exc:sys.exit('Cover check interrupted: '+type(exc).__name__)
