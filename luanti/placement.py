"""Plan and replay the worker's actual footing and aimed block face, in plan coordinates."""
import math

EYE = 1.62
REACH = 4.5
FACES = ((0,-1,0), (-1,0,0), (1,0,0), (0,0,-1), (0,0,1), (0,1,0))
OFFSETS = [(a,b) for a in range(-3,4) for b in range(-3,4) if 0 < a*a+b*b <= 10]


def clear(eye, hit, solid):
    """Walk the grid up to (but excluding) the clicked face. Glass is solid too."""
    cell = [math.floor(a+.5) for a in eye]
    delta = [b-a for a,b in zip(eye,hit)]
    step = [1 if v>0 else -1 for v in delta]
    inc = [1/abs(v) if v else math.inf for v in delta]
    times = [(cell[i]+step[i]*.5-eye[i])/v if v else math.inf for i,v in enumerate(delta)]
    while tuple(cell) not in solid and cell[1]>=0:
        t = min(times)
        if t >= 1-1e-8:
            return True
        # Do not aim through the seam where two blocks touch.
        crossed = [i for i,v in enumerate(times) if v <= t+1e-9]
        if len(crossed)>1:
            for i in crossed:
                other = cell.copy()
                other[i] += step[i]
                if tuple(other) in solid:
                    return False
        for i in crossed:
            cell[i] += step[i]
            times[i] += inc[i]
    return False


def anchors(q, solid, water):
    x,y,z = q
    for dx,dy,dz in FACES[:1] if water else FACES:
        p = x+dx,y+dy,z+dz
        if p[1]==-1 or p in solid:
            yield p


def aim(eye, q, supports, solid):
    for p in supports:
        axis = next(i for i in range(3) if p[i]!=q[i])
        hit = [(a+b)/2 for a,b in zip(q,p)]
        if (eye[axis]-hit[axis])*(q[axis]-p[axis]) < .05:
            continue
        if math.dist(eye,hit)<=REACH and clear(eye,hit,solid):
            return p,hit


def feet(base):
    x,h,z = base
    return [x,h+.51,z]


def eyes(base):
    x,y,z = feet(base)
    return [x,y+EYE,z]


def can_stand(base, solid, q):
    x,h,z = base
    return (h==-1 or base in solid) and all(
        a!=q and a not in solid for a in ((x,h+1,z),(x,h+2,z)))


def walk(a,b):
    # Only flat, edge-connected strides. Both columns have full body clearance.
    return a[1]==b[1] and abs(a[0]-b[0])+abs(a[2]-b[2])<=1


def platform(base, solid):
    """Temporary timber under a single stationary shot, from solid ground up."""
    x,h,z = base
    cells = []
    while h>=0 and (x,h,z) not in solid:
        cells.append((x,h,z))
        h -= 1
    return cells[::-1]


def station(c, solid, last, props, water, indoor, following=None):
    x,y,z = q = tuple(c['place'])
    supports = list(anchors(q,solid,c['item']=='water_bucket'))
    if not supports or q in solid:
        return None
    choices = []
    # For a row, start beside the work so each step can follow the row.
    along = None
    if following and math.dist(q,following)==1 and y==following[1]:
        along = 0 if following[0]!=x else 2
    for dx,dz in OFFSETS:
        u,w = x+dx,z+dz
        # Keep indoor work on the room floor, even near open doors.
        if indoor and not any((u,h,w) in solid for h in range(y)):
            continue
        if indoor and any((x,t,z) in solid for t in range(y+1,40)) and not any(
                (u,t,w) in solid for t in range(y+1,40)):
            continue
        for h in range(max(-1,y-4),y+2):
            base = u,h,w
            if base in water or (u,h+1,w) in water:
                continue
            if (u,h+1,w) in solid or (u,h+2,w) in solid:
                continue
            eye = eyes(base)
            if math.dist(eye,q)>4.95:
                continue
            temp = h>=0 and base not in solid
            if temp and (h>y or c['item']=='water_bucket'):
                continue
            cost = abs(math.hypot(dx,dz)-1.8)+.5*abs(h-y+1)
            if along is not None:
                cost += .55*abs(base[along]-q[along])
            if temp:
                cost += 15
            if last is not None:
                cost += .42*math.dist(last,base)
                if not walk(last,base) or (temp or props) and base!=last:
                    cost += 4
            # Prefer the floor directly around the work over bare ground outside.
            if y>0 and h<0 and (x,0,z) in solid:
                cost += 2
            choices.append((cost,base,temp))
    for _,base,temp in sorted(choices):
        scaffold = platform(base,solid) if temp else []
        if q in scaffold or any(p in water for p in scaffold):
            continue
        occupied = solid.union(scaffold) if scaffold else solid
        eye = eyes(base)
        face = aim(eye,q,supports,occupied)
        if face:
            anchor,hit = face
            return base,scaffold,dict(stride=feet(base),eye=eye,anchor=list(anchor),hit=hit)
    return None


def validate(doc):
    """Replay each take before recording, including imported Blueprint.json files."""
    from excavation import earth
    solid = earth(doc,full=True)
    to_dig = solid-earth(doc)
    water = set(map(tuple,doc.get('water',[])))
    water.update(tuple(c['place']) for c in doc['clicks'] if c['item']=='water_bucket')
    seen = set()
    index = 1
    for s in doc['direction']['shots']:
        if 'first' not in s:
            continue
        if s['first']!=index or s['last']<index or s['last']>len(doc['clicks']):
            raise ValueError('Missing or repeated work in camera list')
        last = None
        props = list(map(tuple,s.get('scaffold',[])))
        for c in doc['clicks'][index-1:s['last']]:
            q = tuple(c['place'])
            if not all(k in c for k in ('stride','eye','hit','delay','anchor')):
                raise ValueError(f'Missing worker pose at action {index}. Recompile this blueprint.')
            x,y,z = c['stride']
            base = x,round(y-.51),z
            occupied = solid.union(props) if props else solid
            digging = c['item']=='dig'
            if (q in seen or q in props or c.get('flight') or list(c['stride'])!=feet(base)
                    or not all(isinstance(n,int) for n in base)
                    or (props and props!=platform(base,solid)) or (not digging and (base in water
                    or (x,base[1]+1,z) in water)) or not can_stand(base,occupied,q)
                    or list(c['eye'])!=eyes(base) or not .2<=c['delay']<=10
                    or (last and (not walk(last,base) or (last!=base and c['delay']<.32)))):
                raise ValueError(f'Unsafe worker position or movement at action {index}, {q}')
            if digging:
                top=[q[0],q[1]+.5,q[2]]
                if (q not in to_dig or list(q)!=c['anchor'] or c['hit']!=top or base==q
                        or c['eye'][1]<=top[1] or math.dist(c['eye'],top)>REACH
                        or not clear(c['eye'],top,occupied) or props or s['label']!='Dig'):
                    raise ValueError(f'Unsafe excavation at action {index}, {q}')
                solid.remove(q)
                to_dig.remove(q)
                last=base
                index+=1
                continue
            if to_dig or q in solid or s['label']=='Dig':
                raise ValueError(f'Uncleared ground at action {index}, {q}')
            pour = c['item']=='water_bucket'
            anchor = tuple(c['anchor'])
            face = aim(c['eye'],q,[anchor],occupied) if anchor in anchors(q,solid,pour) else None
            if not face or c.get('hit')!=face[1]:
                raise ValueError(f'Blocked or unreachable face at action {index}, {q}')
            if not pour:
                solid.add(q)
            seen.add(q)
            last = base
            index += 1
    if to_dig or index!=len(doc['clicks'])+1:
        raise ValueError('Incomplete camera list')
