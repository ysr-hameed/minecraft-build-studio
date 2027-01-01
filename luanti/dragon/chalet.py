"""An accessible spruce chalet. Front is negative Z, the deck faces the camera."""
from sculpture import Scene, bounds
from collections import Counter
from itertools import product

LOG='tree_spruce'
OAK='wood_oak'
DECK='wood_spruce'
STONE='stonebrick'
STAIR='stair_deepslate_tiles'
POSTS=(-5,-2,2,5)


def shell(s):
    s.step('Mark the stone outline','Make an 11 × 10 rectangle. Count both corners on every side.',0,71)
    for x in range(-5,6):
        for z in range(-4,6):
            if abs(x)==5 or z in (-4,5):
                s.put(STONE,x,0,z)
    s.step('Lay the oak floor','Fill the middle with nine rows of eight planks. Face the long front edge.',0,64)
    s.box(OAK,-4,0,-3,4,0,4)
    s.step('Stand the spruce posts','Stack four logs per post. Leave gaps of 2, 3 and 2 across the front.',-23,40)
    for x,z in product(POSTS,(-4,5)):
        s.box(LOG,x,1,z,x,4,z)
    for x in (-5,5):
        s.box(LOG,x,1,0,x,4,0)
    s.step('Leave a front entrance','Leave a three-wide opening. Keep a 2 × 2 window on each side.',0,16)
    for y in range(1,5):
        for x in (-4,-3,3,4):
            if y in (1,4):s.put(OAK,x,y,-4)
    s.box(DECK,-1,4,-4,1,4,-4)
    s.step('Frame the rear windows','Connect the rear posts at the sill and lintel. Keep the centre window three wide.',176,19)
    for x in (-4,-3,-1,0,1,3,4):
        for y in (1,4):s.put(OAK,x,y,5)
    for x,side in [(-5,'left'),(5,'right')]:
        s.step('Build the '+side+' wall','Run the sill and top row between the logs. Keep the two middle rows open.',x*18,24)
        for z in (-3,-2,-1,1,2,3,4):
            for y in (1,4):s.put(OAK,x,y,z)
        for y in (1,2,3,4):s.put(OAK,x,y,4)
    s.step('Glaze the side walls','Fill four 3 × 2 openings. Leave the doorway clear.',90,29)
    for x in (5,-5):
        for z in (-3,-2,-1,1,2,3):
            s.box('glass',x,2,z,x,3,z)
    s.step('Fit the end windows','Fill two windows beside the entrance, then three at the back.',180,24)
    for z in (5,-4):
        for x in (-4,-3,-1,0,1,3,4):
            if z==5 or abs(x)>2:s.box('glass',x,2,z,x,3,z)


def loft(s):
    s.step('Climb to the loft','Start two blocks in from the left wall. Rise one block at a time towards the back.',-35,66)
    for k in range(5):
        if k:s.box(DECK,-3,1,k-1,-3,k,k-1)
        s.put('stair_spruce',-3,k+1,k-1)
    s.step('Make the workbench corner','Group the barrels under the right window. Set a lantern over the worktop.',-15,72)
    s.box('barrel_closed',4,1,-2,4,1,0)
    s.box('furnace',4,1,1,4,1,2,3)
    s.put('crafting_table',4,1,3)
    s.put('lantern_floor',4,2,0)
    s.box('bookshelf',0,1,4,2,1,4)
    s.put('lantern_floor',1,2,4)
    s.step('Extend the balcony','Build two stone feet two high. Add three logs and join back to the porch.',19,28)
    for x in (-3,3):
        s.box(STONE,x,0,-7,x,1,-7)
        s.box(LOG,x,2,-7,x,4,-7)
        s.box(DECK,x,5,-7,x,5,-4)
    s.step('Bridge over the ground floor','Leave four spaces over the stairs. Extend to the balcony posts and raise the side sills.',-6,72)
    for x,z in product(range(-5,6),range(-7,6)):
        if z< -4 and abs(x)>3:continue
        if x==-3 and 0<=z<=3:continue
        if (x,5,z) not in s.blocks:s.put(DECK,x,5,z)
    for x in (-5,5):s.box(DECK,x,6,-3,x,6,4)
    s.step('Trim the balcony edge','Stop the rail at both walls. Set the lights on the corner posts.',6,19)
    for x in (-3,3):
        s.box('spruce_fence',x,6,-7,x,6,-5)
        s.put('lantern_floor',x,7,-7)
    s.box('spruce_fence',-2,6,-7,2,6,-7)
    s.step('Furnish the loft','Leave the landing open. Tuck shelves under the high part of the roof.',-12,64)
    s.box('bookshelf',2,6,0,2,7,3)
    s.box('barrel_closed',-2,6,-2,-2,6,-1)
    s.put('lantern_floor',-2,7,-2)
    s.put('lantern_floor',2,8,2)
    s.box('red_carpet',0,6,-2,0,6,2)


def envelope(s):
    for z,side in [(5,'rear'),(-4,'front')]:
        s.step('Shape the '+side+' gable','Step both edges in by one per row. '+('Keep a tall centre light.' if z==5 else 'Leave a three-wide balcony exit.'),180 if z==5 else 0,12)
        for y in range(6,12):
            for x in range(y-11,12-y):
                edge=abs(x)==11-y
                if (edge or abs(x)==2) and y<10:s.put(LOG,x,y,z)
                elif y==6 and (z==5 or abs(x)>1):s.put(LOG,x,y,z)
                elif y==8 and abs(x)<2:s.put(DECK,x,y,z)

    s.step('Fit the gable glass','Glaze the front sidelights and rear triangle. Keep the balcony exit open.',180,15)
    for z in (5,-4):
        for y in range(7,11):
            for x in range(y-11,12-y):
                if (x,y,z) not in s.blocks and (z==5 or abs(x)>1 or y>=9):s.put('glass',x,y,z)

    # Each roof run starts against a gable, with the two projecting ends added last.
    for sign,side in [(-1,'left'),(1,'right')]:
        s.step('Tile the '+side+' roof slope','Set the low stair edge outwards. Move in one and up one for every new row.',sign*74,37)
        if sign<0:
            for z in (5,-4):s.put(LOG,0,11,z)
        for a in range(6,0,-1):
            for z in range(-5,7):
                if sign==1 and a==6 and z in (1,2):continue
                s.put(STAIR,sign*a,12-a,z,1 if sign<0 else 3)
    s.step('Cap the ridge and eaves','Join the peaks with spruce. Extend both gables two blocks beyond the walls.',29,37)
    s.box(DECK,0,12,-6,0,12,7)
    for z in (-6,7):
        for a in range(6,0,-1):
            for sign in (-1,1):
                s.put('stair_spruce',sign*a,12-a,z,1 if sign<0 else 3)
    s.box('slab_spruce',0,13,-6,0,13,7)
    s.step('Build the stone chimney','Fill the gap in the right eave. Run two brick columns up past the roof and add a lip.',67,19)
    s.box('brick_block',6,0,1,6,10,2)
    s.box('slab_stonebrick',6,11,0,6,11,3)


def garden(s):
    s.step('Light the porch','Hang lanterns under the balcony. Plant flowering hedges below both windows.',-10,21)
    for x in (-2,2):s.put('lantern_ceiling',x,4,-6)
    for x in (-5,5):
        s.put(DECK,x,5,-5)
        s.put('lantern_ceiling',x,4,-5)
        s.box('leaves_azalea_flowering',x,1,-5,x,1,-5,1)
    for x in (-5,-4,-3,3,4,5):
        s.put('leaves_azalea_flowering',x,0,-5,1)
        s.put('leaves_azalea_flowering',x,0,-6,1)
    s.step('Lead the path home','Lay a three-wide path. Mark the gate with matching lantern posts.',12,44)
    s.box('cobble',-1,0,-11,1,0,-5)
    s.box('stair_stonebrick',-1,0,-12,1,0,-12)
    for x in (-3,3):
        s.put(STONE,x,0,-10)
        s.put('spruce_fence',x,1,-10)
        s.put('lantern_floor',x,2,-10)
        for z in (-9,-8):
            s.put('poppy',x,0,z)


def verify(s):
    # Verify the full walk from the gate up all five treads and out to the deck.
    path=[(0,0,z) for z in range(-12,-1)]
    path += [(x,0,-2) for x in (-1,-2,-3)]
    path += [(-3,i+1,i-1) for i in range(5)]
    path += [(x,5,4) for x in range(-3,1)]+[(0,5,z) for z in range(3,-7,-1)]
    for x,y,z in path:
        if (x,y,z) not in s.blocks:raise ValueError('Missing landing')
        for h in (1,2,3) if x==-3 else (1,2):
            if s.blocks.get((x,y+h,z),(0,'air'))[1] not in ('air','red_carpet'):
                raise ValueError(f'Blocked route at {x,y,z}')
    counts=Counter(m for _,m,_ in s.blocks.values())
    if counts[STAIR]!=142 or counts['stair_spruce']!=29 or counts['glass']!=65:
        raise ValueError(f'Check gables, stairs and glazing {counts}')
    return len(path)


def chalet(seed=1701):
    s=Scene('chalet','Cozy Spruce House with a Balcony','Build a glass loft above a lantern-lit porch.','garden',seed)
    s.composition='balcony+chalet+loft'
    shell(s)
    loft(s)
    envelope(s)
    garden(s)
    # Separate cameras and work runs for opposite faces of the same material.
    for i,axis in [(8,0),(9,2),(18,2)]:
        s.chapters[i-1]['pass_axis']=axis
    s.chapters[20]['detail']='eaves'
    s.chapters[21]['detail']='chimney'
    s.chapters[22]['detail']='porch'
    verify(s)
    (x,X),(y,Y),(z,Z)=bounds(s.blocks)
    s.identity=dict(subject='Spruce Survival House',cover='Spruce Loft',width=X-x+1,height=Y-y+1,
                    question='Would you turn the loft into a bedroom or an enchanting room?')
    s.hero=[[13,8,-26],[0,5,-1.3],47,-2]
    s.phone_hero=[[6.5,8,-25],[0,5.9,-1],65,-1.2]
    s.poses=[([.5,7.4,2],[.2,7.25,-5],73,1.3),([0,2.3,-9],[0,2,-2],56,-2),
             ([-14,10,23],[0,6,.5],45,3)]
    return s
