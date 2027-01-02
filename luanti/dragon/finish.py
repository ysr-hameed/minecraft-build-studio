"""Create a verified, local preview. No release actions exist here."""
import os,sys,subprocess as sp,json,math,tempfile
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from editorial import inspect,edits
from graphics import card, cue_track
from sound import soundtrack
from quality import settle,verify
import audience

def ff(*args):
    sp.run(['ffmpeg','-loglevel','error','-nostdin','-y',*map(str,args)],check=True)

def chapters(tmp,plan,edl):
    meta=[';FFMETADATA1','artist=BlockSaaz','title='+plan['title'],
        'comment=Original creative-mode build recorded in Luanti with Mineclonia. https://mineclonia.net']
    if 'recording' in plan:
        from delivery import marker
        meta[-1]+=' '+marker(plan['recording'])
    at=0
    for i,cut in enumerate(edl):
        if not i or (cut['key'] in ('plot','materials') and cut.get('number',1)==1) or (cut['n'] and cut['n']!=edl[i-1]['n']) or cut['key'] in ('ignite','travel_nether') or i==len(edl)-1 or 'gallery' in plan:
            if i:meta.insert(-1,'END='+str(at))
            name=('Reference · ' if cut['key']=='prepare' else '')+(cut['title'] or dict(ignite='Ignition',travel_nether='Nether and back',finish='Final reveal')[cut['key']])
            meta+=['[CHAPTER]','TIMEBASE=1/25','START='+str(at),'title='+name]
        at+=cut['frames']
    meta.insert(-1,'END='+str(at))
    (tmp/'chapters').write_text('\n'.join(meta)+'\n')

def framing(shot,short):
    # Mineclonia awards use a separate notification layer even with HUD off.
    # Keep ignition and arrival below the banner, preserving the aspect ratio.
    if shot.get('speed',1)>1:
        return f"setpts=(PTS-STARTPTS)/{shot['speed']:.8f},fps=25,"
    if shot['key'] in ('ignite','travel_nether'):
        return ('crop=900:1600:90:320,scale=1080:1920:flags=lanczos,' if short else
                'crop=1408:792:256:288,scale=1920:1080:flags=lanczos,')
    if shot.get('reverse'):
        return f"trim=end_frame={shot['frames']},reverse,"
    return ''

def chunks(edl, limit=750):
    """Partition long real-time lessons at cue boundaries. Keep the master EDL intact."""
    for shot in edl:
        cues=shot.get('cues')
        if not cues or shot.get('speed',1)!=1 or shot['frames']<=limit:
            yield shot
            continue
        first=0
        for end in range(1,len(cues)+1):
            start=cues[first]['frame']
            stop=shot['frames'] if end==len(cues) else cues[end]['frame']
            if end<len(cues) and (stop-start<limit or shot['frames']-stop<125):
                continue
            yield dict(shot,start=round(shot['start']+start/25,3),frames=stop-start,
                       cues=[dict(c,lesson_frame=c['frame'],frame=c['frame']-start)
                             for c in cues[first:end]])
            first=end


def blank_ranges(pixels):
    """Find empty loading frames, never discard low-motion but visible gameplay."""
    import itertools
    flags=pixels.std(axis=(1,2))<6
    ranges=[]
    start=0
    for blank,group in itertools.groupby(flags):
        end=start+sum(1 for _ in group)
        if blank:
            ranges.append((start,end))
        start=end
    return ranges


def render(root,dest):
    plan,ranges,db=inspect(root)
    short=plan.get('portrait',False)
    if 'gallery' in plan:plan.update(title='BlockSaaz studio tour',seed=0)
    edl=edits(plan,ranges,short)
    settle(root,plan,edl)
    dest=dest.resolve()
    dest.parent.mkdir(exist_ok=True,parents=True)
    with tempfile.TemporaryDirectory(dir=root) as tmp:
        tmp=Path(tmp).resolve()
        def segment(pair):
            idx,shot=pair
            png=tmp/f'{idx}.png'
            # Daily footage has no full-screen overlay except on reading pages.
            clear=(short or plan.get('continuous')) and not shot.get('page')
            if not clear:
                card(shot,plan,short,png,db)
            d=shot['frames']/25
            inputs=['-threads',2,'-ss',shot.get('start',0),'-i',root/'raw.mkv'] + ([] if clear else ['-i',png])
            if shot.get('page'):
                # Generate a timed reading bar below the static grid. Leave
                # the page fully visible on every frame for pausing.
                inputs=['-i',png]
                filters=(f"[0:v]loop=loop=-1:size=1:start=0,setpts=N/(25*TB),format=yuv420p[v];"
                         "color=c=0xd6b789:s=1920x64:r=25[bar];"
                         f"[v][bar]overlay=x='-W+W*t/{d}':y=H-h,setsar=1,format=yuv420p")
            else:
                filters=("[0:v]"+framing(shot,short)+"setpts=PTS-STARTPTS,setsar=1,eq=contrast=1.045:saturation=1.035:gamma=1.045,unsharp=3:3:.18:3:3:0,pad=ceil(iw/2)*2:ceil(ih/2)*2[v];"
                    "[1:v]format=rgba[g];[v][g]overlay=x='-22*pow(max(0,1-t/0.28),3)':y=0:format=auto,format=yuv420p")
                if clear:
                    filters=filters.split('[v];',1)[0]+',format=yuv420p'
                if shot.get('cues'):
                    inputs+=['-f','concat','-safe','0','-i',cue_track(shot,tmp,idx)]
                    # Keep the back row of the starter foundation clear.
                    top=836 if shot['n']<=2 and plan['kind']=='chalet' else 42
                    filters+=f"[base];[base][{1 if clear else 2}:v]overlay=x=46:y={top}:repeatlast=1,format=yuv420p"
            def encode_clip(chain,count):
                ff(*inputs,'-filter_complex_threads',1,'-filter_complex',chain,
                   '-frames:v',count,'-c:v','libx264','-preset','veryfast','-threads',2,'-crf',18,'-r',25,'-an',tmp/f'{idx}.mp4')
            encode_clip(filters,shot['frames'])
            if short and plan.get('continuous'):
                from quality import frames as decode
                samples=decode(tmp/f'{idx}.mp4',True,fps=25)
                if len(samples)!=shot['frames']:
                    raise ValueError('Incomplete portrait clip '+shot['key'])
                gaps=blank_ranges(samples)
                if gaps:
                    removed=sum(b-a for a,b in gaps)
                    keep=shot['frames']-removed
                    if keep<14 or removed>min(25,shot['frames']*.35):
                        raise ValueError('Unusable portrait view '+shot['key']+' '+str(gaps))
                    print('Cut empty frames from',shot['key'],gaps,flush=True)
                    # Encode again from raw gameplay, never from the compressed preview.
                    expr='+'.join(f'between(n,{a},{b-1})' for a,b in gaps)
                    encode_clip(filters+f",select='not({expr})',setpts=N/(25*TB)",keep)
                    def retime(t):
                        frame=t*25
                        elapsed=sum(max(0,min(frame,b)-a) for a,b in gaps)
                        return round(min(keep-1,frame-elapsed)/25,3)
                    if 'hits' in shot:
                        shot['hits']=[retime(t) for t in shot['hits']]
                    shot.update(frames=keep,removed_blank_frames=gaps)
            return f"file '{idx}.mp4'\n"
        pieces=list(chunks(edl))
        if sum(s['frames'] for s in pieces)!=sum(s['frames'] for s in edl):
            raise ValueError('Chunk frame count mismatch')
        def encode(pair):
            try:
                return segment(pair)
            except sp.CalledProcessError:
                print('Retrying only failed clip',pair[0],flush=True)
                return segment(pair)
        # Start expensive pieces first and concatenate in original timeline order.
        order=sorted(enumerate(pieces),key=lambda p:-p[1]['frames'])
        workers=max(1,min(4,len(os.sched_getaffinity(0))//2)) if hasattr(os,'sched_getaffinity') else 2
        print('Encoding',len(pieces),'clips with',workers,'workers',flush=True)
        with ThreadPoolExecutor(max_workers=workers) as pool:
            results={idx:pool.submit(encode,(idx,shot)) for idx,shot in order}
            cuts=[results[i].result() for i in range(len(pieces))]
        (tmp/'list').write_text(''.join(cuts))
        (root/'cuts.json').write_text(json.dumps(edl,indent=1))
        soundtrack(tmp/'track.wav',plan,edl,short)
        # Native chapter navigation for viewers who want to repeat a construction step.
        chapters(tmp,plan,edl)
        ff('-f','concat','-safe',0,'-i',tmp/'list','-i',tmp/'track.wav','-f','ffmetadata','-i',tmp/'chapters','-map_metadata','2','-map_chapters','-1' if short else '2','-map','0:v','-map','1:a','-c:v','copy','-c:a','aac','-b:a','192k','-movflags','+faststart',dest)
    frames=sum(r['frames'] for r in edl)
    report=verify(dest,short,frames)
    (root/'quality.json').write_text(json.dumps(report,indent=2))
    if 'gallery' not in plan:audience.save(root,plan,db,edl)
    print(dest,report,flush=True)
if __name__=='__main__':render(Path(sys.argv[1]).resolve(),Path(sys.argv[2]))
