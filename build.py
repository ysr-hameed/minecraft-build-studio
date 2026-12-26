from director import *
import json
palette.update(concrete=10107,light=10174,tint=10555,beam=10519,black=10458,hedge=28673,flowers=28674,step=10237,water=10382,blue=10011)
shots=[]
def shot(name,c,d):
 stage(name)
 shots.append([stages[-1][0]-10,name,c,d])
P=place
shot('Outline', [5,7,6,0,0,0],[-1,9,4,0,0,0])
for x in range(-4,5):P('concrete',x,0,-2,x,0,-.45)
for z in range(-1,3):P('concrete',4,0,z,2.45,0,min(1,z))
for x in range(3,-5,-1):P('concrete',x,0,2,max(-3,x),0,.4)
for z in [1,0,-1]:P('concrete',-4,0,z,-2.45,0,z)
shot('Floor',[-5,5,5,-1,0,0],[2,6,5,0,0,0])
walk(-3,1,0)
for z in [-1,0,1]:
 for x in (range(-3,4) if z else range(3,-4,-1)):P('oak',x,0,z,x,1,z+1.25)
shot('Posts',[6.5,5,5,2,1.7,0],[5,4,6,2,2,0])
for x in [4,-4]:
 if x<0:shot('Posts left',[-8,5,-3,-2,2,0],[-7,3,4,-2,2,0])
 for z in ([2,-2] if x>0 else [-2,2]):
  for y in range(1,5):P('concrete',x,y,z,x*.57,1,z*.6)
shot('Back',[-4,5,4,-1,2,-1],[3,4,5,1,2,-1])
for y in range(1,5):
 for x in (range(-3,4) if y%2 else range(3,-4,-1)):
  P('beam',x,y,-2,x,1,-.35)
shot('Sides',[-7,4,3,-3,2,0],[-7.5,3,-2,-3,2,0])
for x in [-4,4]:
 if x>0:shot('Side right',[7.5,5,3,3,2,0],[7.5,3,-2,3,2,0])
 for y in range(1,5):
  for z in ([-1,0,1] if y%2 else [1,0,-1]):P('tint',x,y,z,x*.58,1,z)
shot('Feature wall',[5,3,7,2,2,2],[0,3,7,1.5,2,2])
walk(2,1,1);walk(2,1,3);walk(2,0,4)
for x in (3,2,0):
 for y in range(1,5):P('beam',x,y,2,x,0,3.6)
for y in [3,4]:P('beam',1,y,2,1,0,3.6)
shot('Front glass',[-5.5,4,7,-1.5,2,2],[-1,2.5,7,-1.5,2,2])
for y in range(1,5):
 for x in ([-1,-2,-3] if y%2 else [-3,-2,-1]):P('tint',x,y,2,x,0,3.65)
shot('Light band',[6,5,7,0,3,2],[-3,5.5,7.5,0,3,2])
walk(-3,4,4.6)
for x in range(-4,5):P('black',x,5,2,x,4,4)
shot('Roof',[4,13,-5,0,5,0],[-3,13,4,0,5,0])
walk(5.5,6,4);walk(5.5,6,-3)
for z in range(-2,2):
 for x in (range(4,-5,-1) if z%2==0 else range(-4,5)):
  if x in [-2,2] and z==0:continue
  P('concrete',x,5,z,x,6,z+1.45)
for x in [2,-2]:P('light',x,5,0,x,6,1.55)
shot('Canopy',[-6,8,8,0,5,1],[4,7.8,8,0,5,1])
for z in [2,3]:
 for x in (range(-5,6) if z==2 else range(5,-6,-1)):P('step',x,6,z,x,7,z+1.45)
shot('Trim',[-6,10,7,-2,5,0],[5,10,7,2,5,0])
for x in [-5,5]:
 for z in [1,0,-1,-2]:P('step',x,6,z,x,7,z+1.4)
shot('Deck',[5,4,8,1.5,1,3],[-1,3,8,1,1,3])
walk(5.5,7,5);walk(3,0,5)
for x in range(4,-5,-1):P('spruce',x,0,3,x,0,4.6)
for x in [-4,-3,-2,-1,0,1,2,3,4]:P('spruce',x,0,4,x,0,5.65)
for x in [3,2,1]:P('step',x,0,5,x,0,6.6)
shot('Greenery',[-6,3.2,8,-2,1,3],[1,2.5,8,0,1,3])
for x in [-1,-2,-3,-4]:P('hedge',x,1,3,x,1,4.55)
for x in [-4,-3]:P('flowers',x,2,3,x,1,4.55)
for x in [-1,4]:P('lantern',x,1,4,x,0,5.5)
shot('Pool',[-6,6,9,-2,0,6],[-1,7,10,-2,0,6])
for z in [5,6,7]:
 for x in (range(-4,0) if z%2 else range(-1,-5,-1)):P('water',x,-1,z,x,0,z+1.7)
walk(1,0,9);walk(2,0,6)
finish()
json.dump(shots,open('shots.json','w'))
end=events[-1][0]
shots.extend([[end,'Hero',[6.3,3.8,11,0,2.6,2],[2.3,2,12,0,2.7,2]],[end+105,'Poolside',[-5,1.2,8,-1,2.4,2],[-2,1.1,8,0,2.4,2]],[end+190,'Roof view',[-6,10,10,0,2,2],[3,10,11,0,2,2]],[end+270,'Sunset',[-5,3,12,0,2.5,2],[1,3.8,11,0,2.6,2]]])
with open('cameras','w') as f:
 for a,n,u,v in shots:print(a,*u,*v,file=f)
