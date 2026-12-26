"""Render the included, pre-cut real Minecraft forest hut footage."""
import json, subprocess as sp, wave, tempfile
from pathlib import Path
import numpy as np
root=Path(__file__).resolve().parent
data=json.loads((root/'shots.json').read_text())
widths=[w for start,n,w in data['shots'] for _ in range(n)]
rnd=np.random.default_rng(73)
mix=np.zeros(len(widths)*2000)
def add(start,sound):
    end=min(len(mix),start+len(sound))
    if end>start:mix[start:end]+=sound[:end-start]
def noise(n,window):
    return np.convolve(rnd.standard_normal(n),np.ones(window)/window**.5,'same')
# Wind in the trees and synthesized impacts. No inventory graphics or soundtrack.
mix+=noise(len(mix),180)*.012
for k in data['hits']:
    t=np.arange(6000)/48000
    hz=rnd.uniform(135,280)
    fx=.31*np.sin(6.283*hz*t)*np.exp(-t*58)+.13*noise(len(t),9)*np.exp(-t*43)+.06*noise(len(t),2)*np.exp(-t*230)
    add(k*2000,fx)
    add(k*2000+3050,.12*fx)
for start,_,_ in data['shots']:
    if start>0:add(start*2000-6000,noise(12000,90)*np.hanning(12000)*.045)
mix[-24000:]*=np.linspace(1,0,24000)
with tempfile.TemporaryDirectory() as temp:
    src=Path(temp)/'take.mp4'
    src.write_bytes(b''.join(p.read_bytes() for p in sorted((root/'takes').glob('hut.part*'))))
    audio=Path(temp)/'foley.wav'
    with wave.open(str(audio),'wb') as wav:
        wav.setparams((1,2,48000,0,'NONE','none'))
        wav.writeframes((np.tanh(mix*1.55)*31000).astype('<i2').tobytes())
    dec=sp.Popen(['ffmpeg','-v','error','-i',str(src),'-f','rawvideo','-pix_fmt','rgb24','-'],stdout=sp.PIPE)
    enc=sp.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-s','720x1280','-r','24','-pix_fmt','rgb24','-i','-','-i',str(audio),'-vf','eq=gamma=1.07:saturation=1.12:contrast=1.04,unsharp=5:5:0.45:3:3:0,format=yuv420p','-threads','4','-c:v','libx264','-crf','17','-preset','veryfast','-c:a','aac','-b:a','128k','-movflags','+faststart','Forest-Hut.mp4'],stdin=sp.PIPE)
    from PIL import Image,ImageFilter
    for i,w in enumerate(widths):
        frame=np.frombuffer(dec.stdout.read(640*720*3),np.uint8).reshape(720,640,3)
        h=round(w*16/9)
        frame=frame[:,320-w//2:320+w//2]
        if h>720:
            top=round((h-720)*.54)
            extra=h-720-top
            def extend(band,n,shade):
                pic=Image.fromarray(band).resize((w,n),Image.Resampling.BILINEAR)
                mask=Image.fromarray(np.broadcast_to(np.minimum(np.arange(n)*8,255).astype('uint8')[:,None],(n,w)))
                soft=Image.composite(pic.filter(ImageFilter.GaussianBlur(17)),pic,mask)
                return (np.asarray(soft)*np.linspace(1,shade,n)[:,None,None]).astype(np.uint8)
            sky=extend(frame[:7],top,.87)[::-1]
            grass=extend(frame[-18:][::-1],extra,.60)
            frame=np.concatenate([sky,frame,grass])
        else:frame=frame[(720-h)//2:(720-h)//2+h]
        enc.stdin.write(Image.fromarray(frame).resize((720,1280),Image.Resampling.LANCZOS).tobytes())
    enc.stdin.close()
    assert enc.wait()==0 and dec.wait()==0
sp.run(['ffmpeg','-v','error','-xerror','-i','Forest-Hut.mp4','-f','null','-'],check=True)
print('Verified',len(widths),'frames')
