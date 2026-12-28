"""Parametric two-storey sites. All instructions and quantities follow the chosen geometry."""
from planner import WOOD, ROOF

# roof construction, annex, furnishing, defining technique
DESIGNS={
 'castle':('parapet','keep','armory','crenellated walls'),
 'villa':('terrace','sunroom','lounge','glass balcony'),
 'windmill':('gable','mill','bakery','windmill sails'),
 'lighthouse':('terrace','beacon','charts','lantern room'),
 'pagoda':('tiers','garden','altar','upturned eaves'),
 'greenhouse':('dome','sunroom','plants','glass roof'),
 'library':('gable','archive','shelves','reading gallery'),
 'chalet':('gable','chimney','lounge','timber gable'),
 'cottage':('hip','garden','bakery','garden pergola'),
 'watchtower':('parapet','beacon','charts','lookout deck'),
 'workshop':('hip','chimney','armory','brick chimney'),
 'inn':('gable','archive','bar','timber balcony'),
}
B='stone_bricks'
D='dark_oak_planks'
F='oak_planks'
P='birch_planks'
G='light_blue_stained_glass'
L='sea_lantern'
A='gold_block'
H='oak_leaves'
def box(m,x,y,z,w=1,h=1,d=1):return [m,x,y,z,w,h,d]

def ring(m,x,y,z,w,d):
    return [box(m,x,y,z,w),box(m,x+w-1,y,z+1,1,1,d-2),
            box(m,x,y,z+d-1,w),box(m,x,y,z+1,1,1,d-2)]

def build(spec):
    kind=spec['kind']
    style,annex,room,feature=DESIGNS[kind]
    wall,roof=WOOD[spec['wall']],ROOF[spec['roof']]
    r,t,shift,bal,walk=spec['shape']
    n,d=2*r+1,2*t+1
    x,z=-r-3,shift
    steps=[]; topics=[]
    def add(phase,name,tip,*ops):
        steps.append([phase,tip,list(ops)])
        topics.append(name)
    def shell(*a):add('shell',*a)
    def up(*a):add('upper',*a)
    def top(*a):add('roof',*a)
    def yard(*a):add('exterior',*a)
    b=box
    add('foundation','Stone outline',f'Mark a {n} × {d} rectangle. Keep the middle clear.',*ring(B,-r,0,-t,n,d))
    add('foundation','Floorboards',f'Fill the {n-2} × {d-2} opening with planks.',b(F,1-r,0,1-t,n-2,1,d-2))
    add('foundation','Side wing',f'On the left, start {t-z-2} blocks back from the front. Lay a 5 × 5 floor.',
        *ring(B,x-2,0,z-2,5,5),b(P,x-1,0,z-1,3,1,3))
    shell('Timber frame','Raise four corner posts to level 4. Add two more beside the front door.',
          *[b(D,i,1,j,1,4) for i,j in [(-r,-t),(r,-t),(r,t),(2,t),(-2,t),(-r,t)]])
    shell('Rear windows','Leave a post between the two windows. Put glass above each sill.',
          b(wall,1-r,1,-t,n-2,4),b(D,0,1,-t,1,4),*[b(G,i,2,-t,r-2,2) for i in (2-r,1)])
    shell('Stair wall','Add a window next to the stairs. Leave the corners solid.',
          b(wall,r,1,1-t,1,4,d-2),b(G,r,2,-2,1,2,5))
    shell('Connecting doorway','Open a doorway 3 blocks wide into the wing. Cap it with a beam.',
          b(wall,-r,1,1-t,1,4,d-2),b('air',-r,1,z-1,1,3,3),b(D,-r,4,z-1,1,1,3))
    shell('Front bays','Fit the two front windows. Use a solid sill below each one.',
          *[op for i in (1-r,3) for op in (b(wall,i,1,t,r-3,4),b(G,i,2,t,r-3,2))])
    shell('Entry arch','Bridge the door posts with a beam. Put a lamp at its centre.',
          b(D,-1,4,t,3),b(L,0,4,t),*[b(D,i,3,t) for i in (-1,1)])
    shell('Wing posts','Raise the outside corners four blocks high.',
          *[b(D,i,1,j,1,4) for i in (x-2,x+2) for j in (z-2,z+2)])
    shell('Wing windows','Build a low sill and three panes above it on all three sides.',
          *[op for j in (z-2,z+2) for op in (b(wall,x-1,1,j,3),b(G,x-1,2,j,3,3))],
          b(wall,x-2,1,z-1,1,1,3),b(G,x-2,2,z-1,1,3,3))
    furnishing,object_name={'armory':('iron_block','tool bench'),'lounge':('blue_wool','sofa'),
        'bakery':('cut_copper','counter'),'charts':('bookshelf','map shelf'),'altar':(A,'altar'),
        'plants':(H,'seed beds'),'shelves':('bookshelf','shelves'),'bar':('acacia_planks','counter')}[room]
    shell('Main room',f'Place the {object_name} along the back wall. Add a lamp at each end.',
          b(furnishing,-3,1,1-t,6,3 if room=='shelves' else 1),*[b(L,i,1,1-t) for i in (-4,3)])
    shell('Side room','Make a bench under the side window. Add a reading light.',
          b('acacia_planks',x-1,1,z-1,1,1,3),b(L,x-1,2,z-1))
    shell('Table and seats','Set a table on the left. Leave space to walk around it.',
          b(P,-3,1,0,2),*[b('green_wool',-3,1,i) for i in (-1,1)])
    add('access','Staircase',f'Start {t-2} blocks behind the door on the right. Climb five steps towards the back.',
        *[b(D,r-2,i+1,2-i,2) for i in range(5)],*[b(D,r-2,i,2-i,2) for i in range(1,5)])
    up('Floor frame','Join the posts at level 5. Run beams along all four walls.',*ring(D,-r,5,-t,n,d))
    up('Upper floor','Leave a two-wide stair opening. Keep the landing at the back clear.',
       b(P,1-r,5,1-t,n-4,1,d-2),b(P,r-2,5,1-t,2,1,t-3),b(P,r-2,5,2,2,1,t-2))
    up('Stair rail','Run a low railing beside the stair opening. Light the landing.',
       b(D,r-3,6,-2,1,1,4),b(L,r-3,7,-2))
    up('Wing ceiling','Cover the side room with a 5 × 5 deck.',b(F,x-2,5,z-2,5,1,5))
    up('Upper corners','Raise the four corner posts another three blocks.',
       *[b(D,i,6,j,1,3) for i in (-r,r) for j in (-t,t)])
    up('Gallery windows','Repeat the back windows upstairs. Keep the middle post.',
       b(wall,1-r,6,-t,n-2,3),b(G,2-r,6,-t,n-4,2),b(D,0,6,-t,1,3))
    up('Side windows','Build a narrow frame around each side window.',
       *[op for i in (-r,r) for op in (b(wall,i,6,1-t,1,3,d-2),b(G,i,6,2-t,1,2,d-4))])
    up('Balcony door','Leave a three-wide door in the middle. Frame it with timber.',
       b(wall,1-r,6,t,n-2,3),b('air',-1,6,t,3,2),*[b(D,i,6,t,1,3) for i in (-2,2)],
       *[b(G,i,6,t,r-3,2) for i in (1-r,3)])
    if kind in ('inn','cottage','villa','chalet'):
        up('Sleeping loft','Place two white pillows and a double bed in the far left corner.',
           b('white_wool',2-r,6,1-t,2),b('blue_wool',2-r,6,2-t,2,1,2))
    else:
        up('Upper gallery','Add a desk, seat and lamp below the rear window.',
           b(P,2-r,6,1-t,3),b(L,2-r,7,1-t),b('green_wool',3-r,6,3-t))
    up('Balcony supports','Extend a porch outside the door. Add two support posts.',
       b(B,-bal,0,t+1,2*bal+1,1,2),*[b(D,i,1,t+2,1,4) for i in (-bal,bal)])
    up('Balcony deck',f'Lay a balcony {2*bal+1} blocks wide above the porch.',b(F,-bal,5,t+1,2*bal+1,1,2))
    up('Balcony rail','Place the railing along the front and sides. Light the corners.',
       b(G if style=='terrace' else D,-bal,6,t+2,2*bal+1),
       *[op for i in (-bal,bal) for op in (b(D,i,6,t+1),b(L,i,7,t+2))])
    # Annexes are deliberately offset from the main ridge. Keep the roof's return clear.
    if annex in ('keep','mill','beacon','archive'):
        rise={'keep':6,'mill':5,'beacon':7,'archive':4}[annex]
        cap=6+rise
        for y in range(6,cap,3):
            levels=min(3,cap-y)
            up('Tower course '+str(y),f'Build {levels} hollow courses. Line up the slit windows at the front.',
               *[op for h in range(y,y+levels) for op in ring('bricks' if annex=='mill' else wall,x-2,h,z-2,5,5)],
               b(G,x,y,z+2,1,levels),b(G,x-2,y,z,1,levels))
        up('Tower crown','Close the shaft with a square platform. Light the front corners.',
           b(D,x-2,cap,z-2,5,1,5),*[b(L,i,cap,z+2) for i in (x-2,x+2)])
        if annex=='beacon':
            up('Lantern room','Build a glass lantern room with a bright centre and four posts.',
               *[op for h in (cap+1,cap+2) for op in ring(G,x-2,h,z-2,5,5)],
               *[b(D,i,cap+1,j,1,2) for i in (x-2,x+2) for j in (z-2,z+2)],b(L,x-1,cap+1,z-1,3,2,3))
            cap+=2
        if annex=='keep':
            up('Battlements','Leave a one-block gap between the teeth on each tower wall.',
               *[b(B,x+i,cap+1,z+j) for i in (-2,0,2) for j in (-2,0,2) if i or j])
        else:
            up('Spire','Step the tower roof in by one block per level. Add a gold finial.',
               b(roof,x-2,cap+1,z-2,5,1,5),b(roof,x-1,cap+2,z-1,3,1,3),b(A,x,cap+3,z))
        if annex=='mill':
            up('Windmill sails','Fit four arms to the hub. Offset the cloth by one block on each blade.',
               b(D,x,9,z+3),b(D,x-2,9,z+4,5),b(D,x,6,z+4,1,7),b(A,x,9,z+4),
               b('white_wool',x+1,6,z+4,1,3),b('white_wool',x-1,10,z+4,1,3),
               b('white_wool',x-2,8,z+4,2),b('white_wool',x+1,10,z+4,2))
    elif annex=='chimney':
        up('Brick chimney','Raise a narrow brick chimney on the side roof. Keep the flue hollow.',
           *[op for y in range(6,13) for op in ring('bricks',x-1,y,z-1,3,3)])
        up('Chimney cap','Add a stone lip above the flue. Keep the centre open.',*ring(B,x-1,13,z-1,3,3))
    else:
        up('Garden columns','Raise four columns above the side wing. Plant the back edge.',
           *[b(D,i,6,j,1,3) for i in (x-2,x+1) for j in (z-2,z+2)],b(H,x-1,6,z-2,2))
        up('Sun shade','Space the rafters two blocks apart. Hang two lights below.',
           *[b(D,i,9,z-2,1,1,5) for i in (x-2,x+1)],*[b(roof,x-2,10,j,4) for j in (z-2,z,z+2)],
           *[b(L,x-1,9,j) for j in (z-2,z+2)])
        if annex=='sunroom':
            up('Glass canopy','Fill the gaps above the side garden with glass.',
               *[b(G,x-2,10,j,4) for j in (z-1,z+1)],b(G,x-2,6,z-1,1,3,3))
    top('Roof frame','Join the upper posts. Add an overhang at the front and back.',
        *ring(D,-r,9,-t,n,d),*[b(roof,-r,9,j,n) for j in (-t-1,t+1)])
    if style in ('terrace','parapet'):
        top('Roof terrace','Cover the top floor. Leave a strip of glass over the stairs.',
            b(roof,1-r,9,1-t,n-2,1,d-2),b(G,r-2,9,-2,2,1,4))
        if style=='parapet':
            top('Parapet','Run a stone border around the roof.',*ring(B,-r,10,-t,n,d))
            top('Crenellations','Alternate blocks and gaps on all four sides.',
                *[b(B,i,11,j) for i in range(-r,r+1,2) for j in (-t,t)],
                *[b(B,i,11,j) for i in (-r,r) for j in range(2-t,t,2)])
        else:
            top('Rooftop planting','Line the roof with glass. Add a planter on the left.',
                *ring(G,-r,10,-t,n,d),b(H,1-r,10,1-t,2,1,d-2))
    elif style=='gable':
        for k in range(t,0,-1):
            y=10+t-k
            top(f'Gable level {y}',f'At level {y}, move each slope in one block. Add a window at each end.',
                *[b(roof,-r,y,j,n) for j in (-k,k)],*[b(roof,1-r,y,j,n-2) for j in (1-k,k-1)],*[op for i in (-r,r) for op in
                (b(wall,i,y,1-k,1,1,2*k-1),b(G,i,y,0))])
        top('Ridge','Join the two slopes along the ridge. Cap both ends with gold.',
            b(D,-r,10+t,0,n),*[b(A,i,11+t,0) for i in (-r,r)])
    else:
        for i in range(t):
            y=10+i
            ops=ring(roof,-r+i,y,-t+i,n-2*i,d-2*i)
            if style=='tiers' and i in (1,3):
                ops.extend(b(A,a,y,j) for a in (-r+i-1,r-i+1) for j in (-t+i-1,t-i+1))
            if i<t-1:ops+=ring(G if style=='dome' else roof,1-r+i,y,1-t+i,n-2*i-2,d-2*i-2)
            top('Roof layer '+str(i+1),f'Build a {n-2*i} × {d-2*i} roof course. Step in one block for the next.',
                *ops)
        top('Skylight','Close the centre with glass. Place a beacon on top.',
            b(G,t-r,9+t,0,n-2*t),b(L,0,10+t,0))
    yard('Garden walk',f'Lay a path three blocks wide and {walk} long from the porch.',
         b(B,-1,0,t+3,3,1,walk),b(P,0,0,t+3,1,1,walk))
    yard('Path lanterns','Build two low lanterns beside the path. Add dark caps.',
         *[op for i in (-2,2) for op in (b(B,i,0,t+4,1,2),b(L,i,2,t+4),b(D,i,3,t+4))])
    # A street-facing detail changes the profile and teaches a second technique.
    if kind in ('castle','watchtower'):
        yard('Gate towers','Raise two hollow gate towers outside the porch. Leave five blocks between the towers.',
             *[op for a in (-5,3) for y in range(5) for op in ring(B,a,y,t+3,3,3)])
        yard('Gatehouse','Bridge the two towers above the lamps. Leave the central arch open.',
             b(D,-5,5,t+3,11,1,3),*[b(B,i,4,t+3) for i in (-2,2)],b(L,0,4,t+3))
        yard('Gate teeth','Leave gaps along the top of the gate. Mark each end with a lamp.',
             *[b(B,i,6,t+5) for i in range(-5,6,2)],*[b(L,i,7,t+5) for i in (-5,5)])
    elif kind in ('chalet','cottage','inn'):
        yard('Bay window','Extend the left front window by one block. Put glass on a deep sill.',
             b(B,1-r,0,t+1,r-4,2),b(G,1-r,2,t+1,r-4,2),b(D,1-r,4,t+1,r-4))
        yard('Window awning','Carry the awning one row past the glass. Hang lights under its ends.',
             b(roof,-r,5,t+1,r-3,1,2),*[b(L,i,4,t+2) for i in (-r,-4)])
    elif kind=='pagoda':
        yard('Temple gates','Build a red gateway in front of the porch. Let the top bar overhang both pillars.',
             *[b('red_concrete',i,0,t+5,1,6) for i in (-3,3)],b('red_concrete',-2,4,t+5,5),
             b(D,-5,6,t+5,11),*[b(A,i,7,t+5) for i in (-5,5)])
    elif kind in ('greenhouse','villa','library'):
        yard('Reading terrace','Extend a five-wide terrace on the right. Add a low step by the path.',
             b(P,r+1,0,-2,5,1,7),b(B,r+1,0,5,5))
        yard('Shade frame','Set four posts on a 5 × 7 rectangle. Join the front and back pairs.',
             *[b(D,i,1,j,1,4) for i in (r+1,r+5) for j in (-2,4)],
             *[b(D,r+1,5,j,5) for j in (-2,4)])
        yard('Green canopy','Run three planted strips between the beams. Light both corners.',
             *[b(H,i,5,-1,1,1,5) for i in (r+1,r+3,r+5)],*[b(L,i,4,3) for i in (r+1,r+5)])
        yard('Terrace path','Connect the terrace to the entrance with a stone path.',
             b(B,bal+1,0,t+2,r+4-bal),b(B,r+2,0,6,1,1,t-3))
    elif kind in ('lighthouse','windmill','workshop'):
        yard('Side landing','Extend a raised landing to the left of the path. Add two posts at the end.',
             b(F,-9,0,t+3,7,1,3),b(F,-2,0,t+3),*[b(D,-9,1,j,1,3) for j in (t+3,t+5)])
        yard('Landing rail','Use a low rail along each edge. Carry the lights above the rail.',
             *[b(D,-8,1,j,5) for j in (t+3,t+5)],*[b(L,-9,4,j) for j in (t+3,t+5)])
    if kind in ('castle','watchtower','pagoda'):
        yard('Banners','Hang two narrow banners off the front corners. Cap each with a gold block.',
             *[op for i in (-r,r) for op in (b('red_wool',i,5,t+1,1,4),b(A,i,9,t+2))])
    elif spec['yard']=='pond' or (spec['yard']=='garden' and kind in ('lighthouse','windmill','workshop')):
        yard('Pond outline','Make a stone rim around a three-wide pool on the right.',*ring(B,3,0,t+3,5,5))
        add('water','Fill the pond','Pour along two edges of the pool, starting at the same corner.',b('water_bucket',4,0,t+4,3,1,3))
    elif spec['yard']=='arch':
        yard('Garden arch','Build two pillars at the path entrance. Bridge the top and hang a lamp.',
             *[b(B,i,0,t+2+walk,1,5) for i in (-2,2)],b(D,-3,5,t+2+walk,7),b(L,0,4,t+2+walk))
    else:
        yard('Hedge beds','Plant a pair of L-shaped beds outside the porch.',
             *[op for i in (-4,4) for op in (b(H,i,0,t+3,1,2,walk),b(H,min(i,i//2),0,t+3,3))])
    title=f"{spec['roof'].title()} {kind.title()} with {feature.title()}"
    brief=dict(concept=f'A two-storey {kind} with {feature} and a {annex}.',
        approach='A lit path runs under the balcony. Turn left for the side room and right for the stairs.',
        roof=f'{style.title()} roof with a separate {annex} to the left.',night='Paired garden lamps repeat at the balcony.',
        entry=[0,0,t+3],destinations={'Hall':[0,0,0],'Wing':[x,0,z],'Landing':[r-1,5,-3],
          'Gallery':[0,5,0],'Balcony':[0,5,t+1]},clear=[[0,h,t] for h in (1,2,6,7)],
        details=[dict(name='Balcony lights',min=[-bal,7,t+2],max=[bal,7,t+2],counts={L:2}),
                 dict(name='Wing posts',min=[x-2,1,z-2],max=[x+2,4,z+2],counts={D:4*4})],
        room_view=dict(stand=[1,0,0],eye=[0,3,2],target=[-1,2,2-t],slide=[-1,0,0]))
    if spec.get('mirror'):
        # Reflect the measured footprint before compiling, including its circulation and camera.
        def swap(text):
            return text.replace('left','~').replace('right','left').replace('~','right')
        for step in steps:
            step[1]=swap(step[1])
            for op in step[2]:
                op[1]=1-op[1]-op[4]
        for key in ('roof','approach'):brief[key]=swap(brief[key])
        for v in [brief['entry'],*brief['clear'],*brief['destinations'].values(),*brief['room_view'].values()]:
            v[0]=-v[0]
        for part in brief['details']:
            lo,hi=part['min'],part['max']
            lo[0],hi[0]=-hi[0],-lo[0]
    return dict(title=title,architecture=brief,steps=steps,topics=topics)
