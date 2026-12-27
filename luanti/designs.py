"""Local parametric plans. Briefs are never evaluated as code."""
import re,json
from pathlib import Path

class Unsupported(ValueError):pass

def design(brief):
    b=' '+re.sub(r'[^a-z0-9]+',' ',brief.lower())+' '
    def has(*terms):return any(' '+t+' ' in b for t in terms)
    if has("cove"):return json.loads((Path(__file__).parent/"Cove.json").read_text()),False
    if has("villa","mansion","pool house"):return json.loads((Path(__file__).parent/"Cove.json").read_text()),False
    chapters=[]
    def ch(phase,guide,*ops):
        i=len(chapters)%4
        chapters.append(dict(phase=phase,guide=guide,ops=ops,side=[15,-32,35,-10][i],view=['observer','rear','front','first'][i]))
    def box(m,x,y,z,w=1,h=1,d=1):return [m,x,y,z,w,h,d]
    def ring(m,r,y,h=1):
        return [box(m,-r,y,-r,2*r+1,h,2*r+1),box('air',1-r,y,1-r,2*r-1,h,2*r-1)]
    scale=1 if has('big','large','giant','huge','tall','mega') else -1 if has('tiny','small','mini','little') else 0
    stone='stone_bricks';wood='spruce_planks';glass='light_blue_stained_glass';lamp='sea_lantern'
    light='smooth_quartz';dark='polished_blackstone'
    color=next((m for t,m in [('red','red_concrete'),('black','black_concrete'),('gold','gold_block'),('blue','blue_wool'),('cyan','cyan_concrete'),('yellow','yellow_concrete'),('green','green_wool'),('white','white_concrete'),('orange','acacia_planks'),('copper','cut_copper')] if has(t)),None)
    material=next((m for t,m in [('sandstone','sandstone'),('brick','bricks'),('birch','birch_planks'),('dark oak','dark_oak_planks'),('oak','oak_planks'),('stone',stone),('quartz',light),('spruce',wood),('blackstone',dark)] if has(t)),None)
    pool=has('pool','swimming') and not has('no pool','without pool')
    if has('lighthouse','beacon','light house'):
        title='Harbour Lighthouse'
        r=3+scale;top=13+scale*3;bands=color or 'red_concrete'
        ch('foundation','Build a square base.',box(material or stone,-r-1,0,-r-1,2*r+3,1,2*r+3))
        for y in range(1,top,3):
            ops=ring(bands if (y//3)%2 else light,r,y)
            ops+=ring(bands if (y//3)%2 else light,r,y+1,min(2,top-y-1)) if top-y>1 else []
            ops.append(box('air' if y==1 else glass,0,y,r,1,min(2,top-y)))
            ch('shell','Build the next wall section. Keep the front opening clear.',*ops)
        ch('upper','Extend the gallery out by one block.',box(dark,-r-1,top,-r-1,2*r+3,1,2*r+3))
        ch('upper','Stack three lamps in the middle. Build glass walls around them.',box(lamp,0,top+1,0,1,3,1),*ring(glass,2,top+1,3))
        ch('roof','Make each roof layer smaller. Put gold on top.',*[box(bands,-j,top+7-j,-j,2*j+1,1,2*j+1) for j in (3,2,1)],box('gold_block',0,top+7,0))
        front=r+1
    elif has('castle','fort','fortress','keep','tower','watchtower','kila'):
        single=has('tower','watchtower') and not has('castle','fortress')
        title='Highland Watchtower' if single else 'Four Towers Castle'
        r=4+scale if single else 7+scale*2
        h=(11 if single else 6)+2*scale
        wall=material or stone;trim=color or dark
        ch('foundation','Mark a square courtyard with a stone floor.',box('cobblestone',-r,0,-r,2*r+1,1,2*r+1))
        ch('shell','Build the walls. Leave a gate 3 blocks wide.',*ring(wall,r,1,h),box('air',-1,1,r,3,3),*[box(glass,x,h-2,r,1,2) for x in (-r+2,r-2)])
        ch('upper','Add a flat layer on top of the walls.',box(wall,-r,h+1,-r,2*r+1,1,2*r+1) if single else ring(wall,r,h+1)[0],*([] if single else [ring(wall,r,h+1)[1]]))
        if not single:
            for i in (-r,r):
                for j in (-r,r):
                    ch('upper','Build a corner tower. Make the top wider than the base.',box(wall,i-1,h+2,j-1,3,4,3),box(trim,i-2,h+6,j-2,5,1,5),*[box(wall,i+a,h+7,j+b,1,2) for a in (-2,2) for b in (-2,2)],box(lamp,i,h+7,j))
        ch('roof','Leave a gap of one block between blocks along the top.',*[box(trim,x,h+2,z) for k in range(-r+(0 if single else 2),r+(1 if single else -1),2) for x,z in [(k,r),(k,-r),(r,k),(-r,k)]])
        ch('exterior','Hang two bright lamps beside the gate.',*[box(lamp,x,3,r+1) for x in (-2,2)])
        front=r+2
    elif has('pyramid','ziggurat'):
        title='Sun Temple';r=8+scale*3
        for k in range(r,0,-1):
            ch('foundation' if k==r else 'shell','Step in by one block on every side.',box(material or 'sandstone',-k,r-k,-k,2*k+1,1,2*k+1))
        ch('roof','Put one block on top.',box(color or 'gold_block',0,r,0))
        front=r
    elif has('bridge'):
        title='Lantern Bridge';r=8+scale*3;deck=material or wood
        ch('foundation','Anchor the two end supports.',*[box(stone,x,0,-2,2,2,5) for x in (-r,r-1)])
        ch('shell','Step inward to form the arch.',*[box(stone,x,2,-2,4,1,5) for x in (-r+1,r-4)])
        ch('upper','Run the deck across the opening.',box(deck,-r-1,3,-2,2*r+3,1,5))
        ch('upper','Fit glass rails on both sides.',*[box(glass,-r,4,z,2*r+1) for z in (-2,2)])
        ch('roof','Build posts at both ends. Put a lamp on each post.',*[box(color or dark,x,4,z,1,3) for x in (-r-1,r+1) for z in (-2,2)],*[box(lamp,x,7,z) for x in (-r-1,r+1) for z in (-2,2)])
        front=2
    elif has('pagoda','temple','japanese'):
        title='Mountain Pagoda';r=6+scale
        ch('foundation','Start with a stone platform.',box(stone,-r,0,-r,2*r+1,1,2*r+1))
        for i in range(3):
            k=r-i-2;y=1+i*6
            ch('shell','Frame the room with four red columns and glass walls.',*ring(glass,k,y,4),*[box(color or 'red_concrete',x,y,z,1,4) for x in (-k,k) for z in (-k,k)],box('air',0,y,k,1,3))
            ch('shell','Extend the roof past the walls. Raise each corner.',box(material or dark,-k-2,y+4,-k-2,2*k+5,1,2*k+5),box(wood,-k-1,y+5,-k-1,2*k+3,1,2*k+3),*[box(material or dark,x,y+5,z) for x in (-k-2,k+2) for z in (-k-2,k+2)])
        ch('roof','Finish with a golden spire.',box('gold_block',0,19,0,1,3))
        front=r
    elif has('cottage','cabin','house','home','hut','ghar','bungalow','villa','mansion'):
        modern=has('modern','luxury','bungalow','villa','mansion')
        title='Glass Garden House' if modern else 'Pine Ridge Cabin'
        r=5+scale;z=r-1;front=z+1
        wall=material or (light if modern else 'oak_planks')
        trim=color or (dark if modern else 'dark_oak_planks')
        ch('foundation',f'Lay a {2*r+1} by {2*z+1} plank floor.',box(wood,-r,0,-z,2*r+1,1,2*z+1))
        ch('shell','Raise the walls around a three-block-high entrance.',box(wall,-r,1,-z,2*r+1,4,2*z+1),box('air',1-r,1,1-z,2*r-1,4,2*z-1),box('air',0,1,z,1,3),*[box(glass,x,2,j,r-2,2) for x in (-r+1,2) for j in (-z,z)],*[box(glass,x,2,-z+1,1,2,2*z-1) for x in (-r,r)],*[box(trim,x,1,j,1,4) for x in (-r,r) for j in (-z,z)])
        if modern:
            ch('roof','Extend the roof past the walls. Add a skylight in the middle.',box(trim,-r-1,5,-z-1,2*r+3,1,2*z+3),box('glass',-2,5,-1,5,1,3))
        else:
            for i in range(r+1):
                k=r-i
                ch('roof','Move each side of the roof in one block as you go up.',box(wall,-k,5+i,-z,2*k+1,1,2*z+1),box('air',-k,5+i,1-z,2*k+1,1,2*z-1),*[box(trim,x,5+i,-z-1,1,1,2*z+3) for x in (-k-1,k+1)])
            ch('roof','Cover the ridge with a continuous beam.',box(trim,0,6+r,-z-1,1,1,2*z+3))
        ch('interior','Add a bench, a reading lamp and a shelf.',box('bookshelf',1-r,1,1-z,2,2),box(lamp,r-1,1,1-z),box('blue_wool',1,1,0,3))
        ch('exterior','Frame the front path with hedges and lights.',*[box('oak_leaves',x,0,z+1,r-1,2) for x in (-r,2)],*[box(lamp,x,2,z+1) for x in (-r,r)])
    elif has('pool','pond'):
        title='Garden Pool';front=-5;pool=True
        ch('foundation','Set the back edge of the garden.',box(material or stone,-5,0,-6,11))
    else:raise Unsupported('Offline choices include house, villa, cabin, lighthouse, castle, tower, bridge, pagoda, pyramid and pool. For another idea, configure a model or use --plan.')
    if has('garden','trees','hedges') and title not in ('Garden Pool','Garden Fountain'):
        ch('exterior','Line the approach with low hedges.',*[box('oak_leaves',x,0,front+1,2,2,4) for x in (-7,6)])
    if pool:
        z=front+2
        ch('exterior','Leave a nine by five basin inside the pool rim.',box(color or light,-5,0,z,11,1,7),box('air',-4,0,z+1,9,1,5),*[box(lamp,x,1,j) for x in (-5,5) for j in (z,z+6)])
        ch('water','Pour along two adjacent edges to fill the basin.',box('water_bucket',-4,0,z+1,9,1,5))
    return dict(title=title,chapters=chapters,social=social(title)),False
def social(title):
    desc=f'Watch {title} take shape block by block in this scripted Luanti time-lapse. #VoxelArt #BuildIdeas'
    return dict(youtubeShorts=dict(title=title+' | Block build #Shorts',description=desc),instagram=dict(caption=desc),youtubeLong=dict(title=title+' | Block by block',description=desc,tags=['voxel art','building','timelapse']))
