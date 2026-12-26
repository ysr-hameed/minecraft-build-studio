"""Generate measured Solstice teaching materials and publish the correct layout."""
from pathlib import Path
import subprocess as sp
import json,os,shutil,sys

def finish(folder):
    root=Path(folder)
    world=root/'World'
    movie=world/'Movie.mp4'
    doc=json.loads((world/'take.json').read_text())
    edit=json.loads((world/'edit.json').read_text())
    portrait=os.getenv('JUNIPER_LAYOUT')=='portrait'
    timeline=(world/'timeline.log').read_text().splitlines()
    events=[line.split() for line in timeline]
    assert events[-1][1]=='DONE'
    assert [int(r[2]) for r in events if r[1]=='BLOCK']==list(range(1,len(doc['clicks'])+1))
    target=root/('Short.mp4' if portrait else 'Tutorial.mp4')
    if not portrait and doc.get('direction',{}).get('grounded'):
        from lessons import guide
        guide(doc,edit,root/'Guide')
        sp.run(['ffmpeg','-v','error','-nostdin','-y','-i',movie.resolve(),'-vf','ass=Guide.ass','-c:v','libx264',
                '-preset','veryfast','-threads','4','-crf','18','-c:a','copy','-movflags','+faststart',target.resolve()],cwd=root/'Guide',check=True)
    else:
        shutil.copyfile(movie,target)
    streams=json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-of','json',target]))['streams']
    v=streams[0]
    assert (v['width'],v['height'])==((720,1280) if portrait else (1280,720))
    assert int(v['nb_frames'])==sum(s['frames'] for s in edit)
    assert any(s['codec_type']=='audio' and s['channels']==2 for s in streams)
    sp.run(['ffmpeg','-v','error','-xerror','-i',target,'-f','null','-'],check=True)

if __name__=='__main__':finish(sys.argv[1])
