"""Build a spoken lesson and subtitle cues from the final tutorial timeline."""
from itertools import groupby
import re
import subprocess
import tempfile
from pathlib import Path


def sentences(edit):
    seen=set()
    for chapter,group in groupby(edit,key=lambda s:s.get('chapter') if 'first' in s else None):
        shots=list(group)
        if chapter is None or chapter in seen:continue
        seen.add(chapter)
        start=round(shots[0]['at']*25)
        end=round(shots[-1]['at']*25)+shots[-1]['frames']
        guide=' '.join(shots[0]['guide'].split())
        if not guide:continue
        yield start,end,guide


def cues(doc,edit):
    """Use complete instructions. Fall back to a measured tip in short scenes."""
    for start,end,guide in sentences(edit):
        if end-start<25:continue
        text=guide
        if len(text.split())>(end-start)/10:
            text=re.split(r'(?<=[.!?]) ',text)[0]
        if len(text.split())>(end-start)/9:
            work=[s for s in edit if 'first' in s and start<=round(s['at']*25)<end]
            actions=doc['clicks'][work[0]['first']-1:work[-1]['last']]
            size=[max(v)-min(v)+1 for v in zip(*(c['place'] for c in actions))]
            if all(c['item']=='dig' for c in actions):
                text=f'Dig {size[1]} layers.'
            elif size[1]>max(size[0],size[2]):
                text=f'Build {size[1]} blocks high.'
            elif size[0]>1 and size[2]>1:
                text=f'This section spans {size[0]} by {size[2]} blocks.'
            elif len(actions)==1:
                text='Place one block.'
            else:
                text=f'This row spans {max(size)} blocks.'
        yield start,min(end,start+max(70,len(text.split())*13)),text


def subtitles(doc,edit):
    def clock(frame):
        minutes,s=divmod(frame//25,60)
        return f'{minutes//60:02}:{minutes%60:02}:{s:02},{frame%25*40:03}'
    return ''.join(f'{i}\n{clock(a)} --> {clock(b)}\n{text}\n\n'
                   for i,(a,b,text) in enumerate(cues(doc,edit),1))


def speak(track,rate,doc,edit):
    """Offline, generic English voice. Never cut a word to fit a shot."""
    import numpy as np
    count=0
    with tempfile.TemporaryDirectory() as folder:
        for a,b,line in cues(doc,edit):
            # Read text from a fixed local file, never interpolate plan text
            # into a command or an ffmpeg filter expression.
            words=re.sub(r'(?<=\d)\s*[×x]\s*(?=\d)',' by ',line)
            Path(folder,'line.txt').write_text(words)
            audio=subprocess.check_output(['ffmpeg','-nostdin','-v','error','-f','lavfi',
                '-i','flite=textfile=line.txt:voice=slt','-ar',str(rate),'-ac','1','-f','f32le','-'],cwd=folder)
            voice=np.frombuffer(audio,dtype='<f4')
            room=(b-a)*rate//25
            if not len(voice) or len(voice)>room*1.25:continue
            if len(voice)>room:
                voice=np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-f','f32le',
                    '-ar',str(rate),'-ac','1','-i','pipe:0','-af',f'atempo={len(voice)/room*1.02}',
                    '-f','f32le','-'],input=audio),dtype='<f4')
            if len(voice)>room:continue
            i=a*rate//25
            section=track[i:i+len(voice)]
            section*=.4
            section+=voice[:,None]*(.55/max(.05,float(np.abs(voice).max())))
            count+=1
    if not count:raise ValueError('No narration fits. Give a tutorial step more time or shorten its guide.')
