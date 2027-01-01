"""Reply to narrow, factual questions on recent BlockSaaz episodes. Never log the thread."""
import datetime as dt
import os, re, sys, uuid
from urllib.parse import quote, urlencode
from channel import PARTNERS
import blocksaaz as b

# Match whole questions. Do not send audience text or personal data to models.
QUESTIONS={
    'link':r'(?:where(?: is| can i (?:watch|find)|s) (?:the |this |your )?(?:full )?(?:tutorial|video)(?: link)?|(?:full )?(?:tutorial|video)(?: link)?(?: please| pls)?|(?:can (?:you|i) (?:share|send|get|have) (?:the )?(?:full )?tutorial(?: link)?))',
    'game':r'(?:what (?:game|game name) is (?:it|this|that)|which game(?: is (?:this|it|that))?|what game are you playing|game name(?: please| pls)?|is (?:this|it|that) (?:minecraft|luanti|java|bedrock))',
    'count':r'(?:how many blocks(?: (?:did you use|are there|in total|do i need|is this|does this take|for this build))?|(?:total )?block count(?: please| pls)?)'
}

def answer(message,link,count,game='Minetest Game',supplies=None):
    if not isinstance(message,str) or len(message)>120:return
    q=' '.join(message.lower().strip(' !?.🙏❤❤️').replace("'","").replace("’","").split())
    q=re.sub(r'^(?:bro|bhai|hey|hi|please|pls|plz)[ ,]+','',q)
    q=re.sub(r'[ ,]+(?:bro|bhai|please|pls|plz|thanks)$','',q).strip(' !?.')
    if q in ('video','tutorial','full video','full tutorial','game name','block count') and '?' not in message and len(message.split())==len(q.split()):return
    if q in ('link','link to tutorial','tutorial ka link','full video link do','tutorial dedo',
             'full tutorial link','can you make a tutorial','where is the tutorial link','long video',
             'how to build this','tutorial please','do you have a tutorial','where can i find the full video'):
        q='tutorial link'
    if q in ('which game is it','game ka naam','game konsa hai','what game','minecraft','java or bedrock',
             'is it real minecraft','game name kya hai','is that minecraft','is this minecraft java'):
        q='which game'
    if q in ('materials','material list','materials list','what blocks did you use','blocks list','kitne blocks'):
        q='how many blocks'
    if q in ('how did you record this','is this scripted','how did you make this video'):
        return f'We recorded this build in {game} on Luanti. The builder and cameras follow a script.'
    if supplies:
        for material,amount in supplies.items():
            if q in (f'how many {material}',f'how much {material}',f'how many {material} do i need'):
                return f'{amount:,} × {material}. You can find the full list in the tutorial description.'
    for k,pattern in QUESTIONS.items():
        if not re.fullmatch(pattern,q):continue
        if k=='game':return f'This is {game} on Luanti. We use a scripted builder in creative mode.'
        if k=='link' and link:return 'The full walkthrough is in the Videos tab on YouTube @blocksaaz. Here’s the matching tutorial '+link
        if k=='count' and count:return f'This build uses {count:,} placements. The full tutorial includes the materials and step counts.'


def eligible(c,platform):
    author=c.get('from') or {}
    if (c.get('platform')!=platform or c.get('canReply') is not True or c.get('isHidden')
        or c.get('parentId') or c.get('replies') or c.get('replyCount') or c.get('repliesHasMore')
        or not c.get('id') or not author.get('id') or author.get('isOwner') is not False
        or (author.get('username') or '').lower().strip('@')==b.HANDLE):
        return False
    return True


def game_for(text):
    if 'Mineclonia on Luanti' in text and 'mineclonia-mirror' in text:
        return 'Mineclonia'
    if 'Scripted Luanti gameplay' in text and 'Minetest Game' in text:
        return 'Minetest Game'


def episodes(rows,accounts):
    posts=[]
    for row in rows:
        targets=row.get('platforms') or []
        if row.get('status')!='published' or len(targets)!=1:continue
        dest=targets[0]
        platform=dest.get('platform')
        content=row.get('content') or ''
        game=game_for(content)
        if (not game or platform not in accounts or dest.get('accountId')!=accounts[platform]
                or dest.get('status')!='published' or not row.get('id')):continue
        posts.append((platform,row['id'],content,dest.get('platformPostUrl') or '',game))
    tutorials={}
    for platform,pid,content,url,game in posts:
        if platform!='youtube' or '#shorts' in content.lower():continue
        try:vid=b.youtube_id(url)
        except b.Stop:continue
        match=re.search(r'\b([\d,]{1,8}) placements in \d+ steps\.',content)
        if not match or not re.search(r'^00:00\s+\S',content,re.M):continue
        supplies={k.lower():int(n.replace(',','')) for n,k in
                  re.findall(r'^([\d,]+) × ([A-Za-z ]+)$',content,re.M)}
        tutorials[vid]=(int(match[1].replace(',','')),game,supplies)
    for platform,pid,content,url,game in posts:
        try:own=b.youtube_id(url) if platform=='youtube' else None
        except b.Stop:continue
        vid=own if own in tutorials else PARTNERS.get(own)
        if not vid:
            # Related videos in the footer are deliberately never treated as the paired build.
            match=re.search(r'^Full tutorial(?: on YouTube @blocksaaz)?\s*\nhttps://youtu\.be/([\w-]{11})$',content,re.M)
            if match:vid=match[1]
            elif url.rstrip('/')=='https://www.instagram.com/reel/Dher2y_CwSW':vid='Cm6vgTxHdlc'
        if vid in tutorials and tutorials[vid][1]==game:
            yield platform,pid,'https://youtu.be/'+vid,*tutorials[vid]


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
    checked=sent=errors=read=available=0
    for platform,pid,link,count,game,supplies in list(episodes(rows,accounts))[:24]:
        try:
            query=urlencode(dict(accountId=accounts[platform],postId=pid))
            comments=b.api(b.ZERNIO+'comments?'+query,key)['data']
            checked+=1
            if platform=='youtube' and os.getenv('TUTORIAL_LINK') and link.endswith(b.youtube_id(os.environ['TUTORIAL_LINK'])):
                present=any((c.get('from') or {}).get('isOwner') and link in (c.get('message') or '')
                            for c in comments)
                if present:print('Paired owner comment visible',link)
            for c in comments:
                read+=1
                if not eligible(c,platform):continue
                available+=1
                text=answer(c.get('message'),link,count,game,supplies)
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
    print('Episode threads checked',checked,'comments read',read,'unanswered',available,'eligible authors',len(seen),'sent',sent)
    b.ensure(checked or not rows,'No matching tutorials. Check post recognition.')
    b.ensure(not errors,'Check comment access in Zernio')


if __name__=='__main__':
    try:scan(sys.argv[1:] == ['reply'])
    except b.Stop as e:sys.exit(str(e))
    except Exception as e:sys.exit('Comment check stopped ('+type(e).__name__+')')
