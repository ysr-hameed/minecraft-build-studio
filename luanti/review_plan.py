"""Preflight the actual action ledger before a cloud recording."""
import argparse, json, math, sys
from collections import Counter
from pathlib import Path
from planner import compile_plan

def review(doc):
    actions=doc['clicks']
    if len(actions)>2800:raise ValueError('Split this design into smaller projects.')
    shots=doc['direction']['shots']
    placed=set()
    for c in actions:
        q=tuple(c['place'])
        anchor=tuple(c['anchor'])
        if q in placed or (anchor[1]>=0 and anchor not in placed) or math.dist(q,anchor)!=1:
            raise ValueError(f'Duplicate or unsupported block at {q}')
        placed.add(q)
    numbers=[i for s in shots if 'first' in s for i in range(s['first'],s['last']+1)]
    if numbers!=list(range(1,len(actions)+1)):raise ValueError('The camera list skips or duplicates work')
    spans=[max(a)-min(a)+1 for a in zip(*placed)]
    x,y,z=spans
    count=len(actions)
    styles=Counter(c['item'] for c in actions)
    notes=[]
    chapters=len(doc.get('shots',shots))
    if count<650:notes.append('Compact plan. For a full residence, develop the rooms, landscape and silhouette before filming.')
    if chapters<16:notes.append('Few teachable steps. Separate the frame, openings, roof courses and features.')
    if len(styles)<7:notes.append('Check the palette for structural contrast, lighting and detail.')
    if not set(styles).intersection({'sea_lantern','glowstone'}):notes.append('Check the night reveal. No placed light source.')
    if y>=9 and doc.get('shots') and not any(s['phase']=='access' for s in doc['shots']):
        notes.append('Review circulation and access for any occupied upper level.')
    flight=sum(bool(c.get('flight')) for c in actions)
    for line in [doc['title'],f'Plot {x} × {z}, height {y}',f'{count} placements, {chapters} steps, {len(styles)} item IDs',
                 f'{len(numbers)} actions covered by {sum("first" in s for s in shots)} work shots, {flight} Creative positions']:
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
