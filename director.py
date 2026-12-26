from math import dist,ceil
import random
from pathlib import Path
palette=dict(stone=10056,oak=10161,log=10037,birch=10148,glass=10033,spruce=9975,roof=28896,fence=10020,slab=10071,lantern=16541,poppy=10449,path=10194,bricks=10104,dark=10075,cobble=10445,sandstone=10467,white=10446,red=10314,glow=10171,moss=28681)
rng=random.Random(12)
pos=(-4,0,-0.4)
clock=0
held=None
cells=set()
events=[]
stages=[]
switches=0
def stage(name):
 global clock
 clock+=13
 stages.append((clock,name))
def cue(x,y,z,b,stand):
 global held,pos,clock,switches
 assert all(-12<=k<=12 for k in stand) and stand[1]>=0
 if b:
  assert -8<=x<=8 and -2<=y<=11 and -6<=z<=9
  assert (x,y,z) not in cells,('duplicate',x,y,z)
  assert dist((x,y,z),(stand[0],stand[1]+1.1,stand[2]))<=4.45,('reach',x,y,z)
  assert not(abs(x-stand[0])<.8 and abs(z-stand[2])<.8 and stand[1]<y+1 and stand[1]+1.8>y),('collision',x,y,z)
  cells.add((x,y,z))
 switch=b and b!=held
 travel=ceil(dist(pos,stand)*4.65)
 wait=max(travel+2,rng.randint(6,8)) if b else max(3,travel)
 if switch:
  held=b;wait+=rng.randint(9,12);switches+=1
 clock+=wait
 events.append((clock,x,y,z,palette[b] if b else 0,*stand))
 pos=stand
def walk(u,v,o):cue(round(u),round(v+1),round(o+2),None,(u,v,o))
def place(block,x,y,z,u,v,o):cue(x,y,z,block,(u,v,o))
def finish():
 assert cells
 print(len(cells),'blocks,',switches-1,'material changes,',round(clock/24+17.5,1),'seconds')
 for t,s in stages:print('%6.2fs'%(t/24),s)
 Path('plan').write_text(''.join(' '.join(map(str,r))+'\n' for r in events))
if __name__=='__main__':print('Run python3 build.py')
