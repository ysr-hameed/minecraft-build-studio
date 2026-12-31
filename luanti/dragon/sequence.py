"""Plan contiguous passes. Never pre-fill any part of the current lesson."""
from math import sqrt,ceil
from pathlib import Path
import json
from collections import defaultdict

# Names checked against both Java 1.21.4 registries, misode/mcmeta 1.21.4-registries.
VANILLA=json.loads(Path(__file__).with_name('vanilla.json').read_text())
EFFECTS={'water_source':'water_bucket','lava_source':'lava_bucket','eternal_fire':'flint_and_steel'}

def palette(plan):
    names={b[3] for row in plan['shots'] for b in row['blocks']}
    unknown=names-VANILLA.keys()-EFFECTS.keys()
    if unknown:raise ValueError('No vanilla counterpart: '+str(sorted(unknown)))
    return {k:VANILLA.get(k) or EFFECTS[k] for k in sorted(names)}

def course(row,compact):
    if compact:return list(range(1,len(row['blocks'])+1))
    # Traverse the next strip from the end of the last one instead of
    # teleporting from the right edge of the site back to the left.
    rows=defaultdict(list)
    for i,(x,y,z,*_) in enumerate(row['blocks'],1):
        rows[y,z].append((x,i))
    return [k for j,key in enumerate(sorted(rows,key=lambda a:(a[0],-a[1])))
            for _,k in sorted(rows[key],reverse=bool(j%2))]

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

def continuous(plan):
    plan['materials']=palette(plan)
    compact=plan.get('compact',False)
    if not compact and not plan['portrait']:return
    plan['continuous']=True
    shots=plan['shots']
    weights=[sqrt(len(row['blocks'])) for row in shots]
    count=sum(len(row['blocks']) for row in shots)
    budget=(39 if plan.get('portal') else 47)-1.35*len(shots)
    done=set()
    for i,row in enumerate(shots):
        order=course(row,compact)
        n=len(order)
        # One contact per block for compact projects. On large builds spread
        # every block across the whole interval, even at high timelapse speeds.
        seconds=max(1.35,1.35+max(0,budget)*weights[i]/sum(weights))
        ticks=n if compact else min(n,max(5,round(seconds*6)))
        groups=[order[j*n//ticks:(j+1)*n//ticks] for j in range(ticks)]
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
            cam=dict(eye=a,target=b,fov=min(94,f+6))
        row['work']=dict(ids=ids,steps=steps,heading=directions[0],directions=directions,
            upright=False,beat=.38 if compact else .315,cam=cam,groups=groups,
            seconds=round(seconds,3),level=max(q[1] for q in row['blocks']))
    assert len(done)==count
