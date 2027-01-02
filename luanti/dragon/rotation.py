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

def choose(day,archive,signals,skip=(),catalog=None,*,production=False):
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
    failed={r['replaces']['kind'] for r in history[-daily.COOLDOWN:] if r.get('replaces',{}).get('kind')}
    skip=set(skip)|failed
    blocked=set(skip)|set(recent[-daily.COOLDOWN:])
    def validate(scene):
        if scene.composition in used or scene.title.casefold() in names:
            raise novelty.Repeated('Topic or composition already used')
        if production:
            from courses import construction_review
            construction_review(scene)
        sig=signature(scene)
        novelty.check(sig,archive)
        for vertical in (False,True):
            p=program(scene,vertical)
            from sequence import palette
            palette(p)
            if production:
                from sequence import continuous
                continuous(p)
                contacts=sum(len(r['work']['ids']) for r in p['shots'])
                if contacts>(900 if vertical else 1250):
                    raise ValueError('Too many fragmented runs')
            if catalog:catalog.materials(p)
        return scene

    if production:
        weights=dict(weights)
        for k,score in scores.items():
            weights[k]=weights.get(k,0)+score
        from landmarks import shortlist, landmark
        ranked=shortlist(history,blocked,weights)
        # A strong unrelated feed trend can still win its dedicated build.
        # On an outage prefer an unfilmed landmark over a random starter hut.
        top=max((v for k,v in weights.items() if k not in blocked),default=0)
        for merit,kind,hits in ranked:
            support=max((weights[k] for k in hits),default=0)
            if support<top*.42 and top>=2:continue
            try:
                scene=landmark(kind,rng.randrange(10**8))
                scene.identity['signals']=hits
                result=validate(scene)
                print('Selected',scene.title,'score',merit,'matching themes',hits or ['offline rotation'])
                return result
            except ValueError as error:
                print('Rejected landmark',kind,type(error).__name__)
        # A practical, fully measured house takes precedence over an unrelated
        # single-object proposal when viewers are looking for a home.
        home=max((weights.get(k,0) for k in ('chalet','cottage','lodge','house')),default=0)
        if home and 'chalet' not in recent and 'chalet' not in blocked and home>=max(weights.values())*.5:
            from chalet import chalet
            try:return validate(chalet())
            except ValueError:pass
    # Prefer useful builds over another sculpture when audience signals are weak.
    sculpture_last=bool(history and 'sculpture' in history[-1].get('composition','').split('+'))
    if production and (sculpture_last or not any(k in daily.CATEGORY and k not in blocked and v>0
                              for k,v in scores.items())):
        from courtyards import site,DESIGNS,ALIASES
        available=[k for k in DESIGNS if k not in blocked and k not in recent]
        rng.shuffle(available)
        def relevance(k):
            # Alternate massing even if titles differ (two paired keeps still
            # read as the same silhouette to someone scrolling past).
            shape=DESIGNS[k][1]
            repeats=sum(1 for row in history[-4:] if shape in row.get('composition','').split('+'))
            return weights.get(k,0)+sum(weights.get(alias,0) for alias,name in ALIASES.items() if name==k)-2*repeats
        for topic in sorted(available,key=relevance,reverse=True):
            if max(weights.get('underground',0),weights.get('smithy',0))>relevance(topic) and (
                    'hollow' not in recent or 'smithy' not in recent):
                break
            try:
                building=site(topic,rng.randrange(10**8))
                building.identity['signals']=[k for k in weights if ALIASES.get(k,k)==topic and weights[k]]
                return validate(building)
            except ValueError:continue
    if 'smithy' not in blocked and 'smithy' not in recent and weights.get('smithy',0)>0:
        from smithy import forge
        try:return validate(forge(rng.randrange(10**8)))
        except ValueError:pass
    # Offer the planted workshop once when the feed calls for a hidden base.
    if 'hollow' not in blocked and 'hollow' not in recent and weights.get('underground',0)>0:
        from hollow import lodge
        try:return validate(lodge(rng.randrange(10**8)))
        except ValueError:pass

    # A new solid model can enter the same pipeline without editing the
    # catalogue. A missing key, rate limit or invalid model falls back locally.
    sculpture_recent=any('sculpture' in row.get('composition','').split('+') for row in history[-2:])
    if not production and not sculpture_recent and (signals.get('objects') or (weights and day.toordinal()%4==0)):
        import concepts,os
        if os.getenv('COARENA_API_KEY','').strip():
            candidate=concepts.propose(day,signals,history,daily.ask)
            if candidate and candidate.kind not in blocked:
                try:return validate(candidate)
                except ValueError:pass

    # Keep strong one-off lead builds. An already recorded subject doesn't get
    # another turn just because a side ornament changed.
    originals=[k for k in daily.eligible(recent) if k not in skip and k not in recent]
    rng.shuffle(originals)
    originals.sort(key=lambda k:-scores.get(k,0))
    if originals and ((production and scores.get(originals[0],0)>0 and not signals.get("momentum")) or (not weights and scores.get(originals[0],0)>0) or
        (scores.get(originals[0],0)>0 and len(history)%3==1) or
        (not weights and len(history)%5==1)):
        for k in originals[:3]:
            for _ in range(8 if production else 1):
                seed=rng.randrange(10**8)
                try:
                    scene=validate(extend(design(k,seed),seed))
                except ValueError:continue
                if production and len(scene.blocks)>6000:
                    # Keep the high-interest topic. Compare two additional seeded
                    # designs for fewer real-time actions, never skip a placement.
                    def runtime(candidate):
                        from sequence import continuous
                        p=program(candidate,False)
                        continuous(p)
                        return sum(r['work']['seconds'] for r in p['shots'])
                    choices=[scene]
                    for _ in range(2):
                        alt=rng.randrange(10**8)
                        try:choices.append(validate(extend(design(k,alt),alt)))
                        except ValueError:continue
                    return min(choices,key=runtime)
                return scene

    if production:
        from courtyards import site,DESIGNS
        for topic in sorted(DESIGNS,key=lambda k:-weights.get(k,0)):
            if topic in blocked or topic in recent:continue
            try:return validate(site(topic,rng.randrange(10**8)))
            except ValueError:continue
        # Once the standalone subjects have aired, pair a rested lead with
        # an original, connected wing. Run the same silhouette and lesson checks.
        from courtyards import extension
        choices=[(k,f) for k in DESIGNS if k not in blocked
                 for f in ('reading','garden','market','lookout','smithy','storage')
                 if '+'.join(sorted((k,f,'arcade'))) not in used]
        rng.shuffle(choices)
        for k,f in sorted(choices,key=lambda pair:-sum(weights.get(x,0) for x in pair)):
            try:return validate(extension(k,f,rng.randrange(10**8)))
            except ValueError:continue
    leads=list(forms.BASES)
    if production:
        leads=[k for k in leads if k in ('tower','castle','gatehouse','pavilion','pagoda','tree','mushroom','temple','dome')]
        # Try the most active eligible structural topic before exploring alternatives.
        ranked=sorted((k for k in leads if k not in blocked),
                      key=lambda k:-(weights.get(k,0)+(k in ('castle','gatehouse','tower','tree','temple'))*.15))
    allowed=[k for k in leads if k not in blocked]
    if not allowed:raise ValueError('No eligible structural lead')
    past=[set(row.get('composition','').split('+')) for row in history[-6:]]
    # Keep words from the film itself, including the focal feature, distinct.
    recent_subjects={row.get('headline','').split(' with ')[0].casefold() for row in history[-180:]}
    # Filter recently filmed subjects before sampling. This leaves useful
    # candidates even when the most prominent feed signal is on cooldown.
    fresh={k:forms.related(k).difference({f for f in forms.related(k)
            if forms.subject_for(k,f).casefold() in recent_subjects}) for k in allowed}
    eligible_bases=allowed
    allowed=[k for k in allowed if fresh[k]]
    def pick(options,prior=()):
        def likelihood(k):
            w=weights.get(k,0)+sum(2*weights.get('+'.join(sorted((p,k))),0) for p in prior)
            return (1+min(50,w)*4)/(1+5*sum(k in row for row in past))
        return rng.choices(options,weights=[likelihood(k) for k in options],k=1)[0]
    errors=[]
    checked=0
    for attempt in range(260 if allowed else 0):
        # Try a different topology when the day's strongest match has been used.
        # Move to unbiased exploration if the feeds keep proposing the same lead.
        if attempt==55:weights={}
        expanded=attempt>=85 or (day.toordinal()+attempt)%3!=1
        options=[k for k in ranked if k in allowed] if production else []
        base=options[attempt//4] if options and attempt<min(36,4*len(options)) else pick(allowed)
        choices=[k for k in forms.FEATURES if k not in blocked and all(k not in t for t in past[-3:])]
        if len(choices)<2:choices=list(forms.FEATURES)
        theme=forms.related(base)
        fits=[k for k in choices if k in theme]
        if len(fits)<2:fits=sorted(theme)
        focus=pick([f for f in fits if f in fresh[base]] or sorted(fresh[base]),[base])
        close=forms.related(base,focus)
        accents=[k for k in fits if k!=focus and k in close]
        accent=pick(accents or sorted(close-{focus}),[base,focus])
        layout=pick(list(forms.LAYOUTS),[base]) if expanded else None
        if layout=='grove' and accent not in ('pine','bonsai','flower','coral','crystal','spire'):
            continue
        joint=pick(list(forms.BRACES if layout else forms.JOINTS),[base])
        palette=pick(list(forms.PALETTES),[base,focus])
        signals_used=[k for k in (base,focus,accent,layout,joint,palette) if weights.get(k,0)>0]
        if weights and not signals_used and attempt<28:continue
        proposal='+'.join(sorted([base,focus,accent,joint]+([layout] if layout else [])))
        name=forms.subject_for(base,focus)
        if (proposal in used or
            forms.layout_title(name,accent,layout).casefold() in names):
            continue
        seed=rng.randrange(10**8)
        try:
            scene=forms.grow(base,focus,accent,joint,palette,seed,layout)
            if production:
                from courses import tie_joints
                tie_joints(scene)
            audience.design_titles(scene.title)
            scene.identity['signals']=signals_used
            return validate(scene)
        except ValueError as exc:
            checked+=1
            errors.append(str(exc))
            if checked>=(65 if production else 24):break
    # A second, independent geometry route when themes are saturated.
    # Check all title possibilities cheaply before compiling any more voxels.
    weights=signals.get('momentum',{})
    backup=[(k,a,n) for k in eligible_bases for a in sorted(forms.related(k))
            for n in range(4,13)
            if f'{n}-Petal {forms.BASES[k]}'.casefold() not in recent_subjects
            and f'{n}-Petal {forms.BASES[k]} with {forms.FEATURES[a][1]}'.casefold() not in names]
    rng.shuffle(backup)
    backup.sort(key=lambda row:-(weights.get(row[0],0)+weights.get(row[1],0)))
    for base,accent,n in backup[:16]:
        palette=pick(list(forms.PALETTES),[base,accent])
        try:
            scene=forms.rosette(base,accent,palette,rng.randrange(10**8),n,rng.choice(('fluted','twisted')))
            if production:
                from courses import tie_joints
                tie_joints(scene)
            audience.design_titles(scene.title)
            scene.identity['signals']=[k for k in (base,accent,palette) if weights.get(k,0)>0]
            return validate(scene)
        except ValueError as exc:errors.append(str(exc))
    raise ValueError('No fresh construction passed '+str(errors[-4:]))

def daily_preview(day,live=False,skip=()):
    data,_=novelty.history(None)
    return choose(day,data,trends.research() if live else {},skip,production=True)


def plan_pair(scene,directory):
    directory=Path(directory)
    directory.mkdir(exist_ok=True,parents=True)
    stamp=signature(scene)
    for layout in ('landscape','portrait'):
        take=program(scene,layout=='portrait')
        from sequence import continuous
        continuous(take)
        take.update(composition=scene.composition,fingerprint=stamp['fingerprint'])
        (directory/(layout+'.json')).write_text(json.dumps(take,separators=(',',':')))
    (directory/'proposal.json').write_text(json.dumps(stamp,separators=(',',':')))
    print(scene.title,scene.kind,scene.seed,len(scene.blocks),stamp['fingerprint'])


if __name__=='__main__':
    import os
    india=datetime.timezone(datetime.timedelta(hours=5,minutes=30))
    day=datetime.date.fromisoformat(os.getenv('PREVIEW_DAY') or datetime.datetime.now(india).date().isoformat())
    demo=os.getenv('PREVIEW_SCENE')
    if os.getenv('GITHUB_REF')=='refs/heads/preview/dragon-gate-mineclonia' and os.getenv('GITHUB_EVENT_PATH'):
        message=json.loads(Path(os.environ['GITHUB_EVENT_PATH']).read_text()).get('head_commit') or {}
        if '[hollow]' in message.get('message',''):demo='hollow'
        if '[forge]' in message.get('message',''):demo='forge'
        if '[chalet]' in message.get('message',''):demo='chalet'
    if demo=='chalet':
        from chalet import chalet
        scene=chalet()
    elif demo=='forge':
        from smithy import forge
        scene=forge(872)
    elif demo=='hollow':
        from hollow import lodge
        scene=lodge(712)
    elif demo=='portal':
        # Reproduce one recorded daily seed without reserving it for publication.
        seed=14063622
        scene=extend(design('portal',seed),seed)
    else:
        scene=daily_preview(day,os.getenv('RESEARCH')=='on',skip=list(topics)+['portal'])
    plan_pair(scene,sys.argv[1])
