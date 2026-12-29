"""Three free, source-faithful tutorial covers and a deterministic visual ranking.

The score is an image/layout heuristic, NOT a click-through-rate prediction.
Only completed-build shots are eligible; no generated scenery or paid API.
"""
import hashlib
import io
import json
from pathlib import Path
import re
import statistics
import subprocess as sp
import tempfile

from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont, ImageOps

ROOT = Path(__file__).resolve().parent
FONT = str(ROOT/'fonts'/'BarlowCondensed_700Bold.ttf')
SANS = str(ROOT/'fonts'/'SpaceGrotesk_700Bold.ttf')
SIZE = (1280, 720)
STYLES = ('spotlight', 'cinematic', 'folio')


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


def typography(title, width, max_size, lines=1, face=FONT):
    """Fit measured glyph bounds, never character-count guesses or clipped words."""
    draw = ImageDraw.Draw(Image.new('RGB', (1, 1)))
    words = title.split()
    possibilities = [[title]]
    if lines >= 2:
        possibilities += [[' '.join(words[:i]), ' '.join(words[i:])] for i in range(1, len(words)) if words[i-1] != '&']
    if lines == 3 and len(words)>2:
        possibilities += [[' '.join(words[:i]),' '.join(words[i:j]),' '.join(words[j:])]
                          for j in range(2,len(words)) for i in range(1,j) if '&' not in words]
    for size in range(max_size, 19, -1):
        font = ImageFont.truetype(face, size)
        fits = [p for p in possibilities if all(draw.textbbox((0, 0), s, font=font)[2] <= width for s in p)]
        if fits:
            return min(fits, key=lambda p: max(draw.textlength(s, font=font) for s in p)), font
    raise ValueError('Thumbnail title is too long; use a shorter project title')


def clutter(im, box):
    """Detail under typography; lower means less likely to obscure the build."""
    crop = im.crop(box).convert('L').resize((80, 40))
    raw = list(crop.tobytes())
    return statistics.mean(abs(raw[y*80+x]-raw[y*80+x-1]) for y in range(1,39) for x in range(1,79))


def subject_bounds(doc, shot):
    """Project the actual build ledger through its recorded camera, in pixels.

    Luanti's loc() flips the plan Z axis. Preserve every non-dig/non-water
    placement, including paths and greenery, so crops cannot invent a cutout.
    Unknown/moving cameras fall back to the complete source frame.
    """
    import math
    if not all(k in shot for k in ('eye', 'target')) or shot.get('slide') or not doc.get('clicks'):
        return None
    eye = shot['eye']
    a, b, c = [v-u for u, v in zip(eye, shot['target'])]
    flat, length = math.hypot(a, c), math.sqrt(a*a+b*b+c*c)
    if flat < .001:
        return None
    vf = math.tan(math.radians(shot.get('fov', 54))/2)
    hf = vf*16/9
    projected = []
    for click in doc['clicks']:
        if click['item'] in ('dig', 'water_bucket'):
            continue
        for dx in (-.5, .5):
            for dy in (-.5, .5):
                for dz in (-.5, .5):
                    i, j, k = [click['place'][n]+v-eye[n] for n, v in enumerate((dx, dy, dz))]
                    along = (i*a+k*c)/flat
                    depth = (along*flat+j*b)/length
                    if depth <= .1:
                        return None
                    projected.append((640-(i*c-k*a)/flat/depth/hf*640,
                                      360-(j*flat-along*b)/length/depth/vf*360))
    if not projected:
        return None
    bounds = [min(p[0] for p in projected), min(p[1] for p in projected),
              max(p[0] for p in projected), max(p[1] for p in projected)]
    if bounds[0] < 0 or bounds[1] < 0 or bounds[2] > 1280 or bounds[3] > 720:
        return None
    return bounds


def framed_image(frame, bounds, size):
    """Zoom only when the measured full build fits with breathing room."""
    ratio = size[0]/size[1]
    if bounds is not None:
        left, top, right, bottom = bounds
        width = max((right-left)+48, ((bottom-top)+44)*ratio)
        height = width/ratio
        if width <= 1280 and height <= 720:
            x = min(max(0, (left+right-width)/2), 1280-width)
            y = min(max(0, (top+bottom-height)/2), 720-height)
            crop = (int(x), int(y), min(1280, int(x+width+.999)), min(720, int(y+height+.999)))
            return frame.crop(crop).resize(size, Image.Resampling.LANCZOS), list(crop)
    # Unknown geometry: fit the entire image, never a guessed centre crop.
    photo = ImageOps.contain(frame, size, Image.Resampling.LANCZOS)
    canvas = Image.new('RGB', size, '#101c25')
    canvas.paste(photo, ((size[0]-photo.width)//2, (size[1]-photo.height)//2))
    return canvas, [0, 0, 1280, 720]


def lockup(image, x, y, color):
    """Use the channel's real mark and a single, consistently sized wordmark."""
    with Image.open(ROOT.parent/'branding'/'BlockSaaz-Watermark.png') as src:
        mark = src.convert('RGBA')
        mark = mark.crop(mark.getbbox()).resize((46,52),Image.Resampling.LANCZOS)
    image.paste(mark,(x,y),mark)
    ImageDraw.Draw(image).text((x+58,y+25),'BlockSaaz',font=ImageFont.truetype(SANS,31),fill=color,anchor='lm')


def photo_area(frame, bounds, size):
    # In the fallback keep all source pixels visible. Extend the colour into
    # the unused margin with a defocused version of the same recording.
    photo, crop = framed_image(frame,bounds,size)
    if crop == [0,0,1280,720] and size != SIZE:
        backdrop = ImageOps.fit(frame,size).filter(ImageFilter.GaussianBlur(34))
        full = ImageOps.contain(frame,size,Image.Resampling.LANCZOS)
        photo = ImageEnhance.Brightness(backdrop).enhance(.55)
        photo.paste(full,((size[0]-full.width)//2,(size[1]-full.height)//2))
    return photo,crop


def compose(frame, title, style, bounds=None):
    frame = ImageEnhance.Color(frame.convert('RGB')).enhance(1.10)
    frame = ImageEnhance.Contrast(frame).enhance(1.06)
    frame = frame.filter(ImageFilter.UnsharpMask(radius=1.1,percent=62,threshold=3))
    forest, cream, copper = '#102d25', '#fff6dd', '#ffad70'
    image = Image.new('RGB', SIZE, forest)
    d = ImageDraw.Draw(image)
    if style == 'cinematic':
        # Prioritise a large, continuous photograph. Only put type on the
        # sky when its bottom edge clears the projected roof.
        lines,font = typography(title,1140,121)
        sky = bounds is not None and bounds[1] >= 155
        banner = min(156,max(116,round(font.size*.83)+32))
        size = SIZE if sky else (1280,720-banner)
        photo,crop = (frame,[0,0,1280,720]) if sky else photo_area(frame,bounds,size)
        image.paste(photo,(0,720-size[1]))
        if sky:
            shade = Image.new('L',(1,168))
            shade.putdata([round(220*(1-y/168)**.7) for y in range(168)])
            image.paste(forest,(0,0,1280,168),shade.resize((1280,168)))
        box = [36,0,1244,banner]
        top, bottom = font.getbbox(lines[0])[1::2]
        d.text((640,(banner-bottom+top)//2),lines[0],font=font,anchor='mt',fill=cream)
    else:
        paper = style == 'folio'
        panel = 452 if paper else 428
        if bounds:
            panel = max(340,min(panel,1280-round(bounds[2]-bounds[0])-53))
        size = (1280-panel,720)
        photo,crop = photo_area(frame,bounds,size)
        image.paste(photo,(panel,0))
        if paper:
            d.rectangle((0,0,panel-1,719),fill=cream)
        else:
            # Fade the gutter into the shot. Keep type out of the image.
            mask = Image.new('L',(54,1))
            mask.putdata([round(235*(1-x/54)**2) for x in range(54)])
            image.paste(forest,(panel,0,panel+54,720),mask.resize((54,720)))
        ink = forest if paper else cream
        accent = '#a4401b' if paper else copper
        x = 36
        lockup(image,x,42,ink)
        text = title.title() if paper else title
        lines,font = typography(text,panel-2*x,114 if paper else 142,3,SANS if paper else FONT)
        if font.size < 40:
            lines,font = typography(title,panel-2*x,142,3)
        gap = round(font.size*.23)
        heights = [font.getbbox(line)[3]-font.getbbox(line)[1] for line in lines]
        y = (720-sum(heights)-gap*(len(lines)-1))//2
        box = [x,y,panel-x,720-y]
        for i,(line,height) in enumerate(zip(lines,heights)):
            d.text((x,y),line,font=font,anchor='lt',fill=accent if i else ink)
            y += height+gap
        d.line((x,596,panel-x,596),fill='#b8b39c' if paper else '#496359',width=2)
        d.text((x,636),'Luanti build guide',font=ImageFont.truetype(SANS,28),anchor='lm',fill=ink)
    scale = min(size[0]/(crop[2]-crop[0]),size[1]/(crop[3]-crop[1]))
    fill = 0 if bounds is None else (bounds[3]-bounds[1])*scale/720
    obstruction = clutter(frame,box) if style=='cinematic' and sky else 0
    return image,dict(text_size=font.size,phone_text_size=round(font.size/4,1),
                      text_region_detail=round(obstruction,3),text_box=box,crop=crop,
                      subject_height_fraction=round(fill,3),lines=lines,
                      typeface=font.getname()[0],
                      subject_bounds=None if bounds is None else [round(v,2) for v in bounds])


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


def generate(movie, doc, edit, dest):
    dest = Path(dest)
    dest.mkdir(parents=True, exist_ok=True)
    info = json.loads(sp.check_output(['ffprobe', '-v', 'error', '-select_streams', 'v:0',
                                      '-show_streams', '-of', 'json', str(movie)]))['streams'][0]
    if info['width']*9 != info['height']*16:
        raise ValueError('Thumbnails require a 16:9 landscape recording')
    options, frames, bounds = [], {}, {}
    for label, second in candidates(edit):
        image = Image.open(io.BytesIO(run(['-ss', second, '-i', movie, '-frames:v', 1,
                  '-vf', 'scale=1280:720:flags=lanczos,setsar=1', '-f', 'image2pipe', '-vcodec', 'png', '-']))).convert('RGB')
        score = quality(image.resize((160,90)).convert('L').tobytes())
        if score is not None:
            options.append(dict(label=label, second=second, score=score))
            frames[second] = image
            shot = next(s for s in edit if s.get('label') == label and s['at'] <= second < s['at']+s['frames']/25)
            bounds[second] = subject_bounds(doc, shot)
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
                image, metrics = compose(frames[source['second']], title, style, bounds[source['second']])
                score = round(source['score'] - metrics['text_region_detail']*.9
                              + min(metrics['phone_text_size'], 24)*.20 + metrics['subject_height_fraction']*12, 3)
                ranked.append((score, source, image, metrics))
            # Prefer different real camera views where their score remains competitive.
            ranked.sort(key=lambda row: row[0], reverse=True)
            diverse = [r for r in ranked if r[1]['label'] not in used_labels and r[0] >= ranked[0][0]-8]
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
        report = dict(version=3, run_id=doc.get('recording', {}).get('run_id'), title=title,
                      selected=winner['source'], selected_file=winner['file'], variants=variants,
                      candidates=options, width=1280, height=720, sha256=winner['sha256'],
                      selection_method='Frame clarity, measured build prominence and mobile text size minus text-region detail; not predicted CTR.',
                      source='Completed-build frames from this recording; colour and typography edited.')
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
