"""A single placement ledger, separately framed for each aspect ratio."""
import math, re
from itertools import groupby
from placement import station, arrival, travel_time, validate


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
        def shot(stop):
            nonlocal start
            if stop==start:return
            route=actions[start:stop]
            take=dict(label=chap['phase'].title(),chapter=chap['chapter'],
                first=start+1,last=stop,guide=chap['guide'],dt=.21,
                weight=sum(c['delay'] for c in route)+.75)
            if chap.get('label'):take['topic']=chap['label']
            shots.append(take)
            start=stop

        # Preserve the authored order unless a block needs support or workspace.
        # Complete a post from its base before placing the block above it.
        pending=actions[start:chap['end']]
        # Some plans furnish rooms before closing the roof. The phase alone
        # does not tell us where a shelf or bed should be built from.
        indoor = chap['phase']=='interior' or (
            chap['phase'] in ('shell','upper') and
            bool(re.search(r'\b(beds?|pillows?|desk|table|chairs?|bookcase|bookshelves|shelves|shelf|sofa|counter|bench|benches|seed beds)\b',
                           chap['guide'],re.I)) and
            all(c['place'][1]>0 for c in pending))
        remaining={tuple(c['place']) for c in pending}
        for i in range(start,chap['end']):
            for j,c in enumerate(pending):
                x,y,z=c['place']
                bottom=y
                while (x,bottom-1,z) in remaining:bottom-=1
                if bottom<y and (bottom==0 or (x,bottom-1,z) in solid):continue
                following=pending[j+1]['place'] if j+1<len(pending) else None
                result=station(c,solid,last,water,indoor,following)
                if result:break
            else:
                raise ValueError(f"Step {chap['chapter']}: no clear standing position or exposed support for "
                                 f"{pending[0]['place']}. Leave space or change the build order.")
            actions[i]=pending.pop(j)
            remaining.remove((x,y,z))
            counts[c['item']]=counts.get(c['item'],0)+1
            c['n']=counts[c['item']]
            base,pose,path=result
            # A Short gets about 1.5 s per highlight. Split long flights at
            # a contact so a whole ascent cannot be squeezed into one frame.
            if last and (path is None or i-start>=(32 if large else 25)
                         or (i-start>=8 and any(a.get('approach') for a in actions[start:i]))
                         or math.dist(actions[i-1]['place'],c['place'])>3):
                shot(i)
                last=None
            # A camera change must not skip a nearby takeoff or landing.
            if i and last is None:
                path=arrival(actions[i-1],base,solid,water)
            if path:
                pose['approach']=path
                delay=travel_time(path,pose['stride'])+.24
            else:
                delay=.42 if last and base!=last else (.25 if large else .28)
            if indoor:pose['indoors']=True
            if last and actions[i-1]['place'][::2]==c['place'][::2]:
                delay=max(delay,.36)
            c.update(pose,cut=last is None,delay=delay)
            last=base
            if c['item']!='water_bucket':solid.add((x,y,z))
        shot(chap['end'])
    doc['direction']=dict(mode='adaptive',grounded=True,shots=shots,
        radius=max(10,5+max(abs(c['place'][a]) for c in actions for a in (0,2))))
    if doc['title']=='Moonrise Inn' and all((0,0,k) in solid for k in (1,10)):
        doc['direction']['alpine']=True
    validate(doc)
    return doc

def camera(points,angle,pitch,portrait,hero=False,wide=False):
    lo=list(map(min,zip(*points)))
    hi=list(map(max,zip(*points)))
    mid=[(a+b)/2 for a,b in zip(lo,hi)]
    az,el=map(math.radians,(angle,pitch))
    x,z=math.sin(az),math.cos(az)
    t,r=math.sin(el),math.cos(el)
    view=(x*r,t,z*r)
    hf,vf=((.4,.71) if wide else (.30,.54)) if portrait else ((.98,.47) if wide else (.79,.36))
    def extent(p):
        a,b,c=[i-j for i,j in zip(p,mid)]
        across=abs(z*a-x*c)
        up=abs(b*r-t*(a*x+c*z))
        return (a*x+c*z)*r+b*t+max((across+.65)/hf,(up+.65)/vf)
    d=max(5.1,max(map(extent,points)))+(.8 if hero else 0)
    cam=dict(eye=[a+b*d for a,b in zip(mid,view)],target=mid)
    if wide:cam['fov']=80 if portrait else 66
    return cam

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

def pit_camera(spec, portrait, level):
    """Keep the complete opening in frame from a corner of the rim.

    For the deepest layer the ray from the nearest top face must cross
    ground level before reaching either bank. Limit the overhang using
    similar triangles, then fit the perspective view around the pit.
    """
    w,l,h=spec['width'],spec['length'],spec['depth']
    cx,cz=spec['x']+(w-1)/2,spec['z']+(l-1)/2
    # Keep the same composition for two complete layers at a time.
    high=h-1-2*((h-1-level)//2)
    low=max(0,high-1)
    fov=77 if portrait else 63
    corners=[(x,y,z) for x in (-w/2,w/2) for y in (low+.35,high+2.45) for z in (-l/2,l/2)]
    vf=math.tan(math.radians(fov)/2)
    hf=vf*(9/16 if portrait else 16/9)
    for i in range(1,500):
        height=max(high+4,h)+i*.25
        extra=.39*(height-low-.5)/max(.25,h-1-low)
        x=min((w-1)/2+extra,(.84 if portrait else .42)*(height-low))
        z=min((l-1)/2+extra,(.42 if portrait else .82)*(height-low))
        flat=math.hypot(x,z)
        # Aim halfway between the upper and lower extremes in screen space.
        angles=[math.atan2(height-b,flat-(a*x+c*z)/flat) for a,b,c in corners]
        pitch=(min(angles)+max(angles))/2
        if pitch<math.radians(36):continue
        st,ct=math.sin(pitch),math.cos(pitch)
        for a,b,c in corners:
            f=flat-(a*x+c*z)/flat
            d=f*ct+(height-b)*st
            if (abs(a*z-c*x)/flat>.94*d*hf or
                    abs(f*st-(height-b)*ct)>(.91 if portrait else .77)*d*vf):
                break
        else:
            return dict(eye=[cx+x,height,cz+z],
                        target=[cx,height-flat*math.tan(pitch),cz],
                        fov=fov)
    raise ValueError('Cannot frame the excavation')

def action_points(actions):
    points=[]
    for c in actions:
        x,y,z=c['stride']
        points.extend((c['place'],c['stride'],(x,y+1.9,z)))
        for u,v,w in c.get('approach',[]):
            points.extend(((u,v,w),(u,v+1.9,w)))
    return points


def fits(cam,points,portrait):
    x,y,z=cam['eye']
    a,b,c=[u-v for u,v in zip(cam['target'],cam['eye'])]
    flat=math.hypot(a,c)
    length=math.hypot(flat,b)
    vf=math.tan(math.radians(cam.get('fov',65 if portrait else 54))/2)
    hf=vf*(9/16 if portrait else 16/9)
    for i,j,k in points:
        along=((i-x)*a+(k-z)*c)/flat
        depth=(along*flat+(j-y)*b)/length
        if (abs((i-x)*c-(k-z)*a)/flat+.27>depth*hf*.97
                or abs((j-y)*flat-along*b)/length+.25>depth*vf*(.95 if portrait else .78)):
            return False
    return True


def visibility(cam, actions, walls, glass, platforms, strict=False):
    """Check the work and builder in sequence, including the growing wall."""
    eye=cam['eye']
    cell=tuple(map(round,eye))
    if cell in walls or cell in glass or cell in platforms:return math.inf
    solid=walls.union(platforms)
    misses=0
    for c in actions:
        q=tuple(c['place'])
        if cell==q:return math.inf
        x,y,z=c['stride']
        if blocked(eye,q,solid):misses+=3
        if blocked(eye,(x,y+1.55,z),solid):misses+=1
        for u,v,w in c.get('approach',[]):
            if blocked(eye,(u,v+1.55,w),solid):misses+=1
        if strict and misses:return math.inf
        if c['item']=='dig':solid.discard(q)
        elif 'glass' not in c['item']:solid.add(q)
    return misses


def work_views(doc,portrait):
    """Keep one tripod for several worker cuts and reuse its bearing."""
    from excavation import earth
    walls=earth(doc)
    glass=set()
    shots=doc['direction']['shots']
    clicks=doc['clicks']
    pit=doc.get('excavation')
    heading=40
    layers={}
    j=0
    while j<len(shots):
        first=shots[j]
        if first['label']=='Dig':
            # Establish the direction of travel before pulling back to the rim.
            if j==0 and pit['width']>=8 and pit['length']>=6:
                start=camera(action_points(clicks[:shots[1]['last']]),60 if portrait else 30,34,portrait)
                for s in shots[:2]:s.update(start)
                j+=2
                continue
            level=clicks[first['first']-1]['place'][1]
            if level not in layers:layers[level]=pit_camera(pit,portrait,level)
            first.update(layers[level])
            j+=1
            continue

        actions=clicks[first['first']-1:first['last']]
        if (first['label']=='Foundation' and 0 in layers
                and all(c['place'][1]==0 and c['stride'][1]<=.51 for c in actions)
                and fits(layers[0],action_points(actions),portrait)
                and visibility(layers[0],actions,walls,glass,set())==0):
            first.update(layers[0])
            for c in actions:
                (glass if 'glass' in c['item'] else walls).add(tuple(c['place']))
            j+=1
            continue

        # Keep nearby work together, including short changes of step.
        stop=j+1
        while (stop<min(j+32,len(shots)) and shots[stop]['label']==first['label']
               and shots[stop]['chapter']-first['chapter']<3 and shots[stop]['last']-first['first']<165):
            stop+=1
        platforms=set()
        angles=list(dict.fromkeys((heading,40,15,70,-30,-70,140,-140)))
        # Fit a run first. Shorten it only if the view is obstructed or
        # the builder would be too small to see at the wider distance.
        choice=None
        sizes={min(k,stop-j) for k in (32,12,6,4,3,2,1)}
        for count in sorted(sizes,reverse=True):
            cs=clicks[first['first']-1:shots[j+count-1]['last']]
            points=action_points(cs)
            best=None
            bearing=heading
            loss=math.inf
            for az in angles:
                turn=abs((az-heading+180)%360-180)
                if turn/7>=loss:continue
                for pitch in (34,47,58):
                    cam=camera(points,az,pitch,portrait)
                    if math.dist(cam['eye'],cam['target'])>12:
                        cam=camera(points,az,pitch,portrait,wide=True)
                    distance=math.dist(cam['eye'],cam['target'])
                    if count>1 and distance>(22 if portrait else 19):continue
                    error=visibility(cam,cs,walls,glass,platforms,strict=count>1)
                    cost=error*100+turn/7+(pitch-34)/9+distance*.33
                    if cost<loss:
                        loss,best,bearing=cost,cam,az
                if loss<9:break
            if 0 in layers and count>1 and loss>=10:
                # For work along opposite banks, share the existing view
                # from the rim rather than reversing the camera.
                overview=layers[0]
                if (first['label'] in ('Shell','Access') and fits(overview,points,portrait)
                        and visibility(overview,cs,walls,glass,platforms)==0):
                    loss,best,bearing=10,overview,40
            merit=loss-6*math.log2(count)
            if (choice is None and count==1) or (loss<100 and (choice is None or merit<choice[0])):
                choice=(merit,loss,best,count,cs,points,bearing)
            if loss<=10 and count>=3:break
        _,loss,best,count,cs,points,bearing=choice

        if loss>=100:
            # Look from inside a covered room before considering a high angle.
            inside=room_camera(points,walls.union(platforms),glass,portrait)
            if inside:
                best=inside
            else:
                for pitch in (67,76):
                    cam=camera(points,heading,pitch,portrait)
                    cost=visibility(cam,cs,walls,glass,platforms)*100+pitch
                    if cost<loss:
                        loss,best,bearing=cost,cam,heading
                    if loss<100:break
        if best and j and count==1 and first['label']==shots[j-1]['label']:
            prev=shots[j-1]
            if fits(prev,points,portrait) and visibility(prev,cs,walls,glass,platforms)==0:
                best={k:prev[k] for k in ('eye','target','fov') if k in prev}
                bearing=heading
        if not best:raise ValueError(f"Camera inside a block at action {first['first']}")
        for s in shots[j:j+count]:s.update(best)
        if loss<100 and abs(bearing)<=70:heading=bearing
        for c in cs:
            (glass if 'glass' in c['item'] else walls).add(tuple(c['place']))
        j+=count


def frame(doc,portrait):
    cfg=doc['direction']
    shots=cfg['shots']
    clicks=doc['clicks']
    work_views(doc,portrait)
    if portrait:
        from portrait import direct
        direct(doc,highlights(shots))
    points=[c['place'] for c in clicks]
    front=max(p[2] for p in points)
    for label,ang,el,sun,hold in [('Courtyard',-35,17,.43,3),('Lanterns',22,12,.785,4),('Preview',-24,24,.36,2.6)]:
        shots.append(dict(label=label,hero=[-1,-.49,front+1],sun=sun,hold=hold,weight=hold,
                          **camera(points,ang,el,portrait,True)))
    if 'excavation' in doc:
        spec=doc['excavation']
        surface=[p for p in points if p[1]>=spec['depth']-1]
        for s,angle,el in zip(shots[-3:],(35,40,40),(33,40,40)):
            if portrait:
                from portrait import compose
                s.update(compose(surface,20,39,.1),slide=[.9,-.3,0])
            else:s.update(camera(surface,angle,el,portrait,True))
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

def highlights(main):
    # Protect the signature detail and the first example of each phase.
    main = [s for s in main if not s.get('short_excluded')]
    first={}
    # A 1.5 second clip can show about nine actions clearly.
    def value(s):
        count=s['last']-s['first']+1
        return min(count,9)-.28*max(0,count-9)
    for s in main:
        k=s['chapter']
        if k not in first or value(s)>value(first[k]):first[k]=s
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
    # One more row near the bottom conveys excavation depth. Spend the
    # remaining time on different techniques rather than repeated digging.
    digs=[s for s in main if s['label']=='Dig']
    if len(digs)>3 and len(chosen)<28:
        chosen.append(digs[-1])
    extra=[s for s in main if s not in chosen and s['label']!='Dig' and 4<=s['last']-s['first']<=11
           and first[s['chapter']] in chosen and abs(s['first']-first[s['chapter']]['first'])<=8]
    remaining=min(28-len(chosen),len(extra))
    for i in range(remaining):chosen.append(extra[i*len(extra)//remaining])
    return sorted(chosen,key=lambda s:s['first'])

def edit(shots,portrait):
    main=[s for s in shots if 'first' in s]
    reveals=[s for s in shots if 'hero' in s]
    if portrait:
        main=highlights(main)
    # An underground Short opens inside the finished room. The roof alone
    # would hide the reason for the excavation. Keep the work chronological.
    opening=reveals[-1]
    if portrait and any(s['label']=='Dig' for s in main):
        opening=next((s for s in reveals if s['label']=='Inside'),opening)
    ordered=[opening,*main,*(s for s in reveals if s is not opening)]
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
    # A one-block cut should not flash a new angle for a fraction of a second.
    # Budget time by camera position, without slowing every individual action.
    for _,group in groupby(main,key=lambda s:(s['eye'],s['target'],s.get('fov'))):
        run=list(group)
        span=sum(s['weight'] for s in run)
        minimum=1.5 if portrait else 2.5
        if span<minimum:
            for s in run:s['weight']*=minimum/span
    ordered[-1]['weight']+=(-sum(s['weight'] for s in ordered))%1
    return ordered
