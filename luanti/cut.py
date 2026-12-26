"""Synchronize shots against actual scene changes, then cut the recorded game window."""
import sys,subprocess,json,math,tempfile,shutil
from pathlib import Path
import numpy as np
HERE=Path(__file__).parent.resolve()
FPS=25
def sections(world,partial=False):
    zero=float((world/'zero').read_text())
    data=json.loads((world/'shot.json').read_text())['shots']
    actions=json.loads((world/'take.json').read_bytes())['clicks']
    count=json.loads((world/'shot.json').read_text()).get('preroll',0)
    for line in (world/'timeline.log').read_text().splitlines():
        t,event,*n=line.split()
        if not n:continue
        when=int(t)/1e6-zero
        i=int(n[0])
        if event=='BLOCK':
            count+=1
            assert count==i
            shot['events'].append((when,actions[i-1]['item']))
        elif event=='SHOT':
            shot=data[i-1];shot.update(start=when,events=[],index=i)
        elif event=='END':shot['end']=when
    if not partial:assert count==len(actions)
    data=[s for s in data if 'end' in s]
    stream=subprocess.check_output(['ffmpeg','-v','fatal','-threads','3','-i',world/'raw.mkv','-vf','scale=96:54:flags=fast_bilinear,format=gray','-f','rawvideo','-'])
    frames=np.frombuffer(stream,dtype=np.uint8).reshape((-1,54,96)).astype(np.int16)
    diff=np.r_[0,np.abs(np.diff(frames,axis=0)).mean(axis=(1,2))]
    # The client can render a position change before the new camera angle.
    # Measure both transitions from the image instead of assuming a fixed lag.
    starts=[max(0,data[0]['start']+.06)]
    stops=[]
    for prev,s in zip(data,data[1:]):
        lo=max(int((starts[-1]+.18)*FPS),int((prev['end']-.14)*FPS))
        hi=min(len(diff),int(min(s['start']+2.95,s['end']+.84)*FPS))
        changes=np.where(diff[lo:hi]>22)[0]+lo
        if len(changes):
            changes=changes[changes<=changes[0]+int(1.45*FPS)]
            leave,enter=changes[0]/FPS,changes[-1]/FPS
        else:
            leave,enter=prev['end'],s['start']+.12
        stops.append(leave-.08)
        starts.append(enter+.08)
    stops.append(min(len(diff)/FPS-.08,data[-1]['end']+.5))
    for i,s in enumerate(data):
        s['src_start']=float(starts[i])
        s['src_end']=float(stops[i])
        if s['src_end']-s['src_start']<.16:
            s['src_start']=s['start']+.02;s['src_end']=s['end']-.02
        print(s['index'],round(s['src_start'],2),round(s['src_end'],2),flush=True)
    return data
def movie(world):
    data=sections(world)
    if (world/'retake/shot.json').exists():
        for replacement in sections(world/'retake',True):
            ix=next(i for i,x in enumerate(data) if x.get('first')==replacement.get('first') and x.get('last')==replacement.get('last') and ('first' in replacement or x['eye']==replacement['eye']))
            replacement.update(index=ix+1,alternate=True)
            data[ix]=replacement
    main=[s for s in data if 'first' in s]
    end=[s for s in data if 'hero' in s]
    ordered=[end[-1]]+main+end[:-1]
    end[0]['weight']=2.6
    end[-1]['weight']=2.15
    if len(end)>2:end[1]['weight']=3.2
    duration=min(60,round(sum(s['src_end']-s['src_start'] for s in ordered)))
    total=sum(s['weight'] for s in ordered)
    accum=0;elapsed=0;events=[]
    for s in ordered:
        accum+=s['weight']
        frames=round(accum*FPS*duration/total)-elapsed
        s['frames']=frames;s['at']=elapsed/FPS
        elapsed+=frames
        for t,item in s.pop('events'):
            offset=(t-s['start'])/max(.01,s['end']-s['start'])
            events.append((s['at']+max(0,min(1,offset))*frames/FPS,item))
    (world/'edit.json').write_text(json.dumps(ordered,indent=1))
    with tempfile.TemporaryDirectory() as tmp:
        title=json.loads((world/"take.json").read_text())["title"]
        args=['ffmpeg','-v','error','-nostdin','-y','-f','rawvideo','-pix_fmt','yuv420p','-s','1280x720','-framerate',str(FPS),'-i','pipe:0','-map','0:v','-an','-vf','eq=gamma=1.13:saturation=1.045:contrast=1.03','-c:v','libx264','-preset','veryfast','-crf','17','-threads','4','-c:a','aac','-b:a','192k','-movflags','+faststart','-t',str(duration),'-metadata','title='+title+' | Luanti • Minetest Game','-metadata','comment=Scripted gameplay capture. Minetest Game media by Perttu Ahola, MirceaKitsune, Jordach, and Minetest Game contributors. https://github.com/luanti-org/minetest_game | https://creativecommons.org/licenses/by-sa/3.0/ | Juniper build recorder.',world/'Movie.mp4']
        with subprocess.Popen(args,stdin=subprocess.PIPE) as encode:
            for s in ordered:
                src=world/'retake/raw.mkv' if s.get('alternate') else world/'raw.mkv'
                n=s['frames'];span=s['src_end']-s['src_start']
                vf=f'setpts=(PTS-STARTPTS)*{n/(FPS*span):.7f},fps={FPS},tpad=stop_mode=clone:stop_duration=0.4'
                cmd=['ffmpeg','-v','error','-nostdin','-threads','2','-ss',str(s['src_start']),'-t',str(span),'-i',src,'-vf',vf,'-frames:v',str(n),'-pix_fmt','yuv420p','-f','rawvideo','pipe:1']
                subprocess.run(cmd,stdout=encode.stdin,check=True)
            encode.stdin.close()
            if encode.wait():raise RuntimeError('Movie export failed')
        meta=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-of','json',world/'Movie.mp4']))
        assert int(meta['streams'][0]['nb_frames'])==FPS*duration
        print(world/'Movie.mp4')
if __name__=='__main__':movie(Path(sys.argv[1]))
