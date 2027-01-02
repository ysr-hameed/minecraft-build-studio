"""Reject missing streams, mismatched cuts, blank footage, freezes and silent masters."""
import itertools
import json
from pathlib import Path
import subprocess as sp
import numpy as np


def unlit(samples):
    # Four daylight frames. Ignore sky and the corners of the shot.
    body=np.frombuffer(samples,dtype=np.uint8).reshape(4,64,64)[:,24:56,8:56]
    return bool(np.all((body<8).mean(axis=(1,2))>.88))


def frames(movie, short, start=0, duration=None, fps=5):
    w,h=(54,96) if short else (96,54)
    args=['ffmpeg','-v','error','-xerror','-threads','2','-ss',str(start),'-i',str(movie)]
    if duration is not None:
        args+=['-t',str(duration)]
    args+=['-filter_threads','1','-vf',f'fps={fps},scale={w}:{h}:flags=area,format=gray','-f','rawvideo','-']
    return np.frombuffer(sp.check_output(args),dtype=np.uint8).reshape(-1,h,w).astype(np.float32)


def settle(root,plan,edl):
    # The server logs a crossing before the destination chunks reach the client.
    # Inspect the central field, excluding notifications, and cut into loaded motion.
    for shot in edl:
        if shot.get('reverse') or not shot['key'].startswith('travel_'):
            continue
        video=frames(root/'raw.mkv',plan['portrait'],shot['start'],shot['frames']/25,fps=10)
        h,w=video.shape[1:]
        spread=video[:,h//4:3*h//4,w//8:7*w//8].std(axis=(1,2))
        bad=np.flatnonzero(spread<10)
        if len(bad):
            skip=int(np.ceil((bad[-1]+2)*2.5))
            shot['start']=round(shot['start']+skip/25,3)
            shot['frames']-=skip
        if shot['frames']<20:
            raise ValueError('Chunks did not load before '+shot['key']+' ended')


def longest(mask):
    return max([0]+[len(list(group)) for value,group in itertools.groupby(mask) if value])


def verify(movie,short,expected):
    streams=json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-of','json',movie]))['streams']
    v,a=[next(s for s in streams if s['codec_type']==kind) for kind in ('video','audio')]
    if ((v['width'],v['height'])!=((1080,1920) if short else (1920,1080))
        or v['codec_name']!='h264' or a['codec_name']!='aac' or v['avg_frame_rate']!='25/1'
        or abs(float(a['duration'])-float(v['duration']))>.1 or int(v['nb_frames'])!=expected):
        raise ValueError('Missing or mismatched master stream')
    pixels=frames(movie,short)
    if abs(len(pixels)-expected/5)>1:
        raise ValueError('Truncated decode')
    low=longest(pixels.std(axis=(1,2))<6)
    held=np.abs(np.diff(pixels,axis=0)).mean(axis=(1,2))<.15
    still=longest(held)
    if low>=2 or still>=9:
        if still>=9:
            start=int(np.argmax(np.convolve(held.astype(int),np.ones(still,dtype=int),'valid')))
            print(f'Inspect motion between {start/5:.1f} and {(start+still)/5:.1f} seconds',flush=True)
        raise ValueError(f'Blank or frozen picture ({low/5}s low contrast, {still/5}s still)')
    samples=np.frombuffer(sp.check_output(['ffmpeg','-v','error','-xerror','-i',movie,'-map','0:a:0',
        '-ar','24000','-ac','1','-f','f32le','-']),np.float32)
    rms=float(np.mean(samples**2)**.5)
    if not .005<rms<.4:
        raise ValueError('Silent or excessive audio')
    return dict(frames=expected,duration=expected/25,checked_frames=len(pixels),max_still_seconds=still/5,
                low_contrast_seconds=low/5,mono_rms_db=round(20*np.log10(rms),1))


if __name__=='__main__':
    import sys
    movie,cuts=map(Path,sys.argv[1:3])
    print(verify(movie,'--short' in sys.argv,sum(x['frames'] for x in json.loads(cuts.read_text()))))
