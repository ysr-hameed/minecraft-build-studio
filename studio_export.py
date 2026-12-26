"""Verify one finished project and atomically replace only this studio's latest ZIP."""
from pathlib import Path
import json, subprocess, tempfile, zipfile, sys, re
def verify(p, portrait):
    info=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(p)]))
    v=next(s for s in info['streams'] if s['codec_type']=='video')
    w,h=v['width'],v['height']
    duration=float(info['format']['duration'])
    if duration<=0 or (w*16!=h*9 if portrait else w*9!=h*16) or not any(s['codec_type']=='audio' for s in info['streams']):
        raise ValueError(f'Check format, audio and duration of {p}')
    subprocess.run(['ffmpeg','-v','error','-xerror','-i',str(p),'-f','null','-'],check=True)
    print(p.name,w,h,round(duration,3),flush=True)
    return duration

def package(folder):
    if (folder/'.reference-only').exists():
        if sys.argv[2:]!=['--reference-test']: sys.exit('Reference output refused.')
    else:
        from capture_check import pair
        pair(folder)
    short=verify(folder/'Short.mp4',True)
    long=verify(folder/'Tutorial.mp4',False)
    if long<=short: raise ValueError('Expected a detailed longer tutorial')
    chapters=(folder/'Chapters.txt').read_text()
    stamps=[int(m)*60+int(s) for m,s in re.findall(r'^(\d+):([0-5]\d)\s+',chapters,re.M)]
    if len(stamps)<2 or stamps!=sorted(set(stamps)) or stamps[0]!=0 or stamps[-1]>=long:
        raise ValueError('Check chapter times (MM:SS)')
    copy=(folder/'Publishing.txt').read_text().upper()
    for name in ('YOUTUBE SHORTS','INSTAGRAM REELS','YOUTUBE TUTORIAL'):
        if name not in copy: raise ValueError('Missing '+name)
    plans=sorted((folder/'Blueprints').glob('*.png'))
    if not plans: raise ValueError('Missing blueprint images')
    files=[folder/name for name in ['Short.mp4','Tutorial.mp4','Chapters.txt','Publishing.txt','Steps.txt','Blocks.csv','Materials.csv']]+plans
    if any(not p.is_file() or not p.stat().st_size or folder.resolve() not in p.resolve().parents for p in files):
        raise ValueError('Missing, external or empty project file')
    dest=Path('exports')
    dest.mkdir(exist_ok=True)
    target=dest/('Reference-Test.zip' if (folder/'.reference-only').exists() else 'Latest.zip')
    marker=b'Minecraft Build Studio v1'
    if target.exists():
        with zipfile.ZipFile(target) as old:
            if old.comment!=marker: raise ValueError('Unmanaged Latest.zip, refusing overwrite')
    with tempfile.TemporaryDirectory(dir=dest) as tmp:
        temp=Path(tmp)/target.name
        with zipfile.ZipFile(temp,'w') as z:
            z.comment=marker
            for p in files:z.write(p,p.relative_to(folder))
        with zipfile.ZipFile(temp) as z:
            if z.testzip() is not None: raise ValueError('ZIP integrity failed')
        temp.replace(target)
    print(target)

if __name__=='__main__':
    if len(sys.argv)!=2 and sys.argv[2:]!=['--reference-test']: sys.exit('Usage: python3 studio_export.py FINISHED_PROJECT_FOLDER')
    package(Path(sys.argv[1]))
