"""Large-scale monuments, machines and garden builds for the same film engine."""
from topics import *

def build(s,a,col,trim):
    ball,rod,tube,box,put,step=s.ball,s.rod,s.tube,s.box,s.put,s.step
    k=s.kind
    def column(m,x,z,h):
        box(m,x,0,z,x,h,z)
        for j in (1,h-1):box(trim,x-1,j,z-1,x+1,j,z+1)
    def ring(m,y,r):
        for t in pair:
            box(m,-r,y,r*t,r,y,r*t)
            box(m,r*t,y,-r,r*t,y,r)
    if k=='sword':
        step('Fracture the rock','Start each crack at the impact point.',-32,30)
        ball(('stone','andesite','tuff'),0,-1,0,a,6,a)
        for i in range(9):
            u=i*2*pi/9
            for j in range(1,a+1):
                x,z=round(j*cos(u)+sin(j)),round(j*sin(u))
                y=max([b for b in range(7) if (x,b,z) in s.blocks] or [0]);put(M,x,y,z)
        step('Bevel the blade','Run a bright groove down the centre.',-18,10)
        for y in range(3,26):
            r=min(4,1+y//4)
            box(I,-r,y,-1,r,y,1)
            for t in pair:put(Q,r*t,y,-1)
            put(L if y%3==0 else col,0,y,-2)
        step('Sweep the guard','Build the two wings out from the jewel.',13,2,'out')
        for t in pair:tube(trim,(0,26,0,2.5),(t*6,26,0,1.8),(t*11,23,0,1),(t*12,21,0,.5))
        ball(B,0,26,-2,3,3,1);ball('diamondblock',0,26,-3,2,2,1)
        step('Wrap the grip','Alternate dark bands and finish with a pommel.',-26,6)
        for y in range(28,39):box(N if y%3 else trim,-1,y,-1,1,y,1)
        ball(trim,0,40,0,3,3,3);ball(F,0,40,-3,1,1,1)
    elif k=='rocket':
        step('Cluster three engines','Use one broad bell and two slim boosters.',17,9)
        for x in (-8,0,8):
            for i in range(5):s.loop(B,(x,i,0),(5 if not x else 3)-i*.4,thick=1.1)
            ball(F,x,1,0,3,1,3)
        step('Stack the tanks','Band both tanks at matching heights.',-25,9)
        for x in (-8,8):
            for i in range(5,23):s.loop(col if i in (10,18) else Q,(x,i,0),2.4,thick=1)
            tube(col,(x,23,0,3),(x,29,0,.5))
        step('Taper the nose','Leave a dark wraparound cockpit below the cone.',7,16)
        for i in range(5,32):s.loop(trim if i in (12,24) else Q,(0,i,0),5,thick=1)
        tube(col,(0,32,0,5),(0,42,0,.55))
        # Leave vertical ribs so the nose is supported before the cockpit glass.
        for pos,(_,material,_) in tuple(s.blocks.items()):
            x,y,z=pos
            if 26<=y<=28 and max(abs(x),abs(z))<=6 and abs(x)>0 and abs(z)>0 and material==Q:
                s.put(J,*pos)
        step('Brace the fins','Angle the fins toward the landing pads.',34,7)
        for t in pair:
            for z in (-1,0,1):s.sail(col,(t*10,14,z),(t*15,1,z),(t*10,3,z))
            box(B,t*15-2,0,-3,t*15+2,1,3)
    elif k=='robot':
        step('Set the stance','Put one foot ahead of the other.',24,19)
        for t in pair:
            box(B,5*t-3,0,t*3-5,5*t+3,2,t*3+2)
            tube(I,(5*t,3,t*3,2.4),(6*t,8,t*3-2,2.7),(4*t,14,0,3))
            ball(col,6*t,8,t*3-4,2,2,1)
        step('Armour the chest','Stack wide shoulders over a narrow waist.',-19)
        box(B,-5,12,-3,5,16,3);box(col,-8,16,-4,8,23,4)
        s.loop(trim,(0,19,-5),3,v=(0,1,0),thick=1);ball(L,0,19,-5,2,2,1)
        step('Pose the arms','Bend one elbow up and leave the other down.',10,5)
        for t in pair:
            h=15+t*8
            tube(I,(t*9,21,0,3.5),(t*13,15,-2,2.4),(t*16,h,-7,2.5))
            ball(B,t*16,h,-7,3,3,3)
            for i in range(-2,3,2):rod(trim,(16*t+i,h,-9),(16*t+i,h+t*3,-11))
        step('Cut the visor','Set the emissive strip behind tinted glass.',-9)
        box(I,-5,24,-4,5,31,4);box(B,-5,26,-5,5,29,-5);box(L,-4,27,-6,4,28,-6)
        box(J,-4,27,-7,4,28,-7)
        for t in pair:rod(trim,(5*t,28,0),(8*t,34,0))
    elif k=='gantry':
        step('Plant the tower','Drive four piers below the water.',-19,21)
        for i in pair:
            for j in pair:column(B,-8+i*3,j*3,24)
        step('Cross the braces','Run alternating diagonals between the posts.',26,11)
        for z in (-3,3):
            for y in range(0,24,6):
                for t in pair:rod(Y,(-8+3*t,y,z),(-8-3*t,y+6,z))
        step('Build the jib','Keep a short counterweight behind the tower.',-23,24)
        for z in (-2,2):
            for y in (24,28):box(Y,-21,y,z,19,y,z)
            for x in range(-21,19,4):rod(col,(x,24,z),(x+2,28,z),(x+4,24,z))
        box(D,-20,20,-2,-15,24,2);box(J,-4,21,-2,0,24,2)
        step('Sling the load','Hang two cables above a ribbed container.',14,8)
        for t in pair:
            box('chain',12+t*3,11,0,12+t*3,24,0)
            for j in pair:rod(I,(12+t*3,11,0),(12+t*5,8,j*2))
        box(C,7,4,-2,17,8,2)
        for x in range(7,18,2):box(R,x,4,-3,x,8,-3)
    elif k in ('radar','observatory'):
        step('Build the drum','Leave space for a pivot in the centre.',26,25)
        for y in range(11):s.loop(B if y%5==0 else P,(0,y,0),a if k=='observatory' else 5,thick=1)
        step('Cut a slot','Keep the front open for the telescope.' if k=='observatory' else 'Dish each ring one step higher than the last.',-28,27)
        if k=='observatory':
            for y in range(a+1):s.loop(trim if y%5==0 else I,(0,y+11,0),sqrt(a*a-y*y),thick=1)
            box(None,-4,11,-a-1,4,23,0)
        else:
            for j in range(2,a+3):s.loop(Q,(0,11+j*j*.046,0),j,thick=1)
        step('Aim the receiver','Align the rim with the central shaft.',32,11)
        if k=='observatory':
            tube(T,(0,10,1,3),(0,21,-16,3))
            ball(trim,0,21,-16,4,4,3);ball(J,0,22,-18,3,3,2)
        else:
            box(I,-1,10,-1,1,24,1)
            for t in pair:rod(B,(t*a,17,0),(0,24,0))
            ball(trim,0,25,0,3,2,3);put(L,0,25,-3)
        step('Light the base','Repeat the same lamp detail every quarter turn.',-22,15)
        for i in range(4):
            x,z=round((a+3)*cos(i*pi/2)),round((a+3)*sin(i*pi/2))
            column(D,x,z,6);put(L,x,7,z)
    elif k=='mushroom':
        step('Bend the stems','Vary the height across the grove.',-21,13)
        caps=[(0,22,1,a),(-15,10,-5,6),(15,13,0,7)]
        for x,y,z,d in caps:tube(Q,(x,0,z,d*.45),(x-2,y*.5,z,d*.25),(x,y,z,d*.45))
        step('Spread the gills','Fan light ribs out from each stem.',8,1)
        for x,y,z,d in caps:
            for j in range(16):rod('sandstone',(x,y-2,z),(x+d*cos(j*pi/8),y,z+d*sin(j*pi/8)))
        step('Dome the caps','Round the tops and keep a broad overhang.',24,23)
        for x,y,z,d in caps:
            for h in range(d):s.loop(C,(x,y+h,z),sqrt(d*d-h*h),thick=1.1)
            ball(C,x,y+d,z,4,1,4)
        step('Scatter the spots','Cluster pale spots and hang lights below.',-18,9)
        for x,y,z,d in caps:
            for j in range(7):
                u=2*pi*j/7;h=d*(.36 if j%2 else .68)
                p,q=round(x+sqrt(d*d-h*h)*cos(u)),round(z+sqrt(d*d-h*h)*sin(u))
                ball(Q,p,y+h,q,2,1.6,2);box('chain',p,y-3,q,p,y+round(h),q);put(F,p,y-4,q);put(G,p,y-3,q)
    elif k in ('arbor','shrine'):
        step('Set the piers','Leave a clear walkway between the rows.',-28,25)
        for z in range(-12,13,6):
            for t in pair:column(R if k=='shrine' else 'tree_spruce',t*6,z,10)
        step('Run the deck','Mark the centre stripe and edge the walkway.',20,29)
        box(W,-7,1,-14,7,1,14);box(trim,0,1,-14,0,1,14)
        for t in pair:box('slab_stonebrick',7*t,2,-14,7*t,2,14)
        step('Lift the corners','Curve the ribs with shorter steps near the peak.',-12,6)
        for z in range(-12,13,6):
            for x in range(-9,10):
                h=14-round(4*(x/7)**2) if abs(x)<=7 else 10+abs(x)-7
                box(T,x,h,z-1,x,h+1,z+1)
                put(trim,x,h+2,z)
        step('Drape the canopy','Hang uneven blossom strands.' if k=='arbor' else 'Tile between the ribs and suspend warm lights.',26,11)
        for x in range(-8,9):
            h=14-round(4*(x/7)**2) if abs(x)<=7 else 11
            for z in range(-13,14):
                if z%6 not in (5,0,1):put('leaves_cherry_blossom' if k=='arbor' else T,x,h,z,1 if k=='arbor' else 0)
                if k=='arbor' and abs(x)>5 and s.rng.random()<.32:box('leaves_cherry_blossom',x,h-s.rng.randint(1,6),z,x,h,z,1)
        for z in range(-12,13,6):
            for t in pair:box('chain',4*t,9,z,4*t,13,z);put(F,4*t,8,z)
    elif k=='pyramid':
        step('Stack the terraces','Step inward every two courses.',27,26)
        for y in range(18):ring(('sandstone','sandstonesmooth'),y,17-y//2)
        step('Cut the entrance','Leave three clear through the lowest tier.',-8,6)
        box(None,-1,0,-18,1,3,-7);box(B,-2,-1,-18,2,-1,2)
        for t in pair:box(trim,2*t,0,-18,2*t,4,-18)
        box(trim,-2,4,-18,2,4,-18)
        step('Climb the outside','Split the stairs around the hidden entrance.',-25,18)
        for t in pair:
            for h in range(18):box('stair_stonebrick',3*t,h,-26+h,6*t,h,-26+h,0)
        box('sandstone',-9,17,-9,9,17,9)
        step('Crown the temple','Frame a floating sun over the landing.',18,9)
        for t in pair:
            box(B,6*t,18,-1,6*t,25,1);box(trim,6*t,26,-2,6*t,26,2)
        s.loop(G,(0,24,0),4,v=(0,1,0),thick=1);ball(F,0,24,0,2,2,2)
    elif k=='obelisk':
        step('Suspend an island','Taper the underside to a single stone tip.',-16,8)
        tube(('stone','tuff','andesite'),(0,-9,0,.5),(0,0,0,8))
        step('Grow the spire','Draw a long crystal with two pointed ends.',29,8)
        tube((P,T),(0,6,0,.6),(0,19,0,5),(0,35,0,.6))
        step('Tilt the orbits','Cross two rings at opposite angles.',15,20)
        for t in pair:s.loop(trim if t==1 else I,(0,20,0),a+4,(.8,t*.6,0),(0,0,1),1)
        step('Mark the poles','Fit light cores inside the glass planets.',-16,23)
        for t in pair:
            ball(J,.8*(a+4)*t,20+.6*(a+4),0,3,3,3)
            ball(L,.8*(a+4)*t,20+.6*(a+4),0,2,2,2)
    else:raise ValueError(k)
