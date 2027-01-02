"""Measured landmarks for the daily rotation. Each part has a supported construction pass."""
from sculpture import Scene, bounds
from director import lens

STONE='stonebrick'
DARK='deepslate_tiles'
WHITE='quartz_smooth'
OAK='wood_oak'
WOOD='wood_dark_oak'
LOG='tree_spruce'
RED='red_nether_brick'
TEAL='prismarine_dark'
LAMP='lantern_floor'
FENCE='spruce_fence'
LEAF='leaves_azalea_flowering'
COPPER='mcl_copper:block_cut_preserved'


def rim(s,m,x,z,a,b,y):
    for d in (-1,1):
        s.box(m,x-a,y,z+d*b,x+a,y,z+d*b)
        s.box(m,x+d*a,y,z-b,x+d*a,y,z+b)


def approach(s,z,x=0):
    s.step('Lay the approach','Extend the centre aisle eight blocks. Edge the walk with hedges and paired lanterns.',12,52)
    s.box('cobble',x-1,0,z-8,x+1,0,z-1)
    for d in (-3,3):
        for k in (2,7):
            s.box(STONE,x+d,0,z-k,x+d,1,z-k)
            s.put(LAMP,x+d,2,z-k)
        s.box(LEAF,x+d,0,z-6,x+d,1,z-3,1)


def spire(s,x,z,y,r,roof,trim):
    # Overlap the lower and upper course at each setback.
    for k in range(r,0,-1):
        rim(s,roof,x,z,k,k,y)
        if k>1:rim(s,roof,x,z,k-1,k-1,y)
        else:s.put(roof,x,y,z)
        y+=1
        if k<=2:
            rim(s,roof,x,z,k,k,y)
            if k==1:s.put(roof,x,y,z)
            else:rim(s,roof,x,z,1,1,y)
            y+=1
    s.put(trim,x,y,z)
    s.put(FENCE,x,y+1,z)
    s.put(LAMP,x,y+2,z)


def clock(s):
    s.step('Set the gate footprint','Lay a 23 × 9 stone floor. Leave the centre three blocks clear above the floor.',-8,68)
    s.box(STONE,-11,0,-4,11,0,4)
    s.step('Raise four gate piers','Stack the gate piers ten high. The front and rear openings line up.',15,29)
    for x in (-4,-2,2,4):
        for z in (-4,4):s.box('deepslate_bricks',x,1,z,x,10,z)
    s.step('Spring the arch','Step in one block from both sides at layer five. Join the arch at six.',0,16)
    for z in (-4,4):
        for x in (-3,3):s.box(STONE,x,1,z,x,10,z)
        for x in (-1,1):s.box(STONE,x,5,z,x,10,z)
        s.box(STONE,0,6,z,0,10,z)
    s.step('Connect the wings','Run stone along the outer walls and leave three pairs of tall window slots.',-23,33)
    for sign in (-1,1):
        for z in (-3,3):
            s.box(STONE,5*sign,1,z,11*sign,1,z)
            for x in (5,7,9,11):s.box(STONE,x*sign,2,z,x*sign,6,z)
            s.box(STONE,5*sign,6,z,11*sign,6,z)
        s.box(STONE,11*sign,1,-2,11*sign,6,2)
        s.box(STONE,4*sign,1,-3,4*sign,10,3)
    s.step('Fit amber windows','Fill each narrow opening with four amber panes. Repeat on the rear elevation.',-10,17)
    for z in (-3,3):
        for x in (-10,-8,-6,6,8,10):s.box('glass_orange',x,2,z,x,5,z)
    s.step('Set the arch trim','Trace the entrance with quartz. Place a gold keystone over the central lane.',0,16)
    for d in (-1,1):
        s.box(WHITE,d*2,1,-5,d*2,5,-5)
        s.box(WHITE,d,5,-5,d,6,-5)
    s.put('goldblock',0,6,-5)
    s.step('Lay the watch decks','Cover the two wings at seven. Project the deck three blocks beyond the end walls.',23,46)
    for d in (-1,1):s.box(DARK,5*d,7,-4,14*d,7,4)
    s.step('Cap the side towers','Start each teal spire nine wide. Narrow by a block per side and finish with a lamp.',18,26)
    for d in (-1,1):spire(s,10*d,0,8,4,TEAL,'goldblock')
    s.step('Build the clock chamber','Start the chamber on layer eleven. Stack seven hollow square rings.',-20,25)
    for y in range(11,18):rim(s,STONE,0,0,4,4,y)
    s.step('Project the cornices','Wrap the tower at the base and top of the dial. Extend each ledge out one block.',24,34)
    for y in (9,17):rim(s,DARK,0,0,5,5,y)
    s.step('Set the clock face','Centre a seven-wide dial on layer thirteen. Omit the four corner blocks.',0,15)
    for x in range(-3,4):
        for y in range(-3,4):
            if x*x+y*y<=12:s.put(WHITE,x,13+y,-5)
    s.step('Mark the hours','Add four gold markers at the compass points. Set dark hands to three o’clock.',0,12)
    for x,y in ((0,3),(0,-3),(3,0),(-3,0)):s.put('goldblock',x,13+y,-6)
    s.box('concrete_black',0,13,-6,0,15,-6)
    s.box('concrete_black',1,13,-6,2,13,-6)
    s.step('Finish the steeple','Build an eleven-wide copper cap. Double the two narrowest courses beneath the finial.',20,27)
    spire(s,0,0,18,5,COPPER,'goldblock')
    s.step('Light the passage','Set a pair of lights in each entrance and run a red runner through the arch.',12,21)
    for x in (-1,1):
        for z in (-4,4):s.put('lantern_ceiling',x,4,z)
    s.box('red_carpet',0,1,-4,0,1,4)
    s.step('Hang the colours','Hang red pennants between the windows. Pick out each hem with a gold block.',12,24)
    for side in (-1,1):
        for i in (5,9):
            x=i*side
            s.box(RED,x,3,-4,x,6,-4)
            s.put('goldblock',x,2,-4)
        s.box('deepslate_bricks',11*side,1,-4,11*side,6,-4)
    s.step('Build the forecourt','Make a three-deep walk along each side. Run two raised beds along the outer bays.',17,48)
    for side in (-1,1):
        s.box(STONE,4*side,0,-7,11*side,0,-5)
        s.box(LEAF,5*side,1,-7,10*side,1,-7,1)
        for i in (4,11):
            s.box(DARK,i*side,1,-7,i*side,2,-7)
            s.put(LAMP,i*side,3,-7)
    approach(s,-4)


def pagoda(s):
    s.step('Prepare the plinth','Make a 17 × 17 stone courtyard with the front entrance at the middle of the south edge.',15,66)
    s.box(STONE,-8,0,-8,8,0,8)
    for level,(r,y,h) in enumerate(((5,1,5),(4,8,4),(2,14,3)),1):
        s.step(f'Raise tier {level}',f'Mark an outer square {r*2+1} blocks wide. Stack the red columns {h} high.',-24,31)
        for d in (-1,1):
            for k in (-r,0,r):
                if k or d>0:s.box(RED,k,y,d*r,k,y+h-1,d*r)
                s.box(RED,d*r,y,k,d*r,y+h-1,k)
            s.box(RED,2*d,y,-r,2*d,y+h-1,-r)
        s.step(f'Tie the beams on tier {level}','Join the posts at the top. Add a projecting dark beam beneath each upturned corner.',21,30)
        rim(s,WOOD,0,0,r,r,y+h-1)
        for a in (-1,1):
            for b in (-1,1):
                s.box(WOOD,a*r,y+h-1,b*r,a*(r+1),y+h-1,b*r)
                s.put(WOOD,a*(r+1),y+h-1,b*(r+1))
        s.step(f'Fill the screens on tier {level}','Fit white lattice bays and an amber band. Keep the entrance open between the front posts.',14,18)
        for k in range(1-r,r):
            for x,z in ((k,-r),(k,r),(-r,k),(r,k)):
                if (x,y,z) in s.blocks or (z==-r and abs(x)<2):continue
                for j in range(h-1):s.put('glass_orange' if j==1 else WHITE,x,y+j,z)
        s.step(f'Sweep roof {level} outward','Keep the dark perimeter two blocks outside the posts. Lift each corner with a two-step return.',-24,35)
        t=y+h
        s.box(TEAL,-r-1,t,-r-1,r+1,t,r+1)
        rim(s,WOOD,0,0,r+2,r+2,t)
        s.box(TEAL,-r,t+1,-r,r,t+1,r)
        for a in (-1,1):
            for b in (-1,1):
                x,z=a*(r+2),b*(r+2)
                s.box(WOOD,x-a,t+1,z,x,t+1,z)
                s.put(WOOD,x,t+1,z-b)
                s.put(WOOD,x,t+2,z)
        s.step(f'Hang tier {level} lights','Suspend a lantern from every projecting corner. Cap the raised tips in gold.',-8,17)
        for a in (-1,1):
            for b in (-1,1):
                s.put('lantern_ceiling',a*(r+2),t-1,b*(r+2))
                s.put('goldblock',a*(r+2),t+3,b*(r+2))
    s.step('Set the bronze pinnacle','Centre the finial on the top tier. Finish with a lamp over the spindle.',17,35)
    spire(s,0,0,19,2,COPPER,'goldblock')
    s.step('Build the shrine steps','Keep a straight aisle to the doors. Flank it with low lantern pedestals.',5,44)
    for x in (-2,2):
        s.put(RED,x,1,-7)
        s.put(LAMP,x,2,-7)
    s.box('red_carpet',-1,1,-8,1,1,-3)
    s.step('Frame the courtyard','Build two low red rails. Keep the approach open between the inner posts.',26,28)
    for side in (-1,1):
        s.box(RED,4*side,1,-8,8*side,1,-8)
        s.box(RED,8*side,1,-7,8*side,1,8)
        for z in (-8,0,8):
            s.put(WOOD,8*side,2,z)
            s.put(LAMP,8*side,3,z)
    s.step('Plant the cherry grove','Set two trunks just beyond the courtyard. Spread the pink canopies above the rails.',-12,25)
    for i in (-11,11):
        s.box(LOG,i,0,-4,i,5,-4)
        s.box('leaves_cherry_blossom',i-2,6,-6,i+2,7,-2,1)
        s.box('leaves_cherry_blossom',i-1,8,-5,i+1,8,-3,1)
    approach(s,-8)


def windmill(s):
    s.step('Mark the mill yard','Lay a 13 × 11 stone floor. Mark the centre of the front edge for the door.',14,62)
    s.box(STONE,-6,0,-5,6,0,5)
    s.step('Build the mill base','Stack five stone courses around the yard. Keep a three-wide doorway and two front windows.',0,22)
    for y in range(1,6):
        rim(s,STONE,0,0,6,5,y)
        for x in (-4,4):
            if y in (2,3):s.put(None,x,y,-5)
        if y<4:s.box(None,-1,y,-5,1,y,-5)
    s.step('Glaze the ground floor','Fit clear glass in both front openings before adding the timber uprights.',-14,17)
    for x in (-4,4):s.box('glass',x,2,-5,x,3,-5)
    s.step('Furnish the grain store','Stack hay in the rear corners. Set out two rows of storage barrels.',0,69)
    for x in (-4,4):
        s.box('hay_block',x-1,1,2,x+1,2,4)
        s.box('barrel_closed',x,1,-2,x,1,1)
    s.step('Extend the flour deck','Set a 15 × 13 timber deck on layer six. Let it overhang each wall by one.',17,48)
    s.box('wood_spruce',-7,6,-6,7,6,6)
    s.step('Raise timber ribs','Raise the four corner ribs eight high. Extend the two front braces down to the ground.',-19,28)
    for x in (-5,5):
        s.box(LOG,x,0,-6,x,5,-6)
        for z in (-4,4):s.box(LOG,x,7,z,x,14,z)
    s.step('Close the upper bays','Leave tall slots flanking the axle. Use white infill between the dark ribs.',-18,23)
    for y in range(7,15):
        for x in range(-4,5):
            s.put(WHITE,x,y,4)
            if abs(x)!=3 or y not in (9,10,11):s.put(WHITE,x,y,-4)
        for x in (-5,5):s.box(WHITE,x,y,-3,x,y,3)
    s.step('Glaze the upper slots','Insert amber glass in both three-high openings.',7,18)
    for x in (-3,3):s.box('glass_orange',x,9,-4,x,11,-4)
    s.step('Wrap the gallery','Run a continuous fence around the balcony. Stand a lantern at each corner.',24,35)
    rim(s,FENCE,0,0,7,6,7)
    for x in (-7,7):
        for z in (-6,6):s.put(LAMP,x,8,z)
    s.step('Shape the pitched roof','Start at the wide eaves. Move both slopes inward one block for every rise.',38,33)
    for i in range(7):
        for sign in (-1,1):
            x=sign*(6-i)
            s.box(RED,x,15+i,-5,x,15+i,5)
            if i<6:s.box(RED,x-sign,15+i,-5,x-sign,15+i,5)
    s.step('Close both gables','Fill the triangular ends with spruce. Leave the ridge projecting beyond them.',-22,19)
    for z in (-4,4):
        for i in range(5):s.box('wood_spruce',i-4,15+i,z,4-i,15+i,z)
    s.step('Mount the axle','Bring the axle five blocks forward from the tower at layer thirteen. Add a copper hub.',31,18)
    s.box(LOG,0,13,-9,0,13,-5)
    s.box(COPPER,-1,12,-10,1,14,-10)
    def point(m,x,y,k):
        for _ in range(k):x,y=-y,x
        s.put(m,x,13+y,-10)
    s.step('Make four sail spars','Extend each arm ten blocks from the centre. Offset it one block to the left every three rows.',0,12)
    for k in range(4):
        for y in range(2,11):
            point(WOOD,-y//3,y,k)
            point(WOOD,-(y-1)//3,y,k)
    s.step('Stretch the canvas','Add three strips of white canvas along each spar. Repeat with a quarter turn.',7,12)
    for k in range(4):
        for y in range(4,11):
            for i in range(1,4):point(WHITE,(-y//3)-i,y,k)
    s.step('Set the blade tips','Finish each sail with a red stripe. Add a central gold bearing.',-9,18)
    for k in range(4):
        for x in range(-7,-3):point(RED,x,11,k)
    s.put('goldblock',0,13,-11)
    s.step('Enclose the mill yard','Run two oak fences toward the road. Return them toward the entrance on both sides.',21,39)
    for side in (-1,1):
        s.box(FENCE,10*side,0,-12,10*side,1,1)
        s.box(FENCE,5*side,0,-12,9*side,1,-12)
        s.put(LAMP,5*side,2,-12)
    s.step('Stack the harvest','Keep the sails clear. Make a hay stack on the left and set barrels to the right.',10,38)
    s.box('hay_block',-9,0,-10,-6,1,-7)
    s.box('hay_block',-8,2,-9,-7,2,-7)
    s.box('barrel_closed',6,0,-10,8,1,-8)
    approach(s,-5)


def villa(s):
    s.step('Pour the terrace','Mark a 25 × 15 rectangle. Keep the front four rows free for the sun deck.',-18,60)
    s.box(WHITE,-12,0,-7,12,0,7)
    s.step('Lay the timber deck','Run spruce planks out from the front edge. Leave the pool to the right.',7,54)
    s.box('wood_spruce',-12,0,-14,-1,0,-8)
    s.step('Outline the reflecting pool','Set a quartz rim beside the deck and line it with sea lanterns.',17,49)
    rim(s,WHITE,6,-11,6,3,0)
    s.box('sea_lantern',1,0,-13,11,0,-9)
    s.step('Set the blue surface','Cap the light bed with light-blue glass. This creates a solid, illuminated pool effect.',-22,44)
    s.box('glass_light_blue',1,1,-13,11,1,-9)
    s.step('Frame the lower floor','Build six-high concrete piers. Keep the main entrance open between the central columns.',12,25)
    for x in (-11,-4,0,11):
        for z in (-3,6):s.box(WHITE,x,1,z,x,6,z)
    s.box(WHITE,-11,1,-2,-11,6,5)
    for x in range(-10,11):
        if x not in (-4,0):s.box(WHITE,x,1,6,x,6,6)
    s.step('Panel the studio','Build the projecting oak wall. Run three fins vertically across its front.',-19,23)
    s.box(OAK,-10,1,-3,-5,6,-3)
    for x in (-10,-8,-6):s.box(WOOD,x,1,-4,x,6,-4)
    s.step('Furnish the lounge','Place shelving against the back wall. Leave the east side clear for the staircase.',7,59)
    s.box('bookshelf',-9,1,5,0,3,5)
    s.box('slab_oak',1,1,2,6,1,2)
    for x in (1,6):s.put('shroomlight',x,1,4)
    s.step('Open the stairwell','Make six two-wide steps. Climb toward the rear from the front glass wall.',37,43)
    for i in range(6):s.box('wood_spruce',8,1,i-2,9,i+1,i-2)
    s.step('Glaze the corner','Wrap clear glass around the living room. Stop at each white column.',23,20)
    s.box('glass',1,1,-3,10,6,-3)
    s.box('glass',11,1,-2,11,6,5)
    s.step('Float the upper slab','Extend the floor toward the pool. Leave a two-wide stair opening along the right side.',19,47)
    for x in range(-12,13):
        for z in range(-6,8):
            if not (x in (8,9) and 1<=z<=3):s.put(WHITE,x,7,z)
    s.step('Build the upper suite','Offset the room to the left. Set the charcoal end wall and oak interior wall five high.',-24,28)
    s.box('concrete_black',-11,8,-5,-11,12,5)
    s.box(OAK,-10,8,5,4,12,5)
    s.box(OAK,4,8,-5,4,12,0)
    s.step('Frame the panoramic window','Outline the front in quartz. Set a single dark mullion seven blocks from the left.',-10,19)
    for x in (-11,4):s.box(WHITE,x,8,-6,x,12,-6)
    s.box('concrete_black',-4,8,-5,-4,12,-5)
    s.step('Set the panoramic glass','Fill both front bays with clear glass. Leave an opening to the roof garden.',14,20)
    for x in range(-10,4):
        if x!=-4:s.box('glass',x,8,-5,x,12,-5)
    s.step('Return the white roof','Extend a clean horizontal line over the upper window. Keep the right terrace open.',18,34)
    s.box(WHITE,-12,13,-7,5,13,6)
    s.step('Shade the roof garden','Set four timber uprights. Add a slatted pergola above the front part of the terrace.',25,34)
    for x in (6,11):
        for z in (-5,-1):s.box(WOOD,x,8,z,x,11,z)
        s.box(WOOD,x,12,-5,x,12,-1)
    for z in (-5,-3,-1):s.box(OAK,6,13,z,12,13,z)
    s.step('Plant the terrace','Set a low flowering border along the front balcony. Place lanterns beside the door.',18,19)
    s.box(LEAF,5,8,-6,12,8,-6,1)
    for x in (-4,0):s.put(LAMP,x,1,-4)
    s.step('Add the privacy screen','Wrap the rear terrace with a two-high glass guard. Keep the stair landing clear.',-24,34)
    s.box('glass',5,8,7,12,9,7)
    s.box('glass',12,8,-4,12,9,6)
    s.step('Line the deck','Edge the west side in flowering hedges. Extend a pair of deck chairs toward the pool.',12,40)
    s.box(LEAF,-12,1,-14,-12,2,-7,1)
    for x in (-9,-7):
        s.box('slab_oak',x,1,-12,x,1,-10)
        s.put(OAK,x,1,-9)
    approach(s,-14,-3)


# Each brief has its own plan, audience cues and readable on-screen label.
BRIEFS={
    'gatehouse':(clock,'Medieval Clock Tower Gatehouse','Clock Tower',
        'Join twin teal spires beneath a walk-through passage and a seven-block clock face.',
        'Would you build a market or a castle beyond this gate?',('clock','castle','tower','gatehouse','copper'),-16,12),
    'pavilion':(pagoda,'Japanese Pagoda with Swept Eaves','Cherry Pagoda',
        'Three diminishing roofs turn upward at twelve gold-tipped corners.',
        'Would you put a koi garden or a tea house beside the pagoda?',('pagoda','cherry','temple','pavilion'),23,13),
    'inn':(windmill,'Medieval Windmill with a Grain Store','Windmill',
        'Build four tilted canvas sails around a copper axle above a timber grain store.',
        'Would you add a wheat field or a bakery beside this mill?',('windmill','farm','house','wheel'),-19,12),
    'conservatory':(villa,'Modern Villa with a Rooftop Garden','Modern Villa',
        'Build a glass corner, a walkable staircase and an open rooftop pergola over a glowing pool deck.',
        'Would you put a dining table or a lounge under the pergola?',('modern','house','villa','garden','pool'),27,19),
}


def landmark(kind,seed):
    build,title,cover,hook,question,tags,az,tilt=BRIEFS[kind]
    s=Scene(kind,title,hook,'garden' if build in (pagoda,villa) else 'mountain',seed)
    build(s)
    (x,X),(y,Y),_=bounds(s.blocks)
    s.composition='+'.join(sorted({kind,build.__name__,tags[0],'landmark'}))
    s.identity=dict(subject=title,cover=cover,question=question,width=X-x+1,height=Y-y+1,
                    focus=tags[0],signals=[])
    s.hero=lens(list(s.blocks),az,tilt,False,.83)
    s.phone_hero=lens(list(s.blocks),az*.62,tilt,True,.86)
    s.phone_hero[3]=2
    s.poses=[lens(list(s.blocks),-az,tilt+9,False,.84)]
    return s

def shortlist(history,blocked,weights):
    """Match builds to measured demand. Reward specific paired cues only once."""
    from math import log1p
    used={r.get('headline','').casefold() for r in history}
    recent=[r['kind'] for r in history]
    options=[]
    for kind,(_,title,cover,_,_,tags,_,_) in BRIEFS.items():
        if kind in blocked or kind in recent or title.casefold() in used:continue
        matches={k for k,v in weights.items() if v>0 and set(k.split('+'))<=set(tags)}
        primary=max([0]+[weights[k] for k in matches if '+' not in k])
        pair=max([0]+[weights[k] for k in matches if '+' in k])
        # Distinctive rooflines and practical interiors break ties during feed outages.
        appeal={'gatehouse':4.5,'inn':4.2,'pavilion':4.3,'conservatory':4.4}[kind]
        demand=log1p(primary)+.65*log1p(pair)
        shared=sum(any(tag in row.get('headline','').lower().split() for tag in tags)
                   for row in history[-4:])
        options.append((round(appeal+demand-.8*shared,3),kind,sorted(matches)))
    return sorted(options,reverse=True)
