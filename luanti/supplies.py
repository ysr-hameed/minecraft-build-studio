"""Shared teaching data for the on-screen shopping list and the chapter budget."""
import csv, re, math
from collections import Counter
from pathlib import Path
from lessons import cue, lessons

lua=(Path(__file__).parent/'film/init.lua').read_text().split('local names={')[1].split('}')[0]
NODES=dict(re.findall(r'(\w+)="([\w:]+)"',lua))
NAMES={'stonebrick':'Stone bricks','meselamp':'Mese lamp','water_source':'Water pours',
    'wood':'Wood planks','pine_wood':'Pine planks','aspen_wood':'Aspen planks',
    'junglewood':'Jungle planks','acacia_wood':'Acacia planks','tinblock':'Tin block',
    'goldblock':'Gold block','steelblock':'Steel block','copperblock':'Copper block',
    'obsidian_block':'Obsidian block','silver_sandstone_block':'Silver sandstone',
    'mossycobble':'Mossy cobble','leaves':'Leaves'}
def name(node):
    mod,n=node.split(':')
    if mod=='wool':return n.replace('_',' ').capitalize()+' wool'
    return NAMES.get(n,n.replace('_',' ').capitalize())
def tally(clicks):
    return Counter(NODES[c['item']] for c in clicks if c['item']!='dig')
def pages(doc):
    rows=tally(doc['clicks']).most_common()
    if not rows:return []
    size=math.ceil(len(rows)/math.ceil(len(rows)/12))
    return [rows[i:i+size] for i in range(0,len(rows),size)]

def cards(doc,edit,dest):
    orders=pages(doc)
    events=[]
    def draw(layer,value):
        events.append(f'Dialogue: {layer},{cue(start)},{cue(stop)},Text,,0,0,0,,{{\\fad(90,90)}}'+value)
    def rect(x,y,w,h,color):
        draw(4,r'{\pos(%d,%d)\p1\1c&H%s&}m 0 0 l %d 0 %d %d 0 %d'%(x,y,color,w,w,h,h))
    def label(x,y,txt,size=29,color='F4F9FF',right=False):
        draw(5,r'{\an%d\pos(%d,%d)\fs%d\1c&H%s&}'%(9 if right else 7,x,y,size,color)+txt)
    mint='C9EC80'
    gold='7CCFFF'
    for s in edit:
        if 'page' not in s:continue
        start=s['at']
        stop=start+s['frames']/25
        page=s['page']
        rect(68,64,1144,586,'2C2012')
        rect(68,64,8,586,mint)
        label(116,143,'Materials',42)
        label(1152,111,f'Page {page+1} of {len(orders)}',26,gold,True)
        for j,(node,n) in enumerate(orders[page]):
            x=116+(j//6)*544
            y=220+(j%6)*56
            rect(x,y,495,48,'443225' if j%2==0 else '38291A')
            label(x+14,y+7,name(node),29)
            label(x+474,y+7,f'× {n}',29,gold,True)
        label(116,585,'These totals cover the whole build.'+('   You can reuse the water bucket.' if 'water_bucket' in doc['items'] else ''),24,mint)
    groups=step_groups(edit)
    totals=Counter()
    with (dest/'Step-materials.csv').open('w',newline='') as f:
        w=csv.writer(f)
        w.writerow(['Step','Time (s)','Material','Luanti node','Count','Unit'])
        for i,(_,a,b) in enumerate(groups,1):
            materials=tally(doc['clicks'][a['first']-1:b['last']])
            if a['label']=='Dig':
                w.writerow([i,a['at'],'Ground removed','',b['last']-a['first']+1,'dug'])
            totals.update(materials)
            for node,n in materials.items():
                w.writerow([i,a['at'],name(node),node,n,'pours' if node=='default:water_source' else 'blocks'])
            rows=[]
            for node,n in materials.items():
                part=f'{name(node)} × {n}'
                if rows and len(rows[-1])+len(part)<63:rows[-1]+='     •     '+part
                else:rows.append(part)
            for j in range(0,len(rows),3):
                span=(b['at']+b['frames']/25-a['at'])/math.ceil(len(rows)/3)
                start=a['at']+j//3*span
                stop=start+span
                chunk=rows[j:j+3]
                h=42+30*len(chunk)
                width=min(1180,max(330,42+max(len(t) for t in chunk)*15))
                rect(34,680-h,width,h,'2C2012')
                rect(34,680-h,5,h,gold)
                label(54,687-h,'This step',19,gold)
                for k,t in enumerate(chunk):label(53,714-h+k*30,t,25)
    assert totals==tally(doc['clicks'])
    with (dest/'Guide.ass').open('a') as f:f.write('\n'.join(events)+'\n')

def step_groups(edit):
    groups=[]
    for s in edit:
        if 'first' not in s:continue
        key=s.get('chapter')
        if key is None:key=max(i for i,_,_ in lessons if i<=s['index'])
        if not groups or groups[-1][0]!=key:groups.append([key,s,s])
        groups[-1][2]=s
    return groups
