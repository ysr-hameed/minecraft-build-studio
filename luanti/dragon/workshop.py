"""Select working edges on the real lesson, keeping the camera outside the build."""
from collections import defaultdict

def action(blocks, occupied, surface, portrait):
    limit = 5 if portrait else 9
    # Depth from each of the four sides, first visible voxel in each column.
    best = None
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
                    if best is None or score>best[0]:
                        best=(score,[k for k,_ in run],nx,nz)
    if best is None:
        k=max(range(len(blocks)),key=lambda i:blocks[i][1])
        best=(0,[k+1],0,-1)
    _,ids,nx,nz=best
    return dict(ids=ids,normal=[nx,0,nz],beat=.36 if portrait else .53)
