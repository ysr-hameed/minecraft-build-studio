"""A cutaway hillside workshop with a glazed ridgeline and two open galleries."""
from sculpture import Scene,bounds
from math import hypot

def lodge(seed):
    s=Scene('hollow','Hidden Hillside Workshop','Can you hide a workshop under a flower meadow?','garden',seed)
    s.composition='atrium+hollow+meadow'
    P,B,S=s.put,s.box,s.step
    beam='tree_spruce'
    oak='wood_oak'
    plank='wood_spruce'
    stone=('stonebrick','stonebrick','stonebrickmossy','cobble')
    hedge='leaves_azalea_flowering'
    bulb='lantern_floor'
    S('Lay a stepped foundation','Start with a 21 × 13 floor. Leave a three-block path through the centre.',7,72)
    B(oak,-10,0,-5,10,0,7)
    B(plank,-5,0,-7,5,0,-6)
    for x in (-10,-4,4,10):B(beam,x,0,-5,x,0,7)
    for z in (-5,0,7):B(plank,-10,0,z,10,0,z)
    B(stone,-2,0,-10,2,0,-8)
    S('Frame the two wings','Set spruce posts six blocks apart. Carry the lintels over the openings.',-32,42)
    for x in (-10,-4,4,10):
        for z in (-5,0,7):B(beam,x,1,z,x,5,z)
        B(beam,x,5,-5,x,5,7)
    for z in (-5,7):B(beam,-10,5,z,10,5,z)
    for z in range(-4,7):
        for x in (-10,10):
            if z!=0:B('stripped_oak',x,1,z,x,4,z)
    B(oak,-9,1,7,9,4,7)
    for x in (-7,0,7):B('bookshelf',x-1,1,6,x+1,3,6)
    S('Build the smithy','Face the furnaces into the aisle. Put storage and a workbench beside them.',26,48)
    B('stonebrick',-9,1,1,-5,1,2)
    for x in (-9,-8,-7):P('furnace',x,2,1)
    for x in (-6,-5):P('crafting_table',x,2,1)
    B('barrel_closed',-9,1,4,-8,2,5)
    B(stone,-9,3,2,-7,5,2)
    for x in (-9,-6):P(bulb,x,1,-2)
    S('Furnish the reading room','Leave walking space on both sides of the carpet and light the bookcases.',-20,52)
    B('red_carpet',-1,1,-6,1,1,4)
    B('red_carpet',5,1,1,8,1,4)
    for x in (5,9):
        B('bookshelf',x,1,4,x,3,5)
        P(bulb,x,4,4)
    B('stair_spruce',6,1,5,8,1,5,2)
    B('slab_spruce',6,1,0,8,1,0)
    for x in (-3,3):
        B('barrel_closed',x,1,4,x,1,5)
        P(bulb,x,2,4)
    S('Frame the windows','Build both sills and lintels. Leave each opening three blocks wide.',0,18)
    for d in (-1,1):
        a,b=sorted([d*5,d*9])
        B(stone,a,1,-5,b,1,-5)
        B(oak,a,4,-5,b,4,-5)
        B('glass',a,2,-5,b,3,-5)
        for x in (d*5,d*9):B('stripped_oak',x,2,-5,x,3,-5)
        B('slab_spruce',a,1,-6,b,1,-6)
        B(hedge,a+1,1,-7,b-1,1,-7,1)
        B('shroomlight',d*7,2,-4,d*7,3,-4)
        for x in (d*3,d*5):B(beam,x,1,-7,x,5,-7)
        B('stripped_oak',d*2,1,-7,d*2,4,-7)
        B(beam,d*4,1,-6,d*4,5,-6)
        P(bulb,d*4,1,-7)
    S('Arch the entrance','Step the gable in by one block per layer. Keep three blocks of headroom.',-16,14)
    for x in range(-5,6):
        top=9-abs(x)
        for y in range(4,top+1):
            if y>=5 or abs(x)>=2:P(oak,x,y,-7)
        B(beam,x,top,-8,x,top,-6)
        B('slab_spruce',x,top+1,-8,x,top+1,-6)
    B(beam,-3,5,-8,3,5,-8)
    B('glass',-1,6,-7,1,7,-7)
    P('shroomlight',0,8,-7)
    for d in (-1,1):
        B('stonebrick',d*3,1,-8,d*3,2,-8)
        P(bulb,d*3,3,-8)
        P('stair_spruce',d*2,4,-8,20)
    # Finish both wall frames and the entrance before collecting glass.
    S('Fit the windows','Fill the two open windows and the gable. Set the lights behind the glass.',7,15)
    for pos,(chapter,mat,face) in list(s.blocks.items()):
        if chapter in (4,5) and mat in ('glass','shroomlight','lantern_floor','leaves_azalea_flowering'):
            s.blocks[pos]=(len(s.chapters)-1,mat,face)
    S('Glaze the ridge','Cap the wings with spruce. Run a glass skylight down the centre.',28,43)
    B(plank,-10,6,-5,10,6,7)
    B('glass',-2,6,-4,2,6,5)
    for z in (-4,0,5):B(beam,-2,6,z,2,6,z)
    for x in (-3,3):B(beam,x,6,-5,x,6,6)
    S('Wrap it in a meadow','Keep the glass clear and lower the grass one layer at a time towards the edges.',166,58)
    for x in range(-17,18):
        for z in range(-6,15):
            if abs(x)<=5 and z<=-6:continue
            if abs(x)<=2 and -4<=z<=5:continue
            d=hypot(max(abs(x)-10,0),max(z-7,0))
            h=round(7.3-d*1.15+s.rng.uniform(-.45,.45))
            # The roof ends at y=6. Keep every turf block resting on it.
            if d==0:h=7
            if h<0:continue
            if d>0:
                if z<-5:continue
                if h>0:B('stone',x,0,z,x,h-1,z)
            if z==-6 and abs(x)>5:
                B(beam,x,5,z,x,5,z)
                P('slab_spruce',x,6,z)
                continue
            P('dirt_with_grass',x,h,z)
            if s.rng.random()<.13:P(s.rng.choice(['dandelion','poppy','tulip_red','tulip_orange']),x,h+1,z)
    S('Raise a twin chimney','Use stone around the flue. Leave the glass ridge unobstructed.',-18,20)
    # The solid chimney cap kills a grass block beneath it during long takes.
    B('stonebrick',-9,7,2,-7,8,2)
    for x in (-9,-7):
        B('stonebrick',x,6,2,x,10,2)
        P('slab_cobble',x,11,2)
    S('Plant the approach','Frame the garden path with low hedges and two lantern posts.',7,26)
    for d in (-1,1):
        a,b=sorted((d*4,d*11))
        B('dirt_with_grass',a,0,-13,b,0,-9)
        for x in range(a,b+1):
            for z in range(-13,-8):
                if x in (a,b) or z==-13:P(hedge,x,1,z,1)
                elif s.rng.random()<.84:P(s.rng.choice(['tulip_orange','poppy','dandelion']),x,1,z)
        B(stone,d*3,0,-13,d*3,1,-13)
        B('spruce_fence',d*3,2,-13,d*3,3,-13)
        P(bulb,d*3,4,-13)
        for x in (d*12,d*13): B('hay_block',x,0,-7,x,0,-6)
    B(('cobble','stonebrick','mossycobble'),-1,0,-18,1,0,-11)
    # Mark the furnishing rows while the front is still open.
    s.furnishings={2: [(-9,2,1),(-5,2,1)],3: [(6,1,0),(8,1,0)]}
    s.hero=([9,9,-34],[0,4,-2],42,-7)
    s.phone_hero=([3,9,-38],[0,4,-4],66,-4)
    s.poses=[([0,3,-15],[0,4,-5],58,1),([0,3,-3],[0,2.7,6],68,1.2),([-9,12,-25],[0,4,-5],59,6)]
    s.main_steps=len(s.chapters)
    (x,X),(y,Y),_=bounds(s.blocks)
    s.identity=dict(subject=s.title,cover='Hidden Workshop',question='Would you build a smithy or a library under the hill?',width=X-x+1,height=Y-y+1)
    return s
