"""Checks for authored plans. Validate geometry against the designer's promises."""
from collections import Counter
from pathlib import Path
import json

def verify(doc,brief):
    from review_plan import reachable
    def require(ok,msg):
        if not ok:raise ValueError('Architecture review — '+msg)
    def point(v):
        require(isinstance(v,list) and len(v)==3 and all(type(i)==int for i in v),'Expected [x,level,depth]')
        return tuple(v)
    require(isinstance(brief,dict),'Expected a design brief')
    for key in ('concept','approach','roof','night'):
        require(isinstance(brief.get(key),str) and brief[key].strip(),f'Explain {key}')
    cells={tuple(c['place']):c['item'] for c in doc['clicks'] if c['item']!='dig'}
    support={p for p,v in cells.items() if v!='water_bucket'}
    walk=reachable(support,point(brief.get('entry')))
    require(walk,'Entry lacks a floor or headroom')
    rooms=brief.get('destinations')
    require(isinstance(rooms,dict) and rooms,'Name a destination on every occupied level')
    for label,loc in rooms.items():
        require(point(loc) in walk,f'Cannot walk from entry to {label} at {loc}')
    if 'room_view' in brief:
        from placement import clear
        from excavation import earth
        room=brief['room_view']
        stand=point(room.get('stand'))
        require(stand in walk,'Room view needs a walkable spot for the builder')
        eye=point(room.get('eye'))
        target=point(room.get('target'))
        slide=point(room.get('slide'))
        solid=support|earth(doc)
        require(max(map(abs,slide))<=4 and any(slide),'Use a short camera slide')
        for t in range(21):
            pos=tuple(a+b*t/20 for a,b in zip(eye,slide))
            require(all(-32<=pos[i]<=32 for i in (0,2)) and 1<=pos[1]<=39,'Camera outside plot')
            require(clear(pos,target,solid) and pos!=target,'Obstructed interior view')
            require(abs(pos[0]-stand[0])+abs(pos[2]-stand[2])>1,'Camera touches builder')
    features=brief.get('details')
    require(isinstance(features,list) and features,'Specify the defining details')
    for part in features:
        require(isinstance(part,dict) and isinstance(part.get('name'),str),'Name each detail')
        low,high=point(part.get('min')),point(part.get('max'))
        require(all(a<=b for a,b in zip(low,high)),'Inverted bounds')
        found=Counter(v for p,v in cells.items() if all(a<=n<=b for a,n,b in zip(low,p,high)))
        counts=part.get('counts')
        require(isinstance(counts,dict) and counts,'Give expected block counts')
        for block,n in counts.items():
            require(type(n)==int and n>0 and found[block]==n,
                    f"{part['name']} expects {n} {block}, found {found[block]}")
    for p in brief.get('clear',[]):
        require(point(p) not in cells and p not in doc.get('water',[]),f'Blocked opening at {p}')
    print(f"Verified {len(rooms)} walkable destinations and {len(features)} detail regions")

def export(doc,dest):
    if 'architecture' in doc:
        verify(doc,doc['architecture'])
        (Path(dest)/'Architecture.json').write_text(json.dumps(doc['architecture'],indent=2,ensure_ascii=False)+'\n')
