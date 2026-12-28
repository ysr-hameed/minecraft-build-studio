"""Compile untrusted text or a model's small JSON blueprint to validated boxes."""
import json, os, re, shutil, subprocess, tempfile
from pathlib import Path
from designs import design, social, Unsupported

ROOT=Path(__file__).resolve().parent
KIT=dict(observatory='telescope',library='bookshelves',cafe='counter',
         greenhouse='planters',workshop='workbench',shrine='altar',
         cottage='bench',station='bench')
WOOD=dict(stone='stone_bricks',oak='oak_planks',brick='bricks',birch='birch_planks',
          sandstone='sandstone',quartz='smooth_quartz',spruce='spruce_planks')
ROOF=dict(copper='cut_copper',red='red_concrete',black='black_concrete',
          blue='blue_wool',gold='gold_block',green='green_wool',white='white_concrete')
def pavilion(spec):
    kind=spec['building']
    r={'tiny':3,'medium':4,'large':5}[spec['size']]
    n=2*r+1
    wall,roof=WOOD[spec['material']],ROOF[spec['roof']]
    glass,beam,lamp,leaf='light_blue_stained_glass','dark_oak_planks','sea_lantern','oak_leaves'
    stone,trim='stone_bricks','gold_block'
    title=spec['roof'].title()+' '+kind.title()
    chapters=[]
    def box(m,x,y,z,w=1,h=1,d=1):return [m,x,y,z,w,h,d]
    def add(p,g,*ops):
        chapters.append(dict(phase=p,guide=g,ops=ops,view='observer',side=0))
    def ring(m,k,y):
        return [box(m,-k,y,k,2*k+1),*[box(m,k,y,z) for z in range(k-1,-k-1,-1)],
                *[box(m,x,y,-k) for x in range(k-1,-k-1,-1)],box(m,-k,y,1-k,1,1,2*k-1)]
    add('foundation',f'Outline a {n} × {n} square. Count the corners once.',*ring(stone,r,0))
    add('foundation',f'Fill the {n-2} × {n-2} centre in alternating rows.',box('oak_planks',1-r,0,1-r,n-2,1,n-2))
    add('shell','Raise a 3-block post on each corner.',*[box(beam,x,1,z,1,3) for x,z in [(-r,r),(r,r),(r,-r),(-r,-r)]])
    add('shell','Lay one row along three sides. Leave a doorway 3 blocks wide.',
        box(wall,1-r,1,r,r-2),box(wall,2,1,r,r-2),
        *[box(wall,r,1,z) for z in range(r-1,-r,-1)],
        *[box(wall,x,1,-r) for x in range(r-1,-r,-1)],box(wall,-r,1,1-r,1,1,n-2))
    add('shell',f'Add glass on both sides and the back, {n-2} wide and 2 high.',
        box(glass,-r,2,1-r,1,2,n-2),box(glass,1-r,2,-r,n-2,2),box(glass,r,2,1-r,1,2,n-2))
    add('shell','Add two front windows and a beam above the door at level 3.',
        box(glass,1-r,2,r,r-2,2),box(beam,-1,3,r,3),box(glass,2,2,r,r-2,2))
    detail=spec['detail']
    # Install fixtures before closing the ceiling so the filming camera has a sightline.
    fittings=dict(bookshelves=('bookshelf',n-2,2),counter=('birch_planks',n-3,1),
        planters=(leaf,n-2,1),altar=(trim,3,1),workbench=('iron_block',3,1),
        bench=('acacia_planks',3,1),telescope=('bookshelf',3,1))
    mat,w,h=fittings[detail]
    add('shell',f'Centre a {w} × {h} {mat.replace("_"," ")} run at the back.',box(mat,-(w//2),1,1-r,w,h))
    add('upper','Add a row of beams along the top of the walls.',*ring(beam,r,4))
    add('upper',f'Cover the {n-2} × {n-2} opening from one edge.',box(glass if kind=='greenhouse' else 'spruce_planks',1-r,4,1-r,n-2,1,n-2))
    if kind=='observatory':
        k=r-1
        for i in range(k,0,-1):
            ops=[box(roof,x,5+k-i,z-1) for x,z in [(x,z) for z in range(-i,i+1) for x in (range(-i,i+1) if z%2==0 else range(i,-i-1,-1))] if abs(x)+abs(z)<2*i or i==1]
            add('roof',f'Step the dome in to {2*i+1} × {2*i+1}.'+(' Omit all four corners.' if i>1 else ''),*ops)
        add('roof','Set the beacon on the centre of the dome.',box(lamp,0,5+k,-1))
    else:
        for i in range(r,0,-1):
            add('roof',f'Build the next roof layer {2*i+1} blocks wide.',
                box(glass if kind=='greenhouse' else roof,-i,5+r-i,1-r,2*i+1,1,n-2),
                *[box(wall,-i,5+r-i,z,2*i+1) for z in (-r,r)])
        add('roof','Cap the ridge with a single beam.',box(roof,0,5+r,-r,1,1,n))
    if detail=='telescope' and kind=='observatory':
        add('exterior','Stand the telescope on the front roof terrace.',
            box(trim,-1,5,r),box('black_concrete',-1,6,r,2),box(trim,0,7,r),
            box('black_concrete',1,7,r,2),box(glass,2,8,r))
    add('exterior','Extend the doorway with a 3 × 3 landing.',box('birch_planks',-1,0,r+1,3,1,3))
    if spec['yard']=='pool':
        add('exterior','Line a 5 × 3 basin beyond the landing.',box(stone,-3,0,r+4,7,1,5),box('air',-2,0,r+5,5,1,3))
        add('water','Pour water along two sides that meet at a corner.',box('water_bucket',-2,0,r+5,5,1,3))
    else:
        for x,side in [(-2,'left'),(2,'right')]:
            add('exterior','Light the '+side+' edge of the approach.',
                box(leaf if spec['yard']=='garden' else wall,x,0,r+1,1,1,3),box(lamp,x,1,r+3))
    return dict(title=title,chapters=chapters,social=social(title))

def resolve(idea,model=None):
    if idea.lower() in ('moonrise','moonrise inn','japanese mountain house','japanese mountain inn'):
        from tsukimi import inn
        return inn()
    if idea.startswith('{'):
        data=json.loads(idea)
        if 'steps' in data:
            extra=set(data)-{'steps','title','architecture','excavation','social','topics'}
            if extra:
                raise Unsupported('Unknown plan fields: '+', '.join(sorted(extra)))
            if not isinstance(data['steps'],list):
                raise ValueError('Use a list of steps')
            for i,step in enumerate(data['steps'],1):
                if (not isinstance(step,list) or len(step)!=3 or
                        not all(isinstance(t,str) for t in step[:2]) or not isinstance(step[2],list)):
                    raise ValueError(f'Step {i} needs [phase, instruction, boxes]. Put step names in topics.')
            return dict(title=data['title'],social=social(data['title']),chapters=[
                dict(phase=p,guide=g,ops=ops,view='observer',side=0) for p,g,ops in data['steps']])
        if 'chapters' in data:return data
        model=data
        idea=''
    if idea.lower() in ('solstice','solstice house','full modern house','modern house','modern house with pool'):return None
    if idea=='check':return json.loads((ROOT/'Practice.json').read_text())
    words=set(re.findall('[a-z]+',idea.lower()))
    kind=next((k for k in KIT if k in words),None)
    if words.intersection({'small','mini','little'}):words.add('tiny')
    if words.intersection({'huge','big','giant'}):words.add('large')
    if not kind and {'mountain','japanese'}<=words and words.intersection({'inn','house','ryokan','retreat'}):
        from tsukimi import inn
        return inn()
    if kind is None and idea:
        # Direct catalogue hits take precedence over a model's approximate classification.
        try:
            if words.intersection({'house','hut','home','cabin','bungalow'}) and not words.intersection(
                {'tiny','small','little','modern','castle','tower','villa','pool','bridge','japanese','pagoda'}):
                kind='cottage'
            else:return design(idea)[0]
        except Unsupported:pass
    if not kind and not model:return design(idea)[0]
    s=dict(model or {})
    if kind:s['building']=kind
    kind=s['building']
    for key,options,default in [('size',['tiny','large','medium'],'medium'),('material',WOOD,'stone'),
            ('roof',ROOF,'copper'),('yard',['garden','pool','path'],'garden'),('detail',list(KIT.values()),KIT.get(kind))]:
        s[key]=next((v for v in options if v in words),s.get(key,default))
    if kind=='observatory':s['detail']='telescope'
    elif s['detail']=='telescope':s['detail']=KIT.get(kind,'bench')
    if kind in KIT:
        if 'tiny' not in words and s['size']=='tiny' and idea:s['size']='medium'
        if s['size']=='tiny':return pavilion(s)
        from atelier import hall
        return hall(s,WOOD[s['material']],ROOF[s['roof']])
    return design(' '.join(s[k] for k in ['size','material','roof','building','yard']))[0]

def compile_plan(idea):
    idea=idea.strip()
    if idea.lower() in ('underground skylight base','skylight base'):
        idea='plan:skylight-base'
    if idea.startswith('plan:'):
        key=idea[5:].strip()
        if not re.fullmatch(r'[a-z0-9][a-z0-9_-]{0,63}',key):
            raise ValueError('Use plan: followed by a lowercase plan name')
        path=ROOT/'plans'/(key+'.json')
        if path.is_symlink() or path.resolve().parent!=ROOT/'plans':
            raise ValueError('Use a regular file inside luanti/plans')
        idea=json.dumps(json.loads(path.read_text()),separators=(',',':'),ensure_ascii=False)
    if not idea or len(idea)>50000:raise ValueError('Empty or oversized request')
    ai=idea.lower().startswith('ai:')
    if ai:idea=idea[3:].strip()
    if not idea.startswith('{'):
        words=set(re.findall('[a-z]+',idea.lower()))
        # Only named catalogue options may select an existing template. A
        # compound brief must become a measured plan before it can be filmed.
        options=set(KIT)|set(WOOD)|set(ROOF)|set(KIT.values())|set("""
            a an the with and of on in at for to build make me roof dome lights
            tiny mini small little medium large huge big giant tall mega garden
            path pool swimming pond no without trees hedges forest dark gray
            cyan yellow orange modern luxury full light white spruce blackstone
            check moonrise inn japanese mountain house ryokan retreat solstice
            home hut cabin bungalow ghar villa mansion lighthouse beacon castle
            fortress fort keep tower watchtower kila pyramid ziggurat bridge
            pagoda temple
        """.split())
        unknown=words-options
        if not ai and (unknown or re.search(r'\d',idea)):
            raise Unsupported('Custom plan required for '+idea+'. Write measured steps in luanti/plans.')
        if words & {'underground','excavate','dig','basement','subterranean'}:
            raise Unsupported('Use a measured plan with excavation for underground work.')
    if ai:
        if len(idea)>650:raise ValueError('Keep idea under 650 characters')
        with tempfile.TemporaryDirectory() as temp:
            try:
                subprocess.run(['bash',str(ROOT/'model.sh')],cwd=temp,
                    env=dict(os.environ,IDEA=idea),check=True,timeout=240)
                result=resolve(idea,json.loads((Path(temp)/'proposal.json').read_text()))
            except (subprocess.SubprocessError,OSError,ValueError,KeyError) as exc:
                raise Unsupported('Requested CPU planner failed. No alternate design was selected.') from exc
    else:
        result=resolve(idea)
    if result is None:
        from solstice import plan
        return plan()
    excavation=None
    design_review=None
    if idea.startswith('{'):
        source=json.loads(idea)
        design_review=source.get('architecture')
        excavation=source.get('excavation')
        if 'excavation' in source:
            from excavation import bounds
            bounds(excavation)
            result.pop('excavation',None)
    if idea.startswith('{'):
        from plan_checks import diagnose
        errors=diagnose(result['chapters'])
        if errors:
            raise ValueError('Fix these plan problems and check again.\n'+'\n'.join(errors))
    from route import stage
    with tempfile.TemporaryDirectory() as temp:
        for src in ('prepare.cjs','Build.schema.json'):shutil.copy(ROOT/src,temp)
        (Path(temp)/'Design.json').write_text(json.dumps(result,ensure_ascii=False))
        subprocess.run(['node','prepare.cjs','Design.json'],cwd=temp,check=True)
        doc=json.loads((Path(temp)/'minescript/take.json').read_text())
        # Keep viewer-facing headings separate from the compiler's phase order.
        if idea.startswith('{') and 'steps' in source and 'topics' in source:
            topics=source['topics']
            if (not isinstance(topics,list) or len(topics)!=len(doc['shots'])
                    or any(not isinstance(t,str) or not 1<=len(t.strip())<=32
                           or not t.isprintable() or any(char in t for char in '{}\\') for t in topics)):
                raise ValueError('Give each step a short, plain topic (1–32 characters)')
            for shot,topic in zip(doc['shots'],topics):
                shot['label']=topic.strip()
        doc=stage(doc,excavation)
        if design_review is not None:
            from architecture import verify
            verify(doc,design_review)
            doc['architecture']=design_review
        return doc

if __name__=='__main__':
    idea=os.getenv('IDEA') or Path('request.txt').read_text().splitlines()[0]
    doc=compile_plan(idea)
    if len(doc['clicks'])>2800:raise ValueError('Split this project into smaller builds.')
    Path('Blueprint.json').write_text(json.dumps(doc))
    print(doc['title'],len(doc['clicks']),'actions')
