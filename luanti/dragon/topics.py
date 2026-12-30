"""Subject-specific geometry. Each builder emits the same step, camera and verification contract."""
from sculpture import Scene, pi, sin, cos, sqrt
from gate import gate, B, N, D, K, G, Q, R, F, H, C
T='prismarine_dark'
L='sea_lantern'
A='concrete_orange'
Y='concrete_yellow'
P='prismarine_brick'
W='wood_spruce'
I='ironblock'
J='glass_cyan'
M='magma'
U='concrete_cyan'
pair=(-1,1)
topics={
'kraken':('The Kraken','How do you curl a tentacle with straight blocks?','ocean'),
'submarine':('Reef Explorer','How do you round both ends of a submarine?','ocean'),
'balloon':('Cloud Voyager','Can a square basket carry a round balloon?','sky'),
'butterfly':('Glasswing','What gives these wings their depth?','garden'),
'dragon':('The Ridge Dragon','Start a dragon with one curved line.','mountain'),
'sword':('The Broken Seal','How do you make a blade split the earth?','mountain'),
'volcano':('Lava Falls','Where will the lava flow?','caldera'),
'rocket':('Orbital Lander','Build three engines around one crew capsule.','mountain'),
'robot':('The Iron Sentinel','How do you pose a giant made of blocks?','mountain'),
'radar':('Deep Space Array','Turn a circle into a satellite dish.','desert'),
'gantry':('Harbour Crane','Can a chain hold a shipping container?','ocean'),
'observatory':('Starlight Dome','Where does the telescope fit inside the dome?','mountain'),
'mushroom':('Lantern Grove','How do you light the underside of a mushroom?','garden'),
'arbor':('Wisteria Walk','How do you make a tunnel feel like a garden?','garden'),
'shrine':('Floating Shrine','Why do these roof corners curve up?','ocean'),
'pyramid':('Temple of the Sun','Can a staircase hide a passage?','desert'),
'obelisk':('Crystal Orrery','How do you tilt a ring of blocks?','sky')}

def design(kind,seed=0):
    if kind=='portal':return gate(seed)
    s=Scene(kind,*topics[kind],seed)
    r=s.rng
    s.surface={'ocean':0,'caldera':-7,'sky':-11}.get(s.biome,-1)
    ball,rod,tube,box,put,step=s.ball,s.rod,s.tube,s.box,s.put,s.step
    a=r.randint(9,13)
    col=r.choice([C,Y,A,U,'concrete_purple','concrete_lime'])
    trim=r.choice([G,'mcl_copper:block_cut_preserved','diamondblock'])
    if kind=='kraken':
        step('Shape the mantle','Submerge its widest part and tilt the crown back.',-25)
        ball((R,R,C),0,6,0,7,9,7)
        ball(R,0,11,3,6,6,6)
        step('Coil eight arms','Taper each spiral. Change the height of every tip.',12,28,'out')
        for i in range(8):
            u=i*pi/4+.22
            h=r.randint(6,17)
            pts=[]
            for j in range(23):
                t=j/22; d=4+a*t+6*t+3*sin(t*7)
                angle=u+.5*t+.17*sin(7*t)
                pts.append((d*cos(angle),2-3*sin(t*pi*1.7)+h*t**4,d*sin(angle),2.6-2*t))
            x,y,z,_=pts[-1]
            tube((R,C,C),*pts,(x*.9,y+1,z*.9,1),(x*.84,y-1,z*.84,.65))
        step('Line the suckers','Space orange rings along the inner curves.',-27,9)
        for x,y,z in list(s.blocks):
            if y>1 and x*x+z*z>85 and (x+y)%4==0 and (x,y,z-1) not in s.blocks:put(A,x,y,z-1)
        step('Frame the eyes','Ring the lights in dark blocks and inset the pupils.',0,4)
        for t in pair:
            ball(N,t*3,8,-6,3,3,2);ball(F,t*3,8,-8,2,2,1);box(K,t*3,7,-9,t*3,9,-9)
        tube(B,(0,6,-6,2),(0,4,-10,1.4),(0,3,-9,.5))
    elif kind=='submarine':
        step('Roll the hull','Leave the nose round and narrow the stern.',28,14)
        ball(Y,0,2,0,a+7,6,6,1.45)
        step('Cut the waterline','Stripe both sides just above the water.',-16,12)
        for t in pair:
            for x in range(-a-5,a+6):
                z=round(6*sqrt(1-(x/(a+7))**2))
                box(T,x,1,t*z,x,2,t*z)
            box(T,-a-8,2,t*2,-a,2,t*8)
        step('Seal the windows','Recess glass inside dark rings. Add light behind it.',7,5)
        for x in range(-8,9,4):
            for t in pair:
                z=round(6*sqrt(.88-(x/(a+7))**2))
                ball(T,x,4,t*z,1.8,1.8,1.2);put(L,x,4,t*z);put(J,x,4,t*(z+1))
        step('Lift the periscope','Bend the tube toward the bow.',-25,10)
        box(Y,-4,6,-2,2,10,2);box(J,-4,9,-3,2,9,-3);box(T,-5,11,-3,3,11,3)
        rod(I,(-2,11,0),(-2,16,0),(2,16,0));put(L,3,16,0)
        step('Fan the propeller','Offset three blades around a gold hub.',-58,18)
        box(T,-a-9,2,-1,-a-4,9,1)
        for u in (0,2*pi/3,4*pi/3):
            tube(I,(-a-10,3,0,1),(-a-11,3+4*cos(u),4*sin(u),1.3))
        ball(G,-a-11,3,0,1.3,1.3,1.3)
    elif kind=='balloon':
        step('Weave the gondola','Leave the inside hollow. Raise a rail around the rim.',-25,28)
        box(W,-4,1,-3,4,1,3)
        for t in pair:
            box('wood_oak',-4,2,t*3,4,4,t*3);box(W,t*4,2,-2,t*4,4,2)
            for j in pair:box(D,t*4,1,j*3,t*4,5,j*3)
        step('Suspend the burner','Hang four lines from a metal crosshead.',25,6)
        for t in pair:
            for j in pair:box('chain',t*4,6,j*3,t*4,12,j*3)
        box(B,-4,12,-3,4,12,3);box(F,-2,11,-1,2,11,1)
        step('Round the envelope','Expand each ring to the equator, then reverse.',-12,10)
        for y in range(-14,15):
            rad=max(3,round(a*sqrt(max(0,1-(y/14)**2))))
            s.loop(col,(0,27+y,0),rad,thick=.88)
        step('Stripe the silk','Run light stripes from the burner to the crown.',19,7)
        for x,y,z in list(s.blocks):
            if y>12 and (round(6*__import__('math').atan2(z,x)/pi)%2 or y in (14,39)):
                put(trim if y in (14,39) else Q,x,y,z)
        ball(trim,0,41,0,4,1.5,4)
    elif kind=='dragon':
        step('Curve the spine','Curl the tail back toward the front.',23,31)
        tube((T,P,T),(-a-6,2,-9,.6),(-a-7,3,1,1.8),(-9,5,9,3),(0,8,2,5),(4,12,-3,3),(3,18,-6,2.3))
        step('Plant the legs','Bend the knees and split each foot into three toes.',-30)
        for t in pair:
            tube(T,(t*3,8,3,3),(t*7,4,3,2.5),(t*7,1,-2,1.8))
            for j in (-2,0,2):rod(Q,(t*7,1,-2),(t*7+j,0,-5))
        step('Fan out the wings','Stretch three membranes between the wing bones.',3,20,'out')
        for t in pair:
            root=(t*2,9,3);elbow=(t*(a+3),22,5)
            points=[(t*j,h,z) for j,h,z in [(4,8,7),(12,6,8),(20,9,7),(24,14,5)]]
            for x,y in zip(points,points[1:]):s.sail(U,elbow,x,y)
            for x in points:rod(T,elbow,x)
            tube(P,(*root,2),(*elbow,1.5),(*points[-1],.65))
        step('Sculpt the snout','Push the muzzle forward and sweep the horns back.',-19,2)
        ball(T,3,19,-7,5,4,5);box(P,0,17,-15,6,20,-9)
        for t in pair:
            x=3+t*3;ball(F,x,21,-12,1.75,1.45,1);put(K,x,21,-13);put(K,x,19,-16)
            tube(trim,(x,22,-6,1.5),(x+t*3,26,-3,1),(x+t*3,27,0,.55))
            for z in (-14,-12,-10):put(Q,x,16,z)
    elif kind=='butterfly':
        step('Raise a flower','Bend the stem before you open the petals.',23,14)
        tube(T,(0,-1,0,2),(-3,6,2,1.5),(0,11,0,1))
        for i in range(8):ball('concrete_pink',6*cos(i*pi/4),11,6*sin(i*pi/4),4,1.3,4)
        ball(Y,0,12,0,4,2,4)
        step('Draw the body','Stack three segments over the centre.',-16,10)
        tube(B,(0,13,0,1),(0,20,1,2),(0,26,0,1.4));ball(K,0,26,0,2,2,2)
        step('Tilt four wings','Angle the tips back. Keep a dark outer rim.',11,5,'out')
        for t in pair:
            for x,y,rx,ry,m in [(a,25,a,10,col),(7,16,7,5,A)]:
                for u in range(-rx,rx+1):
                    for v in range(-ry,ry+1):
                        q=(u/rx)**2+(v/ry)**2
                        if q>1:continue
                        for z in (0,1):put(B if q>.78 else m,t*(x+u),y+v+round(u*.43),round((x+u)*.46)+z)
        step('Catch the light','Layer glass over glowing spots. Curl the antennae.',-16,3)
        for t in pair:
            for x,y in [(a+2,26),(8,16)]:
                z=round(x*.46);ball(K,t*x,y,z-1,3.8,3.6,1);ball(L,t*x,y,z-2,2.5,2.5,1);ball(J,t*x,y,z-3,2,2,1)
            rod(B,(0,27,0),(t*2,31,-1),(t*5,33,-1));put(trim,t*5,33,-1)
    elif kind=='volcano':
        step('Break the skyline','Vary each shelf and leave a vent at the top.',-21,30)
        for y in range(-8,21):
            radius=6+(20-y)*.57
            for x in range(-23,24):
                for z in range(-23,24):
                    d=sqrt(x*x+z*z)
                    if radius-4<d<radius+sin(x*.6)+cos(z*.57):put((B,'basalt','blackstone','deepslate_cobbled','basalt_smooth'),x,y,z)
        step('Line the crater','Build a solid bowl under the source blocks.',5,52)
        box('basalt',-5,18,-5,5,19,5)
        ball(M,0,19,0,6,1,6)
        step('Cut the channel','Keep the centre lower than the two banks.',25,26,'down')
        for j in range(23):
            y=20-j;z=-5-round(j*.65);x=round(2*sin(j/5))
            box('basalt',x-3,y-2,z-1,x+3,y-1,z+1)
            for t in pair:box(M,x+3*t,y,z-1,x+3*t,y+1,z+1)
        step('Open the vent','Pour at the crest. Let the lava find the slope.',-9,21)
        box('lava_source',-3,21,-4,3,21,3)
        for j in range(0,23,3):put('lava_source',round(2*sin(j/5)),21-j,-5-round(j*.65))
        s.flows=['lava']
    else:
        from monuments import build
        build(s,a,col,trim)
    return s
