"""A single placement ledger, separately framed for each aspect ratio."""
import math
from itertools import product

SIDES=[(0,1),(1,0),(0,-1),(-1,0)]
def stage(doc):
    blocks=set()
    actions=doc['clicks']
    shots=[]
    for chap in doc['shots']:
        start=chap['from']
        def shot(stop):
            nonlocal start
            if stop==start:return
            route=actions[start:stop]
            shots.append(dict(label=chap['phase'].title(),chapter=chap['chapter'],
                first=start+1,last=stop,guide=chap['guide'],dt=.21,
                weight=sum(c['delay'] for c in route)+.75))
            start=stop
        for i in range(start,chap['end']):
            c=actions[i]
            x,y,z=c['place']
            assert (x,y,z) not in blocks
            assert c['anchor'][1]<0 or tuple(c['anchor']) in blocks
            last=actions[i-1]['stride'] if i>start else None
            # Favour the working side. On a roof move along the previous course.
            axis=max(SIDES,key=lambda v:x*v[0]+z*v[1])
            if chap['phase']=='foundation' and chap['chapter']>1:axis=(0,1)
            if 'at the back' in chap['guide']:axis=(0,1)
            if last and i+1<chap['end']:
                a,b,d=actions[i+1]['place']
                if abs(a-x)==1 and abs(z)==abs(x):axis=(0,1 if z>=0 else -1)
                if abs(d-z)==1 and abs(z)==abs(x):axis=(1 if x>=0 else -1,0)
            floor=chap['phase']=='foundation' and chap['chapter']>1
            deck='Cover the' in chap['guide']
            dome='dome' in chap['guide']
            if floor or deck or dome:axis=(0,-1) if not dome else (0,1)
            choices=[]
            for dx,dz in product(range(-3,4),repeat=2):
                if not 1<=math.hypot(dx,dz)<=3.4:continue
                u,w=x+dx,z+dz
                for h in range(max(-1,y-4),y+2):
                    if h>=0 and (u,h,w) not in blocks:continue
                    if (u,h+1,w) in blocks or (u,h+2,w) in blocks:continue
                    if math.dist((u,h+2,w),(x,y,z))>=4.88:continue
                    foot=[u,h+.51,w]
                    delta=math.dist(last,foot) if last else 0
                    cost=math.hypot(dx-2*axis[0],dz-2*axis[1])+.45*abs(h-y+1)+.33*delta
                    if last and (delta>1.5 or abs(last[1]-foot[1])>.2):cost+=1.1
                    if floor or deck:
                        cost=math.hypot(dx,dz+1)+(0 if h==y else 5)+delta*.5
                    if dome:
                        cost=math.hypot(dx,dz-1)+(0 if h==y-1 else 5)+delta*.58
                    if 'telescope' in chap['guide']:
                        cost=math.hypot(dx,dz+1)+4*abs(h-4)+.5*delta
                    choices.append((cost,foot))
            if choices:foot=min(choices)[1]
            else:
                # Explicitly mark high-work creative positions from the validated ray planner.
                u,v,w=c['eye']
                foot=[u,v-1.62,w]
                c['flight']=True
            gap=math.dist(last,foot) if last else 0
            if last and (gap>1.51 or abs(last[1]-foot[1])>.1 or i-start>=25 or
                         (i-start>=4 and math.dist(actions[i-1]['place'],c['place'])>2)):
                shot(i)
                gap=0
            c.update(stride=foot,delay=round(max(.20,gap*.224),3))
            blocks.add((x,y,z))
        shot(chap['end'])
    doc['direction']=dict(mode='adaptive',grounded=True,shots=shots,
        radius=max(10,5+max(abs(c['place'][a]) for c in actions for a in (0,2))))
    return doc

def camera(points,angle,pitch,portrait,hero=False):
    lo=list(map(min,zip(*points)))
    hi=list(map(max,zip(*points)))
    mid=[(a+b)/2 for a,b in zip(lo,hi)]
    az,el=map(math.radians,(angle,pitch))
    x,z=math.sin(az),math.cos(az)
    t,r=math.sin(el),math.cos(el)
    view=(x*r,t,z*r)
    def extent(p):
        a,b,c=[i-j for i,j in zip(p,mid)]
        across=abs(z*a-x*c)
        up=abs(b*r-t*(a*x+c*z))
        return (a*x+c*z)*r+b*t+max((across+.72)/(.295 if portrait else .76),
                                      (up+.8)/(.525 if portrait else .36))
    d=max(5.1,max(map(extent,points)))+(.8 if hero else 0)
    return dict(eye=[a+b*d for a,b in zip(mid,view)],target=mid)

def frame(doc,portrait):
    cfg=doc['direction']
    shots=cfg['shots']
    clicks=doc['clicks']
    for j,s in enumerate(shots):
        cs=clicks[s['first']-1:s['last']]
        points=[p for c in cs for p in (c['place'],c['stride'],[c['stride'][0],c['stride'][1]+1.9,c['stride'][2]])]
        x,z=[sum(c['stride'][a]-c['place'][a] for c in cs) for a in (0,2)]
        az=math.degrees(math.atan2(x,z))
        pitch=[34,23,40,29][j%4]
        if s['label'] in ('Roof','Foundation','Upper'):pitch=52 if j%2 else 63
        if 'at the back' in s['guide']:pitch=68
        if s['label']=='Interior':
            # Work inside the finished shell, along the builder's validated gaze.
            s.update(eye=cs[0]['eye'],target=cs[len(cs)//2]['place'])
            continue
        az+=[-24,25,-16,18][j%4]*(2 if portrait else 1)
        if 'telescope' in s['guide']:az,pitch=22,25
        s.update(camera(points,az,pitch,portrait))
    points=[c['place'] for c in clicks]
    front=max(p[2] for p in points)
    for label,ang,el,sun,hold in [('Courtyard',-35,17,.43,3),('Lanterns',22,12,.785,4),('Preview',-24,24,.36,2.6)]:
        shots.append(dict(label=label,hero=[-1,-.49,front+1],sun=sun,hold=hold,weight=hold,
                          **camera(points,ang,el,portrait,True)))
    return doc

def edit(shots,portrait):
    main=shots[:-3]
    if portrait:
        # Keep the first example of each step then sample repeated passes.
        first={s['chapter']:s for s in reversed(main)}
        chosen=list(first.values())[::-1]
        if len(chosen)>29:chosen=[chosen[round(i*(len(chosen)-1)/28)] for i in range(29)]
        extra=[s for s in main if s not in chosen and s['last']-s['first']>=4]
        remaining=min(28-len(chosen),len(extra))
        for i in range(remaining):chosen.append(extra[i*len(extra)//remaining])
        main=sorted(chosen,key=lambda s:s['first'])
    ordered=[shots[-1],*main,*shots[-3:-1]]
    for s in ordered:
        span=s['src_end']-s['src_start']
        if 'hero' in s:
            s['weight']={'Courtyard':2,'Lanterns':3.5,'Preview':1.5}[s['label']] if portrait else s['hold']
        else:
            target=min(1.5,span*.76) if portrait else min(7.5,span*.96)
            s['weight']=max(1,round(2*target)/2)
    ordered[-1]['weight']+=(-sum(s['weight'] for s in ordered))%1
    return ordered
