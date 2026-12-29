"""Plain tutorial panels and a compact in-game material strip."""
import math
from functools import lru_cache
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
from inventory import Inventory, WATER, NEAREST, MODS
from lessons import lessons
from plates import drawing
from supplies import name, pages, step_groups, tally

INK = '#fff8e9'
ACCENT = '#ffb781'
MUTED = '#c2d6c9'
PANEL = '#102d25'
LINE = '#3b5a4c'
HUD = (9, 30, 24, 226)
SIZE = (1280, 720)


@lru_cache(maxsize=48)
def font(size, bold=True):
    face = 'SpaceGrotesk_700Bold.ttf' if bold else 'SpaceGrotesk_400Regular.ttf'
    return ImageFont.truetype(str(Path(__file__).with_name('fonts')/face), size)


def write(im, x, y, text, size=26, color=INK, limit=1050, anchor='lm', bold=True, outline=0):
    text = str(text)
    while size > 13 and font(size, bold).getlength(text) > limit:
        size -= 1
    ImageDraw.Draw(im).text((x,y), text, font=font(size,bold), fill=color, anchor=anchor,
                            stroke_width=outline, stroke_fill='#201613')


def wrap(text, size, width):
    lines = []
    current = ''
    for word in text.split():
        together = (current+' '+word).strip()
        if current and font(size).getlength(together) > width:
            lines.append(current)
            current = word
        else:
            current = together
    return lines+[current]


def panel():
    im = Image.new('RGBA', SIZE, (0,0,0,80))
    pen = ImageDraw.Draw(im)
    pen.rounded_rectangle((72,60,1208,648),radius=24,fill=PANEL)
    pen.rounded_rectangle((110,151,218,156),radius=2,fill=ACCENT)
    for y in (154,558):
        pen.line((222 if y==154 else 110,y,1170,y), LINE, 2)
    return im


def item(im, art, node, quantity, x, y, width, size, text=26):
    sprite = art.icon(node,size-10)
    im.alpha_composite(sprite,(x+5,y-size//2+5))
    count = '× '+str(quantity)
    amount = math.ceil(font(text).getlength(count))
    write(im,x+size+16,y,name(node),text,limit=width-size-amount-44)
    write(im,x+width,y,count,text,ACCENT,anchor='rm')


def supplies_page(art, title, orders, i):
    im = panel()
    im.alpha_composite(art.head(), (112,84))
    write(im,178,108,'Materials',38)
    write(im,1166,108,title,25,MUTED,690,'rm',False)
    items = orders[i]
    rows = (len(items)+1)//2
    pitch = min(104,388//rows)
    for j,(node,n) in enumerate(items):
        col, row = divmod(j, rows)
        x = 111 + 566*col
        y = 356 + (2*row-rows+1)*pitch//2
        item(im,art,node,n,x,y,484,min(84,pitch-6),28 if rows<6 else 25)
    hint = 'These totals cover the whole build.'
    if WATER in dict(items):
        hint = 'You can reuse the water bucket.'
    write(im,112,594,hint,22,MUTED,484,bold=False)
    write(im,1165,594,f'Page {i+1} of {len(orders)}',23,MUTED,anchor='rm')
    return im


def plan_page(art, doc, shot, step):
    im = panel()
    view, grid, (w,h,d), materials, level = drawing(doc,shot)
    cols,rows = [max(axis)+1 for axis in zip(*grid)]
    write(im,111,108,{'Side elevation':'Side view','Front elevation':'Front view'}.get(view,view),30)
    title = shot['label']
    if title == 'Feature detail' and 'moon lantern' in shot['note'].lower():
        title = 'Moon lantern'
    write(im,680,108,{'Feature detail':'Detail','Roof course':'Roof','Stair profile':'Stairs',
                      'Starting outline':'Outline','Wall layout':'Walls'}.get(title,title),30)
    cell = max(1,min(84,448//cols,330//rows))
    x0,y0 = 370-cols*cell//2,370-rows*cell//2
    pen = ImageDraw.Draw(im)
    for j in range(rows):
        for i in range(cols):
            x,y = x0+i*cell,y0+j*cell
            pen.rectangle((x,y,x+cell-1,y+cell-1),'#183b31',LINE)
            if (i,j) in grid:
                node, count = grid[i,j]
                pen.rectangle((x,y,x+cell-1,y+cell-1),'#426358')
                size = max(1,cell-2)
                im.alpha_composite(art.face(node).resize((size,size),NEAREST),(x+int(cell>2),y+int(cell>2)))
                if count > 1 and cell>=16:
                    write(im,x+cell//2,y+cell//2,count,min(24,cell-3),INK,anchor='mm',outline=2)
    for a,b,c,d1 in [(x0,y0-23,x0+cols*cell,y0-23),(x0-24,y0,x0-24,y0+rows*cell)]:
        pen.line((a,b,c,d1),MUTED,2)
        for x,y in ((a,b),(c,d1)):
            pen.rectangle((x-3,y-3,x+3,y+3),MUTED)
    for x,y,n in [(370,y0-23,cols),(x0-24,370,rows)]:
        pen.rectangle((x-17,y-13,x+17,y+13),PANEL)
        write(im,x,y,n,21,ACCENT,anchor='mm')
    stacked = any(q>1 for _,q in grid.values())
    foot = {'Top view':'Front edge', 'Front elevation':'Base', 'Side elevation':'Front  →  Back'}[view]
    write(im,353,594,foot+'    ·    1 square = 1 block' if not stacked else 'Numbers show how high to stack the blocks',21,MUTED,488,'mm')
    write(im,680,194,f'{w} wide  ×  {d} deep  ×  {h} high',26,ACCENT,481)
    for size in range(27,15,-1):
        lines = wrap(shot['note'],size,482)
        if len(lines)*(size+6)<=148:
            break
    for j,line in enumerate(lines):
        write(im,680,246+j*(size+6),line,size,limit=482)
    ranked = materials.most_common()
    if len(ranked)<=2:
        for j,(node,n) in enumerate(ranked):
            item(im,art,node,n,680,510-(len(ranked)-1-j)*76,478,68)
    else:
        for j,(node,n) in enumerate(ranked[:6]):
            x,y = 680+(j%2)*250,417+48*(j//2)
            item(im,art,node,n,x,y,228,42,17)
    write(im,680,594,f'Step {step}',23,MUTED)
    write(im,1166,594,f'Level {level}' if len(ranked)<=6 else 'Full list in this step',22,MUTED,anchor='rm')
    return im


def opening(art, doc):
    im = Image.new('RGBA',SIZE)
    xs,_,zs = zip(*(c['place'] for c in doc['clicks']))
    sub = f'{max(xs)-min(xs)+1} × {max(zs)-min(zs)+1} blocks'
    width = min(1180, max(330, math.ceil(font(30).getlength(doc['title']))+112))
    ImageDraw.Draw(im).rounded_rectangle((32,28,32+width,120),radius=16,fill=HUD)
    im.alpha_composite(art.head(), (52,50))
    write(im,118,55,doc['title'],30,INK,width-100)
    write(im,118,94,sub,20,MUTED,bold=False)
    return im


def gameplay(art, idx, count, phase, note, items):
    im = Image.new('RGBA',SIZE)
    pen = ImageDraw.Draw(im)
    title = f'{idx} / {count}'
    if phase.startswith('Dig '):
        title = phase.replace('Dig · ', '')
    offset = math.ceil(font(20).getlength(title))+78
    lines = wrap(note,23,1210-offset)
    right = offset+math.ceil(max(font(23).getlength(t) for t in lines))+16
    pen.rounded_rectangle((32,28,right,48+30*len(lines)),radius=14,fill=HUD)
    pen.line((offset-15,41,offset-15,35+30*len(lines)),LINE,2)
    # Progress stays inside the instruction panel, away from the work.
    pen.line((48,43+30*len(lines),48+round((right-64)*idx/count),43+30*len(lines)),ACCENT,3)
    write(im,48,53,title,20,ACCENT)
    for j,t in enumerate(lines):
        write(im,offset,53+j*30,t,23,INK,right-offset-12)

    # One strip for the whole step. Each batch holds at most three materials.
    if not items:return im
    entries = []
    for node,num in items:
        label,qty = name(node),f'× {num}'
        amount = math.ceil(font(21).getlength(qty))
        width = min(400,86+math.ceil(font(21,False).getlength(label))+amount)
        entries.append((node,label,qty,amount,width))
    x = 32
    pen.rounded_rectangle((x,632,x+sum(e[-1] for e in entries),690),radius=14,fill=HUD)
    for node,label,qty,amount,width in entries:
        if x>32:
            pen.line((x,644,x,678),LINE,2)
        im.alpha_composite(art.icon(node,42),(x+9,640))
        write(im,x+58,661,label,21,INK,width-81-amount,bold=False)
        write(im,x+width-14,661,qty,21,ACCENT,anchor='rm')
        x += width
    return im


def excavation_layers(doc, edit):
    """Group the filmed rows by depth without assuming a fixed row length."""
    depth=doc['excavation']['depth']
    layers={}
    for s in edit:
        if s.get('label')!='Dig':continue
        level=doc['clicks'][s['first']-1]['place'][1]
        start=round(s['at']*25)
        row=layers.setdefault(depth-level,[start,0])
        row[1]=start+s['frames']-row[0]
    for layer,(start,length) in layers.items():
        yield start,length,f'Dig · Layer {layer} of {depth}'


def timeline(doc, edit):
    """Emit one RGBA overlay per change, timed in absolute video frames."""
    art = Inventory(doc)
    orders = pages(doc)
    groups = step_groups(edit)
    starts = {s['first']:i for i,(_,s,_) in enumerate(groups,1)}
    descriptions = {k:(label,note) for k,label,note in lessons}
    def at(shot):
        return round(shot['at']*25)

    for i,s in enumerate(edit):
        if 'page' in s:
            yield at(s), s['frames'], supplies_page(art,doc['title'],orders,s['page'])
        elif 'plate' in s:
            yield at(s), s['frames'], plan_page(art,doc,s,starts[s['begin']])
        elif i == 0 and 'hero' in s:
            yield at(s), s['frames'], opening(art,doc)

    for i,(key,a,b) in enumerate(groups,1):
        phase,note = (a.get('topic',a['label']),a['guide']) if 'guide' in a else descriptions[key]
        items = list(tally(doc['clicks'][a['first']-1:b['last']]).items())
        frames = at(b)+b['frames']-at(a)
        if a['label']=='Dig' and 'excavation' in doc:
            for start,length,title in excavation_layers(doc,edit):
                yield start,length,gameplay(art,i,len(groups),title,note,[])
            continue
        parts = max(1,math.ceil(len(items)/3))
        for j in range(parts):
            start = round(j*frames/parts)
            length = round((j+1)*frames/parts)-start
            yield at(a)+start, length, gameplay(art,i,len(groups),phase,note,items[3*j:3*j+3])


def export(doc, edit, dest):
    """Save one still per cue. The concat input uses the editor's 25 fps clock."""
    folder = dest / 'Handbook'
    folder.mkdir(exist_ok=True)
    blank = Image.new('RGBA',SIZE)
    blank.save(folder/'clear.png')
    rows = []
    for start,length,im in timeline(doc,edit):
        filename = f'frame-{start:06}.png'
        im.save(folder/filename, compress_level=2)
        rows.append((start,length,filename))
    cursor = 0
    with (dest/'Handbook.ffconcat').open('w') as fp:
        fp.write('ffconcat version 1.0\n')
        def still(filename,frames):
            fp.write(f"file 'Handbook/{filename}'\nduration {frames/25:.2f}\n")
        for start,length,filename in sorted(rows):
            assert start>=cursor and length>0, 'Overlapping handbook cues'
            if start>cursor:
                still('clear.png',start-cursor)
            still(filename,length)
            cursor = start+length
        total = sum(s['frames'] for s in edit)
        assert cursor<=total
        if cursor<total:
            still('clear.png',total-cursor)
        fp.write("file 'Handbook/clear.png'\n")
    for mod in ('wool','bucket','default'):
        (folder/f'{mod}-license.txt').write_bytes((MODS/mod/'license.txt').read_bytes())
    (folder/'Credits.txt').write_text(
        'Juniper artwork with scaled and shaded Minetest Game textures. Wool by Cisoun, '
        'bucket by ElementW, default textures by Minetest Game contributors. '
        'Adapted sprites under CC BY-SA 3.0. https://creativecommons.org/licenses/by-sa/3.0/\n'
        'https://github.com/luanti-org/minetest_game\n')
