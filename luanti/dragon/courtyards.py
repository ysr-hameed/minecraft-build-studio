"""Grounded architecture for the live rotation. All wings are built from their own footings."""
from sculpture import Scene,bounds
from random import Random

# Title, plan type, height of the eaves, posts, infill, roof, window, interior.
DESIGNS={
    'archive':('Oak Reading Hall','court',6,'tree_spruce','wood_oak','wood_dark_oak','glass','bookshelf'),
    'watchtower':('Copper Watchtower','spire',9,'stonebrick','deepslate_bricks','mcl_copper:block_cut_preserved','glass_orange','barrel_closed'),
    'conservatory':('Courtyard Garden Hall','garden',6,'stonebrick','quartz_smooth','glass_cyan','glass','leaves_azalea_flowering'),
    'inn':('Mountain Tavern','court',5,'wood_dark_oak','brick_block','deepslate_tiles','glass_orange','barrel_closed'),
    'workshop':('Brick Foundry','twin',5,'brick_block','deepslate_bricks','mcl_copper:block_cut_preserved','glass_orange','furnace'),
    'shrine':('Sun Shrine','spire',5,'quartz_smooth','sandstonesmooth','goldblock','glass_orange','shroomlight'),
    'fortress':('Nether Watch Fort','twin',7,'blackstone','red_nether_brick','nether_brick','glass_orange','shroomlight'),
    'castle':('Twin Keep Castle','twin',8,'deepslate_bricks','stonebrick','deepslate_tiles','glass','barrel_closed'),
    'tower':('Wizard Library Tower','spire',10,'tree_spruce','stonebrick','prismarine_dark','glass_cyan','bookshelf'),
    'pavilion':('Cherry Garden Pavilion','court',5,'stripped_oak','wood_oak','wood_dark_oak','glass','bookshelf'),
    'temple':('Lantern Temple','court',7,'red_nether_brick','quartz_smooth','prismarine_dark','glass_orange','shroomlight'),
    'gatehouse':('Medieval Fortress Gate','twin',6,'stonebrick','wood_spruce','wood_dark_oak','glass','crafting_table'),
    'dome':('Glasshouse Conservatory','garden',5,'tree_spruce','wood_oak','glass','glass','leaves_azalea_flowering'),
    'pagoda':('Mountain Tea House','spire',6,'wood_dark_oak','wood_oak','red_nether_brick','glass','barrel_closed'),
}
ALIASES={'house':'pagoda','villa':'pavilion','watchtower':'tower','greenhouse':'dome','library':'tower',
         'garden':'pavilion','lodge':'pagoda','chalet':'pagoda','cottage':'pagoda','inn':'pagoda'}


def site(kind,seed):
    title,shape,h,post,wall,roof,pane,furniture=DESIGNS[kind]
    rng=Random(seed)
    r=rng.choice((3,4)) if shape=='twin' else rng.choice((5,6,7))
    d=rng.choice((4,5,6)) if shape!='garden' else 8
    gap=rng.choice((3,4,5))
    wings=[-gap-r,gap+r] if shape=='twin' else [0]
    method={'twin':'Join two matching towers with a walk-through arch.',
            'court':'Build a deep porch under a wide, stepped roof.',
            'spire':'Turn a square roof into a lantern spire.',
            'garden':'Use a timber grid to hold a greenhouse roof.'}[shape]
    s=Scene(kind,title,method,'garden',seed)
    def stage(title,note,angle,tilt):
        s.step(title,note,angle,tilt)
        if len(wings)==2:s.chapters[-1]['pass_axis']=0
    stage('Measure the stone base',f'Make each floor {2*r+1} wide and {2*d+1} deep.'+
          (f' Leave {2*gap-1} blocks between towers.' if len(wings)==2 else ' Centre the entrance.'),0,69)
    for c in wings:s.box('stonebrick',c-r,0,-d,c+r,0,d)
    stage('Anchor the timber bays' if 'wood' in post or 'oak' in post or 'tree' in post else 'Raise the corner piers',
          f'Stack each post {h} high. Leave three blocks between the door posts.',22,42)
    for c in wings:
        for a in (-r,-2,2,r):
            for z in (-d,d):s.box(post,c+a,1,z,c+a,h,z)
        for a in (-r,r):s.box(post,c+a,1,0,c+a,h,0)
    panes=[]
    for side,angle in [('front',0),('back',180),('left',-90),('right',90)]:
        opening='Keep the door three wide and three high.' if side=='front' else f'Raise a {wall.replace("_"," ")} sill under the windows.'
        s.step('Frame the '+side+' wall',opening+f' Join the posts at layer {h}.',angle,27)
        for c in wings:
            for k in range(1-r,r) if side in ('front','back') else range(1-d,d):
                x,z={'front':(c+k,-d),'back':(c+k,d),'left':(c-r,k),'right':(c+r,k)}[side]
                if (x,1,z) in s.blocks:continue
                for y in range(1,h+1):
                    if side=='front' and abs(k)<2 and y<=3:continue
                    if y in (1,h) or (shape!='garden' and (y%4==0 or abs(k)%3==0)):
                        s.put(wall,x,y,z)
                    else:panes.append((x,y,z))
    for axis in (0,2):
        s.step('Glaze the '+('sides' if axis==0 else 'ends'),'Work up from each sill. Only fill the openings above the first row.',90 if axis==0 else 180,18)
        s.chapters[-1]['pass_axis']=axis
        for x,y,z in panes:
            if (abs(z)==d)==(axis==2):s.put(pane,x,y,z)
    supplies={'barrel_closed':'barrels','bookshelf':'bookshelves','crafting_table':'crafting tables','furnace':'furnaces',
              'shroomlight':'shroomlights','leaves_azalea_flowering':'flowering hedges'}
    stage('Fit out the interior',f'Line both sides with {supplies[furniture]}. Light the back corners and keep the aisle clear.',0,73)
    for c in wings:
        for a in (-1,1):
            x=c+(r-1)*a
            s.box(furniture,x,1,-d+2,x,1,d-1,1 if furniture.startswith('leaves_') else 0)
            s.put('lantern_floor',x,2,d-1)
    if shape=='twin':
        s.step('Join the towers',f'Bridge the gap at layer {h}. Step the arch in from each wall.',9,30)
        s.box(post,-gap+1,h,-2,gap-1,h,2)
        for a in (-1,1):
            for i in range(1,gap):
                s.box(post,(gap-i)*a,h-gap+i,-2,(gap-i)*a,h-1,2)
        s.box('spruce_fence',-gap+1,h+1,-2,gap-1,h+1,-2)
    if shape=='court':
        s.step('Shelter the entrance','Bring a porch three blocks forward. Support its front corners before adding the canopy.',-14,33)
        s.box('wood_spruce',-r,0,-d-3,r,0,-d-1)
        for x in (-r,r):s.box(post,x,1,-d-3,x,h-1,-d-3)
        s.box(wall,-r,h,-d-3,r,h,-d-1)
    if shape=='garden':
        s.step('Plant a central bed','Border the planting bed with a low stone kerb and leave a path on either side.',11,65)
        for a in (-2,2):s.box('slab_cobble',a,1,-d+3,a,1,d-3)
        s.box('moss',-1,1,-d+3,1,1,d-3)
        s.box(furniture,0,2,-d+3,0,2,d-3,1)
    if kind=='castle':
        s.step('Crown both sentry walks','Stand pairs of merlons above the arch. Leave a single gap between them.',19,33)
        for x in range(-gap+1,gap,2):s.put('stonebrick',x,h+1,2)
    if kind=='temple':
        s.step('Hang the procession lights','Leave the central stairs clear and space the lamps two blocks apart.',2,22)
        for x in (-4,-2,2,4):s.put('lantern_ceiling',x,h-1,-d-2)
    if kind=='tower':
        s.step('Add the reading gallery','Carry a six-block shelf up both sides and set a light at each end.',22,69)
        for x in (-r+1,r-1):s.box('bookshelf',x,2,-d+2,x,3,d-2)
    stage('Run the eaves','Join the upper corners, then extend the roof one block past each wall.',20,57)
    for c in wings:
        for x in range(c-r-1,c+r+2):
            for z in range(-d-1,d+2):
                if shape!='garden' or abs(x-c)%3==0 or abs(z)==d+1:
                    s.put(post,x,h+1,z)
                else:s.put(pane,x,h+1,z)
    stage('Step the roof inward','Start one block in from each edge. Repeat the setback at every level.',-25,42)
    layers=min(r,d) if shape!='twin' else 2
    for c in wings:
        for k in range(layers):
            a,b=r-k,d-k
            for x in range(-a,a+1):
                for z in range(-b,b+1):
                    if max(abs(x)-a,abs(z)-b)>=-1 or k==layers-1:s.put(roof,c+x,h+2+k,z)
    note='Stand a short lamp post on each tower corner.' if shape=='twin' else 'Centre a light under a 3 × 3 cap. Leave a lip on all four sides.'
    stage('Light the skyline',note,-14,20)
    y=h+2+layers
    for c in wings:
        if shape=='twin':
            for a in (-1,1):
                for b in (-1,1):
                    s.put(post,c+a*(r-1),y,b*(d-1))
                    s.put('lantern_floor',c+a*(r-1),y+1,b*(d-1))
        else:
            s.box('shroomlight',c,y,0,c,y+1,0)
            s.box(post,c-1,y+2,-1,c+1,y+2,1)
            if shape=='spire':s.box('spruce_fence',c,y+3,0,c,y+6,0)
    s.step('Set out the entrance path','Bring the three-wide path to the door. Put a lamp on each side of the approach.',7,47)
    for c in wings:
        end=-d-(4 if shape=='court' else 1)
        s.box('cobble',c-1,0,-d-9,c+1,0,end)
        for a in (-3,3):
            s.box(post,c+a,0,-d-8,c+a,1,-d-8)
            s.put('lantern_floor',c+a,2,-d-8)
            s.box('leaves_azalea_flowering',c+a,0,-d-7,c+a,0,-d-4,1)
    # Vary the building profile, rather than relying on palette changes.
    if shape=='court':
        s.step('Project the gable','Build a triangular face over the porch. Narrow it one block on each side per layer.',-18,22)
        for j in range(5):
            s.box(wall,-4+j,h+1+j,-d-3,4-j,h+1+j,-d-3)
        for a in (-4,4):
            s.box(post,a,1,-d-3,a,h-1,-d-3)
        s.step('Trace the bargeboards','Follow both slopes with dark trim. Set a glowing diamond above the entrance.',6,17)
        for a in (-1,1):
            for j in range(5):
                x=a*(4-j)
                s.box('wood_dark_oak',x,h+1+j,-d-4,x+a,h+1+j,-d-4)
        for x,j in ((0,2),(-1,2),(1,2),(0,1),(0,3)):
            s.put('shroomlight',x,h+1+j,-d-4)
    elif shape=='twin':
        s.step('Buttress the outer corners','Start two blocks out at the foot. Step the buttresses back beneath the eaves.',-19,25)
        for c in wings:
            for a in (-r,r):
                s.box('deepslate_bricks',c+a,0,-d-1,c+a,h,-d-1)
                s.box('stonebrick',c+a,0,-d-2,c+a,2,-d-2)
        s.step('Hoist the colours','Bridge the battlements with a hanging crest. Leave the gateway below open.',5,13)
        badge='concrete_red' if kind!='fortress' else 'concrete_purple'
        s.box(badge,-1,h,-3,1,h+3,-3)
        s.put(badge,0,h-1,-3)
        s.put('goldblock',0,h+2,-4)
        for x in (-2,2):
            s.box(post,x,h,-3,x,h+4,-3)
            s.put('lantern_floor',x,h+5,-3)
    elif shape=='spire':
        s.step('Build the side tower','Attach a five-wide hollow tower to the right wall. Leave the front open at ground level.',26,35)
        from landmarks import rim,spire
        c=r+3
        for j in range(h+4):
            rim(s,post,c,-2,2,2,j)
            if 1<=j<=3:s.put(None,c,j,-4)
        s.step('Crown the annex','Set a seven-wide pointed cap over the annex. Turn the path into the small doorway.',26,25)
        spire(s,c,-2,h+4,3,roof,'goldblock')
        s.box('cobble',c,0,-d-6,c,0,-5)
        s.box('cobble',4,0,-d-6,c-1,0,-d-6)
    else:
        s.step('Install the garden ribs','Frame the greenhouse with three pairs of raised ribs. Follow the slope for two steps.',29,33)
        for z in (-d+1,0,d-1):
            for side in (-1,1):
                x=(r+2)*side
                s.box(post,x,0,z,x,h+2,z)
                s.box(post,x-side,h+2,z,x-side,h+3,z)
                s.box(post,x-2*side,h+3,z,x-2*side,h+4,z)
        s.step('Plant the outer beds','Fan out the two side gardens. Mark both ends with stone and lamps.',-22,43)
        for a in (-1,1):
            s.box('moss',a*(r+3),0,-d,a*(r+5),0,d)
            s.box('leaves_azalea_flowering',a*(r+4),1,-d+1,a*(r+4),1,d-1,1)
            for z in (-d,d):
                s.put('stonebrick',a*(r+4),1,z)
                s.put('lantern_floor',a*(r+4),2,z)
    (x,X),(y,Y),(z,Z)=bounds(s.blocks)
    s.composition='+'.join(sorted((kind,shape,'lantern')))
    s.identity=dict(subject=title,cover=title,question='What would you put inside?',width=X-x+1,
                    height=Y-y+1,focus='lantern',signals=[])
    from director import lens
    s.hero=lens(list(s.blocks),-21 if shape=='twin' else 24,16)
    s.poses=[([wings[0]+1,2.2,-d-4],[wings[0],2,0],55,-1)]
    return s


def extension(kind,feature,seed):
    """Compose an occupied main building, a connecting path and a separate wing."""
    s=site(kind,seed)
    title,_,_,timber,_,_,_,_=DESIGNS[kind]
    names={'reading':'Reading Room','smithy':'Forge','garden':'Rose Garden',
           'lookout':'Lookout','storage':'Storehouse','market':'Market'}
    r=s.rng.choice((3,4,5))
    d=s.rng.choice((3,4))
    height={'reading':5,'smithy':4,'garden':3,'lookout':8,'storage':6,'market':4}[feature]
    right=max(x for x,y,z in s.blocks)
    x=right+r+s.rng.randint(4,9)
    z=-s.rng.randint(3,7)
    start=max(a for a,y,b in s.blocks if y==0 and b==min(q[2] for q in s.blocks))
    door=z-d-2
    s.step('Turn off the main path',f'Turn right at the gate. Count {x-start} blocks to the centre of the new wing.',4,64)
    gate=min(b for a,y,b in s.blocks)
    s.box('cobble',start+1,0,gate,x,0,gate)
    s.box('cobble',x,0,gate,x,0,door+1)
    s.step('Outline the '+names[feature].lower(),f'Lay a {2*r+1} × {2*d+1} floor with its entrance facing the path.',-14,68)
    s.box('stonebrick',x-r,0,z-d,x+r,0,z+d)
    s.step('Frame the four corners',f'Raise {height} blocks at each corner. Join the tops along the two short edges.',19,27)
    for a in (x-r,x+r):
        for b in (z-d,z+d):s.box(timber,a,1,b,a,height,b)
        s.box(timber,a,height,z-d,a,height,z+d)
    if feature in ('market','garden'):
        s.step('Make a striped canopy','Lay the two end stripes first. Alternate colours along the span.',-9,54)
        for b in range(z-d-1,z+d+2):
            s.box('concrete_red' if b%2 else 'quartz_smooth',x-r-1,height+1,b,x+r+1,height+1,b)
    else:
        s.step('Screen the back wall','Close the rear between the uprights. Keep both sides open for daylight.',165,20)
        s.box('wood_spruce',x-r+1,1,z+d,x+r-1,height,z+d)
    s.step('Fit the '+names[feature].lower(),'Keep two blocks clear at the entrance. Build along the back and both sides.',4,48)
    mat={'reading':'bookshelf','market':'barrel_closed','garden':'leaves_azalea_flowering',
         'lookout':'spruce_fence','storage':'barrel_closed','smithy':'furnace'}[feature]
    for a in range(-r+1,r):
        s.box(mat,x+a,1,z+d-1,x+a,2 if feature in ('storage','reading') else 1,z+d-1,1 if feature=='garden' else 0)
    for a in (x-r+1,x+r-1):
        s.box(mat,a,1,z-d+1,a,1,z+d-2,1 if feature=='garden' else 0)
    if feature not in ('market','garden'):
        s.step('Set a stepped cap',f'Overhang the {2*r+1}-block face. Reduce the next two courses on all four sides.',25,45)
        for j in range(3):
            s.box('deepslate_tiles',x-r-1+j,height+1+j,z-d-1+j,x+r+1-j,height+1+j,z+d+1-j)
    s.step('Mark the outer gate',f'Hang the lamps one block apart from the posts of the {names[feature].lower()}.',5,24)
    for a in (x-r,x+r):s.put('lantern_ceiling',a,height-1,z-d+1)
    from director import lens
    s.hero=lens(list(s.blocks),19,19)
    s.title=f'{title} with {names[feature]}'
    s.composition='+'.join(sorted((kind,feature,'arcade')))
    s.identity.update(width=max(q[0] for q in s.blocks)-min(q[0] for q in s.blocks)+1,
                      height=max(q[1] for q in s.blocks)+1,subject=s.title)
    return s
