"""Local evidence checks for Studio captures. These checks cannot authenticate gameplay."""
from pathlib import Path
import re, hashlib, json

def digest(p):
    with p.open('rb') as f:
        h=hashlib.sha256()
        for b in iter(lambda:f.read(1024*1024),b''): h.update(b)
        return h.hexdigest()

def capture(folder):
    folder=Path(folder)
    root=folder.parent
    if (root/'.reference-only').exists(): raise SystemExit('Reference project cannot be used in production.')
    required=[folder/n for n in ('raw.mkv','plan','site','timeline','go','logs/latest.log')]+[root/'plan']
    if any(not p.is_file() for p in required):
        raise SystemExit('STOP: missing Minecraft Studio capture, plan, start marker or game log.')
    raw,plan,site,timeline,go,log,master=required
    if raw.stat().st_mtime_ns < go.stat().st_mtime_ns or log.stat().st_mtime_ns < go.stat().st_mtime_ns:
        raise SystemExit('STOP: stale recording or log.')
    if plan.read_bytes()!=master.read_bytes(): raise SystemExit('STOP: wrong build plan.')
    lines=log.read_text(errors='replace')
    if 'Loading Minecraft' not in lines or 'Fabric Loader' not in lines or 'Starting integrated minecraft server' not in lines:
        raise SystemExit('STOP: missing Minecraft Fabric single-player session evidence.')
    session=lines.rpartition('READY')[2]
    if 'READY' not in lines or 'DONE' not in session: raise SystemExit('STOP: incomplete capture.')
    events=[i for i,row in enumerate(plan.read_text().splitlines()) if int(row.split()[4])]
    actual=[(int(i),int(t)) for i,t in re.findall(r'\bPLACE (\d+) (\d+)',session.partition('DONE')[0])]
    counts=[int(float(row.split()[0])) for row in timeline.read_text().splitlines()]
    if not events or [i for i,t in actual]!=events or any(t<1 or t>len(counts) or not ((counts[t-2] if t>1 else 0)<=i<counts[t-1]) for i,t in actual):
        raise SystemExit('STOP: recorded placements do not match the timeline.')
    return {p.name:digest(p) for p in [raw,plan,site,timeline]}

def receipt(folder,video,evidence):
    (folder/'capture.json').write_text(json.dumps(dict(evidence,output=digest(video))))

def pair(root):
    verified=[]
    for name,video in [('portrait','Short.mp4'),('landscape','Tutorial.mp4')]:
        folder=root/name
        proof=capture(folder)
        record=folder/'capture.json'
        if not record.exists() or json.loads(record.read_text())!=dict(proof,output=digest(root/video)):
            raise SystemExit('STOP: missing or mismatched local render receipt.')
        verified.append(proof)
    if verified[0]['site']!=verified[1]['site']: raise SystemExit('STOP: mismatched sites.')
