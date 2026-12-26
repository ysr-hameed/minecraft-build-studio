"""Stage the pinned Debian 13 x86_64 game and X server in a private folder."""
from pathlib import Path
import hashlib, subprocess, json, platform, shutil, zipfile, concurrent.futures
HERE=Path(__file__).parent.resolve()
def stage(base):
    if platform.machine()!='x86_64' or platform.system()!='Linux':raise RuntimeError('This private runtime targets Debian 13 x86_64 Linux.')
    base.mkdir(parents=True,exist_ok=True)
    deps=json.loads((HERE/'packages.json').read_bytes())
    def fetch(name):
        path=base/name
        if not path.exists():
            print('Getting',name,flush=True)
            subprocess.run(['curl','-fsSL','--max-time','120',deps[name]['source'],'-o',path],check=True)
        if hashlib.sha256(path.read_bytes()).hexdigest()!=deps[name]['sha256']:
            raise RuntimeError('File differs from tested release. Check '+str(path))
    with concurrent.futures.ThreadPoolExecutor(4) as pool:list(pool.map(fetch,deps))
    root=base/'root'
    for f in deps:
        if f.endswith('.deb'):subprocess.run(['dpkg-deb','-x',base/f,root],check=True)
    game=base/'games/minetest_game'
    if not game.exists():
        with zipfile.ZipFile(base/'mtg-pin.zip') as z:
            z.extractall(base)
            game.parent.mkdir(exist_ok=True)
            (base/z.namelist()[0]).rename(game)
    link=root/'usr/libexec/share'
    if not link.exists():link.symlink_to('../share')
    for p in (root/'usr/share/luanti/fonts').glob('*.ttf'):
        if p.exists():continue
        target=(p.parent/p.readlink()).resolve()
        target.parent.mkdir(parents=True,exist_ok=True)
        target.symlink_to('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf')
    (base/'home').mkdir(exist_ok=True)
    return root
if __name__=='__main__':stage(HERE/'.runtime')
