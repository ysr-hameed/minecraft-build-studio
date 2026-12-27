"""Partition whole camera takes. Keep a single continuous edit and audio mix."""
import json, math, os, sys
from pathlib import Path

def bounds(doc, parts):
    shots=doc['direction']['shots']
    times=[0.]
    for s in shots:
        if 'first' not in s: break
        moves=doc['clicks'][s['first']:s['last']]
        times.append(times[-1]+(1.87 if len(doc['clicks'])>=650 else 2.23)
                     +sum(c.get('delay',s['dt'])+.015 for c in moves))
    # Keep the entire reveal and any water simulation on the last runner.
    water=next((i for i,s in enumerate(shots[:len(times)-1])
                if any(c['item']=='water_bucket' for c in doc['clicks'][s['first']-1:s['last']])),len(times)-2)
    total=times[-1]+sum(s['hold']+1.37 for s in shots[len(times)-1:])
    cuts=[0]
    for i in range(1,parts):
        candidates=range(cuts[-1]+1,water-(parts-i-1)+1)
        cuts.append(min(candidates,key=lambda j:abs(times[j]-total*i/parts)))
    return cuts+[len(shots)]

def matrix(doc):
    n=len(doc['direction']['shots'])
    parts=min(6,math.ceil(n/32))
    while parts>1:
        try:
            bounds(doc,parts)
            break
        except ValueError:
            parts-=1
    return {'layout':['landscape','portrait'],'part':list(range(parts))}

def window(doc,part,parts):
    cfg=doc['direction']
    cuts=bounds(doc,parts)
    lo,hi=cuts[part:part+2]
    # Film one overlapping lead-in to settle the worker, camera and meshes.
    start=max(0,lo-1)
    shots=cfg['shots'][start:hi]
    return dict(cfg,shots=shots,scenery_shots=cfg['shots'],preroll=shots[0]['first']-1,
                close_slate=part<parts-1,skip=lo-start,offset=lo)

def measure(world,part,parts):
    from cut import sections
    doc=json.loads((world/'take.json').read_text())
    cfg=window(doc,part,parts)
    assert json.loads((world/'shot.json').read_text())==cfg
    data=sections(world,partial=True)
    assert len(data)==len(cfg['shots'])
    rows=[]
    for s in data[cfg['skip']:]:
        rows.append([s['start'],s['end'],s['src_start'],s['src_end'],
                     [t for t,_ in s['events']]])
    assert (world/'timeline.log').read_text().splitlines()[-1].endswith(' DONE')
    (world/'ranges.json').write_text(json.dumps(rows))

def assemble(root,world,parts):
    world.mkdir(parents=True)
    doc=json.loads((root/'0/take.json').read_bytes())
    cfg=doc['direction']
    cuts=bounds(doc,parts)
    shots=[]
    log=['0 READY']
    clock=0
    for part in range(parts):
        src=root/str(part)
        assert (src/'take.json').read_bytes()==(root/'0/take.json').read_bytes()
        assert (src/'Builder.png').read_bytes()==(root/'0/Builder.png').read_bytes()
        rows=json.loads((src/'ranges.json').read_text())
        assert len(rows)==cuts[part+1]-cuts[part]
        (world/str(part)).symlink_to(src.resolve(),target_is_directory=True)
        # Each machine has a different monotonic clock. Rebase whole intervals
        # together, retaining the exact offsets of the original sound cues.
        delta=clock-rows[0][0]+1
        for a,b,x,y,times in rows:
            i=len(shots)+1
            s=cfg['shots'][i-1].copy()
            assert a<b and 0<=x<y and times==sorted(times)
            assert len(times)==s.get('last',0)-s.get('first',1)+1
            log.append(f'{round((a+delta)*1e6)} SHOT {i}')
            events=[]
            for j,t in enumerate(times,s.get('first',1)):
                assert a<=t<=b
                events.append((t+delta,doc['clicks'][j-1]))
                log.append(f'{round((t+delta)*1e6)} BLOCK {j}')
            clock=b+delta
            log.append(f'{round(clock*1e6)} END {i}')
            shots.append(dict(s,part=part,index=i,start=a+delta,end=clock,
                              src_start=x,src_end=y,events=events))
    log.append(f'{round(clock*1e6)+1} DONE')
    (world/'timeline.log').write_text('\n'.join(log)+'\n')
    (world/'take.json').write_bytes((root/'0/take.json').read_bytes())
    (world/'shot.json').write_text(json.dumps(cfg))
    return shots

if __name__=='__main__':
    if sys.argv[1]=='matrix':
        doc=json.loads(Path('Blueprint.json').read_bytes())
        m=matrix(doc)
        if os.getenv('SINGLE')=='true':m['part']=[0]
        style=os.getenv('JUNIPER_STYLE') or next((s[6:].strip() for s in Path('request.txt').read_text().splitlines()[1:] if s.startswith('style=')),'juniper')
        if style not in ('juniper','woodland','grove'):raise ValueError('Unknown style')
        print('style='+style)
        skin=doc.get('media',{}).get('skin') or os.getenv('JUNIPER_BUILDER') or next((s[5:].strip() for s in Path('request.txt').read_text().splitlines()[1:] if s.startswith('skin=')),'ember')
        if skin not in ('ember','glacier','original','custom'):raise ValueError('Unknown skin')
        print('skin='+skin)
        print('matrix='+json.dumps(m))
        print('parts='+str(len(m['part'])))
    else:
        from cut import movie
        target=Path('result/World')
        movie(target,assemble(Path('parts'),target,int(sys.argv[1])))
