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
    """Let the approved subjects coexist with new designs after their roster is spent."""
    import formwork as forms
    import audience
    novelty.validate(archive)
    history=archive['builds']
    recent=[row['kind'] for row in history]
    rng=random.Random(day.isoformat())
    scores=signals.get('scores',{})
    weights=signals.get('momentum',{})
    used={row.get('composition') for row in history}
    names={row.get('headline','').casefold() for row in history}
    blocked=set(skip)|set(recent[-daily.COOLDOWN:])
    def validate(scene):
        if scene.composition in used or scene.title.casefold() in names:
            raise novelty.Repeated('Topic or composition already used')
        sig=signature(scene)
        novelty.check(sig,archive)
        for vertical in (False,True):
            p=program(scene,vertical)
            if catalog:catalog.materials(p)
        return scene

    # Keep strong one-off lead builds. An already recorded subject doesn't get
    # another turn just because a side ornament changed.
    originals=[k for k in daily.eligible(recent) if k not in skip and k not in recent]
    rng.shuffle(originals)
    originals.sort(key=lambda k:-scores.get(k,0))
    if originals and ((not weights and scores.get(originals[0],0)>0) or
        (scores.get(originals[0],0)>0 and len(history)%3==1) or
        (not weights and len(history)%5==1)):
        for k in originals[:3]:
            seed=rng.randrange(10**8)
            try:return validate(extend(design(k,seed),seed))
            except ValueError:continue

    leads=list(forms.BASES)
    allowed=[k for k in leads if k not in blocked]
    if not allowed:raise ValueError('No eligible structural lead')
    past=[set(row.get('composition','').split('+')) for row in history[-6:]]
    # Keep words from the film itself, including the focal feature, distinct.
    recent_subjects={row.get('headline','').split(' with ')[0].casefold() for row in history[-180:]}
    def pick(options,prior=()):
        def likelihood(k):
            w=weights.get(k,0)+sum(2*weights.get('+'.join(sorted((p,k))),0) for p in prior)
            return (1+min(50,w)*4)/(1+5*sum(k in row for row in past))
        return rng.choices(options,weights=[likelihood(k) for k in options],k=1)[0]
    errors=[]
    checked=0
    for _ in range(180):
        base=pick(allowed)
        choices=[k for k in forms.FEATURES if k not in blocked and all(k not in t for t in past[-3:])]
        if len(choices)<2:choices=list(forms.FEATURES)
        theme=forms.related(base)
        fits=[k for k in choices if k in theme]
        if len(fits)<2:fits=sorted(theme)
        focus=pick(fits,[base])
        close=forms.related(base,focus)
        accents=[k for k in fits if k!=focus and k in close]
        accent=pick(accents or sorted(close-{focus}),[base,focus])
        joint=pick(list(forms.JOINTS),[base])
        palette=pick(list(forms.PALETTES),[base,focus])
        proposal='+'.join(sorted((base,focus,accent,joint)))
        name=forms.subject_for(base,focus)
        if (proposal in used or name.casefold() in recent_subjects or
            (name+' with '+forms.FEATURES[accent][1]).casefold() in names):
            continue
        seed=rng.randrange(10**8)
        try:
            scene=forms.grow(base,focus,accent,joint,palette,seed)
            audience.design_titles(scene.title)
            scene.identity['signals']=[k for k in (base,focus,accent,joint,palette) if weights.get(k,0)>0]
            return validate(scene)
        except ValueError as exc:
            checked+=1
            errors.append(str(exc))
            if checked>=14:break
    raise ValueError('No fresh construction passed '+str(errors[-4:]))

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
        scene=daily_preview(day,os.getenv('RESEARCH')=='on',skip=list(topics)+['portal'])
    plan_pair(scene,sys.argv[1])
