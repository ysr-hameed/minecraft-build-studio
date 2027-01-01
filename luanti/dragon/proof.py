"""Sample the delivered edits at real frame indices for a lightweight review download."""
import json
import subprocess
import sys
from pathlib import Path


def select_samples(index):
    # FFmpeg limits expression depth. Keep long, multi-lesson reviews balanced.
    terms=[f'eq(n,{n})' for n in index]
    while len(terms)>1:
        terms=['('+'+'.join(terms[i:i+8])+')' for i in range(0,len(terms),8)]
    return terms[0]


def sample(folder,dest):
    cuts=json.loads((folder/'cuts.json').read_text())
    short=(folder/'Short.mp4').exists()
    movie='Short.mp4' if short else 'Tutorial.mp4'
    dest.mkdir(exist_ok=True,parents=True)
    at=0
    index={}
    for cut in cuts:
        n=cut['frames']
        if not cut.get('page') or cut['key']=='materials' or cut['n']==1:
            fractions=(.1,.57,.92) if cut.get('hits') else (.5,)
            for f in fractions:
                index[at+int(n*f)]=cut['key']
        at+=n
    select=select_samples(index)
    size='270:480' if short else '768:432'
    subprocess.run(['ffmpeg','-v','error','-xerror','-nostdin','-threads','2','-i',folder/movie,
                    '-filter_threads','1','-vf',f"select='{select}',scale={size}:flags=area",
                    '-fps_mode','vfr','-q:v','3',dest/'frame-%03d.jpg'],check=True)
    if len(list(dest.glob('frame-*.jpg')))!=len(index):raise ValueError('Incomplete review samples')
    (dest/'index.json').write_text(json.dumps(index))
    (dest/'quality.json').write_bytes((folder/'quality.json').read_bytes())


if __name__=='__main__':sample(*map(Path,sys.argv[1:]))
