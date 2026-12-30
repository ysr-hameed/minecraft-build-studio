"""Small independent, theme-aware secondary structures, each with a construction lesson."""
from sculpture import cos, sin, pi, bounds
from topics import B,L,T,G,F,R,J,C,Q,N,W,P,I

themes={
    'ocean':'skiff beacon compass turbine buoy',
    'sky':'turbine sundial crystal beacon compass',
    'garden':'bonsai lily sundial compass crystal',
    'mountain':'turbine beacon sundial bonsai compass crystal',
    'desert':'sundial beacon compass crystal turbine',
    'caldera':'crystal beacon furnace compass sundial',
}


def additions(s,rng):
    ext=bounds(s.blocks)
    selected=rng.sample(themes[s.biome].split(),2)
    s.composition='+'.join(sorted([s.kind]+selected))
    s.main_steps=len(s.chapters)
    s.original=set(s.blocks)
    bank=s.biome in ('caldera','ocean','sky')
    accent=rng.choice([G,'mcl_copper:block_cut_preserved','diamondblock'])
    light=F if s.biome in ('caldera','desert') else L
    base=B if s.biome=='caldera' else T
    side=rng.choice([-1,1])
    for i,k in enumerate(selected):
        d=side*(-1)**i
        # Keep the middle clear and anchor the pair beside, never inside, the lead subject.
        x=(ext[0][int(d>0)]+d*7)
        z=-rng.randint(4,14)
        h=rng.randint(7,12)
        def lesson(title,tip):
            s.step(title,tip,d*19,17)
            if k in ('skiff','buoy'):return
            if bank:
                if s.biome=='sky':s.tube((B,P),(x,-7,z,.5),(x,0,z,4.5))
                else:s.box(base,x-3,-10,z-3,x+3,0,z+3)
            s.box(base,x-4,0,z-4,x+4,0,z+4)
            s.loop(accent,(x,1,z),3)
        if k=='skiff':
            lesson('Rig the sail','Bow out the cloth. Leave the mast one block taller.')
            for j in range(-5,6):
                b=min(2,5-abs(j))
                s.box(W,x+j,-1,z-b,x+j,0,z+b)
                for side_z in [-1,1]:s.put(base,x+j,1,z+b*side_z)
            s.rod(W,(x,0,z),(x,h,z))
            s.sail(Q,(x,h-1,z),(x+4,2,z-1),(x,2,z))
            s.sail(R,(x-1,h-2,z),(x-4,2,z+1),(x-1,2,z))
        elif k=='buoy':
            lesson('Mark the channel','Leave a bright stripe visible above the water.')
            s.ball(R,x,0,z,4,2.6,4);s.loop(Q,(x,1,z),4)
            s.box(I,x,1,z,x,h-2,z)
            s.ball(light,x,h-1,z,1.5,1.5,1.5)
        elif k=='compass':
            lesson('Inlay a compass','Use a red point to mark one end of the needle.')
            for j in range(2,6):
                s.loop(base,(x,j,z),max(2,6-j))
            s.loop(Q,(x,6,z),5)
            for t in (-1,1):
                s.sail(R if t==1 else I,(x-1,6,z),(x+1,6,z),(x,6,z+5*t))
            s.put(light,x,7,z)
            s.chapters[-1]['tilt']=54
        elif k=='beacon':
            lesson('Build a signal tower','Wrap the light in glass. Project the cap one block out.')
            for j in range(1,h):
                s.loop(Q if j%4<2 else base,(x,j,z),3 if j<4 else 2,thick=1)
            s.loop(accent,(x,h,z),3)
            for j in range(h,h+3):
                s.loop(J,(x,j,z),2)
                s.put(light,x,j,z)
            s.box(base,x-3,h+3,z-3,x+3,h+3,z+3)
            s.ball(accent,x,h+4,z,2,1,2)
        elif k=='sundial':
            lesson('Tilt the sun ring','Keep the central post vertical as the rim leans.')
            s.box(base,x-1,1,z-1,x+1,6,z+1)
            s.loop(accent,(x,9,z),5,(1,0,0),(0,.8,.6),1)
            s.rod(Q,(x-4,6,z-2),(x+4,12,z+2))
            s.ball(light,x,9,z,2,2,2)
        elif k=='crystal':
            lesson('Split a crystal','Vary the tip heights and let the cores shine through.')
            for t in (-1,0,1):
                b=h+4 if t==0 else h-rng.randint(0,3)
                s.tube(J,(x+t,1,z,1.5),(x+3*t,b-2,z,2),(x+4*t,b,z,.5))
                s.rod(light,(x+t,2,z),(x+3*t,b-2,z))
        elif k=='furnace':
            lesson('Build a brazier','Widen the rim over a narrow waist. Recess the lights.')
            for j in range(h):
                s.loop(base,(x,j,z),2 if j<h-3 else 5-h+j,thick=1)
            s.loop(accent,(x,h,z),5)
            s.ball(F,x,h,z,4,1,4)
            for t in (-1,0,1):s.tube('magma',(x+2*t,h,z,1),(x+t,h+5-abs(t)*2,z,.55))
        elif k=='turbine':
            lesson('Space three blades','Repeat a bent blade every third of a turn.')
            s.tube(I,(x,1,z,2),(x,h,z,1))
            for j in range(3):
                a=j*2*pi/3
                s.sail(Q,(x,h,z-2),(x+3*cos(a+.6),h+3*sin(a+.6),z-2),(x+5*cos(a),h+5*sin(a),z-2))
            s.ball(accent,x,h,z-2,1.5,1.5,1.5)
        elif k=='bonsai':
            lesson('Bend a bonsai','Offset the trunk, then balance two uneven crowns.')
            s.tube('tree_spruce',(x,1,z,2),(x-2,h//2,z,1),(x+1,h,z,1))
            s.rod('tree_spruce',(x-2,h//2,z),(x-3,h-3,z))
            for u,y in [(-3,h-2),(1,h)]:
                s.ball('leaves_cherry_blossom',x+u,y,z,3,2,3)
            for pos,(n,m,o) in s.blocks.items():
                if n==len(s.chapters)-1 and m=='leaves_cherry_blossom':s.blocks[pos]=(n,m,1)
        elif k=='lily':
            lesson('Cup the petals','Lift the outer points above the glowing centre.')
            s.rod(P,(x,0,z),(x,h,z))
            for j in range(6):
                a=j*pi/3
                s.tube('concrete_pink',(x,h-1,z,1.4),(x+3*cos(a),h,z+3*sin(a),1.6),(x+5*cos(a),h+2,z+5*sin(a),.5))
            s.ball(light,x,h+1,z,2,2,2)
        else:raise ValueError(k)
    if any(s.blocks[pos][0]>=s.main_steps for pos in s.original):raise ValueError('Secondary design overlaps the lead')
    s.title+=' & '+dict(bonsai='Bonsai',lily='Light Lily',sundial='Sun Ring',furnace='Fire Bowl',skiff='Sailboat',
        beacon='Beacon',buoy='Buoy',compass='Compass',crystal='Crystals',turbine='Turbine')[selected[0]]
