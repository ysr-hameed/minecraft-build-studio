"""Supply the existing channel cover layout with real completed shots."""
import sys
from pathlib import Path
from editorial import inspect
sys.path.append(str(Path(__file__).resolve().parents[1]))
import thumbnail
from audience import describe


def export(root,folder):
    plan,ranges,_=inspect(root)
    if plan.get('portrait') or 'gallery' in plan:
        raise ValueError('Need a landscape tutorial take')
    return render(plan,ranges,root/'raw.mkv',folder)


def render(plan,ranges,movie,folder):
    doc=dict(branded=True,title=describe(plan)[1],daily=dict(kind=plan['kind'] if 'identity' not in plan else 'generated'),
             clicks=[dict(item=b[3],place=b[:3]) for row in plan['shots'] for b in row['blocks'] if not plan['portal'] or (b[1]>=3 and b[2]>=-14)])
    if 'recording' in plan:doc['recording']=plan['recording']
    edit=[]
    for key,label in [('reveal' if plan['portal'] else 'inspect','Preview'),('finish','Lanterns')]:
        if key not in ranges:continue
        a,b=ranges[key]
        eye,target,fov,_=plan['hero']
        edit.append(dict(hero=True,label=label,at=a+.21,frames=int((b-a-.86)*25),eye=eye,target=target,fov=fov))
    return thumbnail.generate(movie,doc,edit,folder)


if __name__=='__main__':
    export(*map(Path,sys.argv[1:3]))
