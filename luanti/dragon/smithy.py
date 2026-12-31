"""An open-front survival forge. Each course is authored in placement order."""
from sculpture import Scene

def forge(seed):
    s=Scene('smithy','Lantern Blacksmith','Can a whole smithy fit on seven by five blocks?','garden',seed)
    s.compact=True
    s.composition='gabled+lantern+smithy'
    s.identity=dict(subject=s.title,cover='Lantern Forge',question='What would you craft here first?',width=11,height=9)
    def step(title,note,eye,aim,tilt=20):
        s.step(title,note,0,tilt,focus=[eye,aim,49,1.55])
    p=s.put
    step('Build the floor','Lay a 7 × 5 floor. Use six logs for the post bases.',[1,10,-5],[0,0,0],64)
    for z in range(2,-3,-1):
        for x in (range(-3,4) if z%2==0 else range(3,-4,-1)):
            p('tree_spruce' if abs(x)==3 and z%2==0 else 'stonebrick' if z==2 else 'wood_oak',x,0,z)
    step('Raise the posts','Stack three logs above each base. Leave the front open.',[6,6,-10],[0,2,0])
    for x in [-3,3]:
        for z in ([2,0,-2] if x<0 else [-2,0,2]):
            for y in range(1,4):p('tree_spruce',x,y,z)
    step('Light the back wall','Keep the glowstone above the central furnace. Frame it with bricks.',[-2,4,-7],[0,1.8,1.7])
    for y in range(1,4):
        for x in (range(-2,3) if y%2 else range(2,-3,-1)):
            p('glowstone' if x==0 and y==2 else 'brick_block' if abs(x)<2 else 'wood_spruce',x,y,2)
    step('Stock the forge','Centre three furnaces. Add a barrel, a crafting table and an anvil.',[2.1,3.6,-6.8],[0,1.4,.2])
    for x,m in enumerate(['barrel_closed','furnace','furnace','furnace','crafting_table']):p(m,x-2,1,1)
    p('lantern_floor',2,2,1)
    p('anvil',-2,1,-1)
    p('barrel_closed',2,1,-1)
    p('lantern_floor',2,2,-1)
    step('Connect the rafters','Bridge the front and back. Step the gables in toward the ridge.',[-4,7,-10],[0,4,0])
    for z in (2,-2):
        for y in (4,5,6):
            for x in range(y-7,8-y):
                p('glass' if y in (5,6) and x==0 else 'wood_oak' if y>4 else 'wood_spruce',x,y,z)
    step('Shape the roof','Run each course from gable to gable. Extend both ends by one.',[7,11,-11],[0,5,0],40)
    for a in range(4,-1,-1):
        for x in ([-a,a] if a else [0]):
            for z in ([2,3,1,0,-1,-2,-3] if x<=0 else [-2,-3,-1,0,1,2,3]):
                p('slab_spruce' if a==0 else 'stair_spruce',x,8-a,z,0 if not a else (1 if x<0 else 3))
    # The top of each gable joins the ridge, after the two window inserts.
    for z in (2,-2):p('wood_oak',0,7,z)
    step('Hang the lanterns','Hang two lanterns under the beam. Light the path on both sides.',[2,4,-11],[0,2,-2])
    for x in (-2,2):p('lantern_ceiling',x,3,-2)
    for x in (-1,0,1):p('slab_cobble',x,0,-3)
    for d in (1,-1):
        x=3*d
        p('cobble',x,0,-3)
        p('spruce_fence',x,1,-3)
        p('lantern_floor',x,2,-3)
        for z in (-2,-1,0,1,2):p('leaves_azalea_flowering',4*d,0,z,1)
        for z in (1,0,-1):p('poppy',5*d,0,z)
    s.hero=[[5,5,-15],[0,3.55,0],43,-4]
    s.phone_hero=[[2,5,-16],[0,3.5,-.6],68,-3]
    s.poses=[([0,2.3,-5.6],[0,1.85,1],65,1.4)]
    s.main_steps=len(s.chapters)
    return s
