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
    p.add_argument('--plan',type=Path)
    p.add_argument('--out',type=Path)
    p.add_argument('--prepare-only',action='store_true')
    a=p.parse_args()
    brief=' '.join(a.idea).strip() or (a.plan.stem if a.plan else input('What should the character build? ').strip())
    if not brief:raise ValueError('Enter a building idea.')
    out=(a.out or HERE/'Movies'/datetime.datetime.now().strftime('%Y%m%d-%H%M%S-%f')).resolve()
    out.mkdir(exist_ok=False,parents=True)
    if not a.plan and brief.lower() in ('solstice','solstice house','full modern house'):
        from solstice import plan
        from direction import direct
        doc=direct(plan(),os.getenv("JUNIPER_LAYOUT")=="portrait")
        (out/'minescript').mkdir()
        (out/'minescript/take.json').write_text(json.dumps(doc))
        print(doc['title'],len(doc['clicks']),'placements,',len(doc['direction']['shots']),'views',flush=True)
    else:
        obj=json.loads(a.plan.read_bytes()) if a.plan else design(brief)[0]
        for name in ['prepare.cjs','Build.schema.json']:shutil.copy(HERE/name,out/name)
        (out/'Design.json').write_text(json.dumps(obj,indent=2))
        subprocess.run(['node','prepare.cjs','Design.json'],cwd=out,check=True)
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
            capture(out/'World',out/'minescript/take.json',game)
        finally:
            server.terminate();server.wait(timeout=10)
            os.environ.clear();os.environ.update(env)
    from export_world import export
    export(out/"World",out/"Play")
    movie(out/'World')
if __name__=='__main__':run()
