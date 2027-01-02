"""Render transparent type and measured construction diagrams for the video compositor."""
from PIL import Image, ImageDraw, ImageFont
from functools import lru_cache
from pathlib import Path
from collections import Counter
from audience import label
import math
fonts=Path(__file__).resolve().parent.parent/'fonts'
white='#fffef6'; yellow='#f4cc8a'; dark='#131424'
@lru_cache(None)
def font(size,heading=False):
    return ImageFont.truetype(str(fonts/('BarlowCondensed_700Bold.ttf' if heading else 'SpaceGrotesk_700Bold.ttf')),size)
def card(shot,plan,short,target,catalog):
    w,h=(1080,1920) if short else (1920,1080)
    img=Image.new('RGBA',(w,h)); d=ImageDraw.Draw(img)
    key=shot['key']
    n=shot['n']
    def txt(x,y,s,size,color=white,heading=False,edge=0,width=w-140,anchor='lt'):
        while size>14 and font(size,heading).getlength(s)>width:size-=1
        ft=font(size,heading)
        if edge:d.text((x+2,y+5),s,font=ft,fill=dark,anchor=anchor,stroke_width=edge,stroke_fill=dark)
        d.text((x,y),s,font=ft,fill=color,anchor=anchor,stroke_width=edge,stroke_fill=dark)
    def badge(x,y,s):
        width=math.ceil(font(25).getlength(s))+36
        d.rounded_rectangle((x,y,x+width,y+44),radius=9,fill=yellow)
        txt(x+18,y+12,s,25,dark)
    if not short and shot.get('page'):
        lesson_page(shot,plan,target)
        return
    if short or not shot['title'] or key.startswith('work') or plan.get('continuous'):
        img.save(target,compress_level=1)
        return
    bottom=shot['badge'].startswith('BLOCKSAAZ')
    y=758 if bottom else 64
    for j in range(300):
        o=int(162*(1-j/300)**2)
        t=(h-j-1 if bottom else j)
        d.line((0,t,w,t),fill=(4,7,17,o))
    badge(72,y,shot['badge'])
    txt(70,y+60,shot['title'].upper(),110 if bottom else 71,white,True,3,1350)
    if shot['note']:
        if not bottom:
            for j in range(220):d.line((0,h-1-j,w,h-1-j),fill=(6,6,18,int(210*(1-j/220)**1.55)))
        txt(73,951 if bottom else 968,shot['note'],40,white,False,2,1730)
    if n:
        row=plan['shots'][n-1]
        blocks=row['blocks']
        # Sparse orthographic inlay. It uses the exact final cells of this lesson.
        axes=(0,2) if row['tilt']>=30 else (0,1)
        proj={(b[0],b[axes[1]]):b[3] for b in blocks}
        x0=min(x for x,y in proj);x1=max(x for x,y in proj)
        y0=min(y for x,y in proj);y1=max(y for x,y in proj)
        nx,ny=x1-x0+1,y1-y0+1
        d.rounded_rectangle((1608,60,1850,278),radius=17,fill=(10,15,29,214))
        scale=min(193/nx,128/ny)
        common=Counter(b[3] for b in blocks).most_common(1)[0][0]
        for (x,y),m in proj.items():
            a=1729+(x-x0-nx/2)*scale
            b=147+(y1-y-ny/2)*scale
            col=white if m==common else yellow
            d.rectangle((a,b,a+scale-.48,b+scale-.48),fill=col)
        txt(1729,234,f'{nx} × {ny}   '+('TOP' if axes[1]==2 else 'FRONT'),24,white,anchor='mt')
        mat=label(common,catalog)
        amount=sum(b[3]==common for b in blocks)
        material=f'{amount:,} × {mat}'
        d.rounded_rectangle((70,875,108+font(29).getlength(material),929),radius=11,fill=(10,15,29,212))
        txt(89,889,material,29,yellow)
        d.rectangle((0,1072,w,1080),fill=(6,6,18,165))
        d.rectangle((0,1072,w*n/len(plan['shots']),1080),fill=yellow)
    img.save(target,compress_level=1)


# The film and the offline guide use +X to the right and +Z towards the back.
ink = '#162422'
panel = '#263835'
muted = '#c2ccc5'
mint = '#bcd6bb'
swatches = (yellow, mint, '#ff906c', '#9bacff', '#f99bcc', '#8fc6ff', '#b7e86e', '#f3eee1')


def type_line(draw, x, y, text, size, width, color=white, heading=False, anchor='lt'):
    while size>20 and font(size,heading).getlength(text)>width:
        size-=1
    draw.text((x,y),text,font=font(size,heading),fill=color,anchor=anchor)


def plot(draw, box, extent, cells, palette, start=None):
    x0,x1,z0,z1 = extent[:4]
    left,top,right,bottom = box
    w,h = x1-x0+1,z1-z0+1
    s = min((right-left)/w,(bottom-top)/h,112)
    ox,oz = (left+right-w*s)/2,(top+bottom-h*s)/2
    def pos(x,z):
        return ox+(x-x0)*s,oz+(z1-z)*s
    draw.rectangle((ox,oz,ox+w*s,oz+h*s),fill=panel)
    for x,z,item in cells:
        a,b = pos(x,z)
        draw.rectangle((a,b,a+s,b+s),fill=palette.get(item,'#536079'))
    for i in range(w+1):
        x = ox+i*s
        draw.line((x,oz,x,oz+h*s),fill=ink,width=2 if s>=18 else 1)
    for i in range(h+1):
        z = oz+i*s
        draw.line((ox,z,ox+w*s,z),fill=ink,width=2 if s>=18 else 1)
    # Always label both extremes. Space the inner ticks for legibility.
    def ticks(lo,hi):
        interval = next(k for k in (1,2,5,10,20,50) if k*s>=53)
        return sorted({lo,hi}|{n for n in range(lo+1,hi)
                               if n%interval==0 and min(n-lo,hi-n)*s>=48})
    for x in ticks(x0,x1):
        a = pos(x,z1)[0]+s/2
        type_line(draw,a,oz-38,str(x),26,49,muted,anchor='mt')
    for z in ticks(z0,z1):
        b = pos(x0,z)[1]+s/2
        type_line(draw,ox-16,b,str(z),26,50,muted,anchor='rm')
    if start:
        a,b = pos(*start)
        draw.rectangle((a,b,a+s,b+s),outline=white,width=max(2,int(s*.09)))
    type_line(draw,(left+right)/2,oz+h*s+22,'FRONT    /    ONE SQUARE = ONE BLOCK',28,850,mint,anchor='mt')


def layer_diagram(d, shot, plan, row):
    from tutorial import bounds, name
    def line(*args,**kwargs):
        type_line(d,*args,**kwargs)
    lo=shot['lo']
    items=shot['items']
    colors=dict(zip((m for m,_ in items),swatches))
    cells=[(x,z,plan['materials'][m]) for x,y,z,m,p in row['blocks'] if y==lo]
    (x,x1),_,(z,z1)=bounds(row['blocks'])
    plot(d,(140,300,1080,895),(x,x1,z,z1),cells,colors)
    line(1160,280,'PLACE ON EACH LAYER' if shot['hi']>lo else 'PLACE ON THIS LAYER',32,650,mint)
    for i,(item,qty) in enumerate(items):
        y=351+i*69
        d.rounded_rectangle((1160,y,1195,y+35),radius=5,fill=colors[item])
        line(1220,y,name(item),36,480)
        line(1835,y,f'× {qty:,}',36,120,colors[item],anchor='rt')
    if shot['pages']>1:
        line(1160,908,'Grey cells use the other page.',32,670,muted)
    else:
        line(1160,908,'Only add the coloured squares.',32,670,muted)


def shopping_list(d, shot, plan):
    from tutorial import name
    def line(*args,**kwargs):
        type_line(d,*args,**kwargs)
    line(84,261,shot['note'],43,1754,muted)
    items=shot['items']
    for i,(item,qty) in enumerate(items):
        col,r=divmod(i,5)
        x,y=84+col*892,360+r*98
        d.rounded_rectangle((x,y,x+858,y+84),radius=14,fill=panel)
        line(x+25,y+22,name(item),40,650)
        line(x+828,y+22,f'× {qty:,}',41,165,yellow,anchor='rt')
    line(84,884,f"{shot['total']:,} placements    /    "+shot['size'],36,960,mint)
    if shot['n']:
        line(1835,884,'Start at    '+shot['start_at'],36,770,yellow,anchor='rt')
    elif plan.get('portal'):
        line(1835,884,'Bring flint and steel to light the portal.',34,760,yellow,anchor='rt')
    elif any(m in plan['materials'].values() for m in ('lava_bucket','water_bucket','flint_and_steel')):
        line(1835,884,'Pours and fires count uses of the tool.',34,760,yellow,anchor='rt')


def lesson_page(shot, plan, target):
    img=Image.new('RGB',(1920,1080),ink)
    d=ImageDraw.Draw(img)
    def line(*args,**kwargs):
        type_line(d,*args,**kwargs)
    n=shot['n']
    key=shot['key']
    tag=f"STEP {n:02}  /  {len(plan['shots']):02}" if n else 'BUILD REFERENCE'
    if key=='layer':
        if not 1<=n<=len(plan['shots']):
            raise ValueError('Layer diagram needs a valid step')
        tag+='      •      '+plan['shots'][n-1]['title'].upper()
    d.rectangle((82,64,96,102),fill=yellow)
    line(120,65,tag,35,1370,yellow)
    line(1836,65,'BLOCKSAAZ',35,270,muted,True,'rt')
    line(80,129,shot['title'].upper(),92,1620,white,True)
    if shot.get('pages',1)>1:
        line(1835,156,f"{shot['number']} / {shot['pages']}",37,180,mint,anchor='rt')
    if key=='plot':
        x,_,z,_,y,y1=shot['extent']
        plot(d,(140,308,1090,900),shot['extent'],[(x,z,'origin')],{'origin':yellow},(x,z))
        line(1160,304,'RESERVE',32,650,mint)
        line(1160,361,shot['size'],44,680)
        line(1160,478,'FRONT LEFT CORNER',32,680,mint)
        line(1160,534,f'X {x}     Z {z}',53,660,yellow)
        line(1160,633,'Count right to increase X.',40,670)
        line(1160,697,'Count back to increase Z.',40,670)
        line(1160,787,f'Layers run from {y} to {y1}.',40,670)
        line(1160,852,'Each layer is one block high.',38,670,muted)
    elif key=='layer':
        layer_diagram(d,shot,plan,plan['shots'][n-1])
    else:
        shopping_list(d,shot,plan)
    help_text={'materials':'Pause to gather supplies', 'prepare':'Pause to set up this step',
               'layer':'Pause to copy this layer', 'plot':'Keep the front facing you'}[key]
    line(84,964,help_text,32,850,muted)
    line(1836,964,'MINECLONIA   /   LUANTI',29,650,muted,anchor='rt')
    img.save(target,compress_level=1)


def instruction_lines(note):
    """Balance two lines so a short final word never falls off the cue."""
    words=note.split()
    if len(note)<=44 or len(words)<2:return [note]
    pairs=((' '.join(words[:i]),' '.join(words[i:])) for i in range(1,len(words)))
    return min(pairs,key=lambda lines:max(map(len,lines)))


def cue_track(shot, folder, idx):
    """A small, timed corner label. Image timestamps are on the same 25 fps grid as the film."""
    from tutorial import name
    cues=shot['cues']
    lines=instruction_lines(shot['note'])
    listing=folder/f'{idx}.ffconcat'
    with listing.open('w') as out:
        for i,cue in enumerate(cues):
            # Keep counts near the action without boxing in the whole image.
            # The instruction appears at the start, leaving only the material afterwards.
            img=Image.new('RGBA',(860,202))
            d=ImageDraw.Draw(img)
            opening=cue.get('lesson_frame',cue['frame'])<175
            title=f"{shot['n']:02}   {shot['title']}"
            item=name(cue['item'])
            count=f"{cue['through']:,} / {cue['total']:,}"
            line=f"{item}   {count}    ·    Y {cue['layer']}"
            width=810 if opening else min(800,round(font(36).getlength(line))+54)
            d.rounded_rectangle((0,0,width,193 if opening else 68),radius=14,fill=(10,18,15,199))
            if opening:
                type_line(d,22,14,title,39,770,yellow)
                for j,part in enumerate(lines):
                    type_line(d,22,65+37*j,part,31,766,white)
            type_line(d,22,145 if opening else 16,line,34,width-42,mint if opening else white)
            path=folder/f'{idx}-{i}.png'
            img.save(path,compress_level=1)
            end=cues[i+1]['frame'] if i+1<len(cues) else shot['frames']
            out.write(f"file '{path.name}'\nduration {(end-cue['frame'])/25:.2f}\n")
    return listing
