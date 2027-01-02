"""Three free, source-faithful tutorial covers and a deterministic visual ranking.

The score is an image/layout heuristic, NOT a click-through-rate prediction.
Only completed-build shots are eligible; no generated scenery or paid API.
"""
import math
from functools import lru_cache
import hashlib
import io
import json
from pathlib import Path
import re
import statistics
import subprocess as sp
import tempfile

from PIL import Image, ImageChops, ImageDraw, ImageEnhance, ImageFilter, ImageFont, ImageOps

ROOT = Path(__file__).resolve().parent
FONT = str(ROOT/'fonts'/'BarlowCondensed_700Bold.ttf')
SANS = str(ROOT/'fonts'/'SpaceGrotesk_700Bold.ttf')
SIZE = (1280, 720)
PHONE = (320,180)
STYLES = {'impact':(618,6),'sweep':(530,8),'wide':(668,4)}


def run(args):
    return sp.check_output(['ffmpeg', '-v', 'error', '-nostdin', '-y', *map(str, args)])


def candidates(edit):
    for shot in edit:
        if (not shot.get('hero') or shot.get('label') not in ('Preview', 'Courtyard', 'Lanterns')
                or 'page' in shot or 'plate' in shot or shot['frames'] < 20):
            continue
        for fraction in (.35, .65):
            yield shot['label'], round(shot['at'] + shot['frames']/25*fraction, 3)


def quality(raw):
    if len(raw) != 160*90:
        raise ValueError('Incomplete thumbnail frame')
    mean = statistics.mean(raw)
    deviation = statistics.pstdev(raw)
    clipped = sum(v < 8 or v > 247 for v in raw)/len(raw)
    edges = statistics.mean(abs(raw[y*160+x]-raw[y*160+x-1]) for y in range(12,82) for x in range(20,140))
    if not 30 < mean < 225 or deviation < 15 or clipped > .40:
        return None
    return round(deviation*.35 + edges*2 - abs(mean-130)*.12 - clipped*30, 3)


def headline(doc):
    # Preserve Unicode and whole words; never invent a feature or clickbait claim.
    title = re.split(r'\s+with\s+', str(doc['title']), flags=re.I)[0]
    if doc.get('daily',{}).get('kind') == 'lighthouse':
        return 'LIGHTHOUSE BASE'
    if doc.get('daily',{}).get('composition'):
        return title.upper()
    words = re.findall(r'[^\W_]+', title, re.UNICODE)
    if not words:
        raise ValueError('Missing thumbnail title')
    if len(words) > 4:
        kind = str(doc.get('daily', {}).get('kind', '')).replace('_', ' ')
        if kind and all(w.lower() in [x.lower() for x in words] for w in kind.split()):
            words = kind.split()
        else:
            words = words[:4]
    return ' '.join(words).upper()


def clutter(im, box):
    """Detail under typography; lower means less likely to obscure the build."""
    crop = im.crop(box).convert('L').resize((80, 40))
    raw = list(crop.tobytes())
    return statistics.mean(abs(raw[y*80+x]-raw[y*80+x-1]) for y in range(1,39) for x in range(1,79))


def projection(doc, shot):
    """Projected block coverage at quarter size plus precise source bounds.

    Keep the paths as well as the roof in frame. A skyline from the individual
    blocks lets the title sit above a low wing without hitting a taller tower.
    """
    if not all(k in shot for k in ('eye','target')) or shot.get('slide') or not doc.get('clicks'):
        return None, None
    eye = shot['eye']
    a,b,c = [v-u for u,v in zip(eye,shot['target'])]
    flat, length = math.hypot(a,c), math.sqrt(a*a+b*b+c*c)
    if flat < .001:
        return None, None
    vf = math.tan(math.radians(shot.get('fov',54))/2)
    mask = Image.new('L',PHONE)
    pen = ImageDraw.Draw(mask)
    boxes = []
    for click in doc['clicks']:
        if click['item'] in ('dig','water_bucket'):
            continue
        x,y,z = (q-e for q,e in zip(click['place'],eye))
        corners = []
        for i in (x-.5,x+.5):
            for k in (z-.5,z+.5):
                along = (i*a+k*c)/flat
                for j in (y-.5,y+.5):
                    depth = (along*flat+j*b)/length
                    if depth <= .1:
                        return None, None
                    scale = 360/(depth*vf)
                    corners.append((640-(i*c-k*a)*scale/flat,
                                    360-(j*flat-along*b)*scale/length))
        xs,ys = zip(*corners)
        box = min(xs),min(ys),max(xs),max(ys)
        boxes.append(box)
        pen.rectangle(tuple(int(v/4) for v in box),fill=255)
    if not boxes:
        return None, None
    left,top,right,bottom = zip(*boxes)
    bounds = [min(left),min(top),max(right),max(bottom)]
    if bounds[0]<0 or bounds[1]<0 or bounds[2]>1280 or bounds[3]>720:
        return None, None
    return bounds,mask


def title_lines(title):
    words = title.split()
    if len(words)==1:
        return [title]
    if '&' in words[1:-1]:
        split = words.index('&')
    else:
        face = ImageFont.truetype(FONT,80)
        split = min(range(1,len(words)), key=lambda i:
                    abs(face.getlength(' '.join(words[:i])) - 1.4*face.getlength(' '.join(words[i:]))))
    return [' '.join(words[:split]),' '.join(words[split:])]


def lettering(line, width, height, gold):
    """Build an outlined, bevelled word in transparent layers at 2x resolution."""
    font = ImageFont.truetype(FONT,260)
    # Optical spacing after emboldening. Keep counters open and leave a
    # hairline of dark ink between adjacent letter faces.
    glyphs = [font.getbbox(c) for c in line]
    top = min(y for _,y,_,_ in glyphs)
    mask = Image.new('L',(sum(r-l+19 for l,_,r,_ in glyphs)+40,
                          max(b for _,_,_,b in glyphs)-top+40))
    draw = ImageDraw.Draw(mask)
    x = 20
    for char,(l,_,r,_) in zip(line,glyphs):
        draw.text((x-l,20-top),char,font=font,fill=255,stroke_width=8,stroke_fill=255)
        x += r-l+14
    mask = mask.crop(mask.getbbox())
    # Keep letterforms substantial without stretching a very short word.
    ratio = mask.width/mask.height
    h = max(1,min(height,round(width*1.36/ratio)))
    w = max(1,min(width,round(h*ratio*1.24)))
    face = mask.resize((2*w,2*h),Image.Resampling.LANCZOS)
    pad = 32
    size = (face.width+pad*2,face.height+pad*2+30)
    # Build the keyline from the actual letter masks.
    rim = Image.new('L',size)
    rim.paste(face,(pad,pad))
    # A set of circular offsets dilates a glyph without square filter corners.
    outline = rim.copy()
    radius = min(18,max(9,round(h*.18)))
    for i in range(28):
        a = math.tau*i/28
        offset = ImageChops.offset(rim,round(radius*math.cos(a)),round(radius*math.sin(a)))
        outline = ImageChops.lighter(outline,offset)
    art = Image.new('RGBA',size)
    depth = max(1,min(26,round(.25*h)))
    for dy in range(depth,0,-3):
        art.paste('#08080c',(dy//4,dy,size[0]+dy//4,size[1]+dy),outline)
    art.paste('#11121b',(0,0,*size),outline)
    art.paste('#b36500' if gold else '#9295a1',(pad,pad+5,pad+2*w,pad+2*h+5),face)
    art.paste('#fffab1' if gold else '#ffffff',(pad,pad,pad+2*w,pad+2*h),face)
    gradient = ImageOps.colorize(Image.linear_gradient('L'),
                                 '#ffef38' if gold else '#ffffff',
                                 '#ffb600' if gold else '#e9ebf3').resize(face.size)
    lit = ImageChops.darker(face,face.crop((0,-4,face.width,face.height-4)))
    art.paste(gradient,(pad,pad),lit)
    return art.crop(art.getbbox()),h


@lru_cache(maxsize=12)
def title_stack(title, style, compact):
    lines = title_lines(title)
    # White setup above a larger gold punch word. Slightly tuck the second
    # outline into the first so the two lines read as one silhouette.
    width,angle = STYLES[style]
    if compact:
        # Wide skylines sometimes leave only a narrow strip above the roof.
        cap = 50-angle
        parts = [lettering(line,1180,cap,i==len(lines)-1) for i,line in enumerate(lines)]
        stack = Image.new('RGBA',(sum(im.width for im,_ in parts)+32,max(im.height for im,_ in parts)))
        x = 0
        for im,_ in parts:
            stack.alpha_composite(im,(x,0))
            x += im.width+32
        stack = stack.crop(stack.getbbox())
        if stack.width>2380:
            stack = stack.resize((2380,stack.height),Image.Resampling.LANCZOS)
        return stack,cap
    parts = [lettering(line,width if i==0 else int(width*.92),
                       132 if i or len(lines)==1 else 91,i==len(lines)-1)
             for i,line in enumerate(lines)]
    w = max(im.width for im,_ in parts)
    h = sum(im.height for im,_ in parts)
    stack = Image.new('RGBA',(w,h))
    y = 0
    for im,_ in parts:
        stack.alpha_composite(im,((w-im.width)//2,y))
        y += im.height-18
    stack = stack.crop(stack.getbbox())
    return stack,min(cap for _,cap in parts)


@lru_cache(maxsize=16)
def title_art(title, style, right, compact=False):
    stack,cap = title_stack(title,style,compact)
    angle = 0 if compact else STYLES[style][1]
    # Forward lean plus baseline tilt, with no skew of the game itself.
    lean = .19
    stack = stack.transform((stack.width+math.ceil(lean*stack.height),stack.height),
                            Image.Transform.AFFINE,(1,lean,-lean*stack.height,0,1,0),
                            Image.Resampling.BICUBIC)
    stack = stack.rotate(-angle if right else angle,expand=True,resample=Image.Resampling.BICUBIC)
    stack = stack.crop(stack.getbbox())
    return stack.resize((stack.width//2,stack.height//2),Image.Resampling.LANCZOS), cap


def crops(bounds, right, style):
    """Only translate and uniformly zoom within the recorded 16:9 frame."""
    full = (0,0,1280,720)
    if not bounds:
        yield full
        return
    l,t,r,b = bounds
    # Allow room for the builder at the foot of the structure.
    units = min(80,math.ceil(max((r-l+54)/16,(b-t+52)/9,40)))
    if style=='wide':
        units = min(80,units+5)
    for k in sorted({units,min(80,units+6),min(80,units+12),80}):
        w,h = 16*k,9*k
        # Move the subject into the opposite third, retaining clear margins.
        inset = max(26,round(w*.12))
        x = max(0,min(1280-w,math.floor(l-inset) if right else math.ceil(r+inset-w)))
        y = max(0,min(720-h,math.ceil(b+30-h)))
        if x<=l and x+w>=r and y<=t and y+h>=b:
            yield (x,y,x+w,y+h)


def layout(title,style,bounds,mask,branded=False):
    if bounds and mask is None:
        mask = Image.new('L',PHONE)
        ImageDraw.Draw(mask).rectangle(tuple(int(v/4) for v in bounds),fill=255)
    best = None
    for right in (False,True):
        art,cap = title_art(title,style,right)
        alpha = art.getchannel('A')
        # At phone resolution all three variants must clear the roof and walls.
        for crop in crops(bounds,right,style):
            scale = 1280/(crop[2]-crop[0])
            body = None
            if mask is not None:
                body = mask.resize(PHONE,Image.Resampling.NEAREST,box=tuple(v/4 for v in crop))
                safe = body.filter(ImageFilter.MaxFilter(15 if branded else 7))
            for factor in (1,.91,.82,.72,.61,.5,.4,.3):
                if branded and factor>0.91:continue
                if cap*factor < 40:
                    break
                w,h = round(art.width*factor),round(art.height*factor)
                x,y = 1280-32-w if right else 32,26
                if body is not None:
                    area = safe.crop((x//4,y//4,math.ceil((x+w)/4),math.ceil((y+h)/4)))
                    if area.getbbox() and ImageChops.multiply(area,alpha.resize(area.size)).getbbox():
                        continue
                fill = (bounds[3]-bounds[1])*scale/720 if bounds else 0
                score = 1.7*fill + factor - (.035 if right else 0)
                if body is not None:
                    # Prefer the side with a clear run to the top of the build.
                    band = body.crop((0,round(h*.38/4),320,round(h*.56/4))).getbbox()
                    if band:
                        gap = (320-band[2] if right else band[0])*4-w-32
                        score += min(.19,max(0,gap/1300))
                if best is None or score>best[0]:
                    best = score,crop,body,right,(x,y,x+w,y+h),factor,fill
                break
    if best is not None:
        return (*best[1:],False)
    # Keep type readable when neither corner fits. Try the measured sky
    # first, then the foreground. Keep all the original pixels in view.
    art,_ = title_art(title,style,False,True)
    x = (1280-art.width)//2
    ys = [14,720-art.height-14]
    def overlap(y):
        area = mask.crop((x//4,y//4,math.ceil((x+art.width)/4),math.ceil((y+art.height)/4)))
        return area.histogram()[255]
    y = min(ys,key=overlap) if mask is not None else ys[0]
    box = (x,y,x+art.width,y+art.height)
    fill = (bounds[3]-bounds[1])/720 if bounds else 0
    return (0,0,*SIZE),None,False,box,1,fill,True


def arrow_path(body,box,right):
    """Find a real edge of the projected structure across the open sky."""
    if body is None:
        return None
    l,t,r,b = box
    if right:
        body = ImageOps.mirror(body)
        r = 1280-l
    start = r+14
    y = round(t+(b-t)*.50)
    paths = []
    for end_y in range(max(62,y-90),min(630,y+180),8):
        row = body.crop((0,end_y//4,320,end_y//4+1)).getbbox()
        if not row:
            continue
        end = row[0]*4-18
        if end-start < 104:
            continue
        x = max(start,end-282)
        path = []
        for i in range(41):
            u = i/40
            xx = x+(end-x)*u
            yy = y+(end_y-y)*u + min(13,(end-x)*.053)*math.sin(2*math.pi*u)
            path.append((round(xx),round(yy)))
        # Reserve extra space for the arrowhead. Never paint through the roof.
        if any(body.crop(((a-12)//4,(v-18)//4,(a+13)//4,(v+19)//4)).getbbox() for a,v in path):
            continue
        paths.append((abs(end_y-y-6)+.54*abs(end-start-220),path))
    if not paths:
        return None
    path = min(paths,key=lambda pair:pair[0])[1]
    return [(1280-x if right else x,y) for x,y in path]


def draw_arrow(image,path):
    x,y = path[-1]
    a,b = path[-8]
    angle = math.atan2(y-b,x-a)
    head = [(x-37*math.cos(angle+i),y-37*math.sin(angle+i)) for i in (-.62,.62)]
    layer = Image.new('RGBA',(2560,1440))
    d = ImageDraw.Draw(layer)
    for color,width in (('#0a0a10',22),('#ffffff',11)):
        for line in (path,[head[0],path[-1],head[1]]):
            d.line([(2*i,2*j) for i,j in line],fill=color,width=2*width,joint='curve')
            for i,j in (line[0],line[-1],path[-1]):
                d.ellipse((i*2-width,j*2-width,i*2+width,j*2+width),fill=color)
    image.paste(layer.resize(SIZE,Image.Resampling.LANCZOS),(0,0),layer.getchannel('A').resize(SIZE,Image.Resampling.LANCZOS))


def grade(frame):
    # Global tone and colour correction only. Preserve the recorded terrain,
    # weather, shadows, sky and lighting, including the dusk reveal.
    frame = frame.convert('RGB')
    frame = ImageEnhance.Color(frame).enhance(1.22)
    frame = ImageEnhance.Contrast(frame).enhance(1.07)
    frame = frame.filter(ImageFilter.UnsharpMask(radius=18,percent=32,threshold=4))
    return frame.filter(ImageFilter.UnsharpMask(radius=1.1,percent=62,threshold=4))


def daylight_grade(frame):
    """Lift timber and masonry in shade. Roll off the sky and emissive highlights."""
    image=frame.convert('RGB')
    sample=image.resize(PHONE).convert('L').crop((64,32,256,148))
    mean=statistics.mean(sample.tobytes())
    gain=max(.60,min(.96,math.log(153/255)/math.log(min(244,max(18,mean))/255)))
    curve=[round(255*(i/255)**gain) for i in range(256)]
    image=image.point(curve*3)
    image=ImageEnhance.Color(image).enhance(1.24)
    return image.filter(ImageFilter.UnsharpMask(radius=9,percent=23,threshold=5)).filter(
        ImageFilter.UnsharpMask(radius=1,percent=48,threshold=4))


def signature(image,body):
    # Keep the mark away from the platform duration badge and the entrance.
    zones=[(26,640),(26,552),(26,460)]
    x,y=min(zones,key=lambda p:body.crop((p[0]//4,p[1]//4,(p[0]+246)//4,(p[1]+64)//4)).histogram()[255]) if body else zones[0]
    plate=Image.new('RGBA',(242,64))
    ImageDraw.Draw(plate).rounded_rectangle((0,0,241,63),radius=15,fill=(9,18,31,217))
    lockup(plate,10,6,'white')
    image.paste(plate,(x,y),plate)
    return [x,y,x+242,y+64]


def compose(frame, title, style, bounds=None, mask=None, branded=False):
    crop,body,right,box,factor,fill,compact = layout(title,style,bounds,mask,branded)
    image = (daylight_grade if branded else grade)(frame.crop(crop).resize(SIZE,Image.Resampling.LANCZOS))
    x,y,r,b = box
    detail = clutter(image,box)
    # Favour daylight when equally clear takes have different lighting.
    red,green,blue = image.crop(box).resize((1,1)).getpixel((0,0))
    daylight = min(1,max(0,(blue-red)/60))
    art,cap = title_art(title,style,right,compact)
    text = art.resize((r-x,b-y),Image.Resampling.LANCZOS)
    path = arrow_path(body,box,right)
    if path:
        draw_arrow(image,path)
    image.paste(text,(x,y),text)
    mark=signature(image,body) if branded else None
    return image,dict(watermark=mark,text_size=round(cap*factor),phone_text_size=round(cap*factor/4,1),
                      text_region_detail=round(detail,3),daylight=round(daylight,3),text_box=list(box),crop=list(crop),
                      subject_height_fraction=round(fill,3),lines=[title] if compact else title_lines(title),
                      typeface='Barlow Condensed',corner='center' if compact else ('right' if right else 'left'),
                      arrow_tip=list(path[-1]) if path else None,
                      subject_bounds=None if bounds is None else [round(v,2) for v in bounds])


def lockup(image, x, y, color):
    """Use the channel's real mark and a single, consistently sized wordmark."""
    with Image.open(ROOT.parent/'branding'/'BlockSaaz-Watermark.png') as src:
        mark = src.convert('RGBA')
        mark = mark.crop(mark.getbbox()).resize((46,52),Image.Resampling.LANCZOS)
    image.paste(mark,(x,y),mark)
    ImageDraw.Draw(image).text((x+58,y+25),'BlockSaaz',font=ImageFont.truetype(SANS,31),fill=color,anchor='lm')


def comparison(stage, variants, winner):
    """Show each complete cover, plus the selected one at phone size."""
    sheet = Image.new('RGB',(1360,896),'#f6f0df')
    draw = ImageDraw.Draw(sheet)
    ink = '#102d25'
    lockup(sheet,36,18,ink)
    draw.text((1324,44),'Cover proofs',anchor='rm',font=ImageFont.truetype(SANS,26),fill=ink)
    for i,v in enumerate(variants):
        x,y = 36+652*(i%2),100+396*(i//2)
        with Image.open(stage/v['file']) as cover:
            sheet.paste(cover.resize((636,358),Image.Resampling.LANCZOS),(x,y))
        draw.text((x,y+373),v['style'].title(),font=ImageFont.truetype(SANS,20),anchor='lm',fill=ink)
        if v is winner:
            draw.text((x+636,y+373),'Selected',font=ImageFont.truetype(SANS,20),anchor='rm',fill='#99401f')
    with Image.open(stage/winner['file'].replace('.jpg','-mobile.jpg')) as mobile:
        sheet.paste(mobile,(846,575))
    draw.text((1006,790),'Phone preview',font=ImageFont.truetype(SANS,20),anchor='mm',fill=ink)
    save_jpeg(sheet,stage/'Thumbnail-options.jpg')


def save_jpeg(im, path):
    for q in (94, 90, 85, 80):
        im.save(path, 'JPEG', quality=q, optimize=True, subsampling=0)
        if 1000 < path.stat().st_size < 2000000:
            return
    raise ValueError('Thumbnail exceeds the upload size limit')


def natural_cover(frame, style, bounds):
    """Select a clear, sunlit game frame, preserving the path, eaves and real light sources."""
    margin, gamma, colour={'impact':(.925,.81,1.14),'sweep':(.885,.86,1.09),'wide':(.84,.76,1.06)}[style]
    left,top,right,bottom=bounds or (0,0,*SIZE)
    unit=min(80, math.ceil(max((right-left)/16,(bottom-top)/9)/margin))
    w,h=16*unit,9*unit
    x=max(0,min(1280-w,round((left+right-w)/2)))
    y=max(0,min(720-h,round((top+bottom-h)/2)))
    area=(x,y,x+w,y+h)
    img=frame.crop(area).resize(SIZE,Image.Resampling.LANCZOS)
    # Lift dark timber without blowing out the sky. Preserve real shadows.
    curve=[round(255*((v/255)**gamma)) for v in range(256)]
    img=ImageEnhance.Color(img.point(curve*3)).enhance(colour)
    img=img.filter(ImageFilter.UnsharpMask(radius=10,percent=19,threshold=6))
    img=img.filter(ImageFilter.UnsharpMask(radius=1,percent=40,threshold=4))
    size=img.resize(PHONE).convert('L')
    face=size.crop((76,40,244,148))
    detail=statistics.pstdev(face.tobytes())
    exposure=statistics.mean(face.tobytes())
    # Rank the projected build at phone size, not texture in the scenery.
    box=(max(0,int((left-x)*320/w)),max(0,int((top-y)*180/h)),
         min(320,math.ceil((right-x)*320/w)),min(180,math.ceil((bottom-y)*180/h)))
    subject=size.crop(box)
    values=subject.tobytes()
    clipped=sum(v<12 or v>244 for v in values)/max(1,len(values))
    edges=subject.filter(ImageFilter.FIND_EDGES)
    edge=statistics.mean(edges.crop((1,1,edges.width-1,edges.height-1)).tobytes()) if min(edges.size)>2 else 0
    # Reward a legible silhouette and visible midtones without rewarding noisy foliage.
    fill=math.sqrt(max(0,(right-left)*(bottom-top)/(w*h)))
    score=detail*.34-abs(exposure-122)*.40+18*(bottom-top)/h+12*fill+min(edge,32)*.35-40*clipped
    return img,dict(crop=list(area),subject_height_fraction=round((bottom-top)/h,3),
                    subject_clipping=round(clipped,3),subject_edges=round(edge,1),phone_exposure=round(exposure,1),phone_contrast=round(detail,1)),score


def generate(movie, doc, edit, dest):
    dest = Path(dest)
    dest.mkdir(parents=True, exist_ok=True)
    info = json.loads(sp.check_output(['ffprobe', '-v', 'error', '-select_streams', 'v:0',
                                      '-show_streams', '-of', 'json', str(movie)]))['streams'][0]
    if info['width']*9 != info['height']*16:
        raise ValueError('Thumbnails require a 16:9 landscape recording')
    options, frames, bounds = [], {}, {}
    projections = {}
    for label, second in candidates(edit):
        image = Image.open(io.BytesIO(run(['-ss', second, '-i', movie, '-frames:v', 1,
                  '-vf', 'scale=1280:720:flags=lanczos,setsar=1', '-f', 'image2pipe', '-vcodec', 'png', '-']))).convert('RGB')
        score = quality(image.resize((160,90)).convert('L').tobytes())
        if score is not None:
            options.append(dict(label=label, second=second, score=score))
            frames[second] = image
            shot = next(s for s in edit if s.get('label') == label and s['at'] <= second < s['at']+s['frames']/25)
            if shot['at'] not in projections:
                projections[shot['at']] = projection(doc,shot)
            bounds[second] = projections[shot['at']]
    if not options:
        raise ValueError('No clear completed-build frame. Do not publish a blank thumbnail.')
    title = headline(doc)
    variants, used_labels = [], set()
    # Complete the whole set before replacing files. A failed run never publishes half a set.
    with tempfile.TemporaryDirectory(dir=dest) as folder:
        stage = Path(folder)
        for index, style in enumerate(STYLES, 1):
            ranked = []
            for source in options:
                if doc.get('clean_light'):
                    image,metrics,phone=natural_cover(frames[source['second']],style,bounds[source['second']][0])
                    score=round(phone+source['score']*.4+(6 if source['label']=='Preview' else 0),3)
                else:
                    image, metrics = compose(frames[source['second']], title, style, *bounds[source['second']],branded=doc.get('branded',False))
                    score = round(source['score'] - metrics['text_region_detail']*.28
                                  + min(metrics['phone_text_size'], 26)*.45 + metrics['subject_height_fraction']*26
                                  + 4*metrics['daylight'] + (9 if metrics['arrow_tip'] else 0) + (3 if style=='impact' else 0), 3)
                if doc.get('branded'):
                    face=image.resize(PHONE).convert('L').crop((86,44,234,151))
                    values=face.tobytes()
                    level=statistics.mean(values)
                    loss=sum(v<14 or v>246 for v in values)/len(values)
                    metrics.update(phone_exposure=round(level,1),brand='BlockSaaz')
                    score=round(score+min(statistics.pstdev(values),55)*.22
                                -abs(148-level)*.47-loss*46+(12 if source['label']=='Preview' else 0),3)
                ranked.append((score, source, image, metrics))
            # Prefer different real camera views where their score remains competitive.
            ranked.sort(key=lambda row: row[0], reverse=True)
            diverse = [r for r in ranked if r[1]['label'] not in used_labels and r[0] >= ranked[0][0]-13]
            score, source, image, metrics = (diverse or ranked)[0]
            used_labels.add(source['label'])
            name = f'Thumbnail-{index:02d}.jpg'
            save_jpeg(image, stage/name)
            save_jpeg(image.resize((320, 180), Image.Resampling.LANCZOS), stage/f'Thumbnail-{index:02d}-mobile.jpg')
            variants.append(dict(file=name, style=style, score=score, source=source, **metrics,
                                 sha256=hashlib.sha256((stage/name).read_bytes()).hexdigest()))
        winner = max(variants, key=lambda v: v['score'])
        (stage/'Thumbnail.jpg').write_bytes((stage/winner['file']).read_bytes())
        comparison(stage, variants, winner)
        report = dict(version=4, run_id=doc.get('recording', {}).get('run_id'), title=title,
                      selected=winner['source'], selected_file=winner['file'], variants=variants,
                      candidates=options, width=1280, height=720, sha256=winner['sha256'],
                      selection_method='Frame clarity, build size, phone text, arrow clearance, layout and background detail.',
                      source='Completed-build frames from this recording; colour and typography edited.')
        if doc.get('clean_light'):
            report.update(selection_method='Phone contrast, shadow detail, exposure and visible build size.',
                          source='Completed-build frame from this recording. Only crop, colour and sharpening applied.')
        (stage/'Thumbnail.json').write_text(json.dumps(report, indent=2)+'\n')
        for path in sorted(stage.iterdir(), key=lambda p: p.name == 'Thumbnail.json'):
            path.replace(dest/path.name)
    return report


if __name__ == '__main__':
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('movie', type=Path)
    parser.add_argument('plan', type=Path)
    parser.add_argument('edit', type=Path)
    parser.add_argument('destination', type=Path)
    args = parser.parse_args()
    result = generate(args.movie, json.loads(args.plan.read_text()), json.loads(args.edit.read_text()), args.destination)
    print('Selected', result['selected_file'], 'using visual heuristics (not CTR prediction).')
