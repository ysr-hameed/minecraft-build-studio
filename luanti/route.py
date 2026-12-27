"""A single placement ledger, separately framed for each aspect ratio."""
import math
from placement import station, walk, validate


def stage(doc, excavation=None):
    from excavation import prepare, earth
    shots=prepare(doc,excavation) if excavation is not None else []
    solid=earth(doc)
    actions=doc['clicks']
    water=set(map(tuple,doc.get('water',[])))
    water.update(tuple(c['place']) for c in actions if c['item']=='water_bucket')
    counts={}
    large=len(actions)>=650
    for chap in doc['shots']:
        if chap['phase']=='dig':continue
        start=chap['from']
        last=None
        props=[]
        def shot(stop):
            nonlocal start
            if stop==start:return
            route=actions[start:stop]
            take=dict(label=chap['phase'].title(),chapter=chap['chapter'],
                first=start+1,last=stop,guide=chap['guide'],dt=.21,
                weight=sum(c['delay'] for c in route)+.75)
            if chap.get('label'):take['topic']=chap['label']
            if props:take['scaffold']=list(map(list,props))
            shots.append(take)
            start=stop

        # Preserve the authored order unless a block needs support or workspace.
        # Complete a post from its base before placing the block above it.
        pending=actions[start:chap['end']]
        remaining={tuple(c['place']) for c in pending}
        for i in range(start,chap['end']):
            for j,c in enumerate(pending):
                x,y,z=c['place']
                bottom=y
                while (x,bottom-1,z) in remaining:bottom-=1
                if bottom<y and (bottom==0 or (x,bottom-1,z) in solid):continue
                following=pending[j+1]['place'] if j+1<len(pending) else None
                result=station(c,solid,last,props,water,chap['phase']=='interior',following)
                if result:break
            else:
                raise ValueError(f"Step {chap['chapter']}: no clear standing position or exposed support for "
                                 f"{pending[0]['place']}. Leave space or change the build order.")
            actions[i]=pending.pop(j)
            remaining.remove((x,y,z))
            counts[c['item']]=counts.get(c['item'],0)+1
            c['n']=counts[c['item']]
            base,scaffold,pose=result
            if last and (not walk(last,base) or props!=scaffold or i-start>=(32 if large else 25)
                         or math.dist(actions[i-1]['place'],c['place'])>3):
                shot(i)
                last=None
            gap=math.dist(last,base) if last else 0
            c.update(pose,cut=last is None,delay=max(.22 if large else .26,gap*.32))
            last,props=base,scaffold
            if c['item']!='water_bucket':solid.add((x,y,z))
        shot(chap['end'])
    doc['direction']=dict(mode='adaptive',grounded=True,shots=shots,
        radius=max(10,5+max(abs(c['place'][a]) for c in actions for a in (0,2))))
    if doc['title']=='Moonrise Inn' and all((0,0,k) in solid for k in (1,10)):
        doc['direction']['alpine']=True
    validate(doc)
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

def blocked(eye,point,masonry):
    # Sample the open ray to the active face. Transparent panes stay visible.
    n=math.ceil(math.dist(eye,point)*3)
    for i in range(1,n):
        q=tuple(round(a+(b-a)*i/n) for a,b in zip(eye,point))
        if q!=tuple(point) and q in masonry:return True
    return False

def room_camera(points, walls, glass, portrait):
    """Find a clear view inside a finished room, within the final crop."""
    points=sorted(set(map(tuple,points)))
    low=list(map(min,zip(*points)))
    high=list(map(max,zip(*points)))
    center=[(a+b)/2 for a,b in zip(low,high)]
    # Leave space for head, hands, edges of blocks and the tutorial strip.
    horizontal,vertical=(.32,.55) if portrait else (.82,.36)
    # Look at the top surface of recessed blocks, above the surrounding rim.
    targets=[(x,y+.45 if y==low[1] else y,z) for x,y,z in points]
    best=None
    for dy in (2,3,4,1):
        for angle in range(0,360,15):
            x,z=math.sin(math.radians(angle)),math.cos(math.radians(angle))
            for radius in (4,5,6,7,3,8):
                eye=[round(center[0]+radius*x),round(low[1])+dy,round(center[2]+radius*z)]
                if tuple(eye) in walls or tuple(eye) in glass:continue
                a,b,c=[v-u for u,v in zip(eye,center)]
                flat=math.hypot(a,c)
                dist=math.hypot(flat,b)
                if not flat:continue
                sx,sz=a/flat,c/flat
                st,ct=b/dist,flat/dist
                size=0
                for p in points:
                    u,v,w=[n-m for n,m in zip(p,eye)]
                    along=u*sx+w*sz
                    depth=along*ct+v*st
                    if depth<=0:break
                    size=max(size,(abs(u*sz-w*sx)+.4)/(depth*horizontal),
                             (abs(v*ct-along*st)+.26)/(depth*vertical))
                    if size>1:break
                else:
                    if any(blocked(eye,p,walls) for p in targets):continue
                    score=abs(.88-size)+.02*dist-.08*dy
                    if best is None or score<best[0]:
                        best=(score,dict(eye=eye,target=center))
    if best:return best[1]

def frame(doc,portrait):
    cfg=doc['direction']
    shots=cfg['shots']
    clicks=doc['clicks']
    from excavation import earth
    masonry=earth(doc)
    glass=set()
    for j,s in enumerate(shots):
        cs=clicks[s['first']-1:s['last']]
        points=[p for c in cs for p in (c['place'],c['stride'],[c['stride'][0],c['stride'][1]+1.9,c['stride'][2]])]
        x,z=[sum(c['stride'][a]-c['place'][a] for c in cs) for a in (0,2)]
        az=math.degrees(math.atan2(x,z))
        pitch=[34,23,40,29][j%4]
        if s['label']=='Dig':
            # Look along each row from above the open cut, clear of the banks.
            s.update(camera(points,90 if portrait else 0,86,portrait))
            continue
        if s['label'] in ('Roof','Foundation','Upper'):pitch=52 if j%2 else 63
        if 'at the back' in s['guide']:pitch=68
        az+=[-24,25,-16,18][j%4]*(2 if portrait else 1)
        if 'telescope' in s['guide']:az,pitch=62,54
        if cfg.get('alpine'):
            ch=s['chapter']
            if ch in (10,11,12,14,18,21,22,23,24,25,26,27,28,29,30,31,34,39):pitch=68
            if ch in (3,8,16):az=170 if j%2 else 195
            if ch in (4,9,19,20,32,33,38):az=18 if j%2 else -18
            if ch in (6,17):az=-90 if cs[0]['place'][0]<0 else 90
            if ch in (36,37):az=-34
            if ch in (15,19,20):pitch=20
        # A side view shows the worker's hands and the top of a growing post.
        if len(cs)>1 and len({(c['place'][0],c['place'][2]) for c in cs})==1:
            az=math.degrees(math.atan2(x,z))+(62 if j%2 else -62)
            pitch=24
        best=camera(points,az,pitch,portrait)
        if masonry or s.get('scaffold'):
            sample=cs[::max(1,len(cs)//5)]+[cs[-1]]
            walls=masonry.union(map(tuple,s.get('scaffold',[])))
            def misses(cam):
                eye=cam['eye']
                if tuple(map(round,eye)) in walls or tuple(map(round,eye)) in glass:
                    return 10000
                return sum(3*blocked(eye,c['place'],walls)+
                    blocked(eye,[c['stride'][0],c['stride'][1]+1.6,c['stride'][2]],walls) for c in sample)
            score=misses(best)
            for turn,tilt in [(0,68),(60,47),(-60,47),(140,56),(-120,38),(0,82),(0,89.8)]:
                if not score:break
                alt=camera(points,az+turn,tilt,portrait)
                loss=misses(alt)
                if loss<score:best,score=alt,loss
            if score and (s['label']=='Interior' or 'excavation' in doc):
                inside=room_camera(points,walls,glass,portrait)
                if inside:
                    best,score=inside,0
            if score and (s['label']=='Interior' or 'excavation' in doc):
                # A close view from inside the room avoids looking down through the roof.
                middle=cs[len(cs)//2]
                ex,ey,ez=middle['eye']
                tx,ty,tz=middle['place']
                for side in (1,-1,1.5,-1.5):
                    cam=dict(eye=[ex+side*(ez-tz),ey+.3,ez-side*(ex-tx)],target=middle['place'])
                    loss=misses(cam)
                    if loss<score:best,score=cam,loss
            if score>=10000:
                raise ValueError(f"Camera inside a block at action {s['first']}")
        glass.update(tuple(c['place']) for c in cs if 'glass' in c['item'])
        masonry.update(tuple(c['place']) for c in cs if 'glass' not in c['item'])
        s.update(best)
    points=[c['place'] for c in clicks]
    front=max(p[2] for p in points)
    for label,ang,el,sun,hold in [('Courtyard',-35,17,.43,3),('Lanterns',22,12,.785,4),('Preview',-24,24,.36,2.6)]:
        shots.append(dict(label=label,hero=[-1,-.49,front+1],sun=sun,hold=hold,weight=hold,
                          **camera(points,ang,el,portrait,True)))
    if 'excavation' in doc:
        spec=doc['excavation']
        for s,angle,el in zip(shots[-3:],(-35,55,20),(64,72,66)):
            s.update(camera(points,angle,el,portrait,True))
            s['hero']=[spec['x']+spec['width']//2,spec['depth']-.49,front+1]
    room=doc.get('architecture',{}).get('room_view')
    if room:
        from placement import feet
        shots.insert(-2,dict(label='Inside',hero=feet(room['stand']),sun=.44,hold=4,weight=4,
                            eye=room['eye'],target=room['target'],slide=room['slide']))
    if cfg.get('alpine'):
        # Keep both gables and the foreground pond inside the native frame.
        for s,angle,el in zip(shots[-3:],(-31,13,23),(17,8,13)):
            s.update(camera(points,angle,el,portrait,True))
            s['hero']=[0,.51,10]
        shots[-2]['sun']=.772
        # A close look at the maker between the two exterior reveals.
        shots.insert(-2,dict(label='Builder',hero=[0,.51,10],sun=.43,hold=3,
                            weight=3,eye=[-1.6,2.5,14.7 if not portrait else 15.2],
                            target=[0,1.58,9.7]))
    return doc

def edit(shots,portrait):
    main=[s for s in shots if 'first' in s]
    reveals=[s for s in shots if 'hero' in s]
    if portrait:
        # Protect the signature detail and the first example of each phase.
        first={}
        for s in main:
            k=s['chapter']
            if k not in first or s['last']-s['first']>first[k]['last']-first[k]['first']:first[k]=s
        chosen=list(first.values())
        if len(chosen)>29:
            picks={0,len(chosen)-1}
            seen=set()
            for i,s in enumerate(chosen):
                if s['label'] not in seen:picks.add(i)
                seen.add(s['label'])
            import re
            detail=r'\b(moon lantern|red leaves|scarlet|beacon|telescope|finials?|arch|waterfall|dome|skylight|balcony|treads|lanterns|spire|ridge|pillows)\b'
            for i,s in enumerate(chosen):
                if len(picks)<19 and re.search(detail,s['guide'],re.I):picks.add(i)
            while len(picks)<28:
                picks.add(max(range(len(chosen)),key=lambda i:(min(abs(i-j) for j in picks),chosen[i]['weight'])))
            chosen=[chosen[i] for i in sorted(picks)]
        extra=[s for s in main if s not in chosen and s['last']-s['first']>=4]
        remaining=min(28-len(chosen),len(extra))
        for i in range(remaining):chosen.append(extra[i*len(extra)//remaining])
        main=sorted(chosen,key=lambda s:s['first'])
    ordered=[reveals[-1],*main,*reveals[:-1]]
    dig_rows=[s for s in main if s['label']=='Dig']
    for s in ordered:
        span=s['src_end']-s['src_start']
        if 'hero' in s:
            s['weight']={'Courtyard':2,'Builder':1.5,'Inside':2,'Lanterns':3.5,'Preview':1.5}[s['label']] if portrait else s['hold']
        else:
            target=min(1.5,span*.76) if portrait else min(7.5,span*.96)
            s['weight']=max(1,round(2*target)/2)
            if not portrait and s['label']=='Dig' and s is not dig_rows[0]:
                # Teach the first row at normal speed. Keep every repeated
                # row in the tutorial, with about three frames per block.
                blocks=s['last']-s['first']+1
                s['weight']=min(s['weight'],max(1,blocks*3/25+.2))
            if portrait and ('moon lantern' in s['guide'] or 'red leaves' in s['guide'] or 'scarlet' in s['guide']):s['weight']=2
    if not portrait:
        # Hold the instruction long enough to read, even on one-click steps.
        for chapter in sorted({s['chapter'] for s in main}):
            group=[s for s in main if s['chapter']==chapter]
            want=min(7,max(3.5,len(group[0]['guide'].split())*.38))
            span=sum(s['weight'] for s in group)
            if span<want:
                for s in group:s['weight']*=min(want/span,2.2)
    ordered[-1]['weight']+=(-sum(s['weight'] for s in ordered))%1
    return ordered
