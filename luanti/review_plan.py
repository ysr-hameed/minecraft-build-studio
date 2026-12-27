"""Preflight the actual action ledger before a cloud recording."""
import argparse, json, math
from collections import Counter, deque
from pathlib import Path
from planner import compile_plan

def reachable(blocks, start):
    """Walk, climb one block and check the extra head clearance during each jump."""
    def stand(x,y,z):
        return (x,y,z) in blocks and all((x,y+h,z) not in blocks for h in (1,2))
    if not stand(*start):return set()
    queue=deque([start])
    seen={start}
    while queue:
        x,y,z=queue.popleft()
        for dx,dz in ((-1,0),(1,0),(0,-1),(0,1)):
            for dy in (0,-1,1):
                q=(x+dx,y+dy,z+dz)
                if q in seen or not stand(*q):continue
                if dy==1 and (x,y+3,z) in blocks:continue
                if dy==-1 and (x+dx,y+2,z+dz) in blocks:continue
                seen.add(q)
                queue.append(q)
    return seen

def review(doc):
    from placement import validate
    validate(doc)
    actions=doc['clicks']
    if len(actions)>2800:raise ValueError('Split this design into smaller projects.')
    shots=doc['direction']['shots']
    from excavation import earth
    ground=earth(doc)
    placed=set()
    for c in actions:
        if c['item']=='dig':continue
        q=tuple(c['place'])
        anchor=tuple(c['anchor'])
        if q in placed or (anchor[1]>=0 and anchor not in placed and anchor not in ground) or math.dist(q,anchor)!=1:
            raise ValueError(f'Duplicate or unsupported block at {q}')
        placed.add(q)
    if doc['direction'].get('alpine'):
        route=reachable(placed,(0,0,10))
        for landing in [(0,0,1),(-4,0,1),(1,0,-2),(5,5,-2),(0,5,1),(3,5,-2)]:
            if landing not in route:raise ValueError(f'Blocked Moonrise approach to {landing}')
    numbers=[i for s in shots if 'first' in s for i in range(s['first'],s['last']+1)]
    if numbers!=list(range(1,len(actions)+1)):raise ValueError('The camera list skips or duplicates work')
    if doc['direction'].get('mode')=='adaptive':
        from route import frame,edit
        from copy import deepcopy
        for portrait in (True,False):
            positions=frame(deepcopy(doc),portrait)['direction']['shots']
            for shot in positions:shot.update(src_start=0,src_end=4)
            film=edit(positions,portrait)
            if not any('first' in s for s in film):
                raise ValueError('Missing construction footage in camera plan')
        print('Both camera layouts planned')
    spans=[max(a)-min(a)+1 for a in zip(*placed)]
    x,y,z=spans
    count=len(placed)
    styles=Counter(c['item'] for c in actions if c['item']!='dig')
    notes=[]
    chapters=len(doc.get('shots',shots))
    if count<650:notes.append('Compact plan. For a full residence, develop the rooms, landscape and silhouette before filming.')
    if chapters<16:notes.append('Few teachable steps. Separate the frame, openings, roof courses and features.')
    if len(styles)<7:notes.append('Check the palette for structural contrast, lighting and detail.')
    if not set(styles).intersection({'sea_lantern','glowstone'}):notes.append('Check the night reveal. No placed light source.')
    if y>=9 and doc.get('shots') and not any(s['phase']=='access' for s in doc['shots']):
        notes.append('Review circulation and access for any occupied upper level.')
    platforms=sum('scaffold' in s for s in shots)
    for line in [doc['title'],f'Plot {x} × {z}, height {y}',f'{count} placements, {len(actions)-count} blocks dug, {chapters} steps, {len(styles)} item IDs',
                 f'{len(numbers)} actions covered by {sum("first" in s for s in shots)} work shots, {platforms} shots on temporary platforms']:
        print(line)
    for note in notes:print('Review — '+note)
    return notes

if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    choice=ap.add_mutually_exclusive_group()
    choice.add_argument('--idea')
    choice.add_argument('--plan',type=Path)
    choice.add_argument('--blueprint',type=Path)
    args=ap.parse_args()
    if args.blueprint:doc=json.loads(args.blueprint.read_text())
    elif args.plan:doc=compile_plan(json.dumps(json.loads(args.plan.read_text()),ensure_ascii=False,separators=(',',':')))
    else:doc=compile_plan(args.idea or Path('request.txt').read_text().splitlines()[0])
    review(doc)
