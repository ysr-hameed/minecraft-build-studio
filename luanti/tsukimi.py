"""Moonrise Inn, a lantern tower above a mountain tea room."""
from designs import social

def inn():
    steps=[]
    rock,tile,red,post='stone_bricks','black_concrete','red_concrete','dark_oak_planks'
    ash,pine,paper,glass='birch_planks','spruce_planks','white_concrete','light_blue_stained_glass'
    brass,light,jade='gold_block','sea_lantern','cyan_concrete'
    def b(m,x,y,z,w=1,h=1,d=1):return [m,x,y,z,w,h,d]
    def step(phase,guide,*ops):
        steps.append(dict(phase=phase,guide=guide,ops=ops,side=0,view='observer'))
    def rim(m,x,y,z,w,d):
        return [b(m,x,y,z+d-1,w),*[b(m,x+w-1,y,t) for t in range(z+d-2,z-1,-1)],
                *[b(m,i,y,z) for i in range(x+w-2,x-1,-1)],b(m,x,y,z+1,1,1,d-2)]
    # Two extra rows along the front make a deep veranda.
    step('foundation','Trace a 15 × 11 stone border. Start at the front left.',*rim(rock,-7,0,-5,15,11))
    step('foundation','Fill the 13 × 9 centre in rows, turning at each edge.',b(pine,-6,0,-4,13,1,9))
    for z,side in [(-4,'back'),(3,'front')]:
        step('shell',f'Raise six posts on the {side} line, 4 blocks tall. Leave a 3-wide centre.',
             *[b(red,x,1,z,1,4) for x in (-6,-4,-2,2,4,6)])
    step('shell','Run dark sills between posts. Keep the front centre open.',
         *[b(post,x,1,3) for x in (-5,-3,3,5)],b(post,6,1,-3,1,1,6),
         *[b(post,x,1,-4) for x in (5,3,1,0,-1,-3,-5)],b(post,-6,1,-3,1,1,6))
    for x,side in [(-6,'left'),(6,'right')]:
        step('shell',f'Glaze the {side} wall in two bays with a pair of pale dividers.',
             b(glass,x,2,-3,1,3,2),b(paper,x,2,-1,1,3,2),b(glass,x,2,1,1,3,2))
    step('shell','Fill four narrow rear lights. Close the central 3 × 3 bay in white.',
         *[b(glass,x,2,-4,1,3) for x in (-5,-3,3,5)],b(paper,-1,2,-4,3,3))
    step('shell','Stack two panes per front bay. Crown the door with a red lintel.',
         *[b(glass,x,2,3,1,2) for x in (-5,-3,3,5)],*[b(light,x,4,3) for x in (-5,-3,3,5)],b(red,-1,4,3,3))
    step('shell','Set the reading wall at the back. Centre a two-seat tea table beside it.',
         b('bookshelf',-5,1,-3,3,2),b(post,-4,1,0,2),b(jade,-5,1,0),b(jade,-2,1,0))
    step('shell','Lay twin guest mats at the back. Face the white pillows north.',
         *[b(paper,x,1,-3) for x in (0,2)],*[b('blue_wool',x,1,-2,1,1,2) for x in (0,2)])
    step('access','Rise five blocks along the right wall, starting just inside the entrance.',
         *[b(ash,5,1,3-y,1,y,1) for y in range(1,6)])
    step('upper','Tie the posts with a 13 × 8 beam. Join the stair at the side.',*rim(post,-6,5,-4,13,8))
    step('upper','Deck the upper room. Leave the last three stair treads open.',
         b(ash,-5,5,-3,10,1,6),b(ash,5,5,-3),b(ash,5,5,1,1,1,2))
    step('upper','Place 5-high vermilion columns on a 9 × 7 footprint.',
         *[b(red,x,6,z,1,5) for z in (-3,3) for x in (-4,4)])
    step('upper','Frame the rear mountain view with a dark sill and four rows of glazing.',
         b(post,-3,6,-3,7),b(glass,-3,7,-3,7,4))
    step('upper','Glaze the west side. Leave a 2-wide opening toward the east stair.',
         b(post,-4,6,-2,1,1,5),b(glass,-4,7,-2,1,4,5),
         b(post,4,6,0,1,1,3),b(glass,4,7,0,1,4,3))
    step('upper','Centre a low writing desk and flank it with two lanterns.',
         b(light,-2,6,-2),b(post,-1,6,-2,3),b(light,2,6,-2),b(jade,0,6,0))
    step('upper','Build a 7 × 5 screen. Leave a stepped circle open in its centre.',
         b(post,-3,6,3,7),b(paper,-3,7,3,7,3),b('air',-1,7,3,3,3),b('air',-2,8,3,5),b(post,-3,10,3,7))
    step('upper','Fill the moon lantern in three rows of 3, 5 and 3.',
         b(light,-1,7,3,3),b(light,-2,8,3,5),b(light,-1,9,3,3))
    # A wraparound skirt with a continuous front lip and exposed stair access.
    step('roof','Extend the lower beam one block on both sides and across the rear.',
         b(post,-7,5,-5,1,1,9),b(post,-6,5,-5,13),b(post,7,5,-5,1,1,9),b(post,-7,5,4,15))
    step('roof','Wrap the lower roof in a dark 17 × 12 lip.',*rim(tile,-8,5,-6,17,12))
    step('roof','Step the skirt inward. Turn up the four outer corners with gold.',
         *rim(tile,-7,6,-5,15,10),*[b(brass,x,6,z) for x in (-8,8) for z in (-6,5)])
    step('roof','Set a jade band under the upper roof, 9 wide by 7 deep.',*rim(jade,-4,11,-3,9,7))
    step('roof','Add a double overhang. Follow the inner rectangle first.',
         *rim(tile,-5,11,-4,11,9),*rim(tile,-6,11,-5,13,11))
    step('roof','Curl the four tips up. Add gold end caps.',*[b(tile,x,12,z,1,1,2) for x in (-6,6) for z in (-5,4)],
         *[b(brass,x,13,z) for x in (-6,6) for z in (-5,5)])
    for k in (5,4,3,2):
        step('roof',f'Step the hip roof back to {2*k+1} × {2*k-1}. Add an inner support course.',
             *rim(tile,-k,17-k,1-k,2*k+1,2*k-1),*(rim(tile,1-k,17-k,2-k,2*k-1,2*k-3) if k>2 else [b(tile,-1,15,0,3)]))
    step('roof','Close the ridge with a 5-block spine and two raised finials.',
         b(jade,-2,16,0,5),*[b(brass,x,17,0) for x in (-2,2)])
    step('exterior','Hang a lamp under each front corner. Add a red tassel below it.',
         *[b(light,x,4,5) for x in (-7,7)],*[b(red,x,3,5) for x in (-7,7)])
    step('exterior','Frame the approach with a 3-wide path. Leave the pond to its right.',
         b(ash,-1,0,6,3,1,6))
    step('exterior','Outline the pond, 8 × 6 outside. Keep the 6 × 4 centre empty.',
         *rim(rock,2,0,6,8,6))
    step('exterior','Cap the far corners of the pond with stone lanterns.',
         *[b(rock,9,1,z) for z in (6,11)],*[b(light,9,2,z) for z in (6,11)],*[b(tile,9,3,z) for z in (6,11)])
    step('exterior','Branch a maple left of the path. Fork the trunk at level 3.',
         b(post,-7,0,8,1,6),b(post,-9,3,8,2),b(post,-6,4,8,2),b(post,-7,4,7))
    step('exterior','Stagger three scarlet leaf pads. Leave gaps under the canopy.',
         b('red_wool',-10,4,7,3,1,3),b('red_wool',-6,5,7,3,1,3),b('red_wool',-8,6,7,3,1,3),b('orange_wool',-7,7,7,2,1,2))
    step('exterior','Set short hedges under the maple. Light the entrance on both sides.',
         b('oak_leaves',-6,0,6,4),b('oak_leaves',-6,0,10,4),*[b(light,x,1,11) for x in (-1,1)])
    step('water','Fill the pond along adjoining edges. Reuse a single bucket.',b('water_bucket',3,0,7,6,1,4))
    title='Moonrise Inn'
    return dict(title=title,chapters=steps,social=social(title))
