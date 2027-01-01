"""Turn verified live takes into an educational cut and a short cut. All clock times are seconds."""
import json, itertools, re
from pathlib import Path
from collections import Counter
from catalog import Catalog
from audience import describe
import tutorial

def takes(j,row):
    yield str(j),row['work']
    if 'next' in row['work']:
        yield str(j)+'b',row['work']['next']

def inspect(root):
    plan=json.loads((root/'program.json').read_text())
    steps=plan.get('shots',[])
    catalog=Catalog(root/'catalog.json')
    for scene in plan.get('gallery',[plan]):catalog.materials(scene)
    log=(root/'timeline.log').read_text()
    zero=float((root/'zero').read_text())
    ranges={}
    contacts={}
    courses={}
    opened=None
    for row in log.splitlines():
        t,event,*a=row.split()
        if event=='SHOT':
            if opened or a[0] in ranges:raise ValueError('Repeated take')
            opened=a[0]
            start=int(t)/1e6-zero
        if event=='COURSE':
            if opened!='work'+a[0]:raise ValueError('Placement outside course')
            courses.setdefault(a[0],[]).append([int(k) for k in a[1].split(',')])
        if event=='CONTACT':
            key='work'+a[0]
            if opened!=key:raise ValueError('Builder outside take')
            contacts.setdefault(key,[]).append((int(a[1]),int(t)/1e6-zero))
        if event=='END':
            if opened!=a[0]:raise ValueError('Wrong take boundary')
            ranges[opened]=(start,int(t)/1e6-zero)
            opened=None
    if not log.strip().endswith('DONE') or opened:raise ValueError('Incomplete capture')
    if 'gallery' in plan:
        expected=['demo_'+scene['kind'] for scene in plan['gallery']]
        if list(ranges)!=expected:raise ValueError('Missing showcase take')
        return plan,ranges,catalog
    for j,row in enumerate(steps,1):
        if 'work' not in row:raise ValueError('Missing builder plan')
        for label,work in takes(j,row):
            key='work'+label
            if plan.get('continuous'):
                groups=courses.get(label,[])
                if (groups!=work['groups'] or sorted(i for g in groups for i in g)!=list(range(1,len(row['blocks'])+1))
                    or (plan.get('compact') and any(len(g)!=1 for g in groups))):
                    raise ValueError('Omitted or repeated placement in '+key)
            events=contacts.get(key,[])
            if not events or [i for i,_ in events]!=work['ids']:
                raise ValueError('Missing or repeated placement in '+key)
            hits=[t for _,t in events]
            if any(y-x<.2 for x,y in zip(hits,hits[1:])):
                raise ValueError('Placement burst')
            ranges['hits'+label]=hits
    count=sum(len(s['blocks']) for s in steps)
    if 'MISSING ' in log or int(re.search(r'BUILT (\d+)',log)[1])!=count:raise ValueError('World differs from plan')
    if plan.get('portal'):
        expected=sum(2*r+1 for r in plan['portal'])
        if int(re.search(r'IGNITED (\d+)',log)[1])!=expected:raise ValueError('Partial ignition')
        if re.findall(r'ARRIVED (\w+)',log)!=['nether','overworld']:raise ValueError('Incomplete transit')
        if (root/'engine.log').read_text().count('singleplayer teleported to')!=2:raise ValueError('Unexpected return')
    if plan.get('flows') and int(re.search(r'FLOWING (\d+)',log)[1])<=0:raise ValueError('No flow detected')
    return plan,ranges,catalog

def edits(plan,ranges,short):
    if 'gallery' in plan:
        reel=[]
        for j,scene in enumerate(plan['gallery'],1):
            key='demo_'+scene['kind']
            a,b=ranges[key]
            if b-a<3.18:raise ValueError('Short showcase take')
            reel.append(dict(key=key,start=round(a+.5,3),frames=65,title=describe(scene)[1],
                note='',badge=f"BLOCKSAAZ    /    {j:02} OF {len(plan['gallery']):02}",n=0))
        return reel
    chapters=plan['shots']
    portal=bool(plan.get('portal'))
    teaching=plan.get('continuous') and not short
    shots=[]
    def cut(key,seconds,title='',note='',badge='',n=0,late=False,skip=.21):
        a,b=ranges[key]
        span=min(seconds,b-a-skip-.13)
        if span<.55:raise ValueError('Shot too short '+key)
        start=b-.13-span if late else a+skip
        shots.append(dict(key=key,start=round(start,3),frames=round(25*span),title=title,note=note,badge="" if short else badge,n=n))
    subject,cover,_=describe(plan)
    opening,closing=(1.04,2.4) if short else (2.68,4.68)
    if teaching:
        opening,closing=2.24,5.2
    cut('reveal' if portal else 'inspect',opening,cover if short else subject,'' if short else plan['hook'],'BLOCKSAAZ   /   FOR MINECRAFT BUILDERS')
    if portal and not short:
        cut('detail1',1.84)
        cut('approach',1.72,'Will it open?','','THE TEST',late=True)
    if teaching and not portal and plan.get('poses'):
        cut('detail1',1.5)
        cut('finish',1.72,late=True)
    appendix=[]
    for j,row in enumerate(chapters,1):
        if teaching:
            appendix.extend(tutorial.shopping(plan,j))
        duration=row['seconds']
        total=len(chapters)
        if short and portal and not plan.get('continuous') and j>plan.get('main_steps',total):continue
        for label,work in takes(j,row):
            key='work'+label
            # CONTACT records a server write. Allow for the client to receive
            # the new mesh and present it on a software-rendered screen.
            duration_limit=80 if plan.get('continuous') else 12
            if teaching:
                duration_limit=ranges[key][1]-ranges[key][0]
            cut(key,duration_limit,row['title'],n=j,skip=.10)
            shot=shots[-1]
            hits=[t-shot['start']+.26 for t in ranges.get('hits'+label,[])]
            span=(hits[-1]+(.72 if short else .82)) if hits else len(work['ids'])*work['beat']+.15
            if hits and hits[-1]+.2>=shot['frames']/25:raise ValueError('Clipped placement')
            source=max(14,min(shot['frames'],round(25*span)))
            # Match the Pagoda highlights cadence, keeping every contact in order.
            target=max(23,min(70 if 'min_z' in work else 46,round(5*len(work['ids'])+5)))
            if work.get('furnishing'):
                target=round(7*len(work['ids'])+12)
            if plan.get('continuous'):target=round(work['seconds']*25)
            shot['frames']=min(target,source) if short else source
            shot['speed']=source/shot['frames']
            shot['hits']=[round(t/shot['speed'],3) for t in hits]
            if teaching:
                shot['cues']=tutorial.cues(plan,j,shot['hits'])
                shot['note']=row['note']
                shot['items']=list(tutorial.inventory(plan,row['blocks']).items())
        if teaching:
            appendix.extend(tutorial.layers(plan,j))
        if not short or (not plan.get('continuous') and j in (1,3,5,7,plan.get('main_steps',total))):
            cut('build'+str(j),.84 if short else duration,row['title'],row['note'],f'{"CHECK" if teaching else "BUILD"}   /   {j:02} OF {total:02}',j)
            shots[-1]['hits']=[]
        if not short and not teaching and not portal and plan.get('poses') and j==len(chapters)-2:
            cut('detail1',2.72,'Check the silhouette',plan['hook'],'DETAIL')
        if not short and portal:
            if j==1:
                width,height=plan['portal'][0]*2+1,len(plan['portal'])
                first=shots[-1]
                if first['frames']>=145:
                    first['frames']-=78
                    shots.append(dict(first,start=round(first['start']+first['frames']/25,3),frames=78,
                        title=f'{width+2} × {height+2} frame',note=f'Keep all {width*height} blocks inside empty. Add the teeth in front.',badge='MINECRAFT   /   PORTAL SIZE'))
            if j==4:cut('detail1',2.84,'Light behind the brow','Leave a dark pupil so the eyes read from far away.','DETAIL',late=True)
            if j==6:cut('detail3',2.48)
            if j==8:cut('detail4',2.36)
    if portal:
        if not short:cut('detail2',3.6,'One last step','Use flint and steel on the inside edge.','IGNITION')
        cut('ignite',2.36 if short else 3.7,skip=.22)
        cut('mouth',1.6 if short else 3.88)
        cut('approach',1.72 if short else 4.7,late=True)
        cut('travel_nether',1.84 if short else 2.2,skip=1.92)
        cut('nether',1.6 if short else 3.52,'The return gate' if not short else '','This return frame was built before the trip.' if not short else '','NETHER   /   MINECLONIA' if not short else '')
        cut('exit',1.25 if short else 2.78,late=True)
        # The server verifies both crossings. On return, match-cut to the
        # loaded approach in reverse so no empty chunks appear on screen.
        cut('approach',1.28 if short else 2.32,late=True)
        shots[-1].update(key='travel_overworld',reverse=True)
    else:
        for i,_ in enumerate(plan.get('poses',[])):
            if (short and (not plan.get('continuous') or i==0)) or (not short and i):cut(f'detail{i+1}',2 if short else 3.92)
    if teaching:
        cut('finish',3.12)
        shots.extend(tutorial.shopping(plan))
        shots.append(tutorial.setup(plan))
        shots.extend(appendix)
    cut('finish',closing)
    return shots
