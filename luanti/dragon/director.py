"""Shared compiler. Each cut is sized from the blocks in the lesson."""
from sculpture import *
from workshop import action, foundation, furnish
import json
from pathlib import Path
from collections import defaultdict

def validate(s):
    compact=getattr(s,'compact',False)
    g=s.groups()
    if compact:
        # Preserve the authored walk rather than sorting each course by height.
        g=[[] for _ in s.chapters]
        for (x,y,z),(i,m,p) in s.blocks.items():g[i].append((x,y,z,m,p))
        if not all(g) or len(s.blocks)>230:raise ValueError('Invalid single-placement build')
    if not (4<=len(g)<=24 and len(s.blocks)>=(110 if compact else 350) and len(set(m for i,m,p in s.blocks.values()))>=6):raise ValueError("Insufficient structure")
    ext=bounds(s.blocks)
    if max(b-a for a,b in ext)<(6 if compact else 18) or min(b-a for a,b in ext)<5:raise ValueError("Flat or undersized")
    if any(abs(a)>57 or abs(b)>57 for a,b in ext):raise ValueError('Outside set')
    if s.portal:
        if len(set(s.portal))!=1 or not 2<=2*s.portal[0]+1<=21 or not 3<=len(s.portal)<=21:
            raise ValueError('Use a rectangular portal opening within Minecraft dimensions')
        cells={(x,y,0) for y,r in enumerate(s.portal,1) for x in range(-r,r+1)}
        if not 6<=len(cells)<=256 or cells.intersection(s.blocks):raise ValueError("Portal blocked")
        for x,y,z in cells:
            for i,j in ((1,0),(-1,0),(0,1),(0,-1)):
                k=x+i,y+j,z
                if k not in cells and s.blocks.get(k,(None,None))[1]!='obsidian':raise ValueError('Broken frame')
        for z in range(-29,0):
            if (0,0,z) not in s.blocks or any((0,j,z) in s.blocks for j in (1,2,3)):raise ValueError("No clear approach")
    return g

def lens(cells,az,tilt,vertical=False,fill=.8):
    # Use the actual projection of the points rather than the site's bounding sphere.
    cen=[(a+b)/2 for a,b in bounds(cells)]
    yaw,pitch=math.radians(az),math.radians(tilt)
    ray=(sin(yaw)*cos(pitch),sin(pitch),-cos(yaw)*cos(pitch))
    right=(cos(yaw),0,sin(yaw))
    up=(-sin(pitch)*sin(yaw),cos(pitch),sin(pitch)*cos(yaw))
    def dot(p,axis):return sum((i-j)*k for i,j,k in zip(p,cen,axis))
    vf=46 if not vertical else 60
    tangent=math.tan(math.radians(vf*.5))
    h=tangent*(9/16 if vertical else 16/9)
    d=max(dot(p,ray)+max((abs(dot(p,right))+1)/(fill*h),(abs(dot(p,up))+1)/(.72*tangent)) for p in cells)
    eye=[round(j+i*max(10,d),2) for j,i in zip(cen,ray)]
    return [eye,cen,vf,max(-6,min(6,d*.11))]

def program(s,vertical=False,fast=False):
    groups=validate(s)
    shots=[]
    occupied=set()
    generated=vertical and hasattr(s,'identity')
    fill=.925 if generated else .8
    def phone(cam):
        # Move a distant lens inside the map and widen its FOV by the same
        # projection ratio. Preserve the original look direction and margins.
        eye,target,vf,pan=cam
        if eye[2]<-76:
            ratio=(target[2]+76)/(target[2]-eye[2])
            eye=[round(b+(a-b)*ratio,2) for a,b in zip(eye,target)]
            vf=math.degrees(2*math.atan(math.tan(math.radians(vf/2))/ratio))
            if vf>94:raise ValueError('Too wide for phone capture')
        return [eye,target,vf,min(3,pan)]

    for i,(g,row) in enumerate(zip(groups,s.chapters)):
        cells=[p[:3] for p in g]
        cam=lens(cells,row['angle'],row['tilt'],vertical,fill)
        if row['focus'] and not vertical:cam=row['focus']
        if vertical:
            # Compose the current region at phone scale. Wide subjects get their own overview.
            if s.portal and i<10:
                framing=[(0,7,-21,0,6,0),(13,11,-37,3,5,0),(-12,21,-38,0,16,-3),
                         (3,19,-33,0,18,-7),(-4,8,-33,0,8,-7),(13,28,-30,10,25,0),
                         (-20,17,-36,-14,14,6),(19,8,-25,13,5,-5),(5,16,-40,0,1,-16),
                         (-10,8,-37,-3,3,-15)]
                q=framing[i];cam=[q[:3],q[3:],59,4]
            elif generated:cam=phone(cam)
            elif abs(cam[0][2])>76:cam[0][2]=-76
        if max(abs(v) for v in cam[0])>96:raise ValueError('Shot out of bounds')
        work=action(g,occupied,s.surface,vertical,i,i<min(10,max(0,20-len(groups))))
        if not i and s.surface==-1 and all(y==0 for x,y,z in cells):
            work=foundation(g,vertical) or work
        if i in getattr(s,"furnishings",{}):
            work=furnish(g,s.furnishings[i],vertical)
        occupied.update(tuple(c) for c in cells)
        shots.append(dict(row,cam=cam,blocks=g,work=work,seconds=1.25 if fast else 3.6 if vertical else round(min(9,max(5,3.3+math.log2(len(g))/2)),1)))
    hero=s.hero if not vertical else None
    hero=hero or lens(list(getattr(s,'original',s.blocks)),6,10,vertical,fill)
    # Allow sloped wing tips to stay visible in tall frames without sending the client outside the set.
    if generated:hero=phone(hero)
    elif vertical and not s.portal and hero[0][2]<-76:
        hero[2]=min(82,math.degrees(2*math.atan(math.tan(math.radians(hero[2]/2))*abs(hero[0][2])/76)))
    if vertical:hero[0][2]=max(hero[0][2],-78)
    if vertical and hasattr(s,'phone_hero'):hero=s.phone_hero
    if s.portal and vertical:hero=[[0,13,-55],[0,14,0],61,-4]
    return dict(compact=getattr(s,'compact',False),**({"identity":s.identity} if hasattr(s,"identity") else {}),kind=s.kind,title=s.title,hook=s.hook,biome=s.biome,seed=s.seed,shots=shots,hero=hero,
                main_steps=getattr(s,'main_steps',len(shots)),poses=s.poses,portal=s.portal or [],flows=s.flows,surface=s.surface,fast=fast,portrait=vertical)
