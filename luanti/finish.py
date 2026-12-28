"""Generate measured teaching materials and publish the correct layout."""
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
        if doc["direction"].get("mode")=="adaptive":from fieldguide import guide
        else:from lessons import guide
        from supplies import cards
        guide(doc,[s for s in edit if 'page' not in s and 'plate' not in s],root/'Guide')
        cards(doc,edit,root/'Guide')
        from plates import render
        render(doc,edit,root/'Guide')
        from architecture import export
        export(doc,root/'Guide')
        import handbook
        handbook.export(doc,edit,root/'Guide')
        sp.run(['ffmpeg','-v','error','-nostdin','-y','-i',movie.resolve(),
                '-f','concat','-i','Handbook.ffconcat','-filter_complex',
                '[0:v][1:v]overlay=eof_action=pass:repeatlast=1[out]','-map','[out]','-map','0:a',
                '-map_metadata','0','-c:v','libx264',
                '-preset','veryfast','-threads','4','-crf','18','-c:a','copy','-movflags','+faststart',target.resolve()],cwd=root/'Guide',check=True)
    else:
        shutil.copyfile(movie,target)
    info=json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',target]))
    streams=info['streams']
    tags=info['format']['tags']
    if 'Juniper Build Studio'==tags.get('artist'):
        assert 'Luanti' in tags['description'] and 'Scripted' in tags['comment']
    v=streams[0]
    assert v['codec_name']=='h264' and v['avg_frame_rate']=='25/1'
    from record import DIMENSIONS
    assert (v['width'],v['height'])==DIMENSIONS
    assert int(v['nb_frames'])==sum(s['frames'] for s in edit)
    assert any(s['codec_type']=='audio' and s['channels']==2 for s in streams)
    import numpy as np
    raw=sp.check_output(['ffmpeg','-v','error','-xerror','-i',target,'-vf','scale=96:54,format=gray','-f','rawvideo','-'])
    frames=np.frombuffer(raw,dtype=np.uint8).reshape(-1,54,96)
    assert len(frames)==int(v['nb_frames']) and frames.mean(axis=(1,2)).min()>5, 'Blank frame or incomplete decode'
    same=np.flatnonzero(np.diff(np.r_[False,(frames[1:]==frames[:-1]).all(axis=(1,2)),False])).reshape(-1,2)
    longest=max([int(b-a) for a,b in same]+[0])
    print(len(frames),'verified frames. Longest static run in downsample:',longest)
    assert longest<35,'Stalled video'
    sp.run(['ffmpeg','-v','error','-xerror','-i',target,'-map','0:a','-f','null','-'],check=True)
    from delivery import sign_export,digest
    # Hash decoded frames, so changing metadata cannot disguise the same edit.
    sign_export(root,doc,target,tags,digest(raw))
    if not portrait:
        from thumbnail import generate
        generate(movie, doc, edit, root)
        mods=Path(__file__).resolve().parent/'.runtime/games/minetest_game/mods'
        folder=root/'Guide'/'Licenses'
        folder.mkdir(parents=True,exist_ok=True)
        for file in sorted(mods.glob('*/license.txt')):
            shutil.copyfile(file,folder/(file.parent.name+'.txt'))

if __name__=='__main__':finish(sys.argv[1])
