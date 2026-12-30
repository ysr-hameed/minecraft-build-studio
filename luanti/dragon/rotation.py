"""Read-only adapter to the existing daily feed filters, history and topic cooldowns."""
from pathlib import Path
import sys,hashlib,json,random,datetime
sys.path.append(str(Path(__file__).resolve().parents[1]))
import daily,novelty,trends
from topics import design,topics
from director import program
from sculpture import *
from catalog import Catalog

def extend(s,seed):
    """Select a coherent new silhouette and a context-specific second lesson."""
    r=random.Random(seed+636)
    if s.portal:return s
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
    return s

def signature(s):
    return novelty.signature(dict(shots=[dict(chapter=i,guide=r['note']) for i,r in enumerate(s.chapters)],
        clicks=[dict(item=m,place=list(pos),chapter=i) for pos,(i,m,p) in s.blocks.items()],daily=dict(kind=s.kind)))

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
                shapes=novelty.orientations(data['cells'])
                for old in archive['builds']:
                    if novelty.similarity(shapes,novelty.centered(old['cells']))>=novelty.GEOMETRY_LIMIT:
                        raise ValueError('Near-duplicate geometry')
                for vertical in [False,True]:
                    p=program(s,vertical)
                    if catalog:catalog.materials(p)
                return s
            except ValueError as exc:failures.append((k,str(exc)))
    raise ValueError('No eligible build passed quality checks '+str(failures[-5:]))

def daily_preview(day,live=False,skip=()):
    data,_=novelty.history(None)
    return choose(day,data,trends.research() if live else {},skip)
