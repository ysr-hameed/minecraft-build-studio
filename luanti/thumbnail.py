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
STYLES = ('skyline', 'editorial', 'minimal')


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


def compose(frame, title, style):
    im = ImageEnhance.Color(frame.convert('RGB')).enhance(1.12)
    im = ImageEnhance.Contrast(im).enhance(1.07)
    im = im.filter(ImageFilter.UnsharpMask(radius=1.2, percent=65, threshold=3)).convert('RGBA')
    if style == 'skyline':
        lines, font = typography(title, 1144, 94)
        x, y, box = 64, 64, (40, 30, 1240, 175)
    elif style == 'editorial':
        lines, font = typography(title, 385, 96, 2)
        # Pick the quieter side without cropping or moving the actual building.
        left, right = (30, 160, 450, 430), (830, 160, 1250, 430)
        box = min((left, right), key=lambda b: clutter(frame, b))
        x, y = box[0]+20, 205
    else:
        lines, font = typography(title, 960, 68)
        x, y, box = 52, 577, (30, 550, 1050, 665)
    obstruction = clutter(frame, box)
    shade = Image.new('RGBA', SIZE)
    sd = ImageDraw.Draw(shade)
    if style == 'editorial':
        for xx in range(1280):
            distance = xx if x < 640 else 1279-xx
            alpha = int(205 * max(0, 1-distance/780)**1.5)
            sd.line((xx, 0, xx, 720), fill=(5, 12, 22, alpha))
    else:
        for yy in range(720):
            distance = yy if style == 'skyline' else 719-yy
            alpha = int(205 * max(0, 1-distance/255)**1.4)
            sd.line((0, yy, 1280, yy), fill=(5, 12, 22, alpha))
    im = Image.alpha_composite(im, shade)
    d = ImageDraw.Draw(im)
    accent = '#ffcf62' if style != 'minimal' else '#a5f1de'
    d.rounded_rectangle((x, y-29, x+58, y-23), radius=3, fill=accent)
    for i, line in enumerate(lines):
        d.text((x, y+i*(font.size+9)), line, font=font, anchor='lt',
               fill=accent if style == 'editorial' and i == 0 else 'white',
               stroke_width=2, stroke_fill=(7, 15, 24))
    small = ImageFont.truetype(FONT, 19)
    d.text((52, 25), 'BLOCKSAAZ  /  LUANTI', font=small, fill='white',
           stroke_width=1, stroke_fill='#07131f')
    # Reserve lower-right for the YouTube duration badge.
    metrics = dict(text_size=font.size, phone_text_size=round(font.size/4, 1),
                   text_region_detail=round(obstruction, 3), text_box=list(box))
    return im.convert('RGB'), metrics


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
    options, frames = [], {}
    for label, second in candidates(edit):
        image = Image.open(io.BytesIO(run(['-ss', second, '-i', movie, '-frames:v', 1,
                  '-vf', 'scale=1280:720:flags=lanczos,setsar=1', '-f', 'image2pipe', '-vcodec', 'png', '-']))).convert('RGB')
        score = quality(image.resize((160,90)).convert('L').tobytes())
        if score is not None:
            options.append(dict(label=label, second=second, score=score))
            frames[second] = image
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
                image, metrics = compose(frames[source['second']], title, style)
                score = round(source['score'] - metrics['text_region_detail']*.9
                              + min(metrics['phone_text_size'], 24)*.20, 3)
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
        report = dict(version=2, run_id=doc.get('recording', {}).get('run_id'), title=title,
                      selected=winner['source'], selected_file=winner['file'], variants=variants,
                      candidates=options, width=1280, height=720, sha256=winner['sha256'],
                      selection_method='Frame clarity minus text-region detail plus mobile text size; not predicted CTR.',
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
