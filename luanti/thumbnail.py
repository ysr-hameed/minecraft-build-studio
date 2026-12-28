"""Free tutorial covers from this recording's completed-build camera shots."""
import hashlib
import json
from pathlib import Path
import re
import statistics
import subprocess as sp
import tempfile

FONT = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'


def run(args):
    return sp.check_output(['ffmpeg', '-v', 'error', '-nostdin', '-y', *map(str, args)])


def candidates(edit):
    # Never select construction, drawings, material cards or the interior close-up.
    for shot in edit:
        if ('hero' not in shot or shot.get('label') not in ('Preview', 'Courtyard', 'Lanterns')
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
    # Use the real title, not a model's promise or an unrelated Minecraft label.
    title = re.split(r'\s+with\s+', doc['title'], flags=re.I)[0]
    text = ' '.join(re.findall(r'[A-Za-z0-9]+', title)).upper()
    if not text:
        raise ValueError('Missing thumbnail title')
    if len(text) > 25:
        text = str(doc.get('daily', {}).get('kind', 'BLOCK BUILD')).upper()
    return text[:25]


def generate(movie, doc, edit, dest):
    dest = Path(dest)
    dest.mkdir(parents=True, exist_ok=True)
    if not Path(FONT).is_file():
        raise ValueError('Install fonts-dejavu-core for thumbnails')
    options = []
    for label, second in candidates(edit):
        raw = run(['-ss', second, '-i', movie, '-frames:v', 1, '-vf', 'scale=160:90,format=gray',
                   '-f', 'rawvideo', '-'])
        score = quality(raw)
        if score is not None:
            options.append(dict(label=label, second=second, score=score))
    if not options:
        raise ValueError('No clear completed-build frame. Do not publish a blank thumbnail.')
    options.sort(key=lambda row: row['score'], reverse=True)
    chosen = options[0]
    title = headline(doc)
    # Preserve the whole frame and silhouette. Typography stays in the sky band.
    size = min(82, int(1110 / max(1, len(title)) / .68))
    with tempfile.TemporaryDirectory() as folder:
        text = Path(folder)/'title.txt'
        text.write_text(title)
        filters = [
            'scale=1280:720:flags=lanczos,setsar=1',
            'eq=contrast=1.10:saturation=1.14:brightness=0.008',
            'unsharp=5:5:0.45:5:5:0',
            'drawbox=x=0:y=0:w=iw:h=155:color=0x07131f@0.72:t=fill',
            'drawbox=x=44:y=35:w=7:h=94:color=0xffc857:t=fill',
            f'drawtext=fontfile={FONT}:text=BLOCKSAAZ:fontsize=18:fontcolor=0xffc857:x=68:y=27',
            f'drawtext=fontfile={FONT}:textfile={text}:expansion=none:fontsize={size}:fontcolor=white:x=65:y=60:shadowcolor=black@0.5:shadowx=2:shadowy=3',
            'drawbox=x=44:y=644:w=310:h=44:color=0x07131f@0.90:t=fill',
            f'drawtext=fontfile={FONT}:text=FULL BUILD GUIDE:fontsize=23:fontcolor=white:x=62:y=654',
            f'drawtext=fontfile={FONT}:text=LUANTI:fontsize=17:fontcolor=white:x=w-tw-38:y=34:box=1:boxcolor=0x07131f@0.7:boxborderw=10',
        ]
        output = dest/'Thumbnail.jpg'
        run(['-ss', chosen['second'], '-i', movie, '-frames:v', 1, '-vf', ','.join(filters),
             '-map_metadata', '-1', '-q:v', 2, '-update', 1, output])
    if not 10000 < output.stat().st_size < 2000000:
        raise ValueError('Thumbnail is empty or above the conservative upload limit')
    report = dict(version=1, run_id=doc.get('recording', {}).get('run_id'),
                  title=title, selected=chosen, candidates=options, width=1280, height=720,
                  sha256=hashlib.sha256(output.read_bytes()).hexdigest(),
                  source='Completed-build frame from this recording; colour and text edited.')
    (dest/'Thumbnail.json').write_text(json.dumps(report, indent=2)+'\n')
    return report
