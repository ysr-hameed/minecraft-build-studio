"""Compare occupied cells, independent of names, materials and drawing order."""
from pathlib import Path
import json
import subprocess

ROOT=Path(__file__).resolve().parent


def cells(plan):
    if 'clicks' in plan:
        return {tuple(c['place']) for c in plan['clicks'] if c['item'] not in ('dig','water_bucket')}
    groups=([s[2] for s in plan['steps']] if 'steps' in plan else
            [s['ops'] for s in plan['chapters']])
    result=set()
    writes=0
    for ops in groups:
        layer=set()
        for item,x,y,z,w,h,d in ops:
            writes+=w*h*d
            if min(w,h,d)<1 or writes>150000:
                raise ValueError('Invalid size in saved design')
            change=layer.discard if item in ('air','water_bucket') else layer.add
            for a in range(x,x+w):
                for b in range(y,y+h):
                    for c in range(z,z+d):
                        change((a,b,c))
        result.update(layer)
    return result


def views(points):
    """Normalize all eight horizontal orientations to the plot corner."""
    if not points:raise ValueError('Missing solid construction')
    for _ in range(4):
        x,y,z=map(min,zip(*points))
        shape={(a-x,b-y,c-z) for a,b,c in points}
        yield shape
        width=max(a for a,b,c in shape)
        yield {(width-a,b,c) for a,b,c in shape}
        points={(-c,b,a) for a,b,c in points}


def compare(doc,directory,skip=None,retake=False,previous=None):
    shapes=list(views(cells(doc)))
    matches=[]
    files=sorted(directory.glob('*.json'))
    for file in files:
        if file.is_symlink():raise ValueError('Unexpected linked plan')
        if file.name==skip:continue
        old=json.loads(file.read_text())
        other=next(views(cells(old)))
        score=max(len(shape & other)/len(shape | other) for shape in shapes)
        if score==1 and not retake:
            raise ValueError(f'This design matches {file.name}. Change the structure or use an approved retake.')
        if score>=.90:matches.append(f'{file.name} ({score:.1%} overlap)')
    if previous:
        if not retake:raise ValueError('This request repeats '+previous+'. Change the design or confirm a retake.')
        matches.append(previous+' (previous request)')
    return dict(compared=len(files)-int(bool(skip and (directory/skip).exists())),
                similar=matches,retake=retake)


def check_submission(doc,idea,retake,manual=False):
    directory=ROOT/'plans'
    key=idea.strip()
    if key.lower() in ('underground skylight base','skylight base'):key='plan:skylight-base'
    skip=key[5:].strip()+'.json' if key.startswith('plan:') else None
    # The pushed design is already in this checkout. Compare its previous
    # version only if it was requested before. Unused plans may be filmed.
    previous=None
    if skip and not retake:
        commits=subprocess.check_output(['git','log','--format=%H','HEAD' if manual else 'HEAD^','--','request.txt'],
                                        cwd=ROOT,text=True).splitlines()
        for sha in commits:
            def historical(path):
                return subprocess.run(['git','show',sha+':luanti/'+path],cwd=ROOT,
                                      capture_output=True,text=True,check=False)
            request=historical('request.txt').stdout.splitlines()
            if not request:continue
            prior=request[0].strip()
            if prior.lower() in ('underground skylight base','skylight base'):prior='plan:skylight-base'
            if prior!=key:continue
            old=historical('plans/'+skip)
            if old.returncode:continue
            if next(views(cells(json.loads(old.stdout)))) in views(cells(doc)):
                previous=skip
                break
    return compare(doc,directory,skip,retake,previous)
