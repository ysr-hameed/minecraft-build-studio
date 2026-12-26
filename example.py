"""Restore pool-house takes into a separate editing project."""
from pathlib import Path
import shutil,sys
if sys.argv[1:]!=['--reference-test']:
    sys.exit('STOP: sample editing is disabled for production.')
dest=Path('pool-edit')
dest.mkdir(exist_ok=False)
(dest/'.reference-only').touch()
for name in ['render.py','lessons.py','diagrams.py','terrain.py','plan','shots.json','Materials.csv','Blocks.csv','cameras']:
    shutil.copy(name,dest)
for mode in ('portrait','landscape'):
    d=dest/mode
    d.mkdir()
    shutil.copy('example/timeline' if mode=='portrait' else 'landscape/timeline',d/'timeline')
    if mode=='portrait': shutil.copy('example/cuts',d/'cuts')
    parts=sorted(Path('example/takes').glob(mode+'.part*'))
    if not parts: sys.exit('Download the complete repository ZIP including example/takes.')
    with (d/'raw.mkv').open('xb') as f:
        for part in parts:
            with part.open('rb') as inp: shutil.copyfileobj(inp,f)
print('Reference test only. Do not deliver these clips as a new production.')
