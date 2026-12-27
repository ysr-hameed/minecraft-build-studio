"""Detailed hall designs for the constrained planner. Positive depth faces the garden."""
from designs import social

def hall(spec,wall,roof):
    kind=spec['building']
    r=6 if spec['size']=='large' else 5
    n=2*r+1
    stone,oak,cedar,post='stone_bricks','oak_planks','acacia_planks','dark_oak_planks'
    ash,glass,light,hedge='birch_planks','light_blue_stained_glass','sea_lantern','oak_leaves'
    trim,dark,gold='cyan_concrete','black_concrete','gold_block'
    if wall==post:post=stone
    names={'library':'Archive','cafe':'Tea House','station':'Terminus','shrine':'Sanctum',
           'greenhouse':'Winter Garden','cottage':'Lodge','workshop':'Foundry','observatory':'Star Hall'}
    title=spec['roof'].title()+' '+names[kind]
    steps=[]
    def b(mat,x,y,z,w=1,h=1,d=1):return [mat,x,y,z,w,h,d]
    def step(phase,tip,*ops):
        steps.append(dict(phase=phase,guide=tip,view='observer',side=0,ops=ops))
    def ring(mat,x,y,z,w,d):
        return [b(mat,x,y,z+d-1,w),*[b(mat,x+w-1,y,j) for j in range(z+d-2,z-1,-1)],
                *[b(mat,i,y,z) for i in range(x+w-2,x-1,-1)],b(mat,x,y,z+1,1,1,d-2)]
    step('foundation',f'Mark the {n} × 9 hall from the front left.',*ring(stone,-r,0,-4,n,9))
    step('foundation',f'Fill {n-2} × 7 between the stone borders.',b(oak,1-r,0,-3,n-2,1,7))
    # An attached five-wide side room with its own entrance from the main hall.
    step('foundation','Extend the left side by 5 × 7, one block back from the front.',
         *ring(stone,-r-5,0,-3,5,7),b(ash,-r-4,0,-2,3,1,5))
    step('shell','Build posts 5 blocks high at each corner and on both sides of the door.',
         *[b(post,x,1,z,1,5) for x,z in [(-r,-4),(r,-4),(r,4),(2,4),(-2,4),(-r,4)]])
    step('shell','Lay two rows below the back windows. Add a post in the middle.',
         b(wall,1-r,1,-4,n-2,2),b(post,0,3,-4,1,3))
    step('shell','Fill both back windows with glass on levels 3 to 5.',
         *[b(glass,x,3,-4,r-1,3) for x in (1-r,1)])
    step('shell','Build the right wall. Add a window 3 blocks wide in the middle.',
         b(wall,r,1,-3,1,1,7),*[b(wall,r,2,z,1,4,2) for z in (-3,2)],b(glass,r,2,-1,1,4,3))
    step('shell','Leave a gap 3 blocks wide to the left room. Add a beam at level 5.',
         *[b(wall,-r,1,z,1,5,2) for z in (-3,2)],b(post,-r,5,-1,1,1,3))
    for x,side in ((1-r,'left'),(3,'right')):
        step('shell',f'Build the {side} window 3 blocks high. Add a row above and below it.',
             b(wall,x,1,4,r-3),b(glass,x,2,4,r-3,3),b(wall,x,5,4,r-3))
    step('shell','Build the arch above the door. Leave a gap 3 blocks wide below level 4.',
         b(cedar,-1,4,4),b(cedar,1,4,4),b(roof,-1,5,4,3),b(light,0,4,4))
    step('shell','Put four posts at the corners of the 5 × 7 room on the left.',
         *[b(post,x,1,z,1,4) for z in (-3,3) for x in (-r-5,-r-1)])
    step('shell','Add one row of blocks and three rows of glass to each outside wall.',
         *[b(wall,-r-4,1,z,3) for z in (-3,3)],b(wall,-r-5,1,-2,1,1,5),
         *[b(glass,-r-4,2,z,3,3) for z in (-3,3)],b(glass,-r-5,2,-2,1,3,5))
    use={'library':'bookshelf','cafe':'birch_planks','workshop':'iron_block','greenhouse':hedge,
         'shrine':gold,'station':cedar,'observatory':'bookshelf','cottage':'bookshelf'}[kind]
    tip={'library':'shelves','cafe':'serving counter','workshop':'tool bench','greenhouse':'seed beds',
         'shrine':'offering table','station':'ticket desk','observatory':'charts shelf','cottage':'bookcase'}[kind]
    step('shell',f'Put the {tip} along the back wall. Add a lamp at each end.',
         b(use,-3,1,-3,7,3 if kind in ('library','observatory') else 1),
         *[b(light,x,1,-3) for x in (-4,4)])
    if kind=='cottage':
        step('shell','Make a double bed in the room on the left. Put the pillows against the back.',
             b('white_wool',-r-4,1,-2,2),b('blue_wool',-r-4,1,-1,2,1,2))
    else:
        step('shell','Put a desk, a lamp and a seat in the side room.',
             b(post,-r-4,1,-1,1,1,3),b(light,-r-4,2,-1),b(trim,-r-2,1,0))
    if kind=='greenhouse':
        step('shell','Space two planted beds along the aisle. Alternate light and dark leaves.',
             *[b(m,x,1,z) for x in (-3,3) for z,m in enumerate([hedge,'birch_leaves',hedge,'birch_leaves'],-1)])
    elif kind=='shrine':
        step('shell','Frame a sun disc with twin vertical rows of lights.',
             *[b(light,x,2,-3,1,3) for x in (-2,2)],b(gold,-1,3,-3,3))
    else:
        step('shell','Set two benches along the main aisle. Leave the centre open.',
             *[b(cedar,x,1,0,1,1,3) for x in (-3,3)])
    step('upper','Join the walls with beams at level 6. Keep the middle open.',
         *ring(post,-r,6,-4,n,9))
    step('upper','Lay a roof deck across the side room, 5 wide by 7 deep.',
         b(cedar,-r-5,5,-3,5,1,7))
    if kind in ('library','station','workshop'):
        # Visible clock, illuminated dial and offset cap.
        step('upper','Raise a 5 × 5 clock tower. Repeat the hollow ring four times.',
             *[op for y in range(6,10) for op in ring(wall,-r-5,y,-2,5,5)])
        step('upper','Add lights for the clock face. Set the hands to three o’clock.',
             *[op for y in range(10,13) for op in ring(wall,-r-5,y,-2,5,5)],
             b(light,-r-4,10,2,3,3),b(dark,-r-3,11,2,2),b(dark,-r-3,12,2))
        step('upper','Extend the roof one block past each wall. Add a gold tip.',
             b(roof,-r-6,13,-3,7,1,7),b(roof,-r-5,14,-2,5,1,5),b(trim,-r-4,15,-1,3,1,3),b(gold,-r-3,16,0,1,2))
    elif kind=='observatory':
        step('upper','Raise a telescope on the side deck. Step its barrel up toward the west.',
             b(gold,-r-3,6,0,1,2),b(dark,-r-4,8,0,3),b(gold,-r-4,9,0),b(dark,-r-6,9,0,2),b(glass,-r-6,10,0))
    else:
        step('upper','Add a glass railing around the terrace. Put a lamp on one corner.',
             *ring(glass,-r-5,6,-3,5,7),b(light,-r-5,7,3))
    if kind in ('greenhouse','observatory'):
        for i in range(4):
            w=n-2*i
            d=9-2*i
            step('roof',f'Move the dome in one block. Make the outer ring {w} × {d}.',
                 *ring(roof,-r+i,7+i,-4+i,w,d),b(glass,1-r+i,7+i,-3+i,w-2,1,d-2))
        step('roof','Put the beacon on a base 3 blocks wide in the middle of the skylight.',b(roof,-1,11,0,3),b(light,0,12,0))
    else:
        # Open gable, visible ridge and centre glazing. No bulk-filled roof.
        for k in range(4,0,-1):
            y=11-k
            step('roof',f'Build both sides of the roof at level {y}. Add glass at each end.',
                 *[b(roof,-r,y,z,n) for z in (-k,k)],
                 *[b(wall,x,y,1-k,1,1,2*k-1) for x in (-r,r)],
                 *[b(glass,x,y,0) for x in (-r,r)],*[b(post,x,y,z) for z in (-k,k) for x in (-r,r)],
                 *[b(roof,-r+1,y,z,n-2) for z in (-k+1,k-1)])
        step('roof',f'Lay {n} blocks along the ridge. Put gold on both ends.',
             b(roof,-r,11,0,n),*[b(gold,x,12,0) for x in (-r,r)])
    step('exterior','Build a porch 5 blocks wide in front of the door.',
         b(ash,-2,0,5,5,1,3),*[b(post,x,1,7,1,4) for x in (-2,2)])
    step('exterior','Add a 5 × 3 roof over the porch. Hang two lamps.',
         b(roof,-2,5,5,5,1,3),*[b(light,x,4,6) for x in (-2,2)])
    if kind=='station':
        step('exterior','Build a platform across the front. Add a stripe along the long edge.',
             b(stone,-r-5,0,8,2*r+6,1,2),b(gold,-r-5,0,10,2*r+6))
    else:
        step('exterior','Lay three rows of light wood from the porch to the garden.',b(ash,-1,0,8,3,1,3))
    step('exterior','Build a stone lamp on each side of the path. Put a dark block on top.',
         *[b(stone,x,0,6,1,2) for x in (-4,4)],*[b(light,x,2,6) for x in (-4,4)],
         *[b(dark,x,3,6) for x in (-4,4)])
    if spec['yard']=='garden':
        step('exterior','Plant two low hedges. Leave the path to the door clear.',
             *[b(hedge,x,0,7,1,1,1 if kind=='station' else 4) for x in (-5,5)],
             *[b(hedge,x,0,7,2) for x in (-4,3)])
    if spec['yard']=='pool':
        step('exterior','Build a 9 × 5 pool rim one block beyond the path.',*ring(stone,-4,0,12,9,5))
        step('water','Pour water along two sides of the 7 × 3 pool. Start at a corner.',b('water_bucket',-3,0,13,7,1,3))
    return dict(title=title,chapters=steps,social=social(title))
