"""Select working edges on the real lesson, keeping the camera outside the build."""
from collections import defaultdict

def action(blocks, occupied, surface, portrait, portal=False):
    limit = 5 if portrait else 9
    # Depth from each of the four sides, first visible voxel in each column.
    candidates = []
    for side, (nx,nz) in enumerate(((0,-1),(1,0),(-1,0),(0,1))):
        front = {}
        for x,y,z in occupied:
            u,depth = -nz*x+nx*z, nx*x+nz*z
            front[u,y] = max(front.get((u,y),-999),depth)
        lines = defaultdict(dict)
        for index,(x,y,z,*_) in enumerate(blocks,1):
            u,depth = -nz*x+nx*z, nx*x+nz*z
            if depth!=front[u,y] or y<surface:continue
            # Prefer clear space for the worker's head and the rising camera.
            obstruction=max(front.get((u,y+h),-999)-depth for h in (1,2,3))
            for upright in (False,True):
                line,step=(u,y) if upright else (y,u)
                lines[upright,depth,line][step]=(index,obstruction)
        for (upright,depth,line),cells in lines.items():
            for first in cells:
                if first-1 in cells:continue
                last=first
                while last+1 in cells:last+=1
                for start in range(first,max(first,last-limit+1)+1):
                    run=[cells[k] for k in range(start,min(start+limit,last+1))]
                    center=(line if upright else start+(len(run)-1)/2)
                    height=start if upright else line
                    clearance=max(v for _,v in run)
                    score=(len(run)*10-15*max(0,min(6,clearance))-upright*3
                           -(side!=0)*3-.08*abs(center)+.12*height+.05*depth)
                    # Work above the surface, away from the arrival platform.
                    if height<=surface+1:score-=27
                    if portal and nx==0 and any(blocks[k-1][2]<=-28 for k,_ in run):score-=12
                    candidates.append((score,[k for k,_ in run],nx,nz))
    if not candidates:
        k=max(range(len(blocks)),key=lambda i:blocks[i][1])
        candidates.append((0,[k+1],0,-1))
    # Trace to the block, face, torso and boots. Coordinates relative to a
    # selected block use (right, up, outward) as in portalstage/worker.lua.
    eye=(2.29,1.88,4.96 if portrait else 5.59)
    offsets=set()
    for target in [(0,0,0),(-.98,1.07,.99),(-.98,.44,.99),(-.98,-.46,.99)]:
        for tick in range(25):
            offsets.add(tuple(round(a+(b-a)*tick/24) for a,b in zip(eye,target)))
    offsets.discard((0,0,0))
    best=None
    for score,ids,nx,nz in sorted(candidates,key=lambda item:-item[0]):
        if best and score<=best[0]:break
        for k in ids:
            x,y,z=blocks[k-1][:3]
            if any((x-u*nz+d*nx,y+v,z+u*nx+d*nz) in occupied for u,v,d in offsets):
                score-=32
        if not best or score>best[0]:best=(score,ids,nx,nz)
    _,ids,nx,nz=best
    return dict(ids=ids,normal=[nx,0,nz],beat=.36 if portrait else .53)
