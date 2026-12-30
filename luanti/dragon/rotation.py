"""Read-only adapter to the existing daily feed filters, history and topic cooldowns."""
from pathlib import Path
import sys,hashlib,json,random,datetime
sys.path.append(str(Path(__file__).resolve().parents[1]))
import daily,novelty,trends
from topics import design,topics
from director import program
from sculpture import *
from catalog import Catalog
from surroundings import additions

def extend(s,seed):
    """Select a coherent new silhouette and a context-specific second lesson."""
    r=random.Random(seed+636)
    if s.portal:
        additions(s,r)
        return s
    # A pair of orthogonal axis changes alter proportions while keeping each row contiguous.
    groups=s.groups()
    factors=r.sample([1.,1.15,1.28,1.37],3)
    factors[1]=min(factors[1],1.16)
    def span(i,f):
        start=round(i*f)
        return list(range(start,round((i+1)*f)))
    # Do not duplicate attached objects, fluids or delicate one-node trim.
    if s.kind in ('kraken','sword','dragon','butterfly','rocket','robot','obelisk','radar'):
        s.blocks={}
        for i,g in enumerate(groups):
            for x,y,z,m,p in g:
                for key in product(*(span(a,f) for a,f in zip((x,y,z),factors))):s.blocks[key]=(i,m,p)
    ext=bounds(s.blocks)
    width=ext[0][1]-ext[0][0]+1
    height=ext[1][1]-ext[1][0]+1
    # Adapt the detail shot and lesson to the actual chosen proportions.
    s.poses=[([width*.61,height*.56,-max(18,width*.73)],[0,height*.51,0],45,-width*.28)]
    additions(s,r)
    return s

def document(s):
    """Native input to the production geometry + lesson comparison."""
    return dict(shots=[dict(chapter=i,guide=r['note']) for i,r in enumerate(s.chapters)],
        clicks=[dict(item=m,place=list(pos),chapter=i,param2=p) for pos,(i,m,p) in s.blocks.items()],
        daily=dict(kind=s.kind,composition=s.composition,headline=s.title))

def signature(s):
    return novelty.signature(document(s))

def choose(day,archive,signals,skip=(),catalog=None):
    """Fail closed on stale history, compare geometry even on a second visit to a theme."""
    novelty.validate(archive)
    recent=[row['kind'] for row in archive['builds']]
    if set(daily.CATEGORY)!=set(topics)|{'portal'}:raise ValueError('Missing Mineclonia recipe')
    rng=random.Random(day.isoformat())
    candidates=[k for k in daily.eligible(recent) if k not in skip]
    rng.shuffle(candidates)
    candidates.sort(key=lambda k:(recent.count(k),-signals.get('scores',{}).get(k,0)))
    failures=[]
    for k in candidates:
        for _ in range(3):
            seed=rng.randrange(10**8)
            try:
                s=extend(design(k,seed),seed)
                data=signature(s)
                novelty.check(data,archive)
                for vertical in [False,True]:
                    p=program(s,vertical)
                    if catalog:catalog.materials(p)
                return s
            except ValueError as exc:failures.append((k,str(exc)))
    raise ValueError('No eligible build passed quality checks '+str(failures[-5:]))

def daily_preview(day,live=False,skip=()):
    data,_=novelty.history(None)
    return choose(day,data,trends.research() if live else {},skip)


def plan_pair(scene,directory):
    directory=Path(directory)
    directory.mkdir(exist_ok=True,parents=True)
    stamp=signature(scene)
    for layout in ('landscape','portrait'):
        take=program(scene,layout=='portrait')
        take.update(composition=scene.composition,fingerprint=stamp['fingerprint'])
        (directory/(layout+'.json')).write_text(json.dumps(take,separators=(',',':')))
    (directory/'proposal.json').write_text(json.dumps(stamp,separators=(',',':')))
    print(scene.title,scene.kind,scene.seed,len(scene.blocks),stamp['fingerprint'])


if __name__=='__main__':
    import os
    india=datetime.timezone(datetime.timedelta(hours=5,minutes=30))
    day=datetime.date.fromisoformat(os.getenv('PREVIEW_DAY') or datetime.datetime.now(india).date().isoformat())
    if os.getenv('PREVIEW_SCENE')=='portal':
        # Reproduce one recorded daily seed without reserving it for publication.
        seed=14063622
        scene=extend(design('portal',seed),seed)
    else:
        scene=daily_preview(day,os.getenv('RESEARCH')=='on')
    plan_pair(scene,sys.argv[1])
