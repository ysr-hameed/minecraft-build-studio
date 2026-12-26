"""Draw an exact layer or elevation. Every filled square is one block."""
from PIL import Image,ImageDraw,ImageFont
import csv
from lessons import names
cells=[tuple(int(r[k]) for k in ('X','Y','Z','ID')) for r in csv.DictReader(open('Blocks.csv'))]
colors=['#F7FAFF','#E9AB6C','#965927','#8DC5DE','#40505C','#61F0CF','#F1D0C4','#B79671','#5EA84F','#E791C9','#F7C354','#489BFB','#315AE7']
col={m:colors[i%len(colors)] for i,m in enumerate(dict.fromkeys(c[3] for c in cells))}
col.update({10107:'#F5F6F0',10161:'#DFA960',10519:'#A97649',10555:'#8FC4D9',10458:'#3B4950',10174:'#7DFAD6',10011:'#346CC6',10382:'#489BFB'})
def diagram(label,axis,layer,corners,note,progress=1.0):
 x1,y1,x2,y2=corners
 data={(x,z if axis=='Y' else -y):m for x,y,z,m in cells if (y if axis=='Y' else z)==layer}
 im=Image.new('RGB',(1280,720),'#0A1E26');d=ImageDraw.Draw(im)
 def t(x,y,s,n=26,c='white',anchor='lm'):
  while True:
   f=ImageFont.truetype('DejaVuSans-Bold.ttf',n)
   if d.textlength(s,font=f)<(480 if x>655 else 1180) or n==12:break
   n-=1
  d.text((x,y),s,font=f,fill=c,anchor=anchor)
 t(60,70,label,43);t(60,134,note,25,'#78F1CB')
 cols=x2-x1+1;rows=y2-y1+1
 p=min(610//cols,417//rows,95)
 left=375-cols*p//2;top=430-rows*p//2
 for i in range(cols):t(left+(i+.5)*p,top-22,str(i+1),18,'white','mm')
 for j in range(rows):
  t(left-22,top+(j+.5)*p,str(j+1),18,'white','mm')
  for i in range(cols):
   x=left+i*p;y=top+j*p
   shown=(j*cols+i)<progress*rows*cols
   colour=col.get(data.get((x1+i,y1+j)),'#213840') if shown else '#213840'
   d.rectangle((x,y,x+p-3,y+p-3),fill=colour)
   if progress<1 and j*cols+i==int(progress*rows*cols):
    d.rectangle((x,y,x+p-3,y+p-3),outline='#78F1CB',width=3)
 t(375,665,'FRONT' if axis=='Y' else 'FLOOR',17,'#78F1CB','mm')
 visible=[m for (x,y),m in data.items() if x1<=x<=x2 and y1<=y<=y2]
 for i,m in enumerate(dict.fromkeys(visible)):
  y=252+i*48;d.rectangle((731,y-14,759,y+14),fill=col[m]);t(776,y,f'{visible.count(m)} × {names[m]}',23)
 return im
