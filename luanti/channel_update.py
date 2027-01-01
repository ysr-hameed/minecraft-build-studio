"""One-off description update for the existing public BlockSaaz recordings only."""
import hashlib
import re
import sys
import time
import uuid
import blocksaaz as b
from channel import PAIRS, description
from community import game_for
from series_trigger import release_slot


def owned(row,account):
    targets=row.get('platforms') or []
    if len(targets)!=1 or row.get('status')!='published':return
    dest=targets[0]
    if (dest.get('status')!='published' or dest.get('accountId')!=account
            or dest.get('platform')!='youtube'):return
    try:return b.youtube_id(dest.get('platformPostUrl') or '')
    except b.Stop:return None


def edit(key,account,row,vid):
    pid=row.get('id','')
    b.ensure(re.fullmatch('[a-zA-Z0-9_-]+',pid),'Invalid post reference')
    post=b.api(b.ZERNIO+'posts/'+pid,key)
    old=post.get('content') or ''
    b.ensure(owned(post,account)==vid and old==row.get('content') and game_for(old)
             and not post.get('contentNotRetained'),'Post changed or unavailable')
    fresh=description(old,vid)
    if fresh==old:return 'already linked'
    b.ensure(fresh.startswith(old.rstrip()) and len(fresh.encode())<=5000,'Description limit')
    token='BlockSaaz/description/'+vid+'/'+hashlib.sha256(fresh.encode()).hexdigest()
    job=b.api(b.ZERNIO+'posts/'+pid+'/edits',key,method='POST',
              headers={'Idempotency-Key':str(uuid.uuid5(uuid.NAMESPACE_URL,token))},
              body=dict(platform='youtube',accountId=account,content=fresh))
    for _ in range(16):
        if job.get('status') in ('completed','succeeded','success'):
            target=(job.get('result') or {}).get('platformPostId',vid)
            b.ensure(target==vid,'Wrong edit receipt')
            return 'description updated'
        jid=job.get('id','')
        b.ensure(job.get('status')!='failed' and re.fullmatch('[a-zA-Z0-9_-]+',jid),'Description edit failed')
        time.sleep(3)
        job=b.api(b.ZERNIO+'jobs/'+jid,key)
    raise b.Stop('Edit still pending')


def main():
    b.scheduled()
    b.ensure(release_slot()=='extra','Only the requested extra release can update the archive')
    key,account=b.zernio_account('youtube')
    posts=b.api(b.ZERNIO+'posts?status=published&limit=50',key)['data']
    missing=[]
    for wide,short,_ in PAIRS:
        for vid in (wide,short):
            matches=[p for p in posts if owned(p,account)==vid]
            if len(matches)!=1:
                missing.append(vid)
                continue
            try:
                result=edit(key,account,matches[0],vid)
                print(vid,result)
            except b.Stop as exc:
                print(vid,str(exc))
                missing.append(vid)
    print('Unconfirmed videos',','.join(missing) or 'none')
    b.ensure(not missing,'Some archive descriptions need review')


if __name__=='__main__':
    try:main()
    except b.Stop as exc:sys.exit(str(exc))
    except Exception as exc:sys.exit('Description check stopped ('+type(exc).__name__+')')
