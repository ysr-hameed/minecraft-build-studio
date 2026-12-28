"""Reply to narrow, factual questions on recent BlockSaaz episodes. Never log the thread."""
import datetime as dt
import os, re, sys, uuid
from urllib.parse import quote, urlencode
import blocksaaz as b

# Match whole questions. Do not send audience text or personal data to models.
QUESTIONS={
    'link':r'(?:where(?: is| can i (?:watch|find)|s) (?:the |this |your )?(?:full )?(?:tutorial|video)(?: link)?|(?:full )?(?:tutorial|video)(?: link)?(?: please| pls)?|(?:can (?:you|i) (?:share|send|get|have) (?:the )?(?:full )?tutorial(?: link)?))',
    'game':r'(?:what (?:game|game name) is (?:it|this|that)|which game(?: is (?:this|it|that))?|what game are you playing|game name(?: please| pls)?|is (?:this|it|that) (?:minecraft|luanti|java|bedrock))',
    'count':r'(?:how many blocks(?: (?:did you use|are there|in total|do i need|is this|does this take|for this build))?|(?:total )?block count(?: please| pls)?)'
}

def answer(message,link,count):
    if not isinstance(message,str) or len(message)>90:return
    q=' '.join(message.lower().strip(' !?.').replace("'",'').split())
    if q in ('video','tutorial','full video','full tutorial','game name','block count') and '?' not in message:return
    for k,pattern in QUESTIONS.items():
        if not re.fullmatch(pattern,q):continue
        if k=='game':return 'This is Luanti with Minetest Game and our Juniper build mod. The build is scripted.'
        if k=='link' and link:return 'Full step-by-step tutorial on YouTube @blocksaaz — '+link
        if k=='count' and count:return f'This build took {count:,} placements including any water pours. The tutorial shows the material list at the start.'


def eligible(c,platform):
    author=c.get('from') or {}
    if (c.get('platform')!=platform or c.get('canReply') is not True or c.get('isHidden')
        or c.get('parentId') or c.get('replies') or c.get('replyCount') or c.get('repliesHasMore')
        or not c.get('id') or not author.get('id') or author.get('isOwner') is not False
        or (author.get('username') or '').lower().strip('@')==b.HANDLE):
        return False
    return True


def episodes(rows,accounts):
    posts=[]
    for row in rows:
        targets=row.get('platforms',[])
        if row.get('status')!='published' or len(targets)!=1:continue
        dest=targets[0]
        p=dest.get('platform')
        content=row.get('content') or ''
        if (p not in accounts or dest.get('accountId')!=accounts[p] or dest.get('status')!='published'
            or 'Scripted Luanti gameplay' not in content or 'Minetest Game' not in content):continue
        posts.append((p,row['id'],content,dest.get('platformPostUrl') or ''))
    tutorials={}
    for platform,pid,content,url in posts:
        if platform!='youtube' or '00:00  Finished build and materials' not in content:continue
        try:vid=b.youtube_id(url)
        except b.Stop:continue
        match=re.search(r'\b([\d,]{3,6}) placements in \d+ steps\.',content)
        if match:tutorials[vid]=int(match[1].replace(',',''))
    for platform,pid,content,url in posts:
        if '00:00  Finished build and materials' in content and platform=='youtube':
            try:vid=b.youtube_id(url)
            except b.Stop:continue
        else:
            match=re.search(r'^https://youtu\.be/([\w-]{11})$',content,re.M)
            if match:vid=match[1]
            elif url.rstrip('/') in ('https://www.instagram.com/reel/Dher2y_CwSW','https://www.youtube.com/watch?v=4nYG9iphXIU'):
                vid='Cm6vgTxHdlc'
            else:continue
        if vid in tutorials:
            yield platform,pid,'https://youtu.be/'+vid,tutorials[vid]


def scan(live=False):
    if live:
        b.scheduled()
        b.ensure(os.getenv('REPLIES')=='on','Public replies are off')
    accounts={}
    for platform in ('youtube','instagram'):
        try:key,accounts[platform]=b.zernio_account(platform)
        except b.Stop:
            print('Account unavailable for replies',platform)
    b.ensure(accounts,'No verified account')
    rows=b.api(b.ZERNIO+'posts?status=published&limit=30',key)['data']
    seen=set()
    checked=sent=errors=0
    for platform,pid,link,count in list(episodes(rows,accounts))[:15]:
        try:
            query=urlencode(dict(accountId=accounts[platform],postId=pid))
            comments=b.api(b.ZERNIO+'comments?'+query,key)['data']
            checked+=1
            for c in comments:
                if not eligible(c,platform):continue
                text=answer(c.get('message'),link,count)
                author=(platform,c['from']['id'])
                if not text or author in seen or len(seen)>=8:continue
                seen.add(author)
                if not live:continue
                cid=c['id']
                idempotency=str(uuid.uuid5(uuid.NAMESPACE_URL,b.REPO+'/reply/'+cid))
                result=b.api(b.ZERNIO+'comments/'+quote(cid,safe='')+'/replies',key,method='POST',
                             body={'text':text},headers={'Idempotency-Key':idempotency})
                b.ensure(result.get('id'),'Missing reply receipt')
                sent+=1
        except b.Stop as e:
            print(platform,str(e))
            errors+=1
    print('Episode threads checked',checked,'eligible authors',len(seen),'sent',sent)
    b.ensure(not errors,'Check comment access in Zernio')


if __name__=='__main__':
    try:scan(sys.argv[1:] == ['reply'])
    except b.Stop as e:sys.exit(str(e))
    except Exception as e:sys.exit('Comment check stopped ('+type(e).__name__+')')
