import numpy as np,sys,subprocess,json,csv,shutil
from pathlib import Path
from collections import Counter
from lessons import *
from terrain import base,scenery
subprocess.run([sys.executable,'build.py'],check=True)
p=np.loadtxt('plan',ndmin=2)
shots=json.load(open('shots.json'))
assert len(steps)==len(shots)
bounds=[s[0] for s in shots]+[int(p[-1,0])+1]
assert bounds==sorted(bounds) and bounds[0]<=p[0,0]
rows=[(0,*v) for v in base]
for t,x,y,z,m,*_ in p:
 if m:rows.append((int(np.searchsorted(bounds,t,side='right')),int(x),int(y),int(z),int(m)))
assert len(set((x,y,z) for _,x,y,z,m in rows+[(0,*v) for v in scenery]))==len(rows)+len(scenery),'Site or build overlap'
assert all(int(m) in names for _,x,y,z,m in rows+[(0,*v) for v in scenery])
with open('Blocks.csv','w') as f:
 w=csv.writer(f);w.writerow(['Step','X','Y','Z','Block','ID'])
 for i,x,y,z,m in rows:w.writerow([i,x,y,z,names[m],m])
with open('Materials.csv','w') as f:
 w=csv.writer(f);w.writerow(['Scope','Item','Count'])
 for label,counts in [('Build including lining',Counter(m for *_,m in rows)),('Optional surroundings',Counter(m for *_,m in scenery))]:
  for m,n in counts.most_common():w.writerow([label,names[m],n])
for mode in ['portrait','landscape']:
 d=Path(mode);d.mkdir(exist_ok=True)
 assert not (d/'raw.mkv').exists(),'Use a fresh folder to protect previous footage'
 shutil.copy('plan',d/'plan')
 (d/'site').write_text(''.join(' '.join(map(str,v))+'\n' for v in base+scenery))
 if mode=='portrait':
  subprocess.run([sys.executable,'../vertical.py'],cwd=d,check=True)
  cuts=np.loadtxt(d/'cuts',dtype=int,ndmin=2)
  assert cuts[-1,3]==len(p)-1 and (np.diff(cuts[:,2])>=0).all()
 else:
  cam=np.loadtxt('cameras');end=int(p[-1,0])+420
  with open(d/'timeline','w') as f:
   for t in range(1,end+1):
    j=max(0,np.searchsorted(cam[:,0],t,side='right')-1)
    start=cam[j,0]; stop=cam[j+1,0] if j+1<len(cam) else end
    r=np.clip((t-start)/(stop-start),0,1)
    lens=cam[j,1:7]*(1-r)+cam[j,7:]*r
    count=np.searchsorted(p[:,0],t,side='right')
    pos=[np.interp(t,p[:,0],p[:,k]) for k in (5,6,7)]
    target=p[count,1:4] if count<len(p) else [4,2,18]
    print(count,*pos,*target,*lens,int(3000+6000*min(1,t/p[-1,0])+3350*max(0,(t-p[-1,0])/420)),file=f)
 tab=np.loadtxt(d/'timeline')
 assert tab.shape[1]==14 and np.isfinite(tab).all() and np.min(np.diff(tab[:,0]))>=0 and tab[-1,0]==len(p)
 print(mode,len(tab),'capture frames')
from diagrams import diagram
Path('Blueprints').mkdir(exist_ok=True)
for j,v in diagrams.items():diagram(*v).save('Blueprints/Plan-%02d.png'%j)
by_step=[]
for j,(label,guide,detail) in enumerate(steps,1):
 counted=Counter(names[m] for n,x,y,z,m in rows if n==j)
 by_step.append(f'{j:02d}  {label}\n{guide} {detail}\n'+', '.join(f'{n} × {m}' for m,n in counted.items()))
Path('Steps.txt').write_text(title+'\n'+subtitle+'\n\n'+'\n\n'.join(by_step)+'\n')
