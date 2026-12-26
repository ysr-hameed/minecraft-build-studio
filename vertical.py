import numpy as np
a=np.loadtxt('plan')
out=open('timeline','w'); cuts=open('cuts','w')
tick=0
lengths=[]
def shot(n,first,last,c1,c2,tm=5600,factor=None):
 global tick
 assert n>=8 and 0<=first<=last<len(a)
 lengths.append(n)
 print(tick+7,n,first,last,file=cuts)
 for k in range(-6,n):
  f=max(0,k)/(n-1)
  cam=np.array(c1)*(1-f)+np.array(c2)*f
  if factor is None: factor={0:1.18,25:1.27,46:1.09,58:1.09,62:1.20,90:1.09,117:1.13,131:1.1,144:1.11,155:1.1,191:1.23,223:1.20,244:1.22,252:1.16,265:1.23}.get(first,1.15)
  cam[:3]=cam[3:]+factor*(cam[:3]-cam[3:])
  idx=first+(last-first)*f
  u=int(idx); v=min(u+1,last)
  pos=a[u,5:]*(1-idx+u)+a[v,5:]*(idx-u)
  if first==last==len(a)-1:pos=a[-1,5:]
  target=a[round(idx),1:4] if first<len(a)-1 else [0,3,13]
  count=first+int(max(0,(k+1)/(n-3))*(last-first+1)) if k>=0 else first
  count=last+1 if first==last==len(a)-1 else min(last+1,count)
  tick+=1
  print(count,*pos,*target,*cam,tm,file=out)
# Perimeter and floor
shot(72,0,23,[3,12,6,0,.7,0],[-1,12.5,5,0,.7,0])
shot(60,25,45,[-4,9,9,0,.8,0],[0,8,9,0,.8,0])
shot(36,46,49,[-.2,3,7,3,2.5,2],[.9,3.8,7,3,2.7,2])
shot(36,58,61,[.3,4.5,7,-3,2.5,2],[-.6,3.7,7,-3,2.7,2])
shot(60,62,89,[-2,6,10,0,2.7,-1],[1,5.5,10,0,2.6,-1])
shot(36,90,101,[-11,4,2,-3.5,2.6,0],[-11,3,-1,-3.5,2.6,0])
shot(36,117,130,[4,3,10,1.4,2.5,2],[2,3.8,10,1.4,2.5,2])
shot(36,131,142,[-4,3.6,10,-2,2.6,2],[-2,3,10,-2,2.6,2])
shot(36,144,152,[-2,7,15,0,4,2],[1,6.1,15,0,4,2])
shot(60,155,190,[2,19,4,0,5,0],[-1,18,6,0,5,0])
shot(60,191,212,[-4,10,18,0,4,2],[1,9,18,0,4,2])
shot(36,223,240,[4,8,16,0,1.7,3],[1,7,16,0,1.7,3])
shot(36,244,250,[-5,3.7,11,-2,2,3],[-3,3.1,11,-2,2,3],9200)
shot(36,252,263,[-4,7.8,11,-2.5,.7,6],[-2,7.9,11,-2.5,.7,6],10400)
shot(60,len(a)-1,len(a)-1,[-6,8.9,17,0,2.6,2],[-4,7.4,17,0,2.6,2],11700)
shot(60,len(a)-1,len(a)-1,[5.8,5.3,17,0,2.7,2],[1,4.2,16.8,0,2.7,2],12400)
print("Short duration",sum(lengths)/24)
