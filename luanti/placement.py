"""Plan and replay the worker's actual footing and aimed block face, in plan coordinates."""
import math
from itertools import permutations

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


def airborne(base, solid):
    return base[1]>=0 and base not in solid


def free(base, solid, water):
    # Feet are just above the base cell. The body spans two clear cells.
    x,h,z = base
    return (h>=-1 and base not in water and
            all(p not in solid and p not in water for p in ((x,h+1,z),(x,h+2,z))))


def approach(a, b, solid, water):
    """Return the start and bends of a short flight, excluding the destination.

    Axis-aligned legs keep the entire .6-wide body in the checked columns.
    Rise before crossing a lip and fly clear of a ledge before descending.
    A flat walk needs no extra waypoints. None means use a separate take.
    """
    if a is None or a==b:
        return []
    if walk(a,b) and not (airborne(a,solid) or airborne(b,solid)):
        return []
    axes = (1,0,2) if b[1]>a[1] else (0,2,1)
    if sum(abs(a[i]-b[i]) for i in axes)>4:
        return None
    if a[1]==b[1] and not (airborne(a,solid) or airborne(b,solid)):
        return None
    if not free(a,solid,water):
        return None
    for order in permutations(i for i in axes if a[i]!=b[i]):
        here = list(a)
        path = []
        for axis in order:
            path.append(feet(here))
            step = 1 if b[axis]>here[axis] else -1
            while here[axis]!=b[axis]:
                here[axis] += step
                if not free(tuple(here),solid,water):
                    break
            else:
                continue
            break
        else:
            return path
    return None


def arrival(previous, base, solid, water):
    """Keep nearby flights continuous even when the edit changes cameras."""
    if previous is None or previous['item']=='dig':
        return []
    origin = station_base(previous)
    path = approach(origin,base,solid,water)
    if path is not None:
        return path
    # A distant work area needs an edit. Show the final rise or descent in
    # the new view, without sweeping through intervening walls or ceilings.
    if not (previous.get('flight') or airborne(base,solid)):
        return []
    x,h,z = base
    delta = max(-2,min(2,origin[1]-h))
    while delta:
        start = x,h+delta,z
        if free(start,solid,water):
            path = approach(start,base,solid,water)
            if path:
                return path
        delta += 1 if delta<0 else -1
    return []


def travel_time(path, dest):
    return sum(math.dist(a,b) for a,b in zip(path,path[1:]+[dest]))*.30


def station(c, solid, last, water, indoor, following=None):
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
            if not free(base,solid,water):
                continue
            eye = eyes(base)
            if math.dist(eye,q)>4.95:
                continue
            flying = airborne(base,solid)
            if indoor and (h<0 or flying or h>=y):
                continue
            if flying and (h>y or y<2 or c['item']=='water_bucket'):
                continue
            cost = abs(math.hypot(dx,dz)-1.8)+.5*abs(h-y+1)
            if along is not None:
                cost += .55*abs(base[along]-q[along])
            if flying:
                # Prefer a real floor for low work. Stay aloft along a high row.
                cost += 6 if last is None or not airborne(last,solid) else 4
            if last is not None:
                cost += .42*math.dist(last,base)
                if not walk(last,base):
                    if h!=last[1] or flying or airborne(last,solid):
                        cost += .35 + .4*max(0,abs(u-last[0])+abs(w-last[2])-1)
                    else:
                        cost += 4
            if y>0 and h<0 and (x,0,z) in solid:
                cost += 2
            choices.append((cost,base,flying))
    fallback = None
    for cost,base,flying in sorted(choices):
        if fallback and cost>=fallback[0]+4:
            break
        eye = eyes(base)
        face = aim(eye,q,supports,solid)
        if face:
            anchor,hit = face
            pose = dict(stride=feet(base),eye=eye,anchor=list(anchor),hit=hit,flight=flying)
            path = approach(last,base,solid,water)
            if path is not None:
                return base,pose,path
            if fallback is None:
                fallback = cost,base,pose
    if fallback:
        return fallback[1],fallback[2],None


def station_base(c):
    x,y,z = c['stride']
    return x,round(y-.51),z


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
        if s.get('scaffold'):
            raise ValueError('Recompile the blueprint for creative flight.')
        for c in doc['clicks'][index-1:s['last']]:
            q = tuple(c['place'])
            if not all(k in c for k in ('stride','eye','hit','delay','anchor')):
                raise ValueError(f'Missing worker pose at action {index}. Recompile this blueprint.')
            x,y,z = c['stride']
            base = x,round(y-.51),z
            digging = c['item']=='dig'
            flying = airborne(base,solid)
            if (q in seen or c.get('flight',False) is not flying or list(c['stride'])!=feet(base)
                    or not all(type(n) is int for n in base)
                    or (digging and (flying or not can_stand(base,solid,q)))
                    or (not digging and (not free(base,solid,water)
                        or (flying and (q[1]<2 or base[1]>q[1] or c['item']=='water_bucket'))
                        or q in ((x,base[1]+1,z),(x,base[1]+2,z))))
                    or list(c['eye'])!=eyes(base) or not .24<=c['delay']<=10):
                raise ValueError(f'Unsafe worker position or movement at action {index}, {q}')
            path = c.get('approach',[])
            if last is None and not digging:
                previous = doc['clicks'][index-2] if index>1 else None
                expected = arrival(previous,base,solid,water)
            else:
                expected = approach(last,base,solid,water)
            if (path!=expected or (digging and path)
                    or (path and c['delay']<travel_time(path,c['stride'])+.24)
                    or (last and last!=base and not path and c['delay']<.32)):
                raise ValueError(f'Unsafe worker movement at action {index}, {q}')
            if digging:
                top=[q[0],q[1]+.5,q[2]]
                if (q not in to_dig or list(q)!=c['anchor'] or c['hit']!=top or base==q
                        or c['eye'][1]<=top[1] or math.dist(c['eye'],top)>REACH
                        or not clear(c['eye'],top,solid) or s['label']!='Dig'):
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
            face = aim(c['eye'],q,[anchor],solid) if anchor in anchors(q,solid,pour) else None
            if not face or c.get('hit')!=face[1]:
                raise ValueError(f'Blocked or unreachable face at action {index}, {q}')
            if c.get('indoors') and (flying or base[1]<0 or base[1]>=q[1]):
                raise ValueError(f'Indoor work requires a floor at action {index}')
            if not pour:
                solid.add(q)
            seen.add(q)
            last = base
            index += 1
    if to_dig or index!=len(doc['clicks'])+1:
        raise ValueError('Incomplete camera list')
