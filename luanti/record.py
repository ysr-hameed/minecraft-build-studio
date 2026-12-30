import os,sys,subprocess,time,json,shutil
from pathlib import Path
from shots import compose
PORTRAIT=os.getenv('JUNIPER_LAYOUT')=='portrait'
DIMENSIONS=(1080,1920) if PORTRAIT else (1280,720)
SIZE='%dx%d'%DIMENSIONS
def capture(world,take,engine,part=0,parts=1):
    here=Path(__file__).parent.resolve()
    world=world.resolve()
    world.mkdir(exist_ok=False,parents=True)
    shutil.copytree(here/'film',world/'worldmods/film')
    shutil.copytree(here/"juniper",world/"worldmods/juniper")
    shutil.copyfile(here/'run.conf',world/'view.conf')
    doc=json.loads(take.read_bytes())
    # A tall crop needs a much more distant camera to show a whole district.
    # In the default 60-block view fog already starts near 41 blocks.
    if doc.get('direction',{}).get('alpine') or doc.get('daily',{}).get('composition'):
        view=world/'view.conf'
        view.write_text(view.read_text().replace('viewing_range = 60','viewing_range = 112').replace('enable_fog = true','enable_fog = false'))
    if PORTRAIT:
        view=world/'view.conf'
        view.write_text(view.read_text().replace('screen_w = 1280',f'screen_w = {DIMENSIONS[0]}').replace('screen_h = 720',f'screen_h = {DIMENSIONS[1]}').replace('fov = 54','fov = 65'))
    if (here/'juniper/textures/jun_shelf.png').exists():
        with (world/'view.conf').open('a') as f:
            f.write('\nmip_map = true\ntrilinear_filter = true\nambient_occlusion_gamma = 1.05\ntone_mapping = true\nfog_start = 0.68\n')
    shutil.copyfile(take,world/'take.json')
    shots=compose(doc)
    if parts>1:
        from parallel import window
        shots=window(doc,part,parts)
        # A late camera can start above a finished roof. Stream the terrain
        # behind it too, before a reverse angle uncovers the far side.
        with (world/'view.conf').open('a') as f:
            f.write('\nserver_side_occlusion_culling = false\n'
                    'block_send_optimize_distance = 13\n'
                    'full_block_send_enable_min_time_from_building = 0\n'
                    'max_simultaneous_block_sends_per_client = 96\n')
    (world/'shot.json').write_text(json.dumps(shots,indent=1))
    (world/'world.mt').write_text('gameid = minetest\nbackend = sqlite3\nplayer_backend = sqlite3\nauth_backend = sqlite3\nmod_storage_backend = sqlite3\ncreative_mode = true\nenable_damage = false\n')
    log=(world/'server.log').open('w')
    game=subprocess.Popen([engine,'--world',world,'--go','--config',world/'view.conf','--logfile',world/'debug.txt'],stdout=log,stderr=log)
    tl=world/'timeline.log'
    ff=None
    try:
        start=time.monotonic()
        while not tl.exists():
            if game.poll()!=None or time.monotonic()-start>75:raise RuntimeError('Check server.log')
            time.sleep(.06)
        args=['ffmpeg','-nostdin','-v','fatal','-f','x11grab','-framerate','25','-draw_mouse','0','-video_size',SIZE,'-i',os.environ['DISPLAY'],'-c:v','libx264','-preset','ultrafast','-threads','3','-pix_fmt','yuv420p','-crf','16','-fps_mode','cfr',world/'raw.mkv']
        zero=time.monotonic()
        ff=subprocess.Popen(args)
        (world/'zero').write_text(str(zero))
        while game.poll()==None:
            if ff.poll()!=None:raise RuntimeError('Video recorder stopped')
            if 'DONE' in tl.read_text():break
            if time.monotonic()-zero>2200:raise TimeoutError('Game timeout')
            time.sleep(.25)
        if 'DONE' not in tl.read_text():raise RuntimeError('Game exited. Check server.log')
        time.sleep(.28)
    finally:
        if ff and ff.poll() is None:ff.terminate();ff.wait(timeout=10)
        if game.poll() is None:game.terminate();game.wait(timeout=10)
        log.close()
    print('Recorded',world,flush=True)
if __name__=='__main__':capture(Path(sys.argv[1]),Path(sys.argv[2]),os.environ['BIN'])
