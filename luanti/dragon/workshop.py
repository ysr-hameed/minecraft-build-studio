"""Film a growing edge from the Red Pagoda observer camera."""
from collections import defaultdict
import math
from pathlib import Path
import sys
sys.path.append(str(Path(__file__).resolve().parents[1]))
# The unmodified camera/placement modules used by the Red Pagoda shoot (06f4855).
import route
from placement import feet


def runs(blocks,prior,surface):
    lines=defaultdict(dict)
    for idx,(x,y,z,*_) in enumerate(blocks,1):
        if y<surface+1:continue
        for axis in (0,2,1):
            key=(y,z) if axis==0 else (y,x) if axis==2 else (x,z)
            lines[axis,key][(x,y,z)[axis]]=idx
    for (axis,_),line in lines.items():
        for first in line:
            if first-1 in line:continue
            last=first
            while last+1 in line:last+=1
            n=last-first+1
            # Keep a starter block behind the shoulder for a walking take.
            begin=first+int(n>=7 and axis!=1)
            count=min(last-begin+1,10 if axis!=1 else 7)
            for start in sorted({begin,(begin+last-count+1)//2,last-count+1}):
                ids=[line[x] for x in range(start,start+count)]
                p=blocks[ids[0]-1][:3]
                if axis!=1 and any((p[0]+(i if axis==0 else 0),p[1]+h,p[2]+(i if axis==2 else 0)) in prior
                                   for i in range(-1,count) for h in (1,2)):continue
                yield ids,axis,start>first


def observe(actions,solid,portrait,take):
    """Hold a single tripod position for every stride of a run."""
    points=route.action_points(actions)
    mid=[(min(q)+max(q))/2 for q in zip(*points)]
    # Include the surrounding masonry even on a short trim or a vertical run.
    margin=(3.45,2.55,3.1,4.05)[take%4] if portrait else 3.8
    framing=points+[(mid[0]+dx,mid[1],mid[2]+dz) for dx in (-margin,margin) for dz in (-margin,margin)]
    angle=(148,209,137,198,157,220)[take%6]
    # Establish the footprint overhead, hold diagonal views for walkable
    # rows, then drop towards the facade for contrasting trim and details.
    pitches=(72,34,47,58,16,34,47,23,58,34,47,16)
    pitch=pitches[take%len(pitches)]
    if pitch<25:angle=170 if take%2 else 194
    if pitch>65:angle=180
    best=None
    for el in dict.fromkeys((pitch,47,58,34)):
        for az in (angle,360-angle,180,110,250,65,295,25,335):
            cam=route.camera(framing,az,el,portrait)
            if math.dist(cam['eye'],cam['target'])>12:
                cam=route.camera(framing,az,el,portrait,wide=True)
            if not route.fits(cam,points,portrait):continue
            if cam["eye"][1]<=min(a["place"][1] for a in actions)+1:continue
            misses=route.visibility(cam,actions,solid,set(),set())
            if best is None or misses<best[0]:best=misses,cam
            if not misses:break
        if best and not best[0]:break
    if best is None:raise ValueError('No observer framing')
    misses,cam=best
    cam.setdefault('fov',65 if portrait else 54)
    return misses,cam


def action(blocks,prior,surface,portrait,number,paired):
    candidates=list(runs(blocks,prior,surface))
    if not candidates:
        highest=max(range(len(blocks)),key=lambda i:blocks[i][1])
        candidates=[([highest+1],1,False)]
    low=min(blocks[ids[0]-1][1] for ids,_,_ in candidates)
    high=max(blocks[ids[-1]-1][1] for ids,_,_ in candidates)
    split=paired and high-low>=4 and len(blocks)>=42
    levels=(.17,.82) if split else (.55,)
    results=[]
    for part,frac in enumerate(levels):
        def score(entry):
            ids,axis,starter=entry
            x,y,z=blocks[ids[len(ids)//2]-1][:3]
            height=abs(y-(low+(high-low)*frac))
            return (min(len(ids),9)*4+len(ids)+starter*3-(axis==1)*2
                    -height*24/max(4,high-low)-.12*abs(x)-.18*z)
        selected=None
        for ids,axis,starter in sorted(candidates,key=score,reverse=True):
            end=blocks[ids[-1]-1][1]
            if split and part==0 and end>low+(high-low)*.55:continue
            if split and part==0 and len(ids)<3:continue
            if results and blocks[ids[0]-1][1]<=results[-1]['level']:continue
            if results and len(ids)<3:continue
            active=set(ids)
            staged={tuple(b[:3]) for i,b in enumerate(blocks,1) if b[1]<=end and i not in active}
            solid=prior|staged
            options=((1,0),(0,1),(-1,0),(0,-1)) if axis==1 else ([(1,0)] if axis==0 else [(0,1)])
            for dx,dz in options:
                acts=[]
                for k in ids:
                    x,y,z,item,_=blocks[k-1]
                    base=(x-dx,y,z-dz)
                    if axis==1:
                        if any((x-dx,y+h,z-dz) in solid for h in (0,1)):break
                        base=(x-dx,y-1,z-dz)
                    acts.append(dict(place=(x,y,z),stride=feet(base),item=item))
                if len(acts)!=len(ids):continue
                misses,cam=observe(acts,solid,portrait,2*number+part)
                value=score((ids,axis,starter))-misses*8
                if selected is None or value>selected[0]:
                    selected=value,dict(ids=ids,level=end,cam=cam,steps=[a['stride'] for a in acts],
                                        heading=[dx,0,dz],upright=axis==1,beat=.30 if portrait else .39)
                if misses==0:break
            if selected and (selected[0]>=score((ids,axis,starter)) or len(ids)<3):break
        if selected:results.append(selected[1])
    if not results:
        # Enclosed details are completed from above, without putting the
        # observer inside the surrounding wall.
        k=max(range(len(blocks)),key=lambda i:blocks[i][1])
        x,y,z,item,_=blocks[k]
        stride=feet((x-1,y,z))
        _,cam=observe([dict(place=(x,y,z),stride=stride,item=item)],prior,portrait,number)
        return dict(ids=[k+1],level=y,cam=cam,steps=[stride],heading=[1,0,0],upright=False,beat=.4)
    if len(results)>1:results[0]['next']=results[1]
    return results[0]

def foundation(blocks,portrait):
    """Two long parallel rows, from the same high angle before and after the floor fill."""
    rows=defaultdict(dict)
    for k,(x,y,z,*_) in enumerate(blocks,1):
        if y==0:rows[z][x]=k
    full=[z for z,row in rows.items() if 14<=len(row)<=22 and max(row)-min(row)+1==len(row)]
    if len(full)<2:return
    cam=route.camera([b[:3] for b in blocks],180,76,portrait,wide=portrait)
    if portrait:
        # Use more of the phone's width, leaving space on both ends of each run.
        for fov in (63,68,72,76,80):
            cam['fov']=fov
            if route.fits(cam,[b[:3] for b in blocks],True):break
    cam.setdefault('fov',54)
    def lay(z):
        columns=sorted(rows[z])[1:]
        return dict(ids=[rows[z][x] for x in columns],steps=[feet((x-1,0,z)) for x in columns],
                    level=0,heading=[1,0,0],cam=cam,upright=False,beat=.29,min_z=z)
    work=lay(max(full))
    work['next']=lay(min(full))
    return work


def furnish(blocks,ends,portrait):
    # Film along an aisle, with the actor walking on the floor beside a worktop.
    (left,y,z),(right,top,end)=ends
    if (y,z)!=(top,end) or right<left:raise ValueError('Invalid worktop')
    indices={tuple(b[:3]):i for i,b in enumerate(blocks,1)}
    row=list(range(left,right+1))
    centre=(left+right)/2
    side=1 if centre<0 else -1
    cam=dict(eye=[centre+side*1.25,4.3,z-(7.8 if portrait else 6.4)],
             target=[centre,1.8,z-.3],fov=73 if portrait else 48)
    steps=[feet((x,0,z-1)) for x in row]
    ids=[indices[x,y,z] for x in row]
    actions=[dict(place=blocks[i-1][:3],stride=p) for i,p in zip(ids,steps)]
    if not route.fits(cam,route.action_points(actions),portrait):raise ValueError('Clipped worktop')
    return dict(ids=ids,level=y,cam=cam,steps=steps,heading=[0,0,1],upright=True,beat=.46,furnishing=True)
