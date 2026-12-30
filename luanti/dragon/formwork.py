"""Grow a landmark from a load-bearing shape, a focal feature and branching accents.

A branch can carry any of the same features as the centre. Measurements and
connections are derived from the current geometry. No feed text is rendered.
"""
from math import sin, cos, pi, sqrt, hypot, atan2
from sculpture import Scene, bounds

# dark frame, field, highlight, trim, light and translucent infill
PALETTES = {
    'copper': ('deepslate_tiles','mcl_copper:block_cut_preserved','quartz_smooth','goldblock','sea_lantern','glass_cyan'),
    'ocean': ('prismarine_dark','prismarine_brick','quartz_smooth','diamondblock','sea_lantern','glass_light_blue'),
    'cherry': ('wood_spruce','concrete_pink','quartz_smooth','goldblock','shroomlight','glass_purple'),
    'nether': ('blackstone_brick_polished','red_nether_brick','quartz_smooth','goldblock','shroomlight','glass_orange'),
    'ice': ('deepslate_tiles','concrete_cyan','quartz_smooth','ironblock','sea_lantern','glass_cyan'),
    'amethyst': ('blackstone_brick_polished','concrete_purple','quartz_smooth','goldblock','sea_lantern','glass_purple'),
    'desert': ('wood_spruce','concrete_orange','sandstonesmooth','goldblock','shroomlight','glass_orange'),
    'forest': ('wood_spruce','wood_oak','quartz_smooth','moss','shroomlight','glass_cyan'),
}
# Nouns refer to the actual load-bearing geometry, including the deck shape.
BASES = {
    'bridge':'Arch Bridge', 'viaduct':'Viaduct', 'suspension':'Suspension Bridge',
    'ship':'Ship', 'airship':'Airship', 'island':'Sky Island', 'reef':'Ocean Platform',
    'castle':'Castle', 'gatehouse':'Fortress Gate', 'tower':'Spiral Tower',
    'lighthouse':'Lighthouse', 'pagoda':'Pagoda', 'tree':'Great Tree', 'lotus':'Lotus',
    'hourglass':'Hourglass', 'dome':'Glass Dome', 'aqueduct':'Aqueduct',
    'mushroom':'Giant Mushroom', 'temple':'Temple', 'pavilion':'Pavilion',
}
# The same shape can be grown as the focus or at the tips of a branch.
FEATURES = {
    'moon':('Moon','Crescents'), 'star':('Star','Stars'), 'clock':('Clock','Clocks'),
    'wheel':('Ferris Wheel','Wheels'), 'compass':('Compass','Compasses'),
    'windmill':('Windmill','Windmills'), 'flower':('Flower','Blooms'),
    'crystal':('Crystal','Crystals'), 'flame':('Flame','Flames'),
    'sail':('Sail','Sails'), 'spire':('Spire','Spires'), 'lantern':('Lantern','Lanterns'),
    'orb':('Orb','Orbs'), 'balloon':('Balloon','Balloons'), 'bell':('Bell','Bells'),
    'pine':('Pine','Pines'), 'bonsai':('Bonsai','Bonsai'), 'helix':('Helix','Helices'),
    'ring':('Halo','Halos'), 'sword':('Sword','Swords'), 'heart':('Heart','Hearts'),
    'coral':('Coral','Coral Fans'), 'wings':('Winged','Wings'),
}
# Builders can reuse the same parts in a new spatial relationship. The graph
# and the title are compared separately from approximate voxel similarity.
JOINTS = ('chain','buttress','vine','ribbon','arc','fork','cable','fan')
def circle(x,y,z,r,n,phase=0):
    for j in range(n):
        a=2*pi*j/n+phase
        yield x+r*cos(a),y,z+r*sin(a)


def disc(s,mat,x,y,z,r,depth=None,wall=None,flutes=0,twist=0):
    depth = depth or r
    for dx in range(-round(r)-1,round(r)+2):
        for dz in range(-round(depth)-1,round(depth)+2):
            edge=1+(.12*cos(flutes*atan2(dz,dx)+twist) if flutes else 0)
            d=hypot(dx/r,dz/depth)
            if d<=edge and (not wall or d>edge-wall/min(r,depth)):
                s.put(mat,x+dx,y,z+dz)


def grow_base(s,k,p,rng):
    """Return the sockets for the focal work and outer branches."""
    d,b,w,g,l,v=p
    step=s.step
    h=rng.randint(10,16)
    n=rng.randint(6,10)
    half=rng.randint(14,21)
    radius=rng.randint(8,11)
    side=(-1,1)
    if k in ('bridge','viaduct','suspension','aqueduct'):
        spans={'bridge':1,'viaduct':3,'suspension':2,'aqueduct':4}[k]
        half=spans*round(half/spans)
        step('Set the piers',f'Mark {spans+1} supports across a {2*half+1}-block span.',24,24)
        for x in range(-half,half+1,2*half//spans):
            s.box(d,x-1,-4,-3,x+1,h-1,3)
            for y in (0,h-2):s.box(b,x-2,y,-4,x+2,y+1,4)
        step('Curve the ribs','Mirror the two halves around the high point.' if spans==1 else f'Build {spans} equal spans. Mirror each half around its high point.',-14)
        for x in range(-half,half+1):
            t=((x+half)*spans/(2*half))%1
            y=round(1+(h-3)*sqrt(1-(2*t-1)**2))
            for z in (-3,3):
                s.box(b,x,y,z,x,h-1,z)
                s.put(w,x,y-1,z)
                if x%4==0:s.put(l,x,h-2,z)
        step('Lay the crossing',f'Lay a five-block strip between the rails along all {2*half+1} rows.',14,36)
        s.box(d,-half,h,-3,half,h,3)
        s.box('glass_cyan' if k=='aqueduct' else w,-half,h,-2,half,h,2)
        for z in (-3,3):
            for x in range(-half,half+1):
                s.put(g if x%4==0 else b,x,h+1,z)
                if k=='suspension':
                    y=h+round(3+8*(x/half)**2)
                    s.put(w,x,y,z)
                    if x%3==0:s.rod(d,(x,h+1,z),(x,y,z))
        if k=='suspension':
            for x in (-half,half):s.box(d,x-1,h,-3,x+1,h+11,3)
        return h,half,h+(11 if k=='suspension' else 1)
    if k in ('ship','airship'):
        half=rng.randint(17,21)
        h=8
        step('Curve the keel',f'Start with a {half*2+1}-block hull. Taper both ends to one block.',22,26)
        for i in range(-half,half+1):
            r=1+round(5*(1-(i/half)**2))
            for y in range(0,h):
                a=max(0,r-(h-y)**2//11)
                for sign in side:s.put(d if y in (0,1,h-2) else b,i,y,sign*a)
            s.box(w,i,h,-r,i,h,r)
        step('Frame the bow','Raise the tip in two steps. Run trim along the waterline.',-35)
        for x in range(-half,half+1):
            z=1+round(5*(1-(x/half)**2))
            for sign in side:
                s.put(g,x,6,sign*z)
                s.put(d,x,9,sign*z)
                if x%4==0:s.put(l,x,7,sign*z)
        s.rod(g,(half-3,h,0),(half+1,h+3,0),(half+5,h+4,0))
        step('Add lift pods' if k=='airship' else 'Rig the mast',
             'Pair the ribbed lift bags along the hull.' if k=='airship' else 'Bend the canvas out from the centre pole.',-18,17)
        for a in side:
            if k=='airship':
                s.ball(b,0,h+6,9*a,half-2,5,4,hollow=1)
                for x in range(-12,13,6):
                    r=sqrt(1-(x/(half-2))**2)
                    s.loop(w,(x,h+6,9*a),1,(0,5*r,0),(0,0,4*r))
                    s.rod(g,(x,h,3*a),(x,h+4,9*a))
                s.ball(l,-half+2,h+6,9*a,1,2,2)
            else:
                x=a*(half-5)
                s.rod(d,(x,h,0),(x,h+14,0))
                for y in range(10):
                    for j in range(1,10-y):
                        s.put(w if j+y<8 else b,x-a*j,h+3+y,-2*sin(j*pi/9))
        return h,half-3,h+1
    if k in ('tree','lotus','mushroom'):
        h+=2
        step('Spread the roots',f'Divide a circle into {n} roots. Pull each tip down to ground level.',23,30)
        for pos in circle(0,0,0,radius,n):
            s.tube(d,(*pos,1),(pos[0]*.45,2,pos[2]*.45,1.7),(0,5,0,2))
        step('Bend the stem',f'Offset the centre as you climb {h} layers. Return it to the middle.',-21)
        s.tube(d if k=='tree' else w,(0,0,0,4),(3,h*.45,1,2.8),(-1,h*.8,0,2),(0,h,0,2.3))
        step('Grow the canopy',f'Space {n} lobes around the stem. Keep the centre for the crown.',19,23)
        for x,y,z in circle(0,h,0,radius,n):
            if k=='tree':
                s.tube(d,(0,h-5,0,1.7),(x*.6,h-2,z*.6,1.1),(x,h,z,1))
                s.ball((b,b,'moss'),x,h,z,rng.randint(4,6),4,5)
                s.put(l,x,h-4,z)
            elif k=='lotus':
                for i in range(12):
                    t=i/11
                    s.ball(w if i>=9 else b,x*t*1.55,h+6*t*t,z*t*1.55,1+3*sin(t*pi),1,1+3*sin(t*pi))
            else:
                if x==radius:s.ball(b,0,h-2,0,13,5,13,hollow=1.5)
                s.ball(w,x,h+1,z,2,1,2)
        disc(s,g,0,h,0,4)
        return h+1,radius,h
    if k in ('castle','gatehouse','temple','pavilion','pagoda'):
        half=rng.randint(11,15)
        step('Set out the plan',f'Mark two rows of posts, {2*half+1} blocks across and 11 deep.',-22,30)
        for y in range(3):s.box(d if y==0 else b,-half-2+y,y,-7,half+2-y,y,7)
        for x in (-half,-(half//2),half//2,half):
            for z in (-5,5):
                s.box(d,x-1,3,z-1,x+1,h,z+1)
                s.box(g,x-1,h-2,z-1,x+1,h-1,z+1)
        step('Lift the entrance','Join the pillars above head height and outline the central opening.',12)
        for x in range(-half,half+1):
            y=round(h-2-3*(x/half)**2)
            for z in (-5,5):
                s.box(w,x,y,z,x,h,z)
                s.put(l if x%5==0 else g,x,y-1,z)
        step('Shape the roofline','Give each outer corner a one-block overhang. Frame the top in a contrasting block.',-13,27)
        if k in ('castle','gatehouse'):
            s.box(b,-half-2,h,-6,half+2,h+1,6)
            for x in (-half,half):
                for y in range(3,h+4):disc(s,b if y!=h else g,x,y,0,5,wall=1)
                for x1,y,z in circle(x,h+4,0,5,12):s.box(w,round(x1)-1,y,round(z),round(x1)+1,y+1,round(z))
                disc(s,d,x,h+3,0,5)
            for x in range(-half+4,half-3,3):s.box(d,x,h+2,-6,x+1,h+3,-5)
            if k=='castle':
                for y in range(2,h+8):disc(s,b if y%5 else w,0,y,3,6,wall=1)
                disc(s,g,0,h+7,3,6)
            return h+(7 if k=='castle' else 1),half,h+3
        tiers={'temple':1,'pavilion':2,'pagoda':3}[k]
        for a in range(tiers):
            u=half+2-3*a
            y=h+4*a
            for x in range(-u,u+1):
                for z in range(-7+a,8-a):
                    e=max(abs(x)/u,abs(z)/(7-a))
                    rise=round(3*(1-e)+(2*(abs(z)/(7-a))**3*(x/u)**4 if k!='temple' else 0))
                    s.put(g if e>=.99 else b,x,y+rise,z)
            if a+1<tiers:s.box(w,1-u,y+2,a-5,u-1,y+3,5-a)
        return h+4*tiers-1,half,h+1
    if k in ('island','reef'):
        step('Stack the ledges',f'Grow a broken rim from {n} ridges. Widen each layer toward the top.',-17)
        for y in range(-5,h):
            size=3+13*((y+5)/(h+5))**.7 if k=='island' else 11+4*sin(pi*y/h)
            disc(s,d if y<h-2 else b,0,y,0,size,size*.7,wall=2,flutes=n,twist=y*.12)
        step('Cut the terrace','Run a bright outer band under a solid terrace.',20,32)
        disc(s,g,0,h,0,16,12,flutes=n)
        disc(s,'moss' if k=='island' else w,0,h+1,0,15,11,flutes=n)
        step('Hang the lights',f'Drop {n} chains from the rim and stagger their lengths.',6)
        for x,y,z in circle(0,h,0,15,n):
            z*=.71
            drop=rng.randint(4,9)
            s.rod(g,(x,y,z),(x,h-drop,z))
            s.ball(l,x,h-drop,z,1.5,1.5,1.5)
        return h+1,12,h+1
    # Solids of revolution. Vary cross sections, rib count and torsion.
    h=rng.randint(14,20)
    step('Turn the base',f'Make a {2*radius+1}-wide footprint with a raised trim ring.',17,29)
    for j in range(3):disc(s,d if j!=1 else g,0,j,0,radius+1-j*.5)
    step('Shape the profile',f'Build a hollow shell {h} layers high. Trace the outline before filling.',-23)
    profile=[]
    for y in range(3,h+1):
        t=(y-3)/(h-3)
        a={'dome':radius*1.42*sqrt(max(.05,1-t*t)), 'lighthouse':radius*(1-.56*t),
           'hourglass':2+radius*abs(2*t-1)**.85,'tower':radius*(.65+.24*cos(t*pi*2))}[k]
        profile.append(a)
        disc(s,v if k in ('dome','hourglass') else (w if (y//4)%2 else b),0,y,0,a,wall=1.2)
    step('Draw the ribs',f'Run {n} ribs up the outside and bind them with a cap.',20)
    for j in range(n):
        prev=None
        for y,a in enumerate(profile,3):
            t=2*pi*j/n+(y/h*pi*.78 if k=='tower' else 0)
            point=(a*cos(t),y,a*sin(t))
            s.rod(d,prev or point,point)
            prev=point
    disc(s,g,0,h+1,0,profile[-1]+1)
    if k=='lighthouse':
        s.ball(l,0,h+4,0,3,3,3)
        for i in range(2,7):disc(s,v,0,h+i,0,4,wall=1)
        disc(s,d,0,h+7,0,6)
        h+=6
    if k=='hourglass':
        s.ball(g,0,5,0,6,2,6)
        s.rod(g,(0,4,0),(0,h-2,0))
        s.ball(g,0,h-3,0,5,2,5)
    return h+1,radius,round(h*.6)


def feature(s,k,p,at,r,phase,n):
    """Scalable relief, shell or branching sculpture attached at its lower centre."""
    x,y,z=at
    d,b,w,g,l,v=p
    def pt(u,h,t=0):
        return x+r*u,y+r*h,z+r*t
    def line(mat,*a):
        s.rod(mat,*[pt(*q) for q in a])
    def ball(mat,u,h,t,a,c,e):
        s.ball(mat,*pt(u,h,t),max(.8,a*r),max(.8,c*r),max(.8,e*r))
    def stroke(mat,points,width=.1):
        s.tube(mat,*[(*pt(*q),max(.58,width*r)) for q in points])
    disc(s,g,x,y,z,max(1.5,r*.35))
    line(d,(0,0),(0,.35))
    if k in ('clock','wheel','compass','ring','moon','star','heart','flower','windmill'):
        if k=='moon':
            for a in range(-r,r+1):
                for j in range(-r,r+1):
                    if a*a+j*j<=r*r and (a-r*.41)**2+(j-r*.3)**2>(r*.91)**2:
                        for t in (-1,0,1):s.put(g if t else l,x+a,y+r+j,z+t)
            ball(l,.32,1.38,0,.16,.16,.16)
            return
        if k=='heart':
            for a in range(-r,r+1):
                for j in range(-r,r+1):
                    u,h=a/r*1.28,j/r*1.28
                    if (u*u+h*h-1)**3-u*u*h**3<=0:
                        for t in (-1,0,1):s.put('concrete_red' if t else l,x+a,y+r+j,z+t)
            ball(w,-.46,1.58,-.22,.16,.15,.13)
            return
        if k=='star':
            vertices=[]
            for a in range(10):
                angle=2*pi*a/10
                rr=1 if not a%2 else .43
                vertices.append((rr*sin(angle),1+rr*cos(angle),0))
            for a,u in enumerate(vertices):
                end=vertices[(a+1)%10]
                s.sail(w if a%2 else g,pt(*u),pt(*end),pt(0,1,-.33))
                line(l,u,end)
            return
        if k in ('wheel','clock','compass','ring'):
            s.loop(g,(x,y+r,z),r,(1,0,0),(0,1,0),max(.7,.115*r))
            s.loop(d,(x,y+r,z+1),r,(1,0,0),(0,1,0),max(.7,.11*r))
            if k=='ring':
                s.loop(w,(x,y+r,z),r*.76,(1,0,0),(0,.74,.68))
                ball(l,0,1,0,.38,.38,.38)
                return
            if k=='clock':
                for i in range(-r+1,r):
                    a=round(sqrt((r-1)**2-i*i))
                    s.rod(w,(x-a,y+r+i,z),(x+a,y+r+i,z))
                for j in range(12):
                    t=pi*j/6
                    ball(d,.81*cos(t),1+.81*sin(t),-.14,.08,.09,.09)
                stroke(d,[(0,1,-.24),(0,1.64,-.24)],.105)
                stroke(d,[(0,1,-.24),(.48,.8,-.24)],.105)
            if k=='compass':
                for j in range(4):
                    t=pi*j/2
                    u,h=cos(t),sin(t)
                    s.sail('concrete_red' if j==1 else w,pt(.9*u,1+.9*h),pt(-.24*h,1+.24*u),pt(.24*h,1-.24*u))
            if k=='wheel':
                for j in range(n):
                    t=2*pi*j/n
                    line(w,(0,1),(cos(t),1+sin(t)))
                    ball(l,cos(t),1+sin(t),-.16,.17,.17,.17)
        else:
            for j in range(n):
                t=2*pi*j/n+phase
                def ray(dist,a,depth=0):
                    return dist*cos(a),1+dist*sin(a),depth
                line(d,(0,1),ray(1,t))
                if k=='flower':
                    for u in range(3,10):
                        ball(b if u<9 else w,*ray(u/10,t,-.12*sin(u*pi/10)),.19,.19,.16)
                else:
                    s.sail(w,pt(*ray(.18,t)),pt(*ray(1,t)),pt(*ray(.87,t+.41)))
                    line(g,ray(1,t),ray(.87,t+.41))
        ball(l,0,1,-.2,.2,.2,.21)
    elif k in ('crystal','flame','spire','pine','bell','lantern','orb','balloon'):
        for j in range(2*r+1):
            t=j/(2*r)
            a={'crystal':min(.48,.23+t,(1-t)*2),'flame':sin(pi*t)**.65*(1-t*.8),
               'spire':.72*(1-t)**1.4, 'pine':(1-t*.85)*(.95-.43*((j%4)/4)),
               'bell':.72*(1-t**4)**.5+.18*(1-t)**8,
               'lantern':.76 if .15<t<.83 else .96*(1-abs(t-.5)*.55),
               'orb':sqrt(max(0,1-(2*t-1)**2)),
               'balloon':.88*sqrt(max(0,1-(2*t-1)**2))*(.5+t*.8)}[k]
            a=max(1,a*r)
            cx=x+(round(sin(t*7)*t*r*.35) if k=='flame' else 0)
            field={'crystal':v,'flame':'concrete_orange','spire':d,'pine':'moss','bell':g,
                   'lantern':v,'orb':v,'balloon':b}[k]
            mat=g if (j in (0,2*r) or k in ('spire','lantern','bell') and j%max(3,r//2)==0) else field
            disc(s,mat,cx,y+j,z,a,wall=1.3,flutes=4 if k=='crystal' else 0)
            if k in ('balloon','orb','lantern'):
                for pos in circle(cx,y+j,z,a,n,phase):s.put(w if k!='lantern' else d,*pos)
            s.put(l if k not in ('pine','bell') else d,cx,y+j,z)
        ball(l,0,1,0,.35,.35,.35)
    elif k in ('bonsai','coral'):
        def branch(start,a,size,depth):
            u,h,t=start
            end=(u+size*sin(a),h+size*cos(a),t+size*sin(a*3)*.6)
            stroke(d if k=='bonsai' else b,[start,end],.075*depth)
            if depth>1:
                for sign in (-1,1):branch(end,a*.48+sign*(.69+phase*.12),size*.71,depth-1)
            else:
                ball('moss' if k=='bonsai' else l,*end,.39,.22,.33)
        branch((0,0,0),0,.76,4)
    elif k=='wings':
        for sign in (-1,1):
            for j in range(7):
                edge=(1.18-j*.102)*sign
                q=(edge,1.87-j*.18,-.05*j)
                s.sail(b,pt(0,.23),pt(*q),pt(edge*.8,1.56-j*.18,.04))
                line(w,(0,.26),q)
            stroke(g,[(0,.23),(.36*sign,1.21),(sign*1.18,1.87)])
    elif k=='helix':
        for a in (0,pi):
            points=[(.67*sin(t*.22+a),t/20,.67*cos(t*.22+a)) for t in range(41)]
            stroke(w if a else b,points,.14)
            if a:
                for u,h,t in points[::4]:line(l,(u,h,t),(-u,h,-t))
    elif k=='sword':
        stroke(d,[(0,0),(0,.55)],.16)
        stroke(g,[(-.64,.36),(0,.56),(.64,.36)],.12)
        for j in range(round(.58*r),2*r+1):
            a=max(0,min(round(.23*r),2*r-j))
            s.box(w,x-a,y+j,z-1,x+a,y+j,z+1)
            s.put(b,x,y+j,z-1)
        ball(l,0,.52,-.17,.16,.16,.16)
    elif k=='sail':
        line(d,(0,0),(0,2))
        for j in range(1,2*r):
            a=max(1,round((1-j/(2*r))*.9*r))
            for i in range(-a,a+1):
                s.put(b if i<0 else w,x+i,y+j,z-round(sin(abs(i)*pi/a)*.28*r))
        line(g,(-1,.14),(1,.14))
    else:
        raise ValueError('Unknown feature')


TIPS = {
    'clock':'Set the hands in front of the face so the minute marks stay clear.',
    'wheel':'Connect each gondola to the hub before adding the rim.',
    'moon':'Offset a smaller circle up and right to cut the crescent.',
    'bell':'Flare the lip and taper the top to a single hanging point.',
    'wing':'Run the longest feather along the top.',
    'wings':'Step the outer edges down and in. Mirror each feather.',
    'star':'Fold five points towards a raised centre for a faceted star.',
    'flower':'Give each petal a pale tip and recess the centre.',
    'windmill':'Turn each blade through the same angle. Add trim at the tips.',
    'helix':'Wind two opposite strands and join them every few layers.',
    'ring':'Tilt the inner orbit. Leave air around the bright core.',
    'compass':'Make one point red so the rose has a clear heading.',
    'heart':'Keep both lobes round. Bring the bottom to a single point.',
    'spire':'Narrow each tier. Finish with a bright metal finial.',
    'balloon':'Use a wider upper half and pale seams to round the envelope.',
    'sail':'Push the canvas forward between the mast and the edges.',
    'sword':'Widen the guard. Draw a stripe down the middle of the blade.',
    'coral':'Fork the branches, making each new arm shorter than its parent.',
    'bonsai':'Angle the trunk forks and overlap the leaf clusters.',
    'pine':'Stack four-layer skirts. Make each skirt narrower than the last.',
    'lantern':'Build a luminous core. Glaze the sides between the dark ribs.',
    'orb':'Close the glass shell gradually around the glowing centre.',
    'flame':'Curve the tip away from the wider base. Light it from inside.',
    'crystal':'Trace four ridges in glass and taper them into a single tip.',
}


# Alternative support paths change the whole footprint, not just the trim.
LAYOUTS=('spiral','crescent','crown','cascade','grove')
BRACES=('truss','arch','sling')
def layout_title(subject,accent,layout):
    plural=FEATURES[accent][1]
    if not layout:return subject+' with '+plural
    phrase={'spiral':'a Spiral','crescent':'an Arc','crown':'a Crown',
            'cascade':'a Cascade','grove':'a Grove'}[layout]
    return f'{subject} with {phrase} of {plural}'


def branches(s,p,h,reach,anchor,layout,brace,accent):
    d,b,w,g,l,v=p
    rng=s.rng
    radius=min(24,max(17,reach+5))
    r=rng.choice([4,5])
    # Each support grows from the last anchor. Branches can have different
    # elevations, headings and depths. Keep the foreground entrance clear.
    edges=[]
    tips=[]
    if layout=='grove':
        def fork(a,side,depth):
            x,y,z=a
            for sign in (-1,1):
                end=(x+side*(5 if depth else 3),y+rng.randint(3,6),
                     z+sign*(8 if depth else 4))
                edges.append((a,end))
                if depth:fork(end,side,depth-1)
                else:tips.append(end)
        r=3
        for side in (-1,1):fork((side*reach,min(22,anchor),0),side,1)
        hint='Split each arm twice. Raise the smaller forks above their parent.'
    elif layout=='cascade':
        for side in (-1,1):
            a=(side*reach,anchor,0)
            for j in range(3):
                end=(side*(radius+3*j),max(5,min(31,anchor+9)-5*j),11-11*j)
                tips.append(end)
                edges.append((a,end))
                a=end
        hint='Step each pair down five blocks as it comes toward the front.'
    else:
        n=rng.randint(5,8)
        sweep={'spiral':1.7,'crown':2,'crescent':1.12}[layout]*pi
        for j in range(n):
            t=j/(n if layout=='crown' else n-1)
            a=sweep*(t-.5)+pi/2
            y={'spiral':6+22*t,'crown':h+4,'crescent':h+8*sin(pi*t)}[layout]
            end=(round(radius*cos(a)),round(y),round(radius*sin(a)))
            if j:edges.append((tips[-1],end))
            if not j or j==n-1 or j==n//2:
                edges.append(((0,h,0),end))
            tips.append(end)
        if layout=='crown':edges.append((tips[-1],tips[0]))
        hint={'crown':'Close the outer ring at a single height.',
              'spiral':'Climb around the centre from layer 6 to layer 28.',
              'crescent':'Lift the back of the arc above the two ends.'}[layout]
    s.step('Map the '+layout,f'Mark {len(tips)} mounts. '+hint,24,33)
    for a,b1 in edges:
        s.tube(d,(*a,1.35),(*b1,1.2))
    s.step({'truss':'Lock the triangles','arch':'Bow the ribs','sling':'Suspend the cables'}[brace],
           {'truss':'Join the middle of each lower chord to both ends.',
            'arch':'Raise the middle of each rib four blocks above its beam.',
            'sling':'Dip each cable four blocks below the beam at its middle.'}[brace],-25,18)
    for a,b1 in edges:
        for j in range(25):
            t=j/24
            x,y,z=(a[k]*(1-t)+b1[k]*t for k in range(3))
            gap=4*sin(pi*t) if brace!='truss' else 8*min(t,1-t)
            other=(x,y+(gap if brace=='arch' else -gap),z)
            s.put(g,*other)
            if j in (6,12,18):
                s.rod(w,(x,y,z),other)
                s.put(l,*other)
    s.step('Seat the '+FEATURES[accent][1].lower(),TIPS[accent],12,25)
    for x,y,z in tips:
        disc(s,b,x,y,z,r)
        disc(s,'ironblock',x,y-1,z,r-1)
        feature(s,accent,p,(x,y+1,z),r,.2,6)
    s.step('Light the undersides','Set a lamp inside a dark rim underneath every mount.',-17,10)
    for x,y,z in tips:
        disc(s,'obsidian',x,y-2,z,r-1,wall=1)
        disc(s,l,x,y-2,z,r-2)
    return len(tips)


def grow(base,focus,accent,joint,palette,seed,layout=None):
    # Build an actual attachment graph. Endpoints carry scaled copies, each
    # derived from its parent's height, reach and direction.
    biome={'island':'sky','airship':'sky','reef':'ocean','ship':'ocean','bridge':'ocean',
           'viaduct':'ocean','suspension':'ocean','aqueduct':'ocean','lighthouse':'ocean'}.get(
           base,{'cherry':'garden','desert':'desert','forest':'garden'}.get(palette,'mountain'))
    subject=subject_for(base,focus)
    s=Scene(base,subject,'',biome,seed)
    s.surface={'sky':-11,'ocean':0}.get(biome,-1)
    p=PALETTES[palette]
    d,b,w,g,l,v=p
    rng=s.rng
    h,reach,anchor=grow_base(s,base,p,rng)
    radius=min((46-h)//2,rng.randint(8,12))
    count=rng.randint(5,9)
    if focus=='windmill':count=rng.choice([4,5,6])
    s.step('Frame the '+FEATURES[focus][0].lower() if focus!='wings' else 'Frame the wings',
           TIPS[focus],-8,10)
    feature(s,focus,p,(0,h+1,0),radius,rng.random(),count)
    # Expose the true scale regardless of material and adjust the detail lens.
    s.poses=[([radius*.65,h+radius*1.22,-radius*3.25],[0,h+radius,0],47,-radius*.5)]
    if layout:
        mounts=branches(s,p,h,reach,anchor,layout,joint,accent)
    else:
        s.step({'chain':'Hang the outriggers','arc':'Bend the arches','fork':'Split the arms',
                'cable':'Tension the stays','vine':'Twist the vines','buttress':'Raise the braces',
                'fan':'Spread the fan','ribbon':'Weave the bands'}[joint],
               {'chain':'Drape each chain below the line between its ends.',
                'arc':'Step up quickly at the ends. Flatten the arch at the top.',
                'fork':'Build a single trunk and split it high above the base.',
                'cable':'Keep the upper cables taut. Close the triangle below.',
                'vine':'Turn the strands in opposite phases around the same axis.',
                'buttress':'Brace both ends with a sloping strut and a vertical pier.',
                'fan':'Space the outer rays evenly and join them to one seat.',
                'ribbon':'Lay two contrasting bands along the same rising curve.'}[joint],-16,19)
        arm=rng.randint(7,12)
        target=min(26,max(14,reach+arm))
        elevation=min(30,max(6,anchor+rng.randint(-4,9)))
        depth=rng.choice([-7,-3,2,6])
        sockets=[]
        for side in (-1,1):
            start=(side*reach,anchor,0)
            end=(side*target,elevation,depth)
            sockets.append(end)
            for off in (-1,1):
                route=[]
                for j in range(29):
                    t=j/28
                    bump=sin(t*pi)
                    x=side*(reach+(target-reach)*t)
                    y=anchor+(elevation-anchor)*t
                    z=depth*t
                    if joint=='arc':y+=6*bump
                    if joint=='chain':y-=5*bump
                    if joint=='vine':y+=off*2*sin(t*2*pi);z+=off*2*cos(t*2*pi)
                    if joint=='ribbon':y+=off*2+3*sin(t*2*pi)
                    if joint=='fork':y+=4*bump;z+=off*3*bump
                    if joint=='fan':y+=off*bump*4
                    if joint=='cable':y+=off*7*min(t,1-t)
                    if joint=='buttress':y-=off*4*bump
                    route.append((x,y,z+off,1 if joint not in ('chain','cable') else .65))
                s.tube(d if off==-1 else g,*route)
                for pos in route[::7]:s.put(l,*pos[:3])
            s.rod(d,(start[0],start[1],-2),(start[0],start[1],2))
            if joint=='buttress' and biome!='sky':s.box(b,end[0]-1,-4,depth-1,end[0]+1,elevation,depth+1)
            if joint in ('chain','cable','fan','fork'):
                s.rod(w,start,(side*target,elevation-4,depth),end)
        sr=rng.randint(4,6)
        s.step('Mount the '+FEATURES[accent][1].lower(),TIPS[accent],7,12,'out')
        for x,y,z in sockets:
            disc(s,d,x,y,z,sr*.85)
            feature(s,accent,p,(x,y+1,z),sr,.2,6)
        # Parametric border that follows the generated silhouette and supports.
        spacing=rng.choice([3,4])
        s.step('Trace the edge lights',f'Space the lamps {spacing} blocks apart around each outer mount.',17,29)
        for x,y,z in sockets:
            for a,level,c in circle(x,y-1,z,sr*.8,max(6,round(2*pi*sr*.8/spacing))):
                s.put(l,a,level,c)
            s.rod(g,(x,y-1,z),(x,y-3,z))
            s.ball(l,x,y-4,z,1,1,1)
            disc(s,'ironblock',x,y-2,z,1.6,wall=1)
            disc(s,v,x,y-4,z,2,wall=1)
            disc(s,'obsidian',x,y-6,z,1.6)
    span=bounds(s.blocks)
    wide,high=[a[1]-a[0]+1 for a in span[:2]]
    if not 1300<=len(s.blocks)<=27000 or max(len(c) for c in s.groups())>14500:
        raise ValueError('Outside recording budget')
    title=layout_title(subject,accent,layout)
    s.title=title
    s.hook=rng.choice([
        f'Can we fit {FEATURES[accent][1].lower()} on both sides of a {wide}-block span?',
        f'Watch the centre turn into a {FEATURES[focus][0].lower()}.' if focus!='wings' else 'Watch the tips rise above the centre.',
        f'The trick to this {high}-block build is in the side supports.',
        f'How do you balance {FEATURES[accent][1].lower()} on those arms?'])
    s.identity=dict(subject=subject,cover=subject,question=f'What would you put beside this {BASES[base].lower()}?',
                    detail=FEATURES[accent][1],width=wide,height=high,focus=focus,joint=joint,
                    palette=palette,feature=accent)
    if layout:
        s.identity['layout']=layout
        s.hook=f'How do you balance {mounts} mounts in a {layout} around the centre?'
    s.composition='+'.join(sorted([base,focus,accent,joint]+([layout] if layout else [])))
    s.main_steps=len(s.chapters)
    return s

# Prefer parts that make visual sense together and reserve unusual blends for
# themes that actually co-occur in fresh community signals.
COLLECTIONS=[
    ('ship airship reef lighthouse bridge aqueduct viaduct suspension', 'sail compass balloon lantern wheel windmill coral star ring wings bell'),
    ('castle tower gatehouse temple pagoda pavilion bridge', 'sword wings spire crystal flame bell clock lantern moon ring'),
    ('dome tower suspension viaduct hourglass airship', 'compass windmill wheel clock helix orb moon star ring crystal balloon'),
    ('lotus mushroom tree island pagoda pavilion temple', 'flower bonsai heart pine moon orb star lantern crystal coral wings'),
    ('island tower airship gatehouse castle lighthouse', 'flame wings ring moon spire orb crystal sword star')
]
def related(base,focus=None):
    themes=[set(group.split()) for families,group in COLLECTIONS if base in families.split()]
    return set().union(*(group for group in themes if not focus or focus in group))

def subject_for(base,focus):
    lead={'clock':'Clockwork','moon':'Crescent Moon','sail':'Wind Sail','flame':'Fire',
          'star':'Starlight','wheel':'Sky Wheel','flower':'Flower','ring':'Halo',
          'coral':'Coral','bonsai':'Bonsai','heart':'Heart','wings':'Winged',
          'pine':'Pine','orb':'Glowing Orb','helix':'Helix'}.get(focus,FEATURES[focus][0])
    return lead+' '+BASES[base]

def rosette(base,accent,palette,seed,petals,style):
    """Grow a radial sculpture when the familiar lead/focus pairs are spent.

    Sample a polar curve instead of reading from a list of prefab crowns.
    The count in the title is the number of physical lobes in the geometry.
    """
    p=PALETTES[palette]
    d,b,w,g,l,v=p
    biome='sky' if base in ('airship','island') else 'ocean' if base in (
        'ship','lighthouse','bridge','aqueduct','suspension','viaduct','reef') else 'garden'
    subject=f'{petals}-Petal {BASES[base]}'
    name=subject+' with '+FEATURES[accent][1]
    s=Scene(base,name,f'Can we fit {petals} petals around a single glowing centre?',biome,seed)
    s.surface={'sky':-11,'ocean':0}.get(biome,-1)
    h,reach,anchor=grow_base(s,base,p,s.rng)
    radius=min(s.rng.randint(13,19),(51-h)//2)
    middle=h+radius+1
    s.step('Raise the hub',f'Build a central post {radius+1} blocks above the top.',18,19)
    s.box(d,-1,h+1,-1,1,middle,1)
    s.ball(l,0,middle,0,3,3,3)
    s.step('Outline the petals',f'Mark {petals} equal sectors around a circle of radius {radius}.',-17,14)
    depth=s.rng.randint(4,8)
    def point(j,t,side):
        a=(j+.44*side*sin(t*pi))*2*pi/petals
        reach=(.14+.86*t)*radius
        z=depth*sin(pi*t)*(-1 if style=='fluted' and j%2 else 1)
        if style=='twisted':a+=t*pi/petals
        return (reach*sin(a),middle+reach*cos(a),z)
    for j in range(petals):
        for side in (-1,1):
            s.tube(g,*[(*point(j,t/24,side),1.1) for t in range(25)])
    s.step('Glaze each curve','Bridge the two edges with glass. Keep the outer rib visible.',23,17)
    for j in range(petals):
        for t in range(5,26):
            s.rod(v,point(j,t/30,-.74),point(j,t/30,.74))
    s.step('Support the '+FEATURES[accent][1].lower(),'Extend a pair of supports from the base. Cap both ends at the same height.',-14,22)
    tip=max(reach+6,radius+6)
    for sign in (-1,1):
        s.tube(d,(sign*reach,anchor,0,1.7),(sign*tip,h+2,0,1.3))
        disc(s,'ironblock',sign*tip,h+2,0,4)
    s.step('Finish the '+FEATURES[accent][1].lower(),TIPS[accent],8,16)
    for sign in (-1,1):
        feature(s,accent,p,(sign*tip,h+3,0),5,.2,6)
    s.step('Light the centre','Wrap the core with bright blocks. Add one lamp to every tip.',-9,10)
    s.loop('obsidian',(0,middle,-3),3,(1,0,0),(0,1,0),1)
    for j in range(petals):s.ball(l,*point(j,1,0),1.2,1.2,1.2)
    (x,X),(y,Y),_=bounds(s.blocks)
    if len(s.blocks)>22000:raise ValueError('Rosette exceeds capture budget')
    s.identity=dict(subject=subject,cover=subject,width=X-x+1,height=Y-y+1,
                    question='Which blocks would you use for the petals?',palette=palette,
                    focus='rosette',feature=accent,layout=style,petals=petals)
    count=('four','five','six','seven','eight','nine','ten','eleven','twelve')[petals-4]
    s.composition='+'.join(sorted((base,accent,style,'rosette',count)))
    s.poses=[([radius*.7,middle+3,-radius*2.6],[0,middle,0],52,-4)]
    s.main_steps=len(s.chapters)
    return s
