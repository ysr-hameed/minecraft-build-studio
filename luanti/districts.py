"""Compose walkable sites from independent, scalable construction lessons.

Coordinates in a workshop are local to the centre of its pad. The forecourt
(+Z) stays open. Each workshop builds bottom up before its neighbour starts.
"""
import random
from collections import deque

from estates import box, ring, B, D, F, P, G, L, A, H
from planner import WOOD, ROOF

# A subject can lead a project or play a supporting role at another scale.
# The last column biases companions without imposing a fixed site template.
SUBJECTS = {
    'dragon': ('Dragon', 'swept wings', 'volcano portal sword obelisk'),
    'kraken': ('Kraken', 'curling arms', 'submarine volcano pyramid obelisk'),
    'balloon': ('Balloon', 'striped canopy', 'butterfly mushroom radar rocket'),
    'submarine': ('Submarine', 'twin ballast tanks', 'kraken radar gantry rocket'),
    'portal': ('Portal', 'glowing keystone', 'sword dragon obelisk pyramid'),
    'sword': ('Sword', 'winged crossguard', 'portal dragon volcano obelisk'),
    'volcano': ('Volcano', 'glowing crater', 'dragon kraken sword pyramid'),
    'butterfly': ('Butterfly', 'mosaic wings', 'mushroom balloon arbor portal'),
    'rocket': ('Rocket', 'booster fins', 'radar hangar robot gantry'),
    'robot': ('Robot', 'visor and claws', 'rocket hangar gantry radar'),
    'radar': ('Radar', 'stepped dish', 'rocket robot hangar observatory'),
    'gantry': ('Crane', 'lifting hook', 'hangar robot rocket depot'),
    'observatory': ('Observatory', 'stepped glass dome', 'radar archive shrine rocket'),
    'mushroom': ('Mushroom', 'spotted cap', 'treehouse shrine arbor conservatory'),
    'treehouse': ('Treehouse', 'branch deck', 'mushroom arbor conservatory lodge'),
    'arbor': ('Arbor', 'vaulted vines', 'shrine conservatory mushroom treehouse'),
    'shrine': ('Shrine', 'layered eaves', 'arbor archive pyramid treehouse'),
    'pyramid': ('Pyramid', 'inlaid stairway', 'shrine obelisk archive observatory'),
    'obelisk': ('Obelisk', 'split stone spire', 'pyramid shrine observatory arbor'),
    'conservatory': ('Conservatory', 'glass ribs', 'lodge arbor archive treehouse'),
    'lodge': ('Lodge', 'steep gable', 'treehouse conservatory depot archive'),
    'archive': ('Archive', 'reading alcoves', 'shrine observatory lodge conservatory'),
    'hangar': ('Hangar', 'barrel roof', 'radar rocket robot gantry'),
    'depot': ('Depot', 'sawtooth roof', 'hangar gantry lodge archive'),
}


EXTRA = {'dragon','kraken','balloon','submarine','portal','sword','volcano','butterfly'}

def layout(kind, seed):
    rng = random.Random(seed)
    # Daily scenes keep the first two related features and avoid house lots.
    allowed = set(SUBJECTS) - {'lodge','treehouse','archive','depot','hangar','conservatory'}
    related = [k for k in SUBJECTS[kind][2].split() if k in allowed]
    if len(related)<2:
        related += [k for k in ('portal','radar','balloon','butterfly') if k!=kind and k not in related][:2-len(related)]
    wings = rng.sample(related, 2)
    wings.append(rng.choice(sorted(allowed - {kind, *wings})))
    rng.shuffle(wings)
    # Paired lots on one side, one offset lot on the other. Leave the
    # cross street and all thresholds clear, even at maximum radius.
    side = rng.choice((-1, 1))
    lots = [(kind, 0, -6, 5, rng.randint(5, 8))]
    for name, direction, depth in zip(wings, (side, side, -side),
                                      (rng.randint(-9,-6), rng.randint(5,8), rng.randint(-9,6))):
        r = 4 if name=='treehouse' else rng.choice((3, 4))
        lots.append((name, direction*(r+rng.randint(6,9)), depth, r, rng.randint(3,6)))
    pattern = rng.randrange(3)
    if pattern == 1:
        # Two parallel streets with an open central aisle.
        lots = [(name, sign*(r+rng.randint(2,4)), depth, r, h)
                for (name,x,z,r,h),sign,depth in zip(lots,(-side,side,side,-side),(-7,-6,6,6))]
    elif pattern == 2:
        # A long avenue, with a second landmark on the far side.
        lots[2], lots[3] = (lots[2][0],0,8,*lots[2][3:]), (lots[3][0],lots[3][1],rng.randint(-4,3),*lots[3][3:])
    # Some sites get a second street or a rear courtyard. These are
    # additional structures with their own lessons, not decorative clutter.
    count = rng.choice((3,4,4,4,5,5,6))
    if count == 3:
        # Keep one related structure in the cover title.
        if not any(k in related for k,*_ in lots[1:3]):
            lots[1],lots[3] = lots[3],lots[1]
        lots.pop()
    if count >= 5:
        extra = rng.sample(sorted(allowed-{k for k,*_ in lots}), count-4)
        extras = [(k,0,0,4 if k=='treehouse' else 3,rng.randint(3,5)) for k in extra]
        lots = [(k, col*11, depth, r, h) for (k,x,z,r,h),col,depth in
                zip(lots+extras,(0,-side,side,side,-side,0),(-6,-6,-6,6,6,6))]
    return lots


def connect(start, street, pads):
    """Find a short, clear route to existing paving, even around staggered lots."""
    queue = deque([start])
    parent = {start: None}
    while queue:
        p = x,z = queue.popleft()
        if p in street:
            while p is not None:
                street.add(p)
                p = parent[p]
            return
        for q in ((x+1,z),(x-1,z),(x,z+1),(x,z-1)):
            if q not in pads and q not in parent and max(map(abs,q)) <= 28:
                parent[q] = p
                queue.append(q)
    raise ValueError('No path from entrance')



def workshop(name, r, h, wall, roof, add):
    """A module owns [−r,r] in both axes, above its own floor."""
    b = box
    n = 2*r+1
    def square(m, y, a):
        return b(m,-a,y,-a,2*a+1,1,2*a+1)
    def border(m, y, a):
        return ring(m,-a,y,-a,2*a+1,2*a+1)
    def posts(m, a, y, rise):
        return [b(m,x,y,z,1,rise) for x in (-a,a) for z in (-a,a)]
    def pair(m, a, y, z, rise=1):
        return [b(m,x,y,z,1,rise) for x in (-a,a)]
    if name == 'dragon':
        add('Talons','Plant the two rear legs. Turn the tips of the claws out toward the viewer.',
            *pair('green_wool',1,1,0,3),*pair(A,1,1,1))
        add('Spine','Join the legs with a thick body. Extend the tail behind the hips.',
            b('green_wool',-1,4,-1,3,2,3),b('green_wool',0,4,-r,1,1,r-1))
        add('Wing bones','Sweep both wings up from the shoulders. Overlap the joints by one block.',
            *[b(D,x,4+abs(x)-2,0,1,2) for x in range(-r,r+1) if abs(x)>1])
        add('Wing skin','Fan out the red membranes behind the wing bones. Shorten them at the tips.',
            *[b('red_wool',x,3+abs(x),-min(3,r+1-abs(x)),1,1,min(3,r+1-abs(x))) for x in range(-r,r+1) if abs(x)>1])
        add('Dragon head','Lift the neck. Build a wide jaw, two bright eyes and a pair of horns.',
            b('green_wool',0,6,1,1,h-2),b('green_wool',-1,h+4,1,3,2,2),
            *pair(L,1,h+5,2),b('green_wool',-1,h+4,3,3),*pair(A,1,h+6,1,2))
    elif name == 'kraken':
        add('Sea floor','Set a low blue reef around the centre.',square('prismarine_bricks',1,2))
        add('Tentacles','Stretch four arms from the reef past its edges.',
            b('red_concrete',-r,2,0,n),b('red_concrete',0,2,-r,1,1,n))
        add('Curled tips','Curl the arms upward. Hook each tip back toward the body.',
            *[op for i,j in ((1,0),(-1,0),(0,1),(0,-1)) for op in
              (b('red_concrete',r*i,3,r*j,1,h),b('orange_wool',(r-1)*i,h+2,(r-1)*j))])
        add('Mantle','Raise the red mantle above the crossed tentacles.',
            b('red_concrete',-1,3,-1,3,h+1,3))
        add('Sea eyes','Set bright eyes over the beak and finish the crown.',
            *pair(L,1,h+3,2),b(A,0,h+1,2),b('orange_wool',0,h+4,0))
    elif name == 'balloon':
        add('Basket','Build the wicker basket with a hollow centre.',square(F,1,1),*border(wall,2,1))
        add('Suspension','Run four ropes to the burner frame.',*posts(D,1,3,h-1))
        add('Burner','Join the ropes with an iron plate around a lamp.',square('iron_block',h+2,1),b(L,0,h+2,0))
        for a in range(2,r+1):
            add('Balloon band '+str(a),f'Expand to {2*a+1} across. Carry the alternating stripes up the sides.',
                *border('yellow_concrete' if a%2 else 'red_concrete',h+1+a,a-1),
                *border('red_concrete' if a%2 else 'white_wool',h+1+a,a))
        add('Balloon crown','Step the striped canopy inward, then seal the top.',
            *[op for a in range(r,0,-1) for op in
              (*border(roof,h+2+2*r-a,a),*border('white_wool',h+2+2*r-a,a-1)) if a>1],
            square('red_concrete',h+2+2*r-1,1))
    elif name == 'submarine':
        add('Keel','Set a long iron keel between two short cradles.',b('iron_block',0,1,-r,1,1,n))
        add('Pressure hull','Wrap the keel in a yellow hull. Leave the ends narrow.',
            b('yellow_concrete',-1,2,1-r,3,3,n-2),b('yellow_concrete',0,2,-r,1,2,n))
        add('Ballast tanks','Run two blue tanks along the hull and put a lamp on each nose.',
            *[b('cyan_concrete',x,2,1-r,1,2,n-2) for x in (-2,2)],*pair(L,2,2,r))
        add('Portholes','Line the upper hull with glass portholes and add the bow window.',
            *[op for z in range(2-r,r-1,2) for op in pair(G,2,4,z)],b(G,0,4,r))
        add('Periscope','Build a conning tower. Turn the periscope toward the bow.',
            b('yellow_concrete',-1,5,-1,3,2,3),b(D,0,7,0,1,h-1),b(G,0,h+5,1))
    elif name == 'portal':
        add('Gate sill','Inset a row of lamps in a wide black sill.',b('black_concrete',-r,1,-1,n,1,3),b(L,1-r,1,0,n-2))
        add('Gate legs','Raise matching dark pillars at the two ends.',*pair('black_concrete',r,2,0,h))
        add('Rune strips','Line the inside edge of each pillar with blue crystal.',*pair('cyan_concrete',r-1,2,0,h))
        for a in range(r,0,-1):
            add('Stone curve '+str(a),'Bring the two sides inward one block. Keep the centre open.',
                *pair('black_concrete',a,h+2+r-a,0),
                *([] if a==1 else pair('prismarine_bricks',a-1,h+2+r-a,0)))
        add('Keystone','Lock the arch with a lamp and a golden crest.',b(L,0,h+1+r,0),b(A,0,h+2+r,0))
    elif name == 'sword':
        add('Anvil','Step the stone plinth back from a heavy square base.',square(B,1,r-1),square(D,2,r-2))
        add('Blade point','Set a glowing diamond into the centre of the plinth.',b('cyan_concrete',0,3,0))
        add('Blade edges','Run bright edges up either side of a blue central groove.',
            b('iron_block',-1,4,0,3,h+1),b('cyan_concrete',0,4,0,1,h+1))
        add('Wing guard','Span the blade with gold. Sweep the tips down one block.',
            b(A,-r,h+5,0,n),*pair(A,r,h+4,0),b(L,0,h+5,1))
        add('Sword grip','Build a dark grip and cap it with a jewel.',b(D,0,h+6,0,1,3),b(A,-1,h+9,0,3),b(L,0,h+10,0))
    elif name == 'volcano':
        for a in range(r,0,-1):
            y=1+2*(r-a)
            add('Rock shelf '+str(a),f'Raise a two-block cliff and step inward to {2*a+1} wide. Continue the orange stream.',
                *border('cobblestone',y,a),*border('polished_blackstone',y+1,a),
                *([] if a==1 else border('stone',y+1,a-1)),b('orange_wool',0,y,a,1,2),
                *([] if a==1 else [b('red_concrete',0,y+1,a-1)]))
        add('Crater','Light the vent inside the last stone ring.',b('glowstone',0,2*r,0))
        add('Eruption','Lift a twisting plume of glowing blocks above the crater.',
            b('orange_wool',0,2*r+1,0,1,2),b('red_concrete',-1,2*r+2,0),
            b('glowstone',-1,2*r+3,0),b('orange_wool',-2,2*r+3,0))
    elif name == 'butterfly':
        add('Flower stem','Grow a green stem from a four-leaf rosette.',b(H,-2,1,0,5),b(H,0,1,-2,1,1,5),b('green_wool',0,2,0,1,h-1))
        add('Body','Set the dark body upright with a gold head.',b('black_concrete',0,h+1,0,1,5),b(A,0,h+6,0))
        add('Lower wings','Mirror the lower pair of blue wings across the body.',
            *[op for a in range(1,r) for op in pair('cyan_concrete',a,h+1,0,2)])
        add('Upper wings','Spread the upper wings. Finish their outside edges in black.',
            *[op for a in range(1,r+1) for op in pair('orange_wool' if a<r else 'black_concrete',a,h+3,0,2+a)])
        add('Wing spots','Add two pairs of eye spots on the front of the wings.',
            *pair(L,r-1,h+4,1),*pair('blue_wool',r-1,h+1,1))
    elif name == 'rocket':
        add('Nozzles','Space four iron engines around a glowing exhaust.',*posts('iron_block',1,1,2),b(L,0,1,0,1,2))
        add('Fuel tank','Join the engines with a square tank. Wrap the base in a colour band.',
            b('white_concrete',-1,3,-1,3,h,3),square(roof,3,1))
        add('Stabilizers','Step each fin out from the tank. Drop the outer edges to the launch pad.',
            *[op for a in range(2,r+1) for i in (-a,a)
              for op in (b(roof,i,1,0,1,r+4-a),b(roof,0,1,i,1,r+4-a))])
        add('Cockpit','Set a blue window between the two white shoulders.',
            square('white_concrete',h+3,1),b(G,0,h+3,1),square(roof,h+4,1))
        add('Nose cone','Narrow the tip to one block and fit a signal light.',b('white_concrete',0,h+5,0,1,2),b(L,0,h+7,0))
    elif name == 'robot':
        add('Boots','Face both iron feet forward. Keep a gap between them.',
            *[b('iron_block',x,1,-1,2,1,4) for x in (-2,1)])
        add('Legs','Build two narrow legs. Stop at the same height.',*pair(D,1,2,0,h-1))
        add('Armour','Bridge the hips with a five-wide chest. Inset a glowing core.',
            b(wall,-2,h+1,-1,5,3,3),b(L,0,h+2,1))
        add('Claws','Extend the arms from the shoulders and fold each hand forward.',
            b(roof,-r,h+4,0,n),*pair('iron_block',r,h+1,0,3),*pair(A,r,h+1,1))
        add('Visor','Set two bright eyes into a dark visor under the helmet.',
            b('iron_block',-2,h+5,-1,5,3,3),b('black_concrete',-2,h+6,1,5),*pair(L,1,h+6,1),
            b(roof,-2,h+7,-1,5,1,3))
    elif name == 'radar':
        add('Turntable','Stack two stone plates with the narrower one on top.',square(B,1,2),square(wall,2,1))
        add('Dish mount','Lift a central mast. Brace the top with an iron crossbar.',
            b(D,0,3,0,1,h),b('iron_block',-2,h+3,0,5))
        add('Receiver bowl','Centre a shallow three-wide bowl over the axle.',square('iron_block',h+4,1))
        for a in range(2,r+1):
            add('Dish ring '+str(a),f'Widen the dish to {2*a+1} blocks. Raise the outer rim one level.',
                *border(roof,h+2+a,a),*border('iron_block',h+3+a,a))
        add('Feed antenna','Bring a thin receiver above the rim. Light the tip.',b(D,0,h+5,0,1,r),b(L,0,h+5+r,0))
    elif name == 'gantry':
        add('Crane shoes','Use two long runners to spread the load.',*[b(B,x,1,-r,1,1,n) for x in (-r,r)])
        add('Lift towers','Raise a pair of posts on each runner.',*[b(wall,x,2,z,1,h+2) for x in (-r,r) for z in (-2,2)])
        add('Overhead rails','Join the tops with parallel rails. Set lights over the ends.',
            *[b(D,x,h+4,-2,1,1,5) for x in (-r,r)],*pair(L,r,h+4,2))
        add('Travelling beam','Span the tracks with a bright beam. Mount the carriage in the middle.',
            b(roof,-r,h+5,0,n),b('iron_block',-1,h+6,0,3))
        add('Lifting hook','Rest the hook on a crate. Turn the end upward and run the cable to the beam.',
            b(F,0,1,0,2),b(A,0,2,0,3),b(A,2,3,0),b(D,0,3,0,1,h+2))
    elif name == 'observatory':
        add('Rotunda','Leave a three-wide entrance in the base of the sky room.',
            *[op for y in range(1,h+1) for op in border(wall,y,r)],b('air',-1,1,r,3,3),
            *pair(G,r,2,0,h-2),b(G,0,2,-r,1,h-2))
        add('Telescope','Set an angled copper telescope on a pivot. Fit the lens facing the sky.',
            b(D,0,1,-1,1,2),b('cut_copper',-1,3,-1,3),b('cut_copper',1,4,-1,2),b(G,2,5,-1))
        for a in range(r,0,-1):
            add('Dome band '+str(a),f'Step the dome inward to {2*a+1} blocks. Alternate glass with solid ribs.',
                *border(roof,h+r+1-a,a),*border(G,h+r+2-a,a))
        add('Star light','Close the dome with a beacon over the telescope.',b(L,0,h+r+1,0))
    elif name == 'mushroom':
        add('Hollow stem','Build a hollow white stem with an open front.',
            *[op for y in range(1,h+1) for op in border('white_concrete',y,1)],b('air',0,1,1,1,2))
        add('Gills','Fan pale ribs out from the top of the stem.',
            *[b(P,-r,h+1,z,n) for z in range(-r+1,r,2)],b(P,0,h+1,-r,1,1,n))
        add('Cap brim','Round the cap by cutting away the four corners.',
            square('red_concrete',h+2,r),*posts('air',r,h+2,1),*posts(L,r-1,h+2,1))
        add('White spots','Inset white patches near the edge of the red cap.',
            square('red_concrete',h+3,r-1),*posts('white_wool',r-2,h+3,1))
        add('Cap crown','Raise the centre and finish with a single pale spot.',
            square('red_concrete',h+4,r-2),b('white_wool',0,h+4,0))
    elif name == 'treehouse':
        add('Tree roots','Spread four roots at the base of a square trunk.',
            b(D,-2,1,0,5),b(D,0,1,-2,1,1,5),b(D,-1,1,-1,3,h,3))
        add('Branches','Run two forked branches out below the platform.',
            b(D,-r,h+1,0,n),b(D,0,h+1,-r,1,1,n-1))
        start = -(h+2)//2
        add('Tree stair','Climb straight across the front. Double the thickness beneath each raised tread.',
            *[b(P,start+y-1,y,r) for y in range(1,h+2)],
            *[b(D,start+y-1,y-1,r) for y in range(2,h+2)])
        add('Branch deck','Leave the stair edge open. Extend one landing block over the last riser.',
            b(F,-r,h+2,-r,n,1,n-1),b(F,start+h+1,h+2,r))
        add('Tree hut','Frame the hut with four posts. Screen the back with planks.',
            *posts(D,2,h+3,3),b(P,-1,h+3,-2,3,3),*pair(L,2,h+3,1))
        add('Leaf canopy','Spread two layers of leaves over the hut. Trim the top layer back.',
            square(H,h+6,r),*posts('air',r,h+6,1),square('birch_leaves',h+7,r-1))
    elif name == 'arbor':
        add('Garden arcade','Raise three pairs of columns along the garden walk.',
            *[op for z in (-r,0,r) for op in pair(wall,r,1,z,h)])
        add('Vine rails','Join the three column tops on each side with dark beams.',
            *[b(D,x,h+1,-r,1,1,n) for x in (-r,r)])
        for a in range(r-1,0,-1):
            add('Vine arch '+str(a),f'Curve the vines inward. Leave a gap of {2*a-1} between the rails.',
                *[b(H,x,h+r-a,-r,1,2,n) for x in (-a,a)])
        add('Garden skylight','Glaze the ridge and hang a lamp below each end.',
            b(G,0,h+r,-r,1,1,n),*[b(L,0,h+r-1,z) for z in (-r,r)])
    elif name == 'shrine':
        add('Temple posts','Set tall red columns one block in from the platform corners.',*posts('red_concrete',r-1,1,h))
        add('Offering niche','Raise a gold centrepiece between two lamps.',b(B,-1,1,-1,3),b(A,0,2,-1,1,2),*pair(L,1,2,-1))
        add('Lower eaves','Extend the first eave a block past the posts.',square(roof,h+1,r))
        add('Swept corners','Lift the four tips and recess the lantern tier.',
            *posts(A,r,h+2,1),*border(D,h+2,r-2),*border(G,h+3,r-2))
        add('Temple crown','Stack a smaller roof above the glass. Raise a gold finial at its peak.',
            square(roof,h+4,r-1),square(roof,h+5,r-2),b(A,0,h+6,0,1,2))
    elif name == 'pyramid':
        for a in range(r,0,-1):
            add('Temple tier '+str(r-a+1),f'Lay a {2*a+1} square terrace. Inlay three steps across the front.',
                square(wall,r-a+1,a),b(D,-1,r-a+1,a,3))
        add('Sun altar','Put a light between the golden altar blocks.',b(A,-1,r+1,0,3),b(L,0,r+1,0))
    elif name == 'obelisk':
        add('Stone dais','Offset the dark plinth one block inside the base.',square(B,1,r-1),square(D,2,r-2))
        add('Split spire','Separate the two uprights by one block to keep the sky visible.',
            *pair(wall,1,3,-1,h+3),*pair(wall,1,3,0,h+3),*pair(wall,1,3,1,h+3))
        add('Golden bands','Wrap both uprights with a single gold course.',*[b(A,x,h+6,-1,1,1,3) for x in (-1,1)])
        add('Needle tips','Taper each tip to one block. Leave the centre open.',*pair(roof,1,h+7,0,2),*pair(L,1,h+9,0))
    else:
        glazed = name == 'conservatory'
        add('Corner joinery',f'Raise the corners {h} blocks above the {name} floor.',*posts(D,r,1,h))
        add('Rear light',f'Glaze the rear of the {name}. Break the span with a centre post.',
            b(wall,1-r,1,-r,n-2,h),b(G,1-r,2,-r,n-2,h-2),b(D,0,1,-r,1,h))
        add('Side bays',f'Build the {name} sides with a low sill below the glass.',
            *[op for x in (-r,r) for op in (b(wall,x,1,1-r,1,h,n-2),b(G,x,2,1-r,1,h-1 if glazed else h-2,n-2))])
        if name == 'archive':
            add('Reading alcoves','Line the side walls with bookshelves. Leave the reading aisle open.',
                *[b('bookshelf',x,1,2-r,1,2,n-4) for x in (1-r,r-1)])
        elif glazed:
            add('Growing rows','Plant two rows under the glass, away from the main aisle.',
                *[b(H,x,1,1-r,1,1,n-2) for x in (1-r,r-1)])
        elif name == 'lodge':
            add('Sleeping nook','Place a pair of pillows at the back of a blue bed.',
                b('white_wool',1-r,1,1-r,2),b('blue_wool',1-r,1,2-r,2,1,2))
        add('Open portal',f'Frame the {name} entrance. Mount a lamp above each jamb.',
            *pair(D,r-1,1,r,h),b(D,1-r,h,r,n-2),*pair(L,r-1,h,r))
        if name == 'archive':
            add('Reading light','Set a square skylight into the flat roof above the reading aisle.',
                square(roof,h+1,r),square(G,h+1,r-2))
            add('Roof garden','Plant a border around the reading light.',*border(H,h+2,r-1))
        elif name == 'depot':
            for i,x in enumerate(range(-r,r+1,3),1):
                width = min(3,r-x+1)
                add('Roof tooth '+str(i),'Start low and step up toward the right. Glaze the high edge.',
                    *[b(G if j==2 else roof,x+j,h+1,-r,1,j+1,n) for j in range(width)])
        else:
            for i in range(r+1):
                y = h+1+(i//2 if name=='hangar' else i)
                a = r-i
                add('Roof rib '+str(i+1),f'Run the {name} roof along the full depth at level {y}. Keep the ends aligned.',
                    *[b(G if glazed and i%2 else roof,x,y,-r,1,1+(a>0),n) for x in sorted({-a,a})])


def silhouette(name, r, h, wall, roof, add):
    """Optional structural extensions, constrained to the same occupied lot."""
    b = box
    if name in EXTRA:
        add('Marker lights','Mark the four outer corners with low approach lights.',
            *[b(L,x,1,z) for x in (-r,r) for z in (-r,r)])
    elif name == 'rocket':
        add('Booster pods','Attach a pair of tall side boosters beside the lower fins. Cap both tubes.',
            *[op for x in (-r+1,r-1) for op in
              (b('iron_block',x,1,1,1,h+1,2),b(roof,x,h+2,1,1,1,2),b(L,x,h+3,1))])
    elif name == 'robot':
        add('Jet pack','Attach two engine stacks behind the shoulders and extend wings from the stacks.',
            *[b('iron_block',x,h,-2,1,6) for x in (-2,2)],
            b(roof,-r,h+3,-2,2*r+1),*[b(L,x,h+4,-2) for x in (-r,r)])
    elif name == 'radar':
        add('Receiver cage','Add a raised collar of alternating aerials around the dish.',
            *[op for x in (-r,r) for z in range(-r,r+1,2)
              for op in (b(D,x,h+4+r,z,1,2),b(L,x,h+6+r,z))])
    elif name == 'gantry':
        add('Operator cab','Build a glazed cab at the end of the overhead beam. Overhang its front.',
            b(D,r-1,h+6,-1,2,1,3),*ring(G,r-2,h+7,-1,3,3),b(roof,r-2,h+8,-1,3,1,4))
    elif name == 'observatory':
        add('Sky shutters','Frame both sides of the dome with stepped shutter tracks.',
            *[b(D,x,h+r+3-abs(x),z) for z in (-1,1) for x in range(-r,r+1) if abs(x)>0])
    elif name == 'mushroom':
        add('Young caps','Grow a cluster of smaller mushrooms around the main stem.',
            *[op for x in (1-r,r-1) for z in (1-r,r-1)
              for op in (b(P,x,1,z,1,2),b('orange_wool',x-1,3,z,3),b('orange_wool',x,3,z-1,1,1,3),b(L,x,3,z))])
    elif name == 'treehouse':
        add('Bird nest','Frame a bird nest among the leaves. Shade it with a second canopy.',
            *[b(D,x,h+8,z,1,2) for x in (-1,1) for z in (-1,1)],
            b(H,-2,h+10,-2,5,1,5),b(H,-1,h+11,-1,3,1,3))
    elif name == 'arbor':
        add('Screen walls','Infill the sides of the arcade with alternating slats and hanging leaves.',
            *[b(D,x,1,z,1,h) if z%2 else b(H,x,h-1,z,1,2)
              for x in (-r,r) for z in range(1-r,r) if z])
    elif name == 'shrine':
        add('Shrine screens','Wrap the rear and sides in red screens. Leave the entrance open.',
            b('red_concrete',2-r,1,1-r,2*r-3,h),b(G,2-r,2,1-r,2*r-3,h-2),
            *[b(D,x,1,z,1,h) for x in (1-r,r-1) for z in range(2-r,r-1,2)])
    elif name == 'pyramid':
        add('Summit temple','Raise four pillars over the upper terrace and bridge them with a canopy.',
            *[b(D,x,r+1,z,1,3) for x in (-1,1) for z in (-1,1)],
            b(roof,-2,r+4,-2,5,1,5),b(A,0,r+5,0))
    elif name == 'obelisk':
        add('Stone halo','Extend arms from the twin needles and join them in a rectangular halo.',
            b(roof,-r,h+1,0,r-1),b(roof,2,h+1,0,r-1),
            *[b(roof,x,h+2,0,1,8) for x in (-r,r)],b(roof,-r,h+10,0,2*r+1))
    elif name == 'archive':
        add('Clerestory','Lift a glazed reading lantern above the central skylight.',
            *ring(D,2-r,h+2,2-r,2*r-3,2*r-3),*ring(G,2-r,h+3,2-r,2*r-3,2*r-3),b(roof,1-r,h+4,1-r,2*r-1,1,2*r-1))
    elif name == 'depot':
        add('Roof vents','Stand two tall exhaust stacks on the first tooth. Fit a wide cap to each.',
            *[op for z in (-2,2) for op in (b(B,2-r,h+4,z,1,4),b(D,1-r,h+8,z,3))])
    else:
        # Timber ridge trusses or a glazed end wall close the tall gable.
        for z in (-r,r):
            add('Front truss' if z>0 else 'Rear truss','Set a stepped window over the end beam before fitting the rafters.',
                *[b(G if x else D,x,h+1,z,1,r-abs(x) if name!='hangar' else (r-abs(x))//2)
                  for x in range(1-r,r) if name!='hangar' or r-abs(x)>=2])


def build(spec):
    lots = layout(spec['kind'], spec['seed'])
    wall, roof = WOOD[spec['wall']], ROOF[spec['roof']]
    steps, topics, details, rooms, clear = [], [], [], {}, []
    def emit(phase, label, guide, ops):
        steps.append([phase,guide,ops])
        topics.append(label)

    # Disjoint foundations. Connect each front threshold to a common spine,
    # allowing streets to meet without ever placing the same block twice.
    end = max(z+r+2 for _,x,z,r,h in lots)+2
    street = {(i,j) for i in (-1,0,1) for j in range(end-2,end+1)}
    pads = set()
    for name,x,z,r,h in lots:
        n = 2*r+1
        pads.update((i,j) for i in range(x-r,x+r+1) for j in range(z-r,z+r+1))
        label = SUBJECTS[name][0]
        emit('foundation',label+' outline',f'Mark the {label.lower()} site with a {n} × {n} stone perimeter.',
             ring(B,x-r,0,z-r,n,n))
        emit('foundation',label+' floor',f'Fill the {n-2} × {n-2} opening inside the {label.lower()} outline.',
             [box(P if x else F,x-r+1,0,z-r+1,n-2,1,n-2)])
        rooms[label+' approach'] = [x,0,z+r+1]
        clear.extend([[x,y,z+r+1] for y in (1,2)])
    for x,y,z in rooms.values():
        connect((x,z),street,pads)
    emit('foundation','Connecting paths','Pave a three-wide entry. Branch off toward the centre of each front edge.',
         [box(P if i==0 else B,i,0,j) for i,j in sorted(street-pads,key=lambda p:(p[1],p[0]))])

    profiles = random.Random(spec['seed'] ^ 0x45E1)
    for name,x,z,r,h in lots:
        def add(label, guide, *ops):
            emit('shell',label,guide,[[m,x+i,y,z+j,w,rise,d] for m,i,y,j,w,rise,d in ops])
        if name == 'observatory':
            h = max(5,h)
        start = len(steps)
        workshop(name,r,h,wall,roof,add)
        if profiles.getrandbits(1) and name != 'volcano':
            silhouette(name,r,h,wall,roof,add)
            # Film the gable infill while the roof is still open.
            if name in ('hangar','lodge','conservatory'):
                first = topics.index('Roof rib 1',start)
                for series in (steps,topics):
                    series[first:] = series[-2:] + series[first:-2]
        if name in ('observatory','lodge','conservatory','archive','hangar','depot','arbor','shrine','gantry'):
            rooms[name.title()] = [x,0,z+1]
        if name == 'treehouse':
            rooms['Tree hut'] = [x, h+2, z+1]
        details.append(dict(name=name+' foundation',min=[x-r,0,z-r],max=[x+r,0,z+r],counts={B:8*r}))
    yard = spec.get('yard','garden')
    if yard == 'arch':
        emit('exterior','Street portal','Raise two pillars outside the entrance and bridge their tops.',
             [box(wall,x,0,end,1,6) for x in (-2,2)]+[box(D,-3,6,end,7),box(L,0,5,end)])
    elif yard == 'pond':
        emit('exterior','Reflecting pools','Edge the entrance with twin five-wide stone basins.',
             [op for x in (-7,3) for op in ring(B,x,0,end-1,5,5)])
    else:
        emit('exterior','Entry gardens','Frame the entrance with two raised beds and low hedges.',
             [op for x in (-5,3) for op in (box(wall,x,0,end,3),box(H,x,1,end,3))])
    emit('exterior','Entry lanterns','Frame the approach with two low lamps. Keep the centre stripe clear.',
         [op for x in (-1,1) for op in (box(D,x,1,end,1,2),box(L,x,3,end),box(roof,x,4,end))])
    if yard == 'pond':
        emit('water','Pool water','Pour along two adjacent sides inside each stone rim.',
             [box('water_bucket',x,0,end,3,1,3) for x in (-6,4)])
    details.append(dict(name='Entry lights',min=[-1,3,end],max=[1,3,end],counts={L:2}))
    rooms['Main walk'] = [0,0,end-1]
    kind = spec['kind']
    label, feature, _ = SUBJECTS[kind]
    partner = spec.get('partner') or next((k for k,*_ in lots[1:] if k in SUBJECTS[kind][2].split()),lots[1][0])
    if partner not in {k for k,*_ in lots[1:]}:
        raise ValueError('The visible companion must be in the build')
    companion = SUBJECTS[partner][0]
    title = f'{label} & {companion} with {feature.title()}'
    brief = dict(concept=f'{label} with {feature} and {len(lots)-1} connected builds.',
                 approach='Follow the central walk and turn at the paved branches.',
                 roof=f'Independent profiles over {len(lots)} plots. '+feature.capitalize()+' on the main plot.',
                 night='Twin lanterns mark the central walk.',entry=[0,0,end],
                 destinations=rooms,clear=clear,details=details)
    return dict(title=title,architecture=brief,steps=steps,topics=topics)
