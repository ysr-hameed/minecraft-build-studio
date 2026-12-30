"""An original portal inside a dragon's open jaws. All dimensions measured in nodes."""
from sculpture import Scene

B='blackstone_brick_polished'
D='deepslate_tiles'
K='concrete_black'
O='obsidian'
G='goldblock'
Q='quartz_smooth'
R='red_nether_brick'
F='shroomlight'
N='nether_brick'
H='blackstone_gilded'
C='concrete_red'
S='stair_blackstone_brick_polished'

def gate(seed=0):
    s=Scene('portal','Dragon Gate','Can you walk through its jaws?','caldera',seed)
    s.surface=-7
    s.hero=([4,15,-59],[0,14,0],43,-10)
    put,box,tube,ball=s.put,s.box,s.tube,s.ball
    pair=(-1,1)
    s.portal=[5,5,5,5,5,5,5,5,5,4,3,2]
    if seed%3==1:s.portal=[4,4,5,5,5,5,5,5,5,4,4,3]
    if seed%3==2:s.portal=[5,5,5,5,5,5,5,5,4,4,3,3]
    s.step('Cut the arch','Leave 11 clear across the widest row. Use plain obsidian.',-16,10)
    frame=set()
    empty={(x,y,0) for y,r in enumerate(s.portal,1) for x in range(-r,r+1)}
    for x,y,z in empty:
        for i,j in ((1,0),(-1,0),(0,-1),(0,1)):
            if (x+i,y+j,z) not in empty:frame.add((x+i,y+j,z))
    # Fill diagonal corners, so each transfer to a narrower span is a connected step.
    for y,(a,b) in enumerate(zip(s.portal,s.portal[1:]),1):
        if a!=b:
            for t in pair:frame.add(((max(a,b)+1)*t,y+int(a>b),0))
    for y,a in [(0,s.portal[0]),(13,s.portal[-1])]:
        for t in pair:frame.add((t*(a+1),y,0))
    for xyz in sorted(frame):put(O,*xyz)
    s.step('Build the jaw','Wrap the sides in brick. Keep the centre open.',25,21)
    scales=(R,R,R,R,'nether_wart_block')
    for t in pair:
        tube((N,N,B),(t*8,-5,1,4),(t*9,5,2,3.8),(t*9,11,3,4),(t*5,16,4,5))
        ball(scales,t*8,8,1,3.6,7,4)
        tube((B,N),(t*9,6,0,2.1),(t*8,1,-4,2.1),(t*5,0,-8,1.4),(0,-1,-9,1.5))
        s.rod(G,(t*10,4,-2),(t*9,1,-6),(t*5,1,-9),(0,0,-10))
    box((B,D),-6,-2,-10,6,0,4)
    box((N,'nether_wart_block'),-5,0,-8,5,0,-1)
    s.step('Carve the skull','Stack two overlapping domes. Pull the muzzle forward.',-29,14)
    ball(scales,0,16,3,10.5,7.4,8)
    ball(scales,0,15,-4,7.6,3.3,5.5)
    ball(R,0,14,-8,6.1,2.2,3.8)
    ball((N,N,B),0,12.8,-7,6.5,1.3,4.6)
    for t in pair:
        tube(R,(t*7,14,-3,3),(t*4,15,-9,2.25),(t*2,15,-10,1.8))
        box(K,t*2,15,-12,t*4,16,-11)
        put('magma',t*3,15,-12)
        s.rod(N,(t,17,-10),(t*2,18,-6),(t,21,-3),(0,22,0))
        for i in range(3):
            tube(B,(t*8,10+i*2,1,1.7),(t*(13+i),10+i*3,4,.55))
    s.step('Give it a stare','Tilt both brows inward. Set bright eyes one layer back.',10,1,'out')
    for t in pair:
        for i in range(4):
            x=(4+i)*t
            y=17+i//2
            box(K,x,y-1,-7,x,y+2,-2)
            box('concrete_orange',x,y,-8,x,y+1,-8)
            put(F,x,y,-8)
            if i==2:box(K,x,y,-8,x,y+1,-8)
            box(N,x,y+2,-9,x,y+2,-5)
            put('stair_red_nether_brick',x,y+3,-8)
            put('concrete_red',x,y-1,-8)
        tube((R,C),(t*4,18.6,-8.9,1),(t*8,21,-6,1.5),(t*11,23,-1,.7))
    s.step('Sharpen the fangs','Alternate long outer fangs with short inner teeth.',-9,-3,'down')
    for t in pair:
        for x,length,z in [(5,5,-9),(3,3,-11),(1,2,-11)]:
            box(Q,t*x,12,z,t*x,13-length,z+1)
            put('stair_quartz_smooth',t*x,12-length,z,20)
            if x==5:box(Q,t*6,11,z,t*6,12,z+1)
        for x in (4,6,8):
            z=-8 if x<7 else -5
            box(Q,t*x,1,z,t*x,2+(x==6),z)
            put('stair_quartz_smooth',t*x,3+(x==6),z,0)
    s.step('Sweep the horns','Start thick. Bend out, then taper to a single gold tip.',28,9,'out')
    for t in pair:
        k=seed%4
        tube((B,B,H),(t*6,20,2,3.2),(t*11,24,4,2.3),(t*14,27,6,1.9))
        tube((Q,Q,'quartz_block'),(t*11,24,4,2.35),(t*15,27,6,1.8),(t*(17+k),31,8,.95),(t*(16+k),34,9,.5))
        ball(G,t*11,24,4,2.5,2.4,2.35)
        box(Q,t*(16+k),32,8,t*(17+k),33,9)
        put(G,t*(16+k),35,9)
        tube(G,(t*3,21,1,1.45),(t*4,25,3,.6))
    for i in range(5):
        tube((N,B),(0,19+i*.4,-5+i*3,1.5),(0,21+(4-abs(2-i)*2),-4+i*3,.65))
    s.step('Spread the wings','Fan the ribs from the shoulders. Dip each lower edge.',-9,11,'out')
    for t in pair:
        a=(7*t,11,7);b=(22*t,23,8);c=((33+seed%4)*t,15,9)
        tips=[(12*t,3,7),(17*t,1,5),(23*t,5,5),(29*t,6,6),(c[0],8,8)]
        for i,(u,v) in enumerate(zip(tips,tips[1:])):
            mid=((u[0]+v[0])/2,max(u[1],v[1])+3,(u[2]+v[2])/2)
            s.sail((C,C,R),b,u,mid);s.sail((C,C,R),b,mid,v)
        s.sail(R,a,b,tips[0]);s.sail(R,b,c,tips[-1])
        for p in tips:s.rod(N,b,p)
        tube((N,B),(*a,2.6),(15*t,19,7,2),(22*t,23,8,1.7),(*c,1),(*tips[-1],.6))
        tube(Q,(22*t,23,8,1.2),(24*t,26,7,.5))
        put(Q,t*24,25,7)
        s.rod(G,(12*t,18,5),(20*t,23,6),(22*t,23,6))
    s.step('Anchor the claws','Curve three pale talons down over each ledge.',20,16,'down')
    for t in pair:
        tube(scales,(10*t,9,6,2.8),(15*t,5,0,2.6),(13*t,3,-6,2.25))
        for i in (-2,0,2):
            x=t*(13+i)
            tube(N,(13*t,3,-5,1.4),(x,3,-7,1.2))
            put(Q,x,2,-10)
            tube(Q,(x,3,-8,1),(x,2,-9,.85),(x,1,-10,.55))
    s.step('Cross the ravine','Run a five-wide lane down the middle. Add slab curbs.',32,33,'bridge')
    for z in range(-29,0):
        box((D,D,'deepslate_bricks'),-2,0,z,2,0,z)
        if z<-9:
            for t in pair:
                put(B,3*t,0,z);put('slab_deepslate_tiles',3*t,1,z)
                put(B,2*t,-1,z)
                if z in (-27,-19,-11):
                    box(B,3*t,-7,z,3*t,0,z)
        if z%4==0:
            for t in pair:put(H,t*2,0,z)
            put(G,0,0,z)
        else:put('blackstone_chiseled_polished',0,0,z)
    s.step('Hang the lights','Cap each post, then hang a lantern from a short chain.',-26,14,'up')
    for t in pair:
        for z in (-27,-19,-11):
            x=3*t
            box(B,x,1,z,x,4,z)
            box(H,x,4,z,5*t,4,z)
            put(G,x,4,z)
            for dx in (-1,1):put(S,x,1,z+dx,0 if dx<0 else 2)
            put('slab_blackstone_brick_polished',x,5,z)
            put('chain',5*t,3,z);put('lantern_ceiling',5*t,2,z)
            put('lantern_floor',x,2,z-1)
        for x in (13*t,):
            box(B,x-2,-7,-16,x+2,0,-12)
            for k in range(4):
                a=2 if k in (0,3) else 1
                box((H,B),x-a,1+k,-14-a,x+a,1+k,-14+a)
            box('netherrack',x-1,4,-15,x+1,4,-13)
            box('eternal_fire',x-1,5,-15,x+1,5,-13)
    # The portal plane is a protected, exact mask, independent of decorative overlaps.
    for k in empty:s.blocks.pop(k,None)
    for k in sorted(frame):s.blocks[k]=(0,O,0)
    s.poses=[([15,19,-25],[3,16,-6],47,-6),([-13,7,-38],[0,12,-2],47,8),([19,20,-17],[7,22,0],48,-7),([-19,7,-21],[-11,4,-7],56,5)]
    s.chapters[3]['focus']=[[3,20,-26],[0,18,-6],39,-5]
    s.chapters[4]['focus']=[[-3,6,-29],[0,8,-7],43,5]
    s.chapters[7]['focus']=[[21,9,-24],[12,5,-5],43,-6]
    s.chapters[8]['focus']=[[14,20,-38],[0,0,-15],42,-6]
    s.chapters[9]['focus']=[[-13,7,-33],[-3,3,-16],48,6]
    return s
