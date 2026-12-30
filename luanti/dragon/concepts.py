"""Optional open-ended 3-D briefs from the existing zero-price model connection.

Only data enters the voxel compiler. No code, captions, free-form text, links,
file names or command strings from a feed or model are used.
"""
import math

# Words are for naming and public title safety, not a map of modelled objects.
# The same bounded solid operations can make subjects we have never built.
WORDS=set("""
acorn anchor anvil apple aquarium arch armadillo arrow asteroid axe axolotl
badger balloon bamboo barn barrel bat beacon bear bee beetle bell bird blade
boat bonsai book boot bottle boulder bowl box branch bridge butterfly cabin
cactus camera candle cannon canoe car carriage cart castle cat cave cavern
chain chair chandelier chariot cherry chest chicken chimney chipmunk city
claw cliff cloud cobra coin comet compass coral crab crane crown crystal
cup deer desk dish dolphin door dragon dragonfly duck eagle egg elephant
engine eye falcon feather fern fire fish flower forge fortress fountain fox
frog fruit galaxy garden gate gear gem ghost giraffe globe golem goose
guitar hammer harbor harp hawk helmet hive honey horn horse hourglass ice
island jellyfish key kite koi lamp lantern leaf library lighthouse lily lion
lizard lotus machine manta mask mill mine mirror moon moth mountain mushroom
nest octopus orb orchid owl palace panda parrot pavilion pearl penguin petal
phoenix piano pine planet platform pond pumpkin pyramid rabbit raccoon rail
raven ray reef ring robot rocket rose sail satellite scorpion sea serpent
shark sheep shell shield ship shoe shrine snail snake snowflake sparrow spider
spire squid stag star station statue stone submarine sun sword telescope
temple tiger tower train tree trident tunnel turtle vault volcano waterfall
whale wheel windmill wing wolf world airship antler aurora blossom cactus
canopy cathedral celestial chime clock clockwork copper crescent desert
driftwood emerald fantasy floating forest frozen giant glass golden ice
iron lunar moss mountain ocean prism rainbow river royal sky snow solar
steam storm sunken tropical underwater winged winter wooden workshop
""".split())
LABELS={
    'base':('Set the footprint','Measure the outside edges before adding height.'),
    'rim':('Trim the rim','Keep the outer line one block proud of the surface.'),
    'body':('Build the main volume','Start near the middle and step out toward each end.'),
    'head':('Round the head','Stack the widest rows through the middle of the head.'),
    'eyes':('Set the eyes','Use contrasting blocks so both eyes read from a distance.'),
    'tail':('Curve the tail','Step the curve one layer at a time. Check the side view.'),
    'wings':('Spread the wings','Match the two wings around the centre line.'),
    'feet':('Anchor the feet','Mark the outside positions before filling the centres.'),
    'supports':('Raise the supports','Use the same reference height across the frame.'),
    'shell':('Shape the shell','Check the curve from two sides before closing it.'),
    'arches':('Connect the arches','Work inward from each side toward the high point.'),
    'lights':('Place the lights','Space the glowing blocks along the silhouette.'),
    'engine':('Build the engine','Frame the centre before adding the surrounding parts.'),
    'deck':('Lay the deck','Keep the top edge level from end to end.'),
    'crown':('Finish the crown','Mark the tallest point and step down toward both edges.'),
    'spines':('Raise the spines','Taper the tips and leave gaps between them.'),
    'frame':('Outline the frame','Trace the longest edges first.'),
    'detail':('Carve the details','Check the profile from the front and side.'),
    'core':('Shape the core','Use the centre as the reference for each outer layer.'),
    'trim':('Run the trim','Follow the outline and step the corners.'),
    'fins':('Fan the fins','Build out from the widest part of the body.'),
}
OPS=('box','ball','tube','ring','rod')
def compile_scene(spec,seed):
    from sculpture import Scene, bounds
    from formwork import PALETTES
    from director import program
    if set(spec)!={'name','palette','stages'}:raise ValueError('Unexpected brief')
    name=spec['name']
    parts=name.split()
    if not (1<=len(parts)<=3 and name==' '.join(parts) and len(name)<=26 and
            len(set(parts))==len(parts) and all(k in WORDS for k in parts)):
        raise ValueError('Unapproved name')
    stages=spec['stages']
    if not isinstance(stages,list) or not 6<=len(stages)<=10:raise ValueError('Lesson count')
    palette=PALETTES[spec['palette']]+('concrete_black','concrete_red','ironblock')
    title=name.title()+' Sculpture'
    s=Scene(parts[-1],title,'','mountain',seed)
    used=set()
    for i,(label,ops) in enumerate(stages):
        if label in used or not 1<=len(ops)<=8:raise ValueError('Invalid steps')
        used.add(label)
        action,note=LABELS[label]
        s.step(action,note,(-18,22,-11,17)[i%4],15)
        for op,material,*v in ops:
            if (op not in OPS or type(material)!=int or not 0<=material<len(palette)
                or len(v)!={'ball':6,'box':6,'rod':6,'tube':7,'ring':4}[op]
                or any(type(t)!=int or not -30<=t<=40 for t in v)):
                raise ValueError('Unexpected primitive')
            m=palette[material]
            a=tuple(v[:3])
            b=tuple(v[3:6])
            if op=='ball':
                if min(b)<1 or max(b)>12:raise ValueError('Radius')
                s.ball(m,*v)
            elif op=='tube':
                if not 1<=v[-1]<=4:raise ValueError('Thickness')
                s.tube(m,(*a,v[-1]),(*b,v[-1]))
            elif op=='box':
                if math.prod(abs(x-y)+1 for x,y in zip(a,b))>3000:raise ValueError('Box volume')
                s.box(m,*v)
            elif op=='rod':s.rod(m,a,b)
            else:
                if not 2<=v[-1]<=14:raise ValueError('Radius')
                s.loop(m,a,v[-1],(1,0,0),(0,1,0))
            if len(s.blocks)>18000:raise ValueError('Too large')
    groups=s.groups()
    xyz=bounds(s.blocks)
    (x0,x1),(y0,y1),(z0,z1)=xyz
    width=x1-x0+1
    if (not 1500<=len(s.blocks)<=18000 or y0!=0 or y1>44 or y1<15 or
        min(len(row) for row in groups)<10 or width<21 or z1-z0<8 or
        max(abs(x0),abs(x1),abs(z0),abs(z1))>30 or
        not any(m in ('shroomlight','sea_lantern') for i,m,p in s.blocks.values())):
        raise ValueError('Insufficient scale, depth, light or detail')
    # Reject a pile of disconnected primitives. Permit small ornaments.
    free=set(s.blocks)
    todo=[min(free,key=lambda p:p[1])]
    free.remove(todo[0])
    while todo:
        x,y,z=todo.pop()
        for pt in ((x+1,y,z),(x-1,y,z),(x,y+1,z),(x,y-1,z),(x,y,z+1),(x,y,z-1)):
            if pt in free:free.remove(pt);todo.append(pt)
    if len(free)>.03*len(s.blocks):raise ValueError('Detached shapes')
    for step,row in zip(s.chapters,groups):
        (left,right),(bottom,top),_=bounds([pt[:3] for pt in row])
        step['note']=f'{right-left+1} wide, layers {bottom} to {top}. '+step['note']
    s.hook=f'Can we build a {width}-block {name} from simple shapes?'
    s.identity=dict(subject=title,cover=name.title(),width=width,height=y1+1,
                    question=f'What would you add to this {name}?',palette=spec['palette'],source='solid model')
    s.composition='+'.join(sorted(set(parts)|{'sculpture','relief'}))
    s.poses=[([width*.66,y1*.73,-width*.87],[0,y1*.6,0],48,-4)]
    for vertical in (False,True):program(s,vertical)
    return s


def propose(day, signals, history, ask):
    from audience import design_titles
    from formwork import PALETTES
    # The model receives only controlled terms with aggregate weights and a
    # date. It never receives a creator's title, a user's data or a saved plan.
    terms=[k for k in signals.get('objects',{}) if k in WORDS]
    cues=signals.get('momentum',{})
    themes=sorted((k for k in cues if k in WORDS),key=lambda k:-cues[k])[:8]
    if not terms and not themes:return
    prompt=f"""Invent one original, detailed three-dimensional Minecraft-style voxel sculpture for {day}.
Use one of these rising subjects {terms[:10]} or themes {themes}. No characters, people, brands, existing games or logos.
Return exactly {{"name":"two words","palette":"copper","stages":[["base",[["box",0,-9,0,-6,9,2,6]]],...]}}.
Name is one to three distinct lowercase words chosen from {sorted(WORDS)}. End with the physical subject.
Use one of {list(PALETTES)}. Material IDs are 0 dark, 1 theme, 2 white, 3 trim, 4 light, 5 glass, 6 black, 7 red, 8 iron.
Use at least 6 materials including 4. Use 6-10 distinct stages from {list(LABELS)}. Each stage gets 1-8 operations.
Each operation is [op,material,x,y,z,A,B,C]. Integers only. For box or rod ABC is the other corner, ball ABC are radii 1-12.
Tube uses two endpoints plus one extra radius 1-4. Ring takes only [ring,material,x,y,z,radius] in the XY plane.
Ground y=0. Front is negative z. All cells must fit x and z -30 to 30, y 0 to 44.
Aim for 30 wide, 26 high, 16 deep. Use 25 to 40 overlapping solids, 2000-12000 connected blocks.
Leave at least ten visible blocks per stage. Build distinctive features, tapered details and integrated lights."""
    def checked(data):
        words=data['name'].split()
        if not set(words).intersection(terms+themes):raise ValueError('No relevant topic')
        s=compile_scene(data,day.toordinal())
        if s.kind in [r['kind'] for r in history[-12:]]:raise ValueError('Recent subject')
        design_titles(s.title)
        return s
    return ask(prompt,checked,None)[0]
