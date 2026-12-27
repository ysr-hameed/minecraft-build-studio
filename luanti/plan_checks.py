"""Collect independent problems before the full route compiler runs."""
from collections import Counter, deque
import json
from pathlib import Path

SCHEMA=json.loads(Path(__file__).with_name('Build.schema.json').read_text())['$defs']
BLOCKS=set(SCHEMA['block']['enum'])
PHASES=SCHEMA['chapter']['properties']['phase']['enum']
NEIGHBORS=((1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1))


def diagnose(chapters):
    errors=[]
    occupied={}
    seen=set()
    rank=-1
    writes=0
    for n,part in enumerate(chapters,1):
        phase=part['phase']
        if phase not in PHASES:
            errors.append(f'Step {n} has unknown phase {phase!r}. Choose from {", ".join(PHASES)}.')
        else:
            index=PHASES.index(phase)
            if index<rank or n==1 and index!=0:
                errors.append(f'Step {n} ({phase}) is out of order. Follow {", ".join(PHASES)}.')
            if phase=='interior' and not {'shell','roof'}<=seen:
                errors.append(f'Step {n} needs a shell and roof before interior work.')
            rank=max(rank,index)
            seen.add(phase)
        cells={}
        conflicts=Counter()
        examples={}
        for number,op in enumerate(part['ops'],1):
            if not isinstance(op,list) or len(op)!=7 or not isinstance(op[0],str) or not all(type(v)==int for v in op[1:]):
                errors.append(f'Step {n}, box {number} needs a block ID and six integers.')
                continue
            item,x,y,z,w,h,d=op
            if item not in BLOCKS:
                errors.append(f'Step {n}, box {number} uses unknown block {item!r}. See Build.schema.json.')
            if min(w,h,d)<1 or min(x,z)<-32 or y<0 or x+w>33 or z+d>33 or y+h>40:
                errors.append(f'Step {n}, box {number} is outside the plot or has an invalid size.')
                continue
            writes+=w*h*d
            if writes>150000:return errors+['Plan exceeds 150000 writes.']
            for i in range(x,x+w):
                for j in range(y,y+h):
                    for k in range(z,z+d):
                        p=i,j,k
                        if item=='air':
                            cells.pop(p,None)
                            continue
                        if p in occupied:
                            prior=occupied[p]
                            conflicts[prior]+=1
                            examples.setdefault(prior,p)
                        cells[p]=item
        for prior,count in conflicts.items():
            errors.append(f'Step {n} overlaps step {prior} at {count} positions including {examples[prior]}. Leave space in the earlier step.')
        # A whole connected component can be built from one exposed support.
        # The full compiler still checks order, face visibility, basins and reach.
        remaining={p for p,v in cells.items() if v!='water_bucket'}
        while remaining:
            first=remaining.pop()
            queue=deque([first])
            anchored=False
            while queue:
                x,y,z=queue.popleft()
                if y==0:anchored=True
                for a,b,c in NEIGHBORS:
                    q=x+a,y+b,z+c
                    if q in occupied:anchored=True
                    if q in remaining:
                        queue.append(q)
                        remaining.remove(q)
            if not anchored:errors.append(f'Step {n} needs a support at or beside {first}.')
        occupied.update({p:n for p,item in cells.items() if item!='water_bucket'})
    return errors
