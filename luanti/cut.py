"""Synchronize shots against actual scene changes, then cut the recorded game window."""
import os,sys,subprocess,json,math,tempfile,shutil
from pathlib import Path
import numpy as np
HERE=Path(__file__).parent.resolve()
FPS=25
from record import PORTRAIT, SIZE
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
            shot['events'].append((when,actions[i-1]))
        elif event=='SHOT':
            shot=data[i-1];shot.update(start=when,events=[],index=i)
        elif event=='END':shot['end']=when
    if not partial:assert count==len(actions)
    data=[s for s in data if 'end' in s]
    stream=subprocess.check_output(['ffmpeg','-v','fatal','-threads','3','-i',world/'raw.mkv','-vf','scale=96:54:flags=fast_bilinear,format=gray','-f','rawvideo','-'])
    frames=np.frombuffer(stream,dtype=np.uint8).reshape((-1,54,96)).astype(np.int16)
    if json.loads((world/'shot.json').read_text()).get("grounded"):
        # The client renders opaque slates between camera moves. Extract only
        # contiguous picture intervals, so host rendering lag cannot leak a cut.
        lit=frames.mean(axis=(1,2))>5
        runs=np.flatnonzero(np.diff(np.r_[False,lit,False])).reshape(-1,2)
        runs=[(a,b) for a,b in runs if b-a>=FPS*.6 and b/FPS>data[0]['start']]
        if len(runs)!=len(data):
            raise RuntimeError(f"Expected {len(data)} takes, measured {runs}")
        for i,(shot,(a,b)) in enumerate(zip(data,runs)):
            shot['src_start']=float((a+2)/FPS if i else max(a/FPS+.08,shot['start']+.08))
            shot['src_end']=float((b-2)/FPS)
            assert shot['src_end']>shot['src_start']+.4,shot['label']
            print(shot['label'],round(shot['src_start'],2),round(shot['src_end'],2))
        return data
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
def movie(world,data=None):
    if data is None:data=sections(world)
    if (world/'retake/shot.json').exists():
        for replacement in sections(world/'retake',True):
            ix=next(i for i,x in enumerate(data) if x.get('first')==replacement.get('first') and x.get('last')==replacement.get('last') and ('first' in replacement or x['eye']==replacement['eye']))
            replacement.update(index=ix+1,alternate=True)
            data[ix]=replacement
    main=[s for s in data if 'first' in s]
    end=[s for s in data if 'hero' in s]
    ordered=[end[-1]]+main+end[:-1]
    directed='label' in end[-1]
    adaptive=json.loads((world/'shot.json').read_text()).get('mode')=='adaptive'
    if adaptive:
        from route import edit
        ordered=edit(data,PORTRAIT)
    elif directed:
        from direction import select
        ordered=select(data,PORTRAIT)
    if not directed:
        end[0]['weight']=2.6
        end[-1]['weight']=2.15
        if len(end)>2:end[1]['weight']=3.2
    duration=(56 if PORTRAIT else 184) if directed and len(main)>30 else min(60,round(sum(s['src_end']-s['src_start'] for s in ordered)))
    total=sum(s['weight'] for s in ordered)
    if adaptive:duration=round(total)
    if not PORTRAIT and directed:
        from supplies import pages
        cards=pages(json.loads((world/'take.json').read_text()))
        # Insert before construction so every subsequent timestamp includes the list.
        # Use a separate copy without placement audio for each supply screen.
        for page in range(len(cards)):
            ordered.insert(1+page,dict(ordered[0],index=-page-1,page=page,events=[],
                                       label='Build list',weight=6*total/duration))
        duration+=6*len(cards)
        from plates import insert
        duration=insert(ordered,duration)
        # Leave room under the 15-minute unverified channel limit. Keep every card and action.
        if json.loads((world/'take.json').read_text()).get('daily'):duration=min(duration,890)
    def hold(s):return 5 if 'plate' in s else 6 if 'page' in s else 0
    total=sum(s['weight'] for s in ordered if not hold(s))
    picture=duration-sum(map(hold,ordered))
    accum=0;elapsed=0;fixed=0;events=[];steps=[]
    for s in ordered:
        if hold(s):
            frames=hold(s)*FPS
            fixed+=frames
        else:
            accum+=s['weight']
            frames=round(accum*FPS*picture/total)+fixed-elapsed
        s['frames']=frames;s['at']=elapsed/FPS
        elapsed+=frames
        distance=0; previous=None
        for t,action in s.pop('events'):
            offset=(t-s['start'])/max(.01,s['end']-s['start'])
            moment=s['at']+max(0,min(1,offset))*frames/FPS
            events.append((moment,action['item'],action['place'][0]))
            foot=action.get('stride')
            if action.get('flight') or action.get('approach'):
                distance=0
            elif foot and previous:
                distance+=math.dist(previous,foot)
                if distance>=1.28:
                    steps.append((moment,'grass' if foot[1]<0 else 'wood' if foot[1]<1 else 'hard',foot[0]))
                    distance-=1.28
            previous=foot
    assert elapsed==duration*FPS and all(0<=e[0]<duration for e in events+steps)
    (world/'edit.json').write_text(json.dumps(ordered,indent=1))
    with tempfile.TemporaryDirectory() as tmp:
        from audio_mix import mix
        fx=Path(tmp)/'effects.wav'
        from media import attribution
        doc=json.loads((world/"take.json").read_text())
        mix(events,steps,duration,fx,doc=doc,edit=None if PORTRAIT else ordered)
        title=doc['title']
        preset,crf,rate,buffer=('medium','16','14M','28M') if PORTRAIT else ('veryfast','19','2600k','5500k')
        args=['ffmpeg','-v','error','-nostdin','-y','-f','rawvideo','-pix_fmt','yuv420p','-s',SIZE,'-framerate',str(FPS),'-i','pipe:0','-i',fx,'-map','0:v','-map','1:a','-vf','eq=gamma=1.13:saturation=1.045:contrast=1.03','-c:v','libx264','-preset',preset,'-crf',crf,'-maxrate',rate,'-bufsize',buffer,'-threads','4','-c:a','aac','-b:a','192k','-movflags','+faststart','-t',str(duration),'-metadata','title='+title+' | Luanti • Minetest Game','-metadata','comment=Scripted gameplay capture. Minetest Game media by Perttu Ahola, MirceaKitsune, Jordach, and Minetest Game contributors. https://github.com/luanti-org/minetest_game | https://creativecommons.org/licenses/by-sa/3.0/ | Juniper build recorder.',world/'Movie.mp4']
        if 'recording' in doc:
            from delivery import marker
            comment=next(i for i,v in enumerate(args) if str(v).startswith('comment='))
            args[comment]+=' '+marker(doc['recording'])
        kind='Build timelapse' if PORTRAIT else 'Step-by-step tutorial'
        args[args.index('-metadata')+1]='title='+title+' | '+kind
        args[-1:-1]=['-metadata','artist=Juniper Build Studio',
                     '-metadata','genre=Voxel building',
                     '-metadata','description='+attribution(doc,not PORTRAIT)]
        with subprocess.Popen(args,stdin=subprocess.PIPE) as encode:
            for s in ordered:
                src=world/'retake/raw.mkv' if s.get('alternate') else world/'raw.mkv'
                if 'part' in s:src=world/str(s['part'])/'raw.mkv'
                n=s['frames'];span=s['src_end']-s['src_start']
                vf=f'setpts=(PTS-STARTPTS)*{n/(FPS*span):.7f},fps={FPS},tpad=stop_mode=clone:stop_duration=0.4'
                if 'page' in s or 'plate' in s:
                    vf+=',eq=brightness=-0.13:saturation=0.6'
                cmd=['ffmpeg','-v','error','-nostdin','-threads','2','-ss',str(s['src_start']),'-t',str(span),'-i',src,'-vf',vf,'-frames:v',str(n),'-pix_fmt','yuv420p','-f','rawvideo','pipe:1']
                subprocess.run(cmd,stdout=encode.stdin,check=True)
            encode.stdin.close()
            if encode.wait():raise RuntimeError('Movie export failed')
        meta=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-of','json',world/'Movie.mp4']))
        assert int(meta['streams'][0]['nb_frames'])==FPS*duration
        print(world/'Movie.mp4')
if __name__=='__main__':movie(Path(sys.argv[1]))
