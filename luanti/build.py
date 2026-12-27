"""Enter a brief and film it inside a fresh Minetest Game world."""
import argparse,datetime,os,sys,time,json,shutil,subprocess,secrets,tempfile
from pathlib import Path
from setup_runtime import stage,HERE
from record import capture
from cut import movie
from designs import design
def run():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('idea',nargs='*')
    p.add_argument('--blueprint',type=Path)
    p.add_argument('--plan',type=Path)
    p.add_argument('--out',type=Path)
    p.add_argument('--prepare-only',action='store_true')
    p.add_argument('--part',type=int,default=0)
    p.add_argument('--parts',type=int,default=1)
    a=p.parse_args()
    brief=' '.join(a.idea).strip() or a.blueprint or (a.plan.stem if a.plan else input('What should the character build? ').strip())
    if not brief:raise ValueError('Enter a building idea.')
    out=(a.out or HERE/'Movies'/datetime.datetime.now().strftime('%Y%m%d-%H%M%S-%f')).resolve()
    out.mkdir(exist_ok=False,parents=True)
    from planner import compile_plan
    from route import frame
    from direction import direct
    if a.blueprint:doc=json.loads(a.blueprint.read_text())
    elif a.plan:doc=compile_plan(a.plan.read_text().strip())
    else:doc=compile_plan(brief)
    from placement import validate
    validate(doc)
    director=frame if doc['direction'].get('mode')=='adaptive' else direct
    director(doc,os.getenv("JUNIPER_LAYOUT")=="portrait")
    if not a.prepare_only and os.getenv('JUNIPER_LAYOUT') != 'portrait':
        from inventory import capture_tiles
        doc['guide_tiles'] = capture_tiles()
    (out/'minescript').mkdir()
    (out/'minescript/take.json').write_text(json.dumps(doc))
    print(doc['title'],len(doc['clicks']),'placements,',len(doc['direction']['shots']),'views',flush=True)
    if a.prepare_only:return
    cache=HERE/'.runtime'
    root=stage(cache)
    game=root/'usr/libexec/luanti/luanti'
    env=dict(os.environ)
    with tempfile.TemporaryDirectory() as tmp:
        auth=Path(tmp)/'Xauthority'
        auth.touch(mode=0o600)
        num=next(i for i in range(75,295) if not Path('/tmp/.X%d-lock'%i).exists())
        display=f'127.0.0.1:{num}'
        os.environ.update(HOME=str(cache/'home'),DISPLAY=display,XAUTHORITY=str(auth),MINETEST_GAME_PATH=str(cache/'games'),LUANTI_GAME_PATH=str(cache/'games'),LD_LIBRARY_PATH=str(root/'usr/lib/x86_64-linux-gnu'))
        subprocess.run(['xauth','-f',auth,'add',display,'MIT-MAGIC-COOKIE-1',secrets.token_hex(16)],check=True)
        server=subprocess.Popen([root/'usr/bin/Xvfb',':'+str(num),'-screen','0',('720x1280x24' if os.getenv('JUNIPER_LAYOUT')=='portrait' else '1280x720x24'),'-nolisten','local','-nolisten','unix','-listen','tcp','-auth',auth])
        try:
            time.sleep(1.2)
            if server.poll() is not None:raise RuntimeError('Private display failed to start.')
            capture(out/'World',out/'minescript/take.json',game,a.part,a.parts)
        finally:
            server.terminate();server.wait(timeout=10)
            os.environ.clear();os.environ.update(env)
    if a.parts>1:
        from parallel import measure
        measure(out/'World',a.part,a.parts)
        return
    from export_world import export
    export(out/"World",out/"Play")
    movie(out/'World')
if __name__=='__main__':run()
