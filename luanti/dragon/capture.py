"""Preview runner. No publishing modules, keys or production storage."""
import base64, os, shutil, subprocess as sp, time, json, sys
from quality import unlit
from pathlib import Path
out=Path('out').resolve()
out.mkdir(exist_ok=True)
world=Path('session').resolve()
world.mkdir()
from director import program
from topics import design,topics
portrait=os.environ.get("LAYOUT")=="portrait"
dims="1080x1920" if portrait else "1920x1080"
topic=os.getenv("TOPIC","portal")
if os.environ.get("PAIR_DIR"):
    layout='portrait' if portrait else 'landscape'
    plan=json.loads((Path(os.environ['PAIR_DIR'])/(layout+'.json')).read_text())
    assert plan['portrait']==portrait
elif topic=="gallery":
    plan=dict(gallery=[program(design(k)) for k in topics])
elif topic=="daily":
    import datetime,rotation
    day=datetime.date.fromisoformat(os.environ["PREVIEW_DAY"])
    plan=program(rotation.daily_preview(day,os.getenv("RESEARCH")=="on"),vertical=portrait)
else:
    plan=program(design(topic,int(os.getenv("SEED","0"))),vertical=portrait,fast=os.environ.get("QUICK")=="1")
(world/"program.json").write_text(json.dumps(plan))
shutil.copy(world/"program.json",out)
shutil.copytree('portalstage',world/'worldmods/portalstage')
# Reuse the original BlockSaaz worker atlas from the Red Pagoda shoot.
textures=world/'worldmods/portalstage/textures'
textures.mkdir(exist_ok=True)
from timber import write
write(textures)
(textures/'bs_worker.png').write_bytes(base64.b64decode("iVBORw0KGgoAAAANSUhEUgAAAEAAAAAgCAYAAACinX6EAAABlklEQVR4nO2XTUrDQBTHcwgXgi4UWowuShRU/ECkgVbsqivFjYh6hx5AcaXb7gQP4A3cewIXHsIu9ABPXmDC8zH6Ok7iS8wUfmS+2s7/l5kMidrzK6BJpP0JApou4GBpFRCcDC1Tpm23jZPatPMHAUFAENBwAbe9NvwEPPXg+n0CC+lxVuZ16fsS2vnFYxBDYtj+zUMugNZrfwxKExwm21/Kz1cnGb7BayUAJi8wk6R5eCxjW2MEmOCPF/28XNRK0M4vCqBhR3ubGf9KwMdlFzTRzh+9DmLQRDt/FK8dgg+t5KjSBAFBQBDgJmCre+YkoOyH5Mbd2IsgoGwBfMnhn76d7lrBPj5+tjXIMaFpW+W3gE0AXuld5H02ATjOvG1SCbUVgGCY7/qoABqeS1DZAvQHfARM02futAlO62oCiloBLgJMWHpF+NunK6KANF4HH4oSYLt7fyJgPOwAB5efrd0Ghrg/38n4rQAamMuo/AoY7S/nArBMMfuat1N4eC6BPxxdqbwACd/5iQIW5zrgg+85LVG2gE+XZvn295o9NQAAAABJRU5ErkJggg=="))
(world/'world.mt').write_text('gameid = mineclonia\nbackend = sqlite3\nplayer_backend = sqlite3\nauth_backend = sqlite3\nmod_storage_backend = sqlite3\ncreative_mode = true\nenable_damage = false\n')
# The widest lenses sit over 80 nodes from the centre. Stream the far ridge
# as well as the subject, otherwise trees can be drawn above missing ground.
conf=Path('../run.conf').read_text().replace('screen_w = 1280','screen_w = 1920').replace('screen_h = 720','screen_h = 1080').replace('viewing_range = 60','viewing_range = 166')
safe=os.environ.get("STUDIO_SAFE_LIGHT")=="1"
if portrait and not safe:
    conf=conf.replace('enable_dynamic_shadows = false','enable_dynamic_shadows = true').replace('shadow_update_frames = 5','shadow_update_frames = 2')
conf+='''\nmg_name = singlenode
mcl_singlenode_mapgen = false
mcl_mobs_spawn = false
mobs_spawn = false
enable_post_processing = true
enable_bloom = false
bloom_intensity = 0.16
mcl_enable_music = false
mcl_mobspawning = false
enable_weather = false
mcl_enable_weather = false
mcl_show_welcome_message = false
enable_clouds = false
mip_map = true
trilinear_filter = false
bilinear_filter = false
texture_min_size = 32
anisotropic_filter = false
fog_start = 0.70
active_object_send_range_blocks = 12
max_block_send_distance = 11
max_block_generate_distance = 7
server_side_occlusion_culling = false
full_block_send_enable_min_time_from_building = 0
max_simultaneous_block_sends_per_client = 96
'''
if safe:
    conf=conf.replace('enable_shaders = true','enable_shaders = false')
if portrait:conf=conf.replace('screen_w = 1920','screen_w = 1080').replace('screen_h = 1080','screen_h = 1920')
(world/'view.conf').write_text(conf)
log=(out/'engine.log').open('w')
game=sp.Popen(['/usr/games/luanti','--world',world,'--go','--config',world/'view.conf','--logfile',world/'debug.txt'],stdout=log,stderr=log)
tl=world/'timeline.log'
ff=None
retry=False
deadline=580
if plan.get('continuous') and not portrait:
    # Allow for server ticks, camera resets, review shots and portal travel.
    work=sum(len(row['work']['ids'])*(row['work']['beat']+.16) for row in plan['shots'])
    deadline=max(deadline,240+12*len(plan['shots'])+work)

try:
    start=time.monotonic()
    while not tl.exists():
        if game.poll()!=None or time.monotonic()-start>150: raise RuntimeError('Client startup')
        time.sleep(.05)
    ff=sp.Popen(['ffmpeg','-nostdin','-v','error','-f','x11grab','-framerate','25','-draw_mouse','0','-video_size',dims,'-i',os.environ['DISPLAY'],'-c:v','libx264','-preset','veryfast','-threads','3','-pix_fmt','yuv420p','-crf','16','-fps_mode','cfr',out/'raw.mkv'])
    (out/'zero').write_text(str(time.monotonic()))
    seen=0
    probed=False
    while True:
        events=tl.read_text()
        if len(events)>seen: print(events[seen:].strip()); seen=len(events)
        if 'DONE' in events: break
        # Probe the actual visible ground, even when sky and HUD still paint.
        # Another x11grab reader leaves the recording and its clock untouched.
        if not probed and 'CONTACT 1 ' in events:
            probed=True
            samples=sp.check_output(['ffmpeg','-v','error','-f','x11grab','-framerate','4',
                '-draw_mouse','0','-video_size',dims,'-i',os.environ['DISPLAY'],
                '-frames:v','4','-vf','scale=64:64:flags=area,format=gray','-f','rawvideo','-'],timeout=12)
            if unlit(samples):
                if safe:raise RuntimeError('Ground still black in fallback capture')
                retry=True
                break
        if game.poll()!=None or ff.poll()!=None or time.monotonic()-start>deadline:raise RuntimeError('Recording interrupted')
        time.sleep(.1)
    time.sleep(.4)
finally:
    if ff and ff.poll() is None:ff.terminate();ff.wait(timeout=15)
    if game.poll() is None:game.terminate();game.wait(timeout=10)
    log.close()
    print((out/'engine.log').read_text(errors='replace')[-2600:])
    for name in ('catalog.json','timeline.log'):
        if (world/name).exists():shutil.copy(world/name,out)

if retry:
    print('Unlit first course. Repeating this plan with native vertex lighting.',flush=True)
    world.rename(world.with_name('session-unlit'))
    (out/'raw.mkv').unlink(missing_ok=True)
    os.environ['STUDIO_SAFE_LIGHT']='1'
    os.execv(sys.executable,[sys.executable,'-u',*sys.argv])
