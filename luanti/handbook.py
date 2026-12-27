"""A two-page field book and an unobtrusive in-game material strip."""
import math
from functools import lru_cache
from PIL import Image, ImageDraw, ImageFont
from inventory import Inventory, WATER, NEAREST, MODS
from lessons import lessons
from plates import drawing
from supplies import name, pages, step_groups, tally

INK = '#372720'
RUST = '#963b28'
UMBER = '#6b4b35'
PAPER = '#ffefc9'
CREAM = '#fff6dc'
HONEY = '#ffcf68'
SIZE = (1280, 720)


@lru_cache(maxsize=48)
def font(size, bold=True):
    return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans' +
                              ('-Bold' if bold else '') + '.ttf', size)


def write(im, x, y, text, size=26, color=INK, limit=1050, anchor='lm', bold=True, outline=0):
    text = str(text)
    while size > 13 and font(size, bold).getlength(text) > limit:
        size -= 1
    ImageDraw.Draw(im).text((x,y), text, font=font(size,bold), fill=color, anchor=anchor,
                            stroke_width=outline, stroke_fill='#201613')


def heading(im, x, y, text, limit=426, scale=2, color=INK):
    # Rasterize once at low resolution for a sharp, stepped title.
    for n in range(21, 8, -1):
        f = font(n)
        if f.getlength(text)*scale <= limit:
            break
    mask = Image.new('L', (math.ceil(f.getlength(text))+4, n*2))
    ImageDraw.Draw(mask).text((1,n), text, font=f, fill=255, anchor='lm')
    mask = mask.point(lambda a: 255 if a >= 112 else 0)
    mask = mask.resize((mask.width*scale,mask.height*scale), NEAREST)
    im.paste(color, (x,y-n*scale,x+mask.width,y+n*scale), mask)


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


def rim(pen, x, y, w, h, fill, hi, lo, t=3):
    pen.rectangle((x,y,x+w-1,y+h-1), fill)
    pen.rectangle((x,y,x+w-1,y+t-1), hi)
    pen.rectangle((x,y,x+t-1,y+h-1), hi)
    pen.rectangle((x,y+h-t,x+w-1,y+h-1), lo)
    pen.rectangle((x+w-t,y,x+w-1,y+h-1), lo)


def book():
    page = Image.new('RGBA', SIZE, (16, 12, 8, 90))
    d = ImageDraw.Draw(page)
    # Chamfered leather cover, page edges and shallow centre binding.
    for x,y,w,h,c in [(50,52,1180,637,'#271b18'),(55,57,1170,626,'#9b512c'),
                      (60,62,1160,616,'#673321'),(69,68,1142,597,'#351f19')]:
        d.rectangle((x+9,y,x+w-9,y+h), c)
        d.rectangle((x,y+9,x+w,y+h-9), c)
    for side in (0,1):
        x = 76 + side*566
        for j,col in enumerate(('#b98751','#eac288','#bd915b','#f3d599','#cfa56c',PAPER)):
            top = 78 - j*3
            d.rectangle((x,top+6,x+562,top+563),col)
            d.rectangle((x+7,top,x+555,top+569),col)
        for i, col in enumerate(('#ba8f5a','#e0bd85','#f6deaa','#fbe7bc')):
            a = 638 - 6*i if not side else 642 + 6*i
            d.rectangle((a-5 if not side else a,68,a if not side else a+5,633),col)
        d.line((x+28,154,x+531,154),'#c69661',3)
        d.line((x+28,558,x+531,558),'#c69661',3)
    for y in (120, 346, 572):
        rim(d,621,y,38,13,'#926243','#deb879','#553728')
    # Sewn bookmark.
    d.polygon([(1120,40),(1164,40),(1164,128),(1142,114),(1120,128)],'#68251b')
    d.polygon([(1124,40),(1160,40),(1160,121),(1142,109),(1124,121)],'#bb4433')
    d.rectangle((1127,40,1130,108),'#ee7954')
    return page


def item(im, art, node, quantity, x, y, width, size, text=26):
    pen = ImageDraw.Draw(im)
    rim(pen,x,y-size//2,size,size,'#486173' if 'glass' in node else '#be9c71','#835b3b','#fffbe4',3)
    sprite = art.icon(node,size-10)
    im.alpha_composite(sprite,(x+5,y-size//2+5))
    count = '× '+str(quantity)
    amount = math.ceil(font(text).getlength(count))
    write(im,x+size+16,y,name(node),text,limit=width-size-amount-44)
    write(im,x+width,y,count,text,RUST,anchor='rm')


def supplies_page(art, title, orders, i):
    im = book()
    im.alpha_composite(art.head(), (112,84))
    heading(im,176,108,'Materials')
    write(im,680,108,title,31,UMBER,407)
    items = orders[i]
    rows = (len(items)+1)//2
    pitch = min(104,388//rows)
    for j,(node,n) in enumerate(items):
        col, row = divmod(j, rows)
        x = 111 + 566*col
        y = 356 + (2*row-rows+1)*pitch//2
        item(im,art,node,n,x,y,484,min(84,pitch-6),28 if rows<6 else 25)
    hint = 'Pause here to gather your blocks.'
    if WATER in dict(items):
        hint = 'Reuse one bucket for every pour.'
    write(im,112,594,hint,22,UMBER,484,bold=False)
    write(im,1165,594,f'Page {i+1} of {len(orders)}',23,UMBER,anchor='rm')
    return im


def plan_page(art, doc, shot, step):
    im = book()
    view, grid, (w,h,d), materials, level = drawing(doc,shot)
    cols,rows = [max(axis)+1 for axis in zip(*grid)]
    heading(im,111,108,view)
    title = shot['label']
    if title == 'Feature detail' and 'moon lantern' in shot['note'].lower():
        title = 'Moon lantern'
    heading(im,680,108,title,408)
    cell = max(1,min(84,448//cols,330//rows))
    x0,y0 = 370-cols*cell//2,370-rows*cell//2
    pen = ImageDraw.Draw(im)
    for j in range(rows):
        for i in range(cols):
            x,y = x0+i*cell,y0+j*cell
            pen.rectangle((x,y,x+cell-1,y+cell-1),'#f5deae','#d6b47d')
            if (i,j) in grid:
                node, count = grid[i,j]
                pen.rectangle((x,y,x+cell-1,y+cell-1),'#624f40')
                size = max(1,cell-2)
                im.alpha_composite(art.face(node).resize((size,size),NEAREST),(x+int(cell>2),y+int(cell>2)))
                if count > 1 and cell>=16:
                    write(im,x+cell//2,y+cell//2,count,min(24,cell-3),CREAM,anchor='mm',outline=2)
    for a,b,c,d1 in [(x0,y0-23,x0+cols*cell,y0-23),(x0-24,y0,x0-24,y0+rows*cell)]:
        pen.line((a,b,c,d1),UMBER,2)
        for x,y in ((a,b),(c,d1)):
            pen.rectangle((x-3,y-3,x+3,y+3),UMBER)
    for x,y,n in [(370,y0-23,cols),(x0-24,370,rows)]:
        pen.rectangle((x-17,y-13,x+17,y+13),PAPER)
        write(im,x,y,n,21,RUST,anchor='mm')
    stacked = any(q>1 for _,q in grid.values())
    foot = {'Top view':'Front edge', 'Front elevation':'Base', 'Side elevation':'Front  →  Back'}[view]
    write(im,353,594,foot+'    ·    1 square = 1 block' if not stacked else 'Numbers show stack heights',21,UMBER,488,'mm')
    write(im,680,194,f'{w} wide  ×  {d} deep  ×  {h} high',26,RUST,481)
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
    write(im,680,594,f'Step {step}',23,UMBER)
    write(im,1166,594,f'Level {level}' if len(ranked)<=6 else 'See step for full list',22,UMBER,anchor='rm')
    return im


def opening(art, doc):
    im = Image.new('RGBA',SIZE)
    xs,_,zs = zip(*(c['place'] for c in doc['clicks']))
    sub = f'{max(xs)-min(xs)+1} × {max(zs)-min(zs)+1} plot    ·    {len(xs):,} placements'
    width = min(970, max(430, int(font(34).getlength(doc['title']))+124))
    rim(ImageDraw.Draw(im),32,30,width,98,(36,25,22,219),'#cf9d63','#231610')
    im.alpha_composite(art.head(), (54,55))
    heading(im,125,63,doc['title'][:40],width-116,2,CREAM)
    write(im,127,101,sub,20,HONEY,width-120)
    return im


def gameplay(art, idx, count, phase, note, items):
    im = Image.new('RGBA',SIZE)
    pen = ImageDraw.Draw(im)
    dark = (34,24,23,222)
    lines = wrap(note,24,996)
    title = f'Step {idx} of {count}    ·    {phase}'
    width = min(1176, max(int(font(21).getlength(title)),
                          *(int(font(24).getlength(t)) for t in lines))+50)
    rim(pen,32,30,width,58+31*len(lines),dark,'#bd915d','#211713')
    write(im,54,55,title,21,HONEY,width-43)
    for j,t in enumerate(lines):
        write(im,54,88+j*31,t,24,CREAM,width-43)
    x = 32
    for node,num in items:
        label = name(node)
        qty = f'× {num}'
        w = min(394,106+round(font(22).getlength(label)+font(23).getlength(qty)))
        rim(pen,x,618,w,70,dark,'#bd915d','#211713')
        im.alpha_composite(art.icon(node,52),(x+10,627))
        write(im,x+72,652,label,22,CREAM,w-106-round(font(23).getlength(qty)))
        write(im,x+w-15,652,qty,23,HONEY,anchor='rm')
        x += w+9
    return im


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
        phase,note = (a['label'],a['guide']) if 'guide' in a else descriptions[key]
        items = list(tally(doc['clicks'][a['first']-1:b['last']]).items())
        frames = at(b)+b['frames']-at(a)
        parts = math.ceil(len(items)/3)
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
