"""Plan visible excavation before the first foundation block.

Y=0 in the plan is the bottom build layer. In Luanti the surface stays at -1
and the whole take, including its cameras, moves down by the dig depth.
"""


def bounds(spec):
    keys = ('x','z','width','length','depth')
    if (not isinstance(spec,dict) or set(spec)!=set(keys)
            or any(type(spec[k]) is not int for k in keys)):
        raise ValueError('Excavation needs integer x, z, width, length and depth')
    x,z,w,l,d = (spec[k] for k in keys)
    if not (-32<=x and -32<=z and w>=2 and l>=2 and x+w<=33
            and z+l<=33 and 1<=d<=12 and w*l*d<=2800):
        raise ValueError('Excavation must fit the plot, be at least 2 × 2 and 1–12 blocks deep (2800 actions total)')
    return x,z,w,l,d


def earth(doc, full=False):
    """Include a margin beyond the excavation for walking and camera checks."""
    if 'excavation' not in doc:
        return set()
    x,z,w,l,d = bounds(doc['excavation'])
    return {(i,h,k) for i in range(x-4,x+w+4) for k in range(z-4,z+l+4)
            if full or not (x<=i<x+w and z<=k<z+l) for h in range(d)}


def prepare(doc,spec):
    from placement import eyes, feet
    x,z,w,l,d = bounds(spec)
    if len(doc['clicks'])+w*l*d>2800:
        raise ValueError('Digging and placement together exceed 2800 actions')
    for q in [c['place'] for c in doc['clicks']]+doc.get('water',[]):
        if not (x<=q[0]<x+w and z<=q[2]<z+l):
            raise ValueError(f'Extend the excavation to include {q}')
    doc['excavation']=spec
    actions=[]
    shots=[]
    for h in reversed(range(d)):
        for row in range(l):
            first=len(actions)+1
            # The first row is dug from the next intact row. Then work from
            # the clear strip behind the shovel. Never dig under the worker.
            for j in range(w):
                u=x+(w-1-j if row%2 else j)
                k=z+row
                base=(u,h,k+1) if row==0 else (u,h-1,k-1)
                actions.append(dict(item='dig',chapter=1,place=[u,h,k],anchor=[u,h,k],
                                    hit=[u,h+.5,k],stride=feet(base),eye=eyes(base),
                                    cut=(j%16==0),delay=.32))
                if j%16==15 or j==w-1:
                    shots.append(dict(label='Dig',chapter=1,first=first,last=len(actions),
                        guide=f'Dig a {w} × {l} pit, {d} blocks deep. Clear one layer at a time.',
                        dt=.32,weight=.75+.32*(len(actions)-first+1)))
                    first=len(actions)+1
    for c in doc['clicks']:
        c['chapter']+=1
    for s in doc['shots']:
        s['chapter']+=1
        s['from']+=len(actions)
        s['end']+=len(actions)
    doc['shots'].insert(0,{'chapter':1,'phase':'dig','from':0,'end':len(actions),'guide':shots[0]['guide']})
    doc['clicks'][:0]=actions
    return shots
