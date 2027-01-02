"""Plan contiguous passes. Never pre-fill any part of the current lesson."""
from math import ceil, sqrt
from pathlib import Path
import json
from courses import route, batches

# Names checked against both Java 1.21.4 registries, misode/mcmeta 1.21.4-registries.
VANILLA=json.loads(Path(__file__).with_name('vanilla.json').read_text())
EFFECTS={'water_source':'water_bucket','lava_source':'lava_bucket','eternal_fire':'flint_and_steel'}

def palette(plan):
    names={b[3] for row in plan['shots'] for b in row['blocks']}
    unknown=names-VANILLA.keys()-EFFECTS.keys()
    if unknown:raise ValueError('No vanilla counterpart: '+str(sorted(unknown)))
    return {k:VANILLA.get(k) or EFFECTS[k] for k in sorted(names)}

def stride(block,solid,prev):
    x,y,z=block[:3]
    best=None
    for dx,dz in ((1,0),(-1,0),(0,1),(0,-1)):
        a,b=x-dx,z-dz
        for h in (y-1,y,y-2,y+1):
            if h< -1 or any((a,h+i,b) in solid for i in (1,2)):continue
            pos=[a,h+.51,b]
            score=abs(h-y+1)*.55+(.0 if h==-1 or (a,h,b) in solid else 2.4)
            if prev:score+=sum((i-j)**2 for i,j in zip(prev,pos))**.5
            if best is None or score<best[0]:best=score,pos,[dx,0,dz]
    if best:return best[1:]
    return [x,y+1.51,z],[0,0,1]

def shifted(cam,slide,factor):
    return dict(cam,**{k:[u+v*factor for u,v in zip(cam[k],slide)] for k in ('eye','target')})


def working_views(row,tall,occupied=()):
    """Track the active face in stable runs. Cut only at a handoff, never mid-swing."""
    from route import camera, fits
    from itertools import groupby
    w=row['work']
    axis=row.get('pass_axis')
    detail=None if tall else row.get('detail')
    def section(g):
        x,y,z,m,_=row['blocks'][g[-1]-1]
        if detail=='eaves':
            return (1 if z>0 else -1) if m=='stair_spruce' else 0
        if detail=='chimney':return int(y>=6)

        if axis is None:return 0
        return 1 if row['blocks'][g[-1]-1][axis]>0 else -1
    views={}
    start=0
    for side,part in groupby(w['groups'],section):
        groups=list(part)
        # Avoid rapid cuts. Film the two ends of an eave from opposite sides.
        pieces=max(1,round(len(groups)/(42 if tall else 32)))
        for j in range(pieces):
            a,b=(len(groups)*i//pieces for i in (j,j+1))
            points=[row['blocks'][i-1][:3] for g in groups[a:b] for i in g]
            for x,y,z in w['steps'][start+a:start+b]:
                points.extend(((x,y,z),(x,y+1.9,z)))
            angle=row['angle']
            tilt=max(13,row['tilt'])
            if detail=='eaves' and side:
                angle,tilt=(180 if side>0 else 0),21
            elif detail=='porch':
                angle,tilt=0,7
            elif side and axis is not None:
                angle=(90*side if axis==0 else 180 if side>0 else 0)
            cam=camera(points,180-angle,tilt,tall)
            cam['fov']=65 if tall else 54
            while cam['fov']<94 and not fits(cam,points,tall):cam['fov']+=2
            if not fits(cam,points,tall):raise ValueError('Cannot frame active row')
            if max(map(abs,cam['eye']))>78:cam=w['cam']
            if tall:
                # Keep the near plane out of previously built walls and roofs.
                def clear(view):
                    x,y,z=view['eye']
                    return all((round(x+dx),round(y+dy),round(z+dz)) not in occupied
                               for dx in (-.6,0,.6) for dy in (-.6,0,.6) for dz in (-.6,0,.6))
                if not clear(cam):
                    for pitch in (35,48,62,74):
                        alt=dict(camera(points,180-angle,pitch,True),fov=70)
                        if clear(alt) and fits(alt,points,True):
                            cam=alt
                            break
            if b-a>=3 and (cam['eye'][0]!=cam['target'][0] or cam['eye'][2]!=cam['target'][2]):
                # A short, constant-distance lateral track. Check the builder
                # and every target at both extremes of the camera move.
                x,y,z=[u-v for u,v in zip(cam['target'],cam['eye'])]
                scale=sqrt(x*x+y*y+z*z)/sqrt(x*x+z*z)*min(.045 if tall else .075,.006*(b-a))
                for factor in (1,.7,.4):
                    slide=[z*scale*factor,0,-x*scale*factor]
                    if tall and not all(clear(shifted(cam,slide,d/4)) for d in range(-4,5)):
                        continue
                    if all(fits(shifted(cam,slide,d),points,layout) for d in (-1,1)
                           for layout in ((False,True) if tall else (False,))):
                        cam=dict(cam,slide=slide,count=b-a)
                        break
            views[str(start+a+1)]=cam
        start+=len(groups)
    return views


def continuous(plan):
    plan['materials']=palette(plan)
    compact=plan.get('compact',False)
    plan['continuous']=True
    shots=plan['shots']
    weights=[sqrt(len(row['blocks'])) for row in shots]
    count=sum(len(row['blocks']) for row in shots)
    budget=(39 if plan.get('portal') else 47)-1.35*len(shots)
    done=set()
    for i,row in enumerate(shots):
        grid=row['work'].get('min_z')
        ground=-1 if plan.get('portal') and i==0 else plan['surface']
        order=route(row,done,ground)
        n=len(order)
        # One contact per block for compact projects. On large builds spread
        # every block across the whole interval, even at high timelapse speeds.
        seconds=max(1.35,1.35+max(0,budget)*weights[i]/sum(weights))
        ticks=n if compact else min(n,max(5,round(seconds*6)))
        groups=batches(row['blocks'],order,ticks)
        # Preserve the support order, even when there are many material runs.
        if len(groups)>210:
            raise ValueError('Too many material changes for a readable lesson')
        if 'pass_axis' in row:
            from itertools import groupby
            axis=row['pass_axis']
            groups=[list(part) for g in groups for _,part in groupby(g,key=lambda k:row['blocks'][k-1][axis])]
        if row.get('detail')=='eaves':
            from itertools import groupby
            def edge(k):
                _,_,z,m,_=row['blocks'][k-1]
                return z if m=='stair_spruce' else 0
            groups=[list(part) for g in groups for _,part in groupby(g,key=edge)]
        if not plan['portrait']:
            # Subdivide the exact same route, including the Short. Demonstrate small details one click at a time. Bound
            # repeat widths by both the lesson size and the whole build.
            limit=min(ceil(count/540),ceil(n/48))
            groups=[g[i:i+limit] for g in groups for i in range(0,len(g),limit)]
        # A held item must match the entire visible placement, even in timelapse.
        if any(len({row['blocks'][k-1][3] for k in g})!=1 for g in groups):
            raise ValueError('Mixed material pass')
        ids=[];steps=[];directions=[]
        for group in groups:
            k=group[-1]
            ids.append(k)
            pos,d=stride(row['blocks'][k-1],done,steps[-1] if steps else None)
            steps.append(pos);directions.append(d)
            for k in group:done.add(tuple(row['blocks'][k-1][:3]))
        if compact:
            a,b,_,_=row['focus']
            if plan['portrait']:
                views=[([0,10,-4],[0,0,0],76),([6,6,-10],[0,2,0],76),
                       ([-2,4,-8],[0,2,1.7],70),([1.3,3.4,-7.1],[0,1.4,.1],75),
                       ([-4,7,-12],[0,4,0],74),([7,12,-14],[0,5,0],70),([3,5,-15],[0,2,-1],73)]
                a,b,f=views[i]
            else:f=54
            seconds=(n*(.195 if n>=25 else .30)+.42)
            cam=dict(eye=a,target=b,fov=f)
        else:
            a,b,f,_=row['cam']
            if 'furnishing' in row['work'] and plan['kind']=='hollow' and i==2:
                a,b,f=[-6,5.4,-10],[-7,2.5,1.5],62
            # Compose the working surface separately from the wide recap.
            cam=dict(eye=a,target=b,fov=min(94,f+2))
            if not plan['portrait'] and len(row['blocks'])>15:
                from director import lens
                a,b,f,_=lens([q[:3] for q in row['blocks']],row['angle'],max(row['tilt'],24),False,.84)
                cam=dict(eye=a,target=b,fov=f+4)
        from route import action_points, fits, camera
        points=action_points([dict(place=row['blocks'][k-1][:3],stride=pos)
                              for k,pos in zip(ids,steps)])
        points.extend(b[:3] for b in row['blocks'])
        tall=plan['portrait']
        if not fits(cam,points,tall):
            if not compact:
                # The cinematic detail lens can crop the wings of a large
                # sculpture. Fit the entire active layer and the builder instead.
                cam=camera(points,180-row['angle'],max(18,row['tilt']),tall,wide=True)
            while not fits(cam,points,tall) and cam['fov']<95:
                cam['fov']+=2
            if not fits(cam,points,tall):raise ValueError('Clipped build course')
        # Keep enough texture pixels on screen, including small interiors.
        while cam['fov']>42 and fits(dict(cam,fov=cam['fov']-2),points,tall):
            cam['fov']-=2
        beat=.38 if compact else .315
        if not plan['portrait']:
            beat=.82 if n<=48 else .64
            if compact:
                beat=.96
            seconds=beat*len(groups)
        row['work']=dict(ids=ids,steps=steps,heading=directions[0],directions=directions,
            upright=False,beat=beat,cam=cam,groups=groups,
            seconds=round(seconds,3),level=max(q[1] for q in row['blocks']))
        if grid is not None:row['work']['min_z']=grid
        if not compact:
            row['work']['angles']=working_views(row,tall,done)
        if not tall:
            row['seconds']=3.2
    if len(done)!=count:raise ValueError('Duplicate destination')
