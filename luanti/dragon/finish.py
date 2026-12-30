"""Create a verified, local preview. No release actions exist here."""
import os,sys,subprocess as sp,json,math,tempfile
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from editorial import inspect,edits
from graphics import card
from sound import soundtrack

def ff(*args):
    sp.run(['ffmpeg','-loglevel','error','-nostdin','-y',*map(str,args)],check=True)

def render(root,dest):
    plan,ranges,db=inspect(root)
    short=plan['portrait']
    edl=edits(plan,ranges,short)
    dest=dest.resolve()
    dest.parent.mkdir(exist_ok=True,parents=True)
    (root/'cuts.json').write_text(json.dumps(edl,indent=1))
    with tempfile.TemporaryDirectory(dir=root) as tmp:
        tmp=Path(tmp).resolve()
        def segment(pair):
            idx,shot=pair
            png=tmp/f'{idx}.png'
            card(shot,plan,short,png,db)
            d=shot['frames']/25
            # Hold captions through the shot, with an eight-frame settle.
            filters=("[0:v]setpts=PTS-STARTPTS,setsar=1,eq=contrast=1.032:saturation=1.08:gamma=1.055,unsharp=5:5:.26:3:3:0,pad=ceil(iw/2)*2:ceil(ih/2)*2[v];"
                "[1:v]format=rgba[g];[v][g]overlay=x='-22*pow(max(0,1-t/0.28),3)':y=0:format=auto,format=yuv420p")
            ff('-threads',2,'-ss',shot['start'],'-i',root/'raw.mkv','-i',png,'-filter_complex_threads',1,'-filter_complex',filters,
               '-frames:v',shot['frames'],'-c:v','libx264','-preset','veryfast','-threads',2,'-crf',16,'-r',25,'-an',tmp/f'{idx}.mp4')
            return f"file '{idx}.mp4'\n"
        with ThreadPoolExecutor(max_workers=2) as pool:cuts=list(pool.map(segment,enumerate(edl)))
        (tmp/'list').write_text(''.join(cuts))
        soundtrack(tmp/'track.wav',plan,edl,short)
        ff('-f','concat','-safe',0,'-i',tmp/'list','-i',tmp/'track.wav','-map','0:v','-map','1:a','-c:v','copy','-c:a','aac','-b:a','192k','-movflags','+faststart',dest)
    frames=sum(r['frames'] for r in edl)
    streams=json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-of','json',dest]))['streams']
    v,a=streams
    assert (v['width'],v['height'])==((1080,1920) if short else (1920,1080))
    assert abs(float(a['duration'])-float(v['duration']))<.10 and a['codec_name']=='aac'
    assert int(v['nb_frames'])==frames
    print(dest,frames/25,'s',flush=True)
if __name__=='__main__':render(Path(sys.argv[1]).resolve(),Path(sys.argv[2]))
