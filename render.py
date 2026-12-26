"""Edit a prepared take. Use python3 render.py portrait or landscape."""
from pathlib import Path
import json,sys,csv,numpy as np,subprocess as sp,random,wave,functools
from PIL import Image, ImageDraw, ImageFont
from lessons import *
from terrain import base
from collections import Counter
mode=sys.argv[1]; assert mode in ('portrait','landscape')
folder=Path(mode); short=mode=='portrait'
W,H=(720,1280) if short else (1280,720)
fps=24
reference=Path('.reference-only').exists()
if reference:
 if sys.argv[2:]!=['--reference-test']: sys.exit('Reference project. Production export refused.')
else:
 from capture_check import capture,receipt
 evidence=capture(folder)
T=np.loadtxt(folder/'timeline'); plan=np.loadtxt('plan')
source=folder/'raw.mkv';result='Short' if short else 'Tutorial'
def probe(file):
 return json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(file)]))
info=probe(source)
assert info['streams'][0]['width']==W and info['streams'][0]['height']==H
assert abs(float(info['format']['duration'])*fps-len(T))<1.1,'Raw take length mismatch'
cues=[];chapters=[];clock=0
files=[]
navy='#0A1E26';mint='#78F1CB';gray='#c5d7dd'
@functools.lru_cache(None)
def font(n):return ImageFont.truetype('DejaVuSans-Bold.ttf',n)
def text(img,x,y,txt,size,maxwidth,color='white',pos='lm',stroke=0):
 d=ImageDraw.Draw(img)
 while font(size).getlength(txt)>maxwidth and size>12:size-=1
 assert font(size).getlength(txt)<=maxwidth,txt
 d.text((x,y),txt,anchor=pos,font=font(size),fill=color,stroke_width=stroke,stroke_fill=navy)
def chapter(s):chapters.append((clock,s))
def frame(im):
 global clock
 encoder.stdin.write(im.tobytes());clock+=1
def card(head,lines,seconds):
 im=Image.new('RGB',(W,H),navy)
 text(im,65,74,title.upper(),20,1140,mint)
 text(im,64,148,head,48,1140)
 for k,v in enumerate(lines):
  y=234+k*57
  text(im,66,y,v,27,1120,gray)
 for j in range(round(fps*seconds)):
  copy=im.copy();ImageDraw.Draw(copy).rectangle((66,665,66+int(1140*j/(fps*seconds)),670),fill=mint);frame(copy)
def newfile(tag):
 global encoder
 path=folder/(tag+'.mp4');files.append(path)
 encoder=sp.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-framerate','24','-i','-','-vf','eq=gamma=1.065:contrast=1.04:saturation=1.09,format=yuv420p','-c:v','libx264','-preset','veryfast','-threads','4','-crf','17',str(path)],stdin=sp.PIPE)
def close():
 encoder.stdin.close();assert encoder.wait()==0
def clip(start,end,hook=False,lesson=None):
 assert 0<=start<end<=len(T),(start,end)
 proc=sp.Popen(['ffmpeg','-v','error','-threads','2','-ss',str(start/fps),'-i',str(source),'-frames:v',str(end-start),'-pix_fmt','rgb24','-f','rawvideo','-'],stdout=sp.PIPE)
 ids=T[:,0].astype(int)
 if lesson is not None:
  label,guide,detail=steps[lesson]
  startcount=ids[start-1] if start else 0
  full=np.count_nonzero(plan[startcount:ids[end-1],4])
 for i in range(start,end):
  im=Image.frombytes('RGB',(W,H),proc.stdout.read(W*H*3))
  d=ImageDraw.Draw(im,'RGBA')
  if hook and not short:
   text(im,W//2,210 if short else 570,title,63,round(W*.86),'white','mm',3)
   if not short:text(im,640,643,subtitle,26,1150,mint,'mm',2)
  if lesson is not None:
   blocks=np.count_nonzero(plan[startcount:ids[i],4])
   d.rounded_rectangle((32,24,492,77),9,fill=(8,25,30,222))
   text(im,51,50,f'{lesson+1:02}   {label}',24,305,mint)
   text(im,470,50,f'{blocks} / {full}',23,110,'white','rm')
   d.rounded_rectangle((35,602,1245,699),10,fill=(8,25,30,221))
   text(im,640,631,guide,27,1150,'white','mm')
   text(im,640,671,detail,23,1150,gray,'mm')
   d.rectangle((0,712,int(W*(i-start+1)/(end-start)),719),fill=mint)
  prev=ids[i-1] if i else 0
  if ids[i]>prev and plan[ids[i]-1,4]:cues.append((clock,int(plan[ids[i]-1,4])))
  frame(im)
 proc.stdout.close();assert proc.wait()==0
newfile('edited')
if short:
 cuts=np.loadtxt(folder/'cuts',dtype=int,ndmin=2)
 for j,(start,n,_,_) in enumerate(np.roll(cuts,1,axis=0)):clip(start-1,start-1+n,hook=j==0)
else:
 shots=json.load(open('shots.json'));end=int(plan[-1,0])
 chapter('Preview');clip(len(T)-90,len(T),True)
 chapter('Materials')
 counts=Counter([int(m) for m in plan[:,4] if m]+[v[3] for v in base])
 items=[f'{n}   {names[m]}' for m,n in counts.most_common()]
 for i in range(0,len(items),7):card('Materials  •  '+str(i//7+1),items[i:i+7],6)
 for j,(t,label,*_) in enumerate(shots):
  chapter(steps[j][0]);endframe=shots[j+1][0]-1 if j+1<len(shots) else end
  start=0 if j==0 else t-1
  group=Counter(int(r[4]) for r in plan if start<r[0]<=endframe and r[4])
  quantities='    /    '.join(f'{n} × {names[m]}' for m,n in group.items())
  card(f'{j+1:02}   {steps[j][0]}',[*steps[j][1:],quantities],4.5)
  if j+1 in diagrams:
   from diagrams import diagram
   panel=diagram(*diagrams[j+1])
   for n in range(144):
    image=diagram(*diagrams[j+1],progress=n/52) if n<52 else panel.copy()
    ImageDraw.Draw(image).rectangle((0,712,int((n+1)*1280/144),719),fill=mint)
    frame(image)
  clip(start,endframe,lesson=j)
 chapter('Finished build');clip(end,len(T)-90)
 chapter('Checklist')
 for i in range(0,len(items),7):card('Pause to check your materials',items[i:i+7],5)
close()
print(result,clock,'frames',round(clock/24,3),'s',flush=True)
# Mix synchronized placement foley. Optional rights-cleared music is supplied separately.
# Original short procedural impact effects. No game audio files required.
@functools.lru_cache(None)
def fx(kind,n):
 t=np.arange(7200)/48000
 noise=np.random.default_rng(77+n).normal(size=len(t))
 pitch={'wood':185,'stone':112,'grass':270}[kind]*(.93+.033*n)
 thud=np.sin(2*np.pi*pitch*t+2*np.sin(62*t))*np.exp(-38*t)
 grain=np.convolve(noise,np.ones(7)/7,mode='same')*np.exp(-44*t)
 return (.55*thud+grain+noise*np.exp(-230*t)*.28).astype('float32')
rng=random.Random(8)
with wave.open(str(folder/'effects.wav'),'wb') as w:
 w.setparams((1,2,48000,0,'NONE','none'));pos=0
 for f,m in cues:
  if m==10382 or f*2000<pos:continue
  kind='wood' if m in (10161,9975,10519,10020,10037) else 'grass' if m in (28673,28674) else 'stone'
  a=fx(kind,rng.randint(1,4))[:min(8200,(clock-f)*2000)].copy()
  a*=.38/(np.max(abs(a))+.001);a[-300:]*=np.linspace(1,0,len(a[-300:]))
  w.writeframes(b'\0\0'*(f*2000-pos));w.writeframes((a*32767).astype('<i2').tobytes());pos=f*2000+len(a)
 w.writeframes(b'\0\0'*(clock*2000-pos))
meta=[';FFMETADATA1'];labels=[]
for (i,name),(k,_) in zip(chapters,chapters[1:]+[(clock,'')]):
 meta+=['[CHAPTER]','TIMEBASE=1/24',f'START={i}',f'END={k}','title='+name]
 labels.append(f'{i//1440:02d}:{(i//24)%60:02d} {name}')
(folder/'meta').write_text('\n'.join(meta)+'\n')
if labels:Path('Chapters.txt').write_text('\n'.join(labels)+'\n')
cmd=['ffmpeg','-y','-v','error','-i',str(files[0]),'-i',str(folder/'effects.wav'),'-f','ffmetadata','-i',str(folder/'meta')]
if Path('music.wav').exists():
 cmd+=['-stream_loop','-1','-i','music.wav','-filter_complex',f'[3:a]volume=0.55,afade=t=out:st={clock/24-1}:d=1[m];[1:a][m]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.88[a]','-map','0:v','-map','[a]']
else:cmd+=['-map','0:v','-map','1:a']
sp.run(cmd+['-map_chapters','2','-c:v','copy','-ac','2','-c:a','aac','-b:a','192k','-movflags','+faststart',result+'.mp4'],check=True)
v=probe(result+'.mp4')['streams'][0];assert int(v['nb_frames'])==clock
sp.run(['ffmpeg','-v','error','-xerror','-i',result+'.mp4','-f','null','-'],check=True)

if not reference: receipt(folder,Path(result+'.mp4'),evidence)
