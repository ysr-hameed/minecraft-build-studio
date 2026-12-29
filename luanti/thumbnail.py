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

from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont

FONT = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
SIZE = (1280, 720)
STYLES = ('spotlight', 'cinematic', 'blueprint')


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


def typography(title, width, max_size, lines=1):
    """Fit measured glyph bounds, never character-count guesses or clipped words."""
    draw = ImageDraw.Draw(Image.new('RGB', (1, 1)))
    words = title.split()
    possibilities = [[title]]
    if lines == 2:
        possibilities += [[' '.join(words[:i]), ' '.join(words[i:])] for i in range(1, len(words))]
    for size in range(max_size, 19, -1):
        font = ImageFont.truetype(FONT, size)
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
        width = max((right-left)*1.16+30, ((bottom-top)*1.16+30)*ratio)
        height = width/ratio
        if width <= 1280 and height <= 720:
            x = min(max(0, (left+right-width)/2), 1280-width)
            y = min(max(0, (top+bottom-height)/2), 720-height)
            crop = (int(x), int(y), min(1280, int(x+width+.999)), min(720, int(y+height+.999)))
            return frame.crop(crop).resize(size, Image.Resampling.LANCZOS), list(crop)
    # Unknown geometry: fit the entire image, never a guessed centre crop.
    from PIL import ImageOps
    photo = ImageOps.contain(frame, size, Image.Resampling.LANCZOS)
    canvas = Image.new('RGB', size, '#101c25')
    canvas.paste(photo, ((size[0]-photo.width)//2, (size[1]-photo.height)//2))
    return canvas, [0, 0, 1280, 720]


def compose(frame, title, style, bounds=None):
    frame = ImageEnhance.Color(frame.convert('RGB')).enhance(1.20)
    frame = ImageEnhance.Contrast(frame).enhance(1.10)
    frame = frame.filter(ImageFilter.UnsharpMask(radius=1.2, percent=65, threshold=3))
    accent = '#ffca5c' if style != 'blueprint' else '#7aeee1'
    image = Image.new('RGB', SIZE, '#0b1420')
    if style == 'spotlight':
        photo, crop = framed_image(frame, bounds, (840,720))
        image.paste(photo, (440,0))
        # Fade only the edge of the image into the headline panel.
        shade = Image.new('RGBA', SIZE)
        sd = ImageDraw.Draw(shade)
        for x in range(440,510):
            sd.line((x,0,x,720),fill=(11,20,32,int(220*(510-x)/70)))
        image = Image.alpha_composite(image.convert('RGBA'),shade).convert('RGB')
        x, y, width = 42, 190, 370
        d = ImageDraw.Draw(image)
        d.rectangle((42,135,95,142),fill=accent)
        words = title.split()
        first = words[0]
        _, big = typography(first, width, 142)
        d.text((x,y),first,font=big,fill=accent,anchor='lt')
        rest = ' '.join(words[1:])
        lines, font = typography(rest or 'BUILD',width,70,2)
        yy = y+big.size+22
        for line in lines:
            d.text((x,yy),line,font=font,fill='white',anchor='lt'); yy += font.size+14
        d.rounded_rectangle((42,580,253,623),radius=8,fill=accent)
        d.text((58,590),'FULL BUILD GUIDE',font=ImageFont.truetype(FONT,18),fill='#0b1420')
        obstruction = 0.0
        box = [0,0,440,720]
    elif style == 'blueprint':
        photo, crop = framed_image(frame,bounds,(790,620))
        # A framed, enlarged authentic scene with no fake architecture.
        mask = Image.new('L',photo.size)
        ImageDraw.Draw(mask).rounded_rectangle((0,0,789,619),radius=24,fill=255)
        image.paste(photo,(465,50),mask)
        d = ImageDraw.Draw(image)
        d.rounded_rectangle((464,49,1256,671),radius=25,outline='#334958',width=2)
        d.text((42,115),'THE BUILD SERIES',font=ImageFont.truetype(FONT,19),fill=accent)
        lines,font=typography(title,390,92,2)
        y=200
        for i,line in enumerate(lines):
            d.text((42,y),line,font=font,fill=accent if i==0 else 'white',anchor='lt'); y+=font.size+18
        d.line((42,530,120,530),fill=accent,width=4)
        d.text((42,555),'STEP BY STEP',font=ImageFont.truetype(FONT,24),fill='white')
        obstruction=0.0;box=[0,0,440,720]
    else:
        photo,crop=framed_image(frame,bounds,SIZE)
        if bounds is not None and (bounds[1]-crop[1])*720/(crop[3]-crop[1]) < 170:
            photo, crop = frame.copy(), [0,0,1280,720]
        if bounds is None or bounds[1] < 170:
            # No guaranteed sky band: reserve an actual header outside the photo.
            from PIL import ImageOps
            contained = ImageOps.contain(frame, (1280, 540), Image.Resampling.LANCZOS)
            photo = Image.new('RGB', SIZE, '#0b1420')
            photo.paste(contained, ((1280-contained.width)//2, 180+(540-contained.height)//2))
            crop = [0,0,1280,720]
        image=photo.convert('RGBA')
        shade=Image.new('RGBA',SIZE);sd=ImageDraw.Draw(shade)
        for yy in range(720):
            sd.line((0,yy,1280,yy),fill=(6,13,23,int(215*max(0,1-yy/220)**1.6)))
        image=Image.alpha_composite(image,shade).convert('RGB');d=ImageDraw.Draw(image)
        lines,font=typography(title,1150,92)
        d.text((48,49),lines[0],font=font,fill='white',anchor='lt',stroke_width=2,stroke_fill='#07131f')
        d.rectangle((48,150,140,157),fill=accent)
        box=[35,30,1240,180];obstruction=clutter(photo,box)
    d=ImageDraw.Draw(image)
    d.text((42,26),'BLOCKSAAZ',font=ImageFont.truetype(FONT,18),fill='white',stroke_width=1,stroke_fill='#07131f')
    d.text((42,677),'LUANTI  /  BUILD TUTORIAL',font=ImageFont.truetype(FONT,15),fill='#c2d0d9',stroke_width=1,stroke_fill='#07131f')
    fill = 0.0 if bounds is None else min(1, (bounds[3]-bounds[1])/(crop[3]-crop[1])) * (620/720 if style == 'blueprint' else 1)
    metrics=dict(text_size=font.size,phone_text_size=round(font.size/4,1),text_region_detail=round(obstruction,3),
                 text_box=box,crop=crop,subject_height_fraction=round(fill,3),
                 subject_bounds=None if bounds is None else [round(v,2) for v in bounds])
    return image,metrics

def save_jpeg(im, path):
    for q in (94, 90, 85, 80):
        im.save(path, 'JPEG', quality=q, optimize=True, subsampling=0)
        if 1000 < path.stat().st_size < 2000000:
            return
    raise ValueError('Thumbnail exceeds the upload size limit')


def generate(movie, doc, edit, dest):
    dest = Path(dest)
    dest.mkdir(parents=True, exist_ok=True)
    if not Path(FONT).is_file():
        raise ValueError('Install fonts-dejavu-core for thumbnails')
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
        sheet = Image.new('RGB', (1280, 816), '#0b1220')
        draw = ImageDraw.Draw(sheet)
        draw.text((30, 18), 'BLOCKSAAZ / THUMBNAIL OPTIONS', font=ImageFont.truetype(FONT, 28), fill='white')
        for i, v in enumerate(variants):
            x, y = (i%2)*640, 70+(i//2)*373
            sheet.paste(Image.open(stage/v['file']).resize((640,360)), (x, y))
            draw.rectangle((x, y, x+255, y+28), fill='#0b1220')
            label = f"{i+1:02d} / {v['style'].upper()}" + (' / SELECTED' if v is winner else '')
            draw.text((x+10,y+5), label, font=ImageFont.truetype(FONT,16), fill='#ffcf62')
        draw.text((665, 495), 'AUTOMATIC SELECTION', font=ImageFont.truetype(FONT,23), fill='#ffcf62')
        for n, line in enumerate(['Based on frame clarity, text size', 'and detail behind the headline.', 'Visual heuristic, not a CTR forecast.', 'All views come from this video.']):
            draw.text((665,545+n*34), line, font=ImageFont.truetype(FONT,21), fill='white')
        save_jpeg(sheet, stage/'Thumbnail-options.jpg')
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
