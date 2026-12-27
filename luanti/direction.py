"""Frame the phone and landscape cameras separately in world space."""
import math

def direct(doc,portrait):
    if doc['direction'].get('mode')=='adaptive':
        from route import frame
        return frame(doc,portrait)
    shots=doc['direction']['shots']
    doc['direction']['portrait']=portrait
    for j,s in enumerate(shots,1):
        if 'first' not in s:
            if portrait:
                s['eye']={'Arrival':[9,8,27],'Blue hour':[-10,9,28],
                    'Pergola':[16,12,23],'Poolside':[-3,3,16]}[s['label']]
                s['target']=[0,4.2,3]
            continue
        cs=doc['clicks'][s['first']-1:s['last']]
        pts=[p for c in cs for p in (c['place'],c['stride'],[c['stride'][0],c['stride'][1]+1.9,c['stride'][2]])]
        if portrait:
            # Choose an axis near the direction of travel for long side runs.
            lo=list(map(min,zip(*pts)));hi=list(map(max,zip(*pts)))
            mid=[(a+b)/2 for a,b in zip(lo,hi)]
            eye=s['eye']
            if hi[0]-lo[0]>=8 and j<=9:
                eye=[mid[0]+(14 if j%2 else -14),12,mid[2]+6]
            if j==31:eye=[4,14,0]
            if j==34:eye=[-3,11,0]
            v=[a-b for a,b in zip(eye,mid)]
            norm=math.hypot(*v)
            v=[a/norm for a in v]
            r=math.hypot(v[0],v[2])
            right=[v[2]/r,0,-v[0]/r]
            up=[-v[1]*v[0]/r,r,-v[1]*v[2]/r]
            def proj(pt,axis):return sum((a-b)*c for a,b,c in zip(pt,mid,axis))
            d=max(6.5,max(proj(p,v)+max((abs(proj(p,right))+.65)/.304,(abs(proj(p,up))+.6)/.505) for p in pts))
            s['eye']=[m+a*d for m,a in zip(mid,v)]
            s['target']=mid
        s['weight']=max(1.9,s['weight'])
    return doc

def select(shots,portrait):
    if shots and 'chapter' in shots[0]:
        from route import edit
        return edit(shots,portrait)
    if not portrait:return [shots[-1],*shots[:-1]]
    # Match cuts on repeated rows and symmetric work, retaining every major stage.
    picks=[69,1,2,3,4,5,7,9,10,12,14,17,21,23,24,28,31,32,34,35,37,39,43,45,46,51,52,53,55,56,59,60,63,65,66,67,68]
    chosen=[shots[i-1] for i in picks]
    for s in chosen:
        s['weight']={69:1.75,66:1.45,67:2.15,68:3.0}.get(s['index'],.8+s['weight']*.27)
    return chosen
