"""Plan the vertical edit as a sequence of views, before recording in Luanti."""
import math
from excavation import earth
from route import action_points, fits, visibility

# Nearest-neighbour training examples for the Short, in blocks and degrees.
# Input: long and short footprint spans, rise, builder travel span.
# Output: desired image height of a one-block face, downward pitch.
# Keep these independent of project names, text, materials and chapter IDs.
EXAMPLES = (
    (0,0,0,0, .175,24),  # single fitting
    (1,0,1,1, .155,24),
    (1,1,0,2, .145,32),
    (2,0,0,1, .140,29),
    (2,2,1,2, .125,33),
    (0,0,4,0, .112,19),  # post
    (2,1,3,2, .115,24),
    (3,1,0,3, .115,32),
    (4,2,1,3, .105,34),  # furniture
    (3,2,3,4, .100,28),
    (4,4,0,4, .089,42),
    (6,0,0,6, .090,36),  # beam
    (6,2,4,5, .080,26),
    (7,4,0,6, .073,42),
    (9,0,3,8, .066,31),  # wall
    (11,1,0,10,.063,40),
    (14,0,0,14,.052,42), # long row
    (10,6,0,10,.050,46),
    (16,8,4,14,.039,39),
)


def preference(actions):
    def span(values):return max(values)-min(values)
    x,y,z=zip(*(c['place'] for c in actions))
    u,_,v=zip(*(c['stride'] for c in actions))
    features=(*sorted((span(x),span(z)),reverse=True),span(y),max(span(u),span(v)))
    near=sorted((math.dist(features,row[:4]),row[4],row[5]) for row in EXAMPLES)[:3]
    weights=[1/(.05+d*d) for d,_,_ in near]
    return tuple(sum(w*row[i] for row,w in zip(near,weights))/sum(weights) for i in (1,2))


def compose(points,yaw,pitch,scale):
    """Fit the actual work to a vertical frame. Balance near and far margins."""
    az,el=map(math.radians,(yaw,pitch))
    x,z=math.sin(az),math.cos(az)
    t,r=math.sin(el),math.cos(el)
    forward=(x*r,t,z*r)
    right=(z,0,-x)
    up=(-x*t,r,-z*t)
    center=[(max(v)+min(v))/2 for v in zip(*points)]
    vf=math.tan(math.radians(65)/2)
    distance=max(4.25,.5/(vf*scale))
    for axis,limit in ((right,vf*9/16*.88),(up,vf*.80)):
        bounds=[]
        for i,j,k in points:
            a,b,c=i-center[0],j-center[1],k-center[2]
            along=(a*x+c*z)*r+b*t
            offset=a*axis[0]+b*axis[1]+c*axis[2]
            bounds.append((along+(offset+.54)/limit,along+(.54-offset)/limit))
        hi,lo=map(max,zip(*bounds))
        distance=max(distance,(hi+lo)/2)
        shift=(hi-lo)*limit/2
        center=[a+shift*b for a,b in zip(center,axis)]
    return dict(eye=[a+distance*b for a,b in zip(center,forward)],target=center)


def scenes(doc,shots):
    """Snapshot the real walls at each highlight, including unshown actions."""
    walls=earth(doc,full=True)
    glass=set()
    cursor=0
    for shot in shots:
        start=shot['first']-1
        for c in doc['clicks'][cursor:start]:
            cell=tuple(c['place'])
            if c['item']=='dig':walls.discard(cell)
            else:(glass if 'glass' in c['item'] else walls).add(cell)
        cursor=start
        actions=doc['clicks'][start:shot['last']]
        yield (actions,action_points(actions),preference(actions),walls.copy(),glass.copy(),
               set(map(tuple,shot.get('scaffold',[]))))


def cost(cam,scene,pitch):
    _,points,(size,tilt),_,_,_=scene
    if not fits(cam,points,True):return math.inf
    vf=math.tan(math.radians(cam.get('fov',65))/2)
    distance=sum(math.dist(cam['eye'],p) for p in points)/len(points)
    ratio=2*vf*distance*size
    # A distant fitting is harder to read than a distant row of blocks.
    return (1 if size<.085 else 5)*math.log2(ratio)**2+((pitch-tilt)/35)**2


def direct(doc,shots):
    """Find the lowest-cost sequence, trading subject size against new cuts."""
    views=list(scenes(doc,shots))
    rim=next((t for t in reversed(doc['direction']['shots']) if t['label']=='Dig'),None)
    def position(take):
        return {k:take[k] for k in ('eye','target','fov') if k in take}
    def bearing(cam):
        x,y,z=[a-b for a,b in zip(cam['eye'],cam['target'])]
        return round(math.degrees(math.atan2(x,z))),math.degrees(math.atan2(y,math.hypot(x,z)))
    # At each boundary retain the best path for each outgoing bearing.
    paths=[{} for _ in range(len(shots)+1)]
    paths[0][40]=(0,[])
    for i,s in enumerate(shots):
        for j in range(i+1,min(i+5,len(shots))+1):
            if s['label']!=shots[j-1]['label'] and 'Access' in (s['label'],shots[j-1]['label']):break
            run=views[i:j]

            points=[p for scene in run for p in scene[1]]
            size=sum(scene[2][0] for scene in run)/len(run)
            candidates=[compose(points,yaw,pitch,size) for yaw in (15,40,68)
                        for pitch in (24,36,49,60)]
            # Reuse clear room and pit views when a wall rules out a closer one.
            if rim:candidates.append(position(rim))
            candidates.append(position(s))
            if j>i+1:candidates.append(position(shots[j-1]))
            for cam in candidates:
                yaw,pitch=bearing(cam)
                def transition(prev):
                    turn=abs((prev-yaw+180)%360-180)
                    return paths[i][prev][0]+(turn/16)**2
                prev=min(paths[i],key=transition)
                score=transition(prev)+12
                threshold=paths[j].get(yaw,(math.inf,))[0]
                for scene in run:
                    score+=cost(cam,scene,pitch)
                    if score>=threshold:break
                else:
                    if all(not visibility(cam,a,w,g,p,strict=True) for a,_,_,w,g,p in run):
                        paths[j][yaw]=(score,paths[i][prev][1]+[cam]*(j-i))
            if j==i+1 and not paths[j]:
                # A confined space may only offer a partially visible shot.
                cam=position(s)
                yaw,_=bearing(cam)
                best=min(paths[i].values(),key=lambda p:p[0])
                paths[j][yaw]=(best[0]+100,best[1]+[cam])
    for s,cam in zip(shots,min(paths[-1].values(),key=lambda p:p[0])[1]):
        s.pop('fov',None)
        s.update(cam)
