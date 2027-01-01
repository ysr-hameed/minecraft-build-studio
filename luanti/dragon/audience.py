"""Use the geometry and the verified edit to write practical, game-aware build notes."""
from collections import Counter
import tutorial
from pathlib import Path
import json, sys
sys.path.append(str(Path(__file__).resolve().parents[1]))
from media import MINECLONIA_CREDIT, SCORE_CREDIT
from channel import description

# Subject for search, cover copy, viewer question. A sculpture never promises game mechanics.
SUBJECTS={
    'portal':('Dragon Nether Portal','Dragon Portal','Would you walk into its mouth?'),
    'kraken':('Giant Kraken','Giant Kraken','Which tentacle would you wrap around a ship?'),
    'submarine':('Yellow Submarine','Submarine','Would you give this submarine a glass nose?'),
    'balloon':('Hot Air Balloon','Sky Balloon','What would you hang below this balloon?'),
    'butterfly':('Giant Butterfly','Glass Wings','Which two colours would you use for the wings?'),
    'dragon':('Mountain Dragon Statue','Ridge Dragon','What would you put beneath those wings?'),
    'sword':('Giant Sword in Stone','Giant Sword','What would you hide under the blade?'),
    'volcano':('Volcano with Lava Falls','Lava Falls','Where would you put the lava spillway?'),
    'rocket':('Space Rocket','Space Rocket','What would you add to the launch pad?'),
    'robot':('Giant Robot Statue','Giant Robot','What should the robot hold?'),
    'radar':('Giant Satellite Dish','Space Dish','Where would you aim the dish?'),
    'gantry':('Harbour Crane','Harbour Crane','Which colour would you give the cargo?'),
    'observatory':('Domed Observatory','Observatory','Would you build this above the clouds?'),
    'mushroom':('Giant Glowing Mushrooms','Glow Caps','What would you put under the caps?'),
    'arbor':('Flower Garden Archway','Garden Tunnel','What flowers would you trail over the arch?'),
    'shrine':('Floating Shrine','Ocean Shrine','Would you reach this shrine by boat or bridge?'),
    'pyramid':('Desert Temple Pyramid','Sun Temple','What would you put at the top?'),
    'obelisk':('Floating Crystal Rings','Crystal Rings','How many rings would you add?'),
}
NOTICE='Recorded in Mineclonia on Luanti using scripted creative mode. Repetitive construction is skipped between shots. Unofficial fan guide. Not approved by or associated with Mojang or Microsoft.'
LABELS={'eternal_fire':'Fire on netherrack','lava_source':'Lava source','red_nether_brick':'Red Nether Bricks',
    'nether_brick':'Nether Bricks','lantern_floor':'Lantern (standing)','lantern_ceiling':'Lantern (hanging)',
    'chain':'Chain','blackstone_gilded':'Gilded Blackstone','glass_cyan':'Cyan Stained Glass'}
OPTIONS={
    'blackstone_gilded':'Polished Blackstone','goldblock':'Yellow Concrete','red_nether_brick':'Red Concrete',
    'diamondblock':'Light Blue Concrete','ironblock':'Light Gray Concrete','quartz_smooth':'White Concrete',
    'quartz_block':'White Concrete','mcl_copper:block_cut_preserved':'Orange Terracotta',
    'prismarine_dark':'Cyan Terracotta','prismarine_brick':'Cyan Concrete','sea_lantern':'Glowstone',
    'shroomlight':'Glowstone','deepslate_tiles':'Deepslate Bricks','blackstone_brick_polished':'Deepslate Bricks',
    'concrete_black':'Black Terracotta','nether_wart_block':'Red Terracotta',
    'concrete_yellow':'Yellow Terracotta','concrete_cyan':'Cyan Terracotta','wood_spruce':'Oak Planks',
    'wood_oak':'Spruce Planks','glass_cyan':'Glass','sandstonesmooth':'Sandstone','basalt':'Smooth Basalt',
    'deepslate_cobbled':'Cobblestone','sandstone':'Cut Sandstone','stone':'Andesite','blackstone':'Basalt',
    'tree_spruce':'Oak Log','leaves_cherry_blossom':'Azalea Leaves','concrete_red':'Red Terracotta',
}
def describe(plan):
    if 'identity' in plan:
        meta=plan['identity']
        return meta['subject'],meta['cover'],meta['question']
    return SUBJECTS[plan['kind']]


def label(m,db):
    return LABELS.get(m) or db.nodes[db.resolve(m)]['description'].splitlines()[0]

def stats(plan,db):
    counts=Counter(b[3] for s in plan['shots'] for b in s['blocks'])
    # Only suggest substitutions for solid decoration or lighting actually placed.
    swaps=[(m,OPTIONS[m]) for m in OPTIONS if counts[m] and not (m=='concrete_black' and plan['biome']=='caldera')]
    ideas=[f'{label(m,db)} → {other}' for m,other in swaps[:2]]
    return counts,ideas

def outline(plan):
    if plan['portal']:
        w,h=2*plan['portal'][0]+1,len(plan['portal'])
        return (f'Build a {w+2} × {h+2} rectangle with {2*(w+h)+4} obsidian, including the corners. '
                f'Keep the {w} × {h} opening clear and light the inside with flint and steel. The teeth sit in front of the frame.')
    a=plan['shots'][0]
    return a['title']+'. '+a['note']

def markers(cuts):
    # YouTube timestamps need enough room between chapters, unlike native MP4 chapters.
    end=sum(c['frames'] for c in cuts)//25
    elapsed=0
    guided=any(c['key']=='plot' for c in cuts)
    marks=[(0,'Finished build')]
    seen=set()
    map_frames=Counter()
    for c in cuts:
        if c['key']=='layer':
            map_frames[c['n']]+=c['frames']
    for c in cuts:
        t=elapsed//25
        elapsed+=c['frames']
        # Seek to preparation when present, otherwise to the first placement.
        if c['key']=='materials' and c['number']==1:
            title='Materials and block counts'
        elif c['key']=='plot':
            title='Plot and coordinates'
        elif c['n'] and c['key']=='prepare' and c['n'] in seen:
            title=f"Step {c['n']} layer maps"
            map_frames[c['n']]=0
        elif c['n'] and (c['key']=='prepare' or c['key'].startswith('work')):
            if c['n'] in seen:continue
            seen.add(c['n'])
            title=(f"{c['n']}. " if guided or c['key']=='prepare' else '')+c['title']
        elif c['key']=='layer' and map_frames[c['n']]>=20*tutorial.FPS:
            map_frames[c['n']]=0
            if t-marks[-1][0]<10:
                continue
            title=f"Step {c['n']} layer maps"
        elif c['key'] in ('ignite','travel_nether'):
            title=c['title'] or ('Ignition' if c['key']=='ignite' else 'Portal trip')
        else:
            continue
        if t-marks[-1][0]>=10 and end-t>=10:
            marks.append((t,title))
        else:
            start,heading=marks[-1]
            if len(heading)+len(title)+3<=90:
                marks[-1]=(start,heading+' / '+title)
    return '\n'.join(f'{t//60:02}:{t%60:02}  {s}' for t,s in marks) if len(marks)>=3 else ''

EXTRAS={'beacon':'Signal Tower','bonsai':'Bonsai','buoy':'Buoy','compass':'Compass',
        'crystal':'Crystals','furnace':'Brazier','lily':'Light Lily','skiff':'Sailboat',
        'sundial':'Sun Ring','turbine':'Turbine'}

SHORT_HOOKS={
    'portal':"A Nether Portal in a Dragon’s Mouth", 'kraken':'A Giant Kraken in the Bay',
    'submarine':'A Submarine Made of Blocks','balloon':'A Balloon Above the Mountains',
    'butterfly':'A Butterfly with Four Giant Wings','dragon':'A Dragon on the Ridgeline',
    'sword':'A Giant Sword in Stone','volcano':'Lava Pours Down the Volcano',
    'rocket':'Three Engines, One Rocket','robot':'Building a Giant Robot',
    'radar':'Building a Dish for Deep Space','gantry':'A Crane Over Open Water',
    'observatory':'A Telescope Under a Dome','mushroom':'Giant Mushrooms with Hidden Lights',
    'arbor':'A Tunnel Made of Flowers','shrine':'A Shrine Above the Water',
    'pyramid':'A Temple for the Sun','obelisk':'Crystal Rings in the Sky',
}

def titles(kind,composition,seconds):
    if kind=='portal' and composition=='beacon+crystal+portal':
        return ('Dragon Nether Portal for Minecraft Builders | 13 × 12 Frame Tutorial',
                'A Dragon Mouth Nether Portal for Minecraft Builders | 11 × 10 Opening')
    subject=SUBJECTS[kind][0]
    names=[EXTRAS[k] for k in sorted(composition.split('+')) if k and k!=kind]
    detail=' & '.join(names)
    label=' | For Minecraft Builders'
    article='' if kind in ('mushroom','obelisk') else 'a '
    extra=(', '+detail) if detail else ''
    title=f'{subject} for Minecraft Builders | {detail} Tutorial' if detail else f'How to Build {article}{subject}{label}'
    suffix=(' • '+detail if detail else '')+label
    short=SHORT_HOOKS[kind]+f' in {seconds}s'+suffix
    if len(short)>100:short=SHORT_HOOKS[kind]+suffix
    if max(len(title),len(short))>100:raise ValueError('Audience title too long')
    return title,short

def design_titles(name):
    pair=(f'{name} | Tutorial for Minecraft Builders', f'{name} | Idea for Minecraft Builders')
    if max(map(len,pair))>100:
        raise ValueError('Long design title')
    return pair


def tutorial_copy(plan, cuts, credits, keyword, tip, original_title):
    blocks = [b for r in plan['shots'] for b in r['blocks']]
    amounts = tutorial.inventory(plan, blocks)
    subject = describe(plan)[0]
    project = plan['title'] if 'identity' in plan else subject
    title = project+' | Step-by-Step Tutorial for Minecraft Builders'
    if len(title)>100 or ('identity' not in plan and plan.get('composition')):
        # Preserve the recorded extras and exact portal measurements.
        title = original_title
    tags = list(dict.fromkeys([subject, subject+' tutorial', 'how to build '+subject.lower(),
                'Minecraft building tutorial', 'block by block guide' if plan['compact'] else 'layer by layer build',
                'Mineclonia', 'Luanti', 'BlockSaaz']))
    if plan['kind']=='chalet':
        tags.extend(['spruce house tutorial','survival house ideas','loft staircase','balcony build'])
    supplies = [f'{n:,} × {tutorial.name(m)}' for m,n in amounts.most_common()]
    if plan.get('portal'):
        supplies.append('Flint and steel to activate the portal')
    if tutorial.EFFECTS.keys() & amounts.keys():
        supplies.append('Pours and fires count uses of the tool.')
    method = ('Follow each individual placement.' if plan['compact'] else
              'Build along in order. The full shopping list and layer maps follow the walkthrough.')
    intro = (f'{plan["hook"]}\n{project} build tutorial with a full materials list and layer maps.\n'
             f'{tutorial.dimensions(blocks)}. {len(blocks):,} placements in {len(plan["shots"])} steps.')
    times = markers(cuts)
    sections = [intro,outline(plan),method,'Chapters\n'+times if times else '',
                'Minecraft materials and quantities\n'+'\n'.join(supplies),tip,
                NOTICE.replace(' Repetitive construction is skipped between shots.',''),
                credits,'#MinecraftBuilds '+keyword+' #BlockSaaz']
    desc = description('\n\n'.join(s for s in sections if s))
    if len(desc.encode())>5000 or len(title)>100:
        raise ValueError('Tutorial copy exceeds channel limits')
    return {'title':title, 'description':desc, 'tags':tags}


def drafts(plan,db,cuts):
    subject,_,question=describe(plan)
    counts,swaps=stats(plan,db)
    seconds=round(sum(c['frames'] for c in cuts)/25)
    if 'identity' in plan:
        title,short=design_titles(plan['title'])
        if plan['kind']=='chalet':
            short=f'A Spruce Loft in {seconds} Seconds | House Build for Minecraft Builders'
    else:
        title,short=titles(plan['kind'],plan.get('composition',''),seconds)
    tags=['Minecraft build ideas',subject,subject+' build','Minecraft building tutorial','Mineclonia','BlockSaaz']
    import re
    keyword='#NetherPortal' if plan['portal'] else '#'+re.sub('[^A-Za-z0-9]','',subject)
    tip='Minecraft palette options\n'+'\n'.join(swaps) if swaps else ''
    credits=MINECLONIA_CREDIT+'\n'+SCORE_CREDIT
    if not plan['portrait'] and plan.get('continuous'):
        return {'status':'draft', 'youtube_tutorial':tutorial_copy(plan,cuts,credits,keyword,tip,title)}
    body=outline(plan)+'\n\n'+tip+'\n\n'+NOTICE
    if plan.get('continuous'):
        message=('Every block is placed separately on camera.' if plan.get('compact')
                 else 'Timelapse includes every layer. Large rows are built in accelerated groups.')
        body=body.replace('Repetitive construction is skipped between shots.',message)
        if plan.get('compact'):
            amounts=Counter(plan['materials'][b[3]] for row in plan['shots'] for b in row['blocks'])
            body+='\n\nMinecraft materials\n'+'\n'.join(f'{n} × {m.replace("_"," ").title()}' for m,n in amounts.items())
    if 'identity' in plan:
        info=plan['identity']
        body=(f"{plan['title']} for Minecraft builders. {info['width']} wide × {info['height']} high. "
              f"{sum(counts.values()):,} placements in {len(plan['shots'])} steps.\n\n"+body)
    if plan['portrait']:
        timing=(f'{seconds}s build' if 'identity' in plan else f'{seconds}s highlights from a {sum(counts.values()):,}-block build')
        desc=f"{question}  {timing}.\n\n{body}\n\n#MinecraftBuildIdeas {keyword} #BlockSaaz"
        return dict(status='draft',youtube_short=dict(title=short,description=description(desc+' #Shorts\n\n'+credits),tags=tags),
                    instagram_reel=dict(caption=description(desc+'\n\n'+credits)))
    desc=f"{body}\n\n{markers(cuts)}\n\n{credits}\n#MinecraftBuilds {keyword} #BlockSaaz"
    return dict(status='draft',youtube_tutorial=dict(title=title,description=description(desc),tags=tags))

def save(root,plan,db,cuts):
    (root/'Social.json').write_text(json.dumps(drafts(plan,db,cuts),ensure_ascii=False,indent=2))
