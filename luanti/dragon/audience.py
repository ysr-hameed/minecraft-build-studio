"""Use the geometry and the verified edit to write practical, game-aware build notes."""
from collections import Counter
from pathlib import Path
import json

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
NOTICE='Recorded in Mineclonia on Luanti using scripted creative mode. Unofficial fan guide. Not approved by or associated with Mojang or Microsoft.'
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
    marks=[(0,'Finished build')]
    for c in cuts:
        t=elapsed//25
        if (c['n'] or c['key'] in ('ignite','travel_nether')) and t-marks[-1][0]>=10 and end-t>=10:
            marks.append((t,c['title'] or ('Ignition' if c['key']=='ignite' else 'Portal trip')))
        elapsed+=c['frames']
    return '\n'.join(f'{t//60:02}:{t%60:02}  {s}' for t,s in marks) if len(marks)>=3 else ''

def drafts(plan,db,cuts):
    subject,_,question=SUBJECTS[plan['kind']]
    counts,swaps=stats(plan,db)
    extra=plan['title'].partition(' & ')[2]
    if extra=='Beacon':extra='Signal Tower'
    title=f'How to Build a {subject}'+(f' + {extra}' if extra else '')+' | For Minecraft Builders'
    if subject.startswith(('Giant Glowing','Floating Crystal')):title=title.replace('Build a ','Build ')
    if subject.startswith(('Ocean','Orbital','Iron')):title=title.replace('Build a ','Build an ')
    seconds=round(sum(c['frames'] for c in cuts)/25)
    short=(f"A Nether Portal Inside a Dragon's Mouth" if plan['portal'] else subject)+f' in {seconds}s | For Minecraft Builders'
    tags=['Minecraft build ideas',subject,subject+' build','Minecraft building tutorial','Mineclonia','BlockSaaz']
    keyword='#NetherPortal' if plan['portal'] else '#'+''.join(subject.split())
    tip='Minecraft palette options\n'+'\n'.join(swaps) if swaps else ''
    body=outline(plan)+'\n\n'+tip+'\n\n'+NOTICE
    credits='Mineclonia source and credits · https://github.com/mineclonia-mirror/mineclonia/tree/83ca01d3558818ee2704928ede362327c72506c0'
    if plan['portrait']:
        desc=f"{question}  {sum(counts.values()):,} placements in {seconds}s.\n\n{body}\n\n#MinecraftBuildIdeas {keyword} #BlockSaaz"
        return dict(status='draft',youtube_short=dict(title=short,description=desc+' #Shorts\n\n'+credits,tags=tags),
                    instagram_reel=dict(caption=desc+'\n\n'+credits))
    desc=f"{body}\n\n{markers(cuts)}\n\n{credits}\n#MinecraftBuilds {keyword} #BlockSaaz"
    return dict(status='draft',youtube_tutorial=dict(title=title,description=desc,tags=tags))

def save(root,plan,db,cuts):
    (root/'Social.json').write_text(json.dumps(drafts(plan,db,cuts),ensure_ascii=False,indent=2))
