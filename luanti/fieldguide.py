"""Write chapter cards, numbered layer diagrams and a measured Luanti ledger."""
import csv, re, textwrap
from collections import Counter
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
from lessons import HEADER,stamp,cue

def clean(s):
    return ' '.join(re.sub(r'[{}\\]','',s).split())

def guide(doc,edit,dest):
    dest.mkdir(exist_ok=True)
    maps=dest/'Blueprints'
    maps.mkdir(exist_ok=True)
    lua=(Path(__file__).parent/'film/init.lua').read_text().split('local names={')[1].split('}')[0]
    nodes=dict(re.findall(r'(\w+)="([\w:]+)"',lua))
    title=clean(doc['title'])
    actions=doc['clicks']
    depth=doc.get('excavation',{}).get('depth',0)
    built=[c for c in actions if c['item']!='dig']
    counts=Counter(c['item'] for c in built)
    codes=dict(zip(counts,'ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789abcdefghi'))
    positions={tuple(c['place']):c['item'] for c in built}
    for p in doc.get('water',[]):positions[tuple(p)]='water_bucket'
    xs,ys,zs=zip(*positions)
    cols,rows=max(xs)-min(xs)+1,max(zs)-min(zs)+1
    with (dest/'Materials.csv').open('w',newline='') as fp:
        out=csv.writer(fp)
        out.writerow(['Key','Node ID','Placement actions','Final cells'])
        totals=Counter(positions.values())
        for k,v in counts.items():out.writerow([codes[k],nodes[k],v,totals[k]])
    with (dest/'Blocks.csv').open('w',newline='') as fp:
        out=csv.writer(fp)
        out.writerow(['Action','Chapter','Level','Column','Row','Luanti X','Y','Z','Node ID','Shot start (s)','Movement'])
        for shot in edit:
            if 'first' not in shot:continue
            for i in range(shot['first'],shot['last']+1):
                c=actions[i-1]
                x,y,z=c['place']
                if c['item']=='dig':continue
                out.writerow([i,c['chapter'],y,x-min(xs)+1,max(zs)-z+1,x,y-depth,-z,nodes[c['item']],shot['at'],'hover' if c.get('flight') else 'land' if c.get('approach') else 'supported'])
    def font(size):
        return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',size)
    mint,ivory='#88efd0','#fff8e8'
    for y in sorted(set(ys)):
        level=Counter(v for (x,h,z),v in positions.items() if y==h)
        cell=max(23,min(76,820//max(cols,rows)))
        canvas=Image.new('RGB',(1480,max(1090,rows*cell+250,len(level)*40+225)),'#102431')
        pen=ImageDraw.Draw(canvas)
        def line(x,y,s,size=22,color=ivory,anchor='lm'):
            pen.text((x,y),s,font=font(size),fill=color,anchor=anchor)
        line(64,55,'Level '+str(y),21,mint)
        line(64,108,title[:46],32)
        line(970,109,'Materials and counts',19,mint)
        for i,(mat,total) in enumerate(level.items()):
            line(970,171+40*i,codes[mat],22,mint)
            line(1010,171+40*i,nodes[mat].split(':')[1].replace('_',' ').title(),20)
            line(1400,171+40*i,str(total),20,ivory,'rm')
        for col in range(cols):
            left=90+col*cell
            line(left+cell/2,166,str(col+1),min(18,cell-10),mint,'mm')
            for row in range(rows):
                top=190+row*cell
                if col==0:line(62,top+cell/2,str(row+1),min(18,cell-10),mint,'mm')
                item=positions.get((min(xs)+col,y,max(zs)-row))
                pen.rectangle((left,top,left+cell-2,top+cell-2),fill='#275063' if item else '#193544')
                if item:line(left+cell/2,top+cell/2,codes[item],min(25,cell-7),ivory,'mm')
        line(90,220+rows*cell,'Row 1 faces the approach. Blank cells stay empty.',18,mint)
        canvas.save(maps/f'Level-{y:02}.png')
    groups=[]
    for s in edit:
        if 'chapter' in s and groups[-1].get('chapter')==s['chapter']:continue
        groups.append(s)
    ass=[HEADER]
    chapters=[]
    steps=[]
    for i,s in enumerate(groups):
        start=s['at']
        stop=max(t['at']+t['frames']/25 for t in edit if t.get('chapter')==s.get('chapter'))
        if not i:stop=s['at']+s['frames']/25
        if 'hero' in s and i:
            if s['label']=='Courtyard':chapters.append(f'{stamp(start)}  Finished build')
            continue
        label=title[:40] if not i else f"Step {i} of {len(doc['shots'])}    {s.get('topic',s['label'])}"
        note=f'{cols} × {rows} blocks' if not i else clean(s['guide'])
        chapters.append(f'{stamp(start)}  {label}   {note}')
        steps.append(f'{stamp(start)}   {label}\n{note}\n')
        lines=textwrap.wrap(note,65) or ['']
        height=59+31*len(lines)
        width=max(420,min(1210,int(max([font(25).getlength(l) for l in lines]+[font(21).getlength(label.upper())]))+62))
        def event(layer,body):
            ass.append(f'Dialogue: {layer},{cue(start)},{cue(stop)},Text,,0,0,0,,{{\\fad(90,80)}}'+body)
        event(0,r'{\pos(34,28)\p1\1c&H2C2012&\alpha&H18&}m 0 0 l %d 0 %d %d 0 %d'%(width,width,height,height))
        event(1,r'{\pos(34,28)\p1\1c&HCBED83&}m 0 0 l 5 0 5 %d 0 %d'%(height,height))
        event(2,r'{\pos(56,39)\fs21\1c&HCBED83&}'+label)
        for k,l in enumerate(lines):event(2,r'{\pos(55,%d)\fs28}'%(67+31*k)+l)
        length=int(1210*i/len(doc['shots']))
        if length:event(1,r'{\pos(35,696)\p1\1c&HCBED83&}m 0 0 l %d 0 %d 4 0 4'%(length,length))
    (dest/'Guide.ass').write_text('\n'.join(ass)+'\n')
    (dest/'Chapters.txt').write_text('\n'.join(chapters)+'\n')
    (dest/'Steps.txt').write_text('\n'.join(steps)+'\n')
