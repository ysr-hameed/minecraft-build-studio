"""Construct a lesson in material passes with a contiguous working edge."""
from collections import defaultdict
from heapq import heappush, heappop
from itertools import groupby

LIGHT={'lantern_floor','lantern_ceiling','sea_lantern','glowstone','shroomlight','rod','beacon'}
FITTINGS={'furnace','crafting_table','barrel_closed','bookshelf','anvil','bell','red_carpet'}
PLANTS={'dandelion','poppy','tulip_orange','tulip_red','vine','leaves_azalea_flowering','leaves_cherry_blossom'}
BELOW={'lantern_floor','anvil','red_carpet','dirt_with_grass','dandelion','poppy','tulip_orange','tulip_red'}
DIRECTIONS=((0,1,0),(1,0,0),(-1,0,0),(0,0,-1),(0,0,1),(0,-1,0))


def phase(name):
    if name.startswith('glass'):return 5
    if name in LIGHT:return 7
    if name in PLANTS:return 8
    if name in FITTINGS:return 6
    if name.startswith(('slab_','stair_')) or name in ('chain','spruce_fence'):return 4
    if name=='tree_spruce':return 0
    if name=='stripped_oak':return 1
    if name.startswith('wood_'):return 3
    if name in ('water_source','lava_source','eternal_fire'):return 9
    return 2


def route(row,done,surface):
    """Build from supported cells. Finish the active material before changing hand."""
    blocks=row['blocks']
    grid={tuple(b[:3]):i for i,b in enumerate(blocks,1)}
    placed=set(done)
    free=set(grid.values())
    pools=defaultdict(list)
    queued=set()
    def neighbours(pos):
        x,y,z=pos
        for a,b,c in DIRECTIONS:yield (x+a,y+b,z+c)
    def key(i):
        x,y,z,m,_=blocks[i-1]
        if row.get('detail')=='eaves' and m=='stair_spruce':
            return (z,y,x,i)
        if row.get('pass_axis') is not None:
            return (blocks[i-1][row['pass_axis']],y,x if y%2 else -x,z,i)
        # Post by post, then infill in horizontal courses.
        if m in ('tree_spruce','stripped_oak'):
            return (x,z,y,i)
        return (y,-z,x if z%2 else -x,i)
    def offer(i):
        if i not in free or i in queued:return
        x,y,z,m,_=blocks[i-1]
        if m=='lantern_ceiling':
            if (x,y+1,z) not in placed:return
        elif m=='eternal_fire':
            if (x,y-1,z) not in placed:return
        elif y>surface+1 and (x,y-1,z) not in placed:
            if m in BELOW or not any(p in placed for p in neighbours((x,y,z))):return
        heappush(pools[m],key(i))
        queued.add(i)
    for i in free:offer(i)
    order=[]
    prev=None
    hand=None
    while free:
        if hand is None or not pools[hand]:
            choices=[m for m,q in pools.items() if q]
            if not choices:
                i=min(free)
                raise ValueError(f"Unsupported placement in {row.get('title','course')} at {blocks[i-1][:4]}")
            else:
                hand=min(choices,key=lambda m:(phase(m),-len(pools[m]),m))
        close=[] if prev is None else [grid[p] for p in neighbours(prev)
            if grid.get(p) in queued and blocks[grid[p]-1][3]==hand]
        if close:
            i=min(close,key=key)
        else:i=pools[hand][0][-1]
        free.remove(i)
        queued.remove(i)
        while pools[hand] and pools[hand][0][-1] not in free:heappop(pools[hand])
        order.append(i)
        prev=tuple(blocks[i-1][:3])
        placed.add(prev)
        for p in neighbours(prev):
            if p in grid:offer(grid[p])
    return order


def construction_review(scene):
    """Reject floating sets and unfilmable work before reserving a topic."""
    if scene.biome in ('sky','ocean','caldera') and not scene.portal:
        raise ValueError('Choose a site with a verifiable solid foundation')
    groups=scene.groups()
    if len(groups)<6 or len(scene.blocks)>12500:
        raise ValueError('Use a detailed subject that fits the recording budget')
    placed=set()
    from collections import Counter
    for chapter,blocks in zip(scene.chapters,groups):
        order=route(dict(chapter,blocks=blocks),placed,scene.surface)
        runs=[m for m,_ in groupby(blocks[k-1][3] for k in order)]
        if max(Counter(runs).values())>3 or len(runs)>20:
            raise ValueError('Fragmented lesson. Simplify the material passes.')
        if any(m.startswith("glass") for m in runs) and any(w in chapter['title'].lower() for w in ('wall','gable','window','glaze','frame')):
            start=next(i for i,m in enumerate(runs) if m.startswith('glass'))
            if any(phase(m)<5 for m in runs[start:]):
                raise ValueError('Close the frame before fitting the windows')
        placed.update(tuple(b[:3]) for b in blocks)


def batches(blocks,order,ticks):
    """Split only within one material. Preserve first and last individual clicks."""
    if ticks>=len(order):return [[i] for i in order]
    runs=[list(g) for _,g in groupby(order,key=lambda i:blocks[i-1][3])]
    counts=[1]*len(runs)
    for _ in range(ticks-len(runs)):
        j=max(range(len(runs)),key=lambda k:len(runs[k])/counts[k])
        counts[j]+=1
    result=[]
    for j,(run,n) in enumerate(zip(runs,counts)):
        if j==0 and len(run)>1:
            result.append(run[:1]);run=run[1:];n=max(1,n-1)
        end=j==len(runs)-1 and len(run)>1
        if end:
            last=run.pop()
            n=max(1,n-1)
        result.extend(run[i*len(run)//n:(i+1)*len(run)//n] for i in range(n))
        if end:result.append([last])
    return result


def tie_joints(scene):
    """Close short diagonal joins in a generated landmark with visible matching blocks.

    Every new block enters the lesson, inventory, camera checks and novelty record.
    Never bridge long empty spans, substitute for a post or alter a custom blueprint.
    """
    from collections import deque
    if scene.surface!=-1:return
    built=set()
    budget=min(100,len(scene.blocks)//30)
    def neighbours(p):
        x,y,z=p
        for a,b,c in DIRECTIONS:yield x+a,y+b,z+c
    for j,group in enumerate(scene.groups()):
        pending={p[:3] for p in group}
        ready=deque(sorted(p for p in pending if p[1]<=0 or any(q in built for q in neighbours(p))))
        while pending:
            while ready:
                p=ready.popleft()
                if p not in pending:continue
                pending.remove(p)
                built.add(p)
                ready.extend(q for q in neighbours(p) if q in pending)
            if not pending:break
            if budget<=0:raise ValueError('Too many disconnected parts')
            # Only tie a tiny joint to real masonry. A component with no
            # local connection is rejected and another topic is tried.
            candidates=sorted(pending,key=lambda p:(p[1],p))
            queue=deque((q,(),q) for q in candidates)
            visited=set(pending)
            while queue:
                p,path,seed=queue.popleft()
                if p in built or p[1]<0:
                    for q in path:
                        material=scene.blocks[seed][1]
                        scene.blocks[q]=(j,material,0)
                        built.add(q)
                        budget-=1
                    ready.append(seed)
                    break
                for q in neighbours(p):
                    if q in visited:continue
                    visited.add(q)
                    if q in built or q[1]<0:queue.append((q,path,seed))
                    elif q not in scene.blocks and len(path)<min(3,budget):
                        queue.append((q,path+(q,),seed))
            else:raise ValueError('Unconnected feature')
