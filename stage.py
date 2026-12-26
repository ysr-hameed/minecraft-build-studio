"""Stage only a fresh, separate single-player Fabric game directory."""
from pathlib import Path
import argparse, shutil
p=argparse.ArgumentParser()
p.add_argument('mode',choices=['portrait','landscape'])
p.add_argument('--go',action='store_true')
a=p.parse_args()
d=Path(a.mode)
if d.is_symlink() or (d/'raw.mkv').exists() or (d/'go').exists():
    p.error('Use a fresh copy of the project.')
for name in ('timeline','site','plan'):
    if not (d/name).is_file(): p.error('Run prepare.py first.')
if a.go:
    if not (d/'saves/StudioTake/level.dat').is_file() or not (d/'setup').is_file():
        p.error('Load a new disposable StudioTake world in the staged directory.')
    (d/'go').touch(exist_ok=False)
else:
    if any((d/f).exists() for f in ('saves','mods','setup')):
        p.error('Only stage a fresh directory.')
    (d/'mods').mkdir()
    shutil.copy('mods/'+a.mode+'.jar',d/'mods/studio.jar')
    shutil.copy('fabric/fabric-api-0.116.19+1.21.1.jar',d/'mods')
    (d/'setup').touch(exist_ok=False)
    print('Game and working directory:',d.resolve())
