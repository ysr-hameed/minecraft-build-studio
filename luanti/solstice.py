"""Solstice House. Coordinates are x, elevation, depth toward the pool.
Each camera covers a single continuous work path on already built ground.
"""
from math import dist
from collections import Counter

W,G,T,D,O,P,L,H,B,A,F,U,S = (
    'white_concrete','light_blue_stained_glass','glass','dark_oak_planks',
    'acacia_planks','oak_planks','sea_lantern','oak_leaves','black_concrete',
    'bookshelf','cyan_concrete','water_bucket','smooth_quartz')

def plan():
    world={}; clicks=[]; shots=[]
    def walk(label,eye,target,route,pace=.125):
        first=len(clicks)+1
        for pos,group in route:
            if not group: continue
            x,y,z=pos
            below=(round(x),round(y-.51),round(z))
            assert y<0 or below in world, (label,'unsupported',pos)
            assert not any((round(x),round(y+.3+i),round(z)) in world for i in (0,1)),(label,'inside',pos)
            for j,(kind,a,b,c) in enumerate(group):
                q=(a,b,c)
                assert q not in world,(label,'duplicate',q)
                assert dist((x,y+1.48,z),q)<5,(label,'reach',pos,q)
                anchors=[(a,b-1,c),(a-1,b,c),(a+1,b,c),(a,b,c-1),(a,b,c+1),(a,b+1,c)]
                anchor=next((v for v in anchors if v[1]==-1 or v in world),None)
                assert anchor is not None,(label,'support',q)
                world[q]=kind
                clicks.append(dict(item=kind,place=q,anchor=anchor,feet=pos,group=len(group),part=j))
        last=len(clicks)
        assert last>=first
        # Spread strides across all vertical placements at this station.
        for i in range(first-1,last):
            c=clicks[i]; n=c['group']; j=c['part']
            prev=clicks[max(first-1,i-j-1)]['feet']
            nxt=clicks[min(last-1,i+n-j)]['feet']
            f=(j+.5)/n-.5
            c['stride']=[a+abs(f)*(b-a) for a,b in zip(c['feet'],prev if f<0 else nxt)]
        for i in range(first-1,last):
            c=clicks[i]
            # Limit the sway at gaps between far-apart posts.
            if dist(c['feet'],c['stride'])>.48: c['stride']=list(c['feet'])
            speed=dist(c['stride'],clicks[max(first-1,i-1)]['stride'])
            c['delay']=max(pace,speed/3.8)
            x,y,z=c['stride']
            assert y<0 or (round(x),round(y-.51),round(z)) in world
            assert dist((x,y+1.48,z),c['place'])<5
        shots.append(dict(first=first,last=last,eye=eye,target=target,dt=pace,
                          label=label,weight=1.05+sum(c['delay'] for c in clicks[first-1:])*.66))
    def across(xs,y,z,func):
        return [((x,y,z),func(x)) for x in xs]
    def along(zs,x,y,func):
        return [((x,y,z),func(z)) for z in zs]
    grass=-.49
    # Outline first. Count the four corners only once.
    walk('Front sill  /  13 blocks',[-3,7,14],[0,0,2],across(range(-6,7),grass,4,lambda x:[(W,x,0,2)]),.255)
    walk('Right edge  /  6 more',[13,5,4],[6,.4,-1],along(range(1,-5,-1),8,grass,lambda z:[(W,6,0,z)]),.24)
    walk('Back  /  12 more',[5,12,-13],[0,0,-3],across(range(5,-7,-1),grass,-6,lambda x:[(W,x,0,-4)]),.25)
    walk('Left edge  /  close the last 5',[-13,6,2],[-6,.4,-1],along(range(-3,2),-8,grass,lambda z:[(W,-6,0,z)]),.255)
    for j in range(5):
        z=j-3
        walk('Oak row '+str(j+1)+'  /  11 across',[[2,14,3],[-5,8,9],[6,10,7],[-2,13,4],[2,12,8]][j],[0,.4,z],
             across(range(-5,6) if j%2==0 else range(5,-6,-1),.51,z-1,
                    lambda x:[(P,x,0,z)]),.252)
    # Stone uprights before timber, beams and uninterrupted panes.
    for x,z in [(-6,2),(-6,-4),(6,-4),(6,2)]:
        walk('Corner post  /  4 high',[x*1.85,3.3,z+(6 if z>0 else -6)],[x,2,z],
             across([x+(2 if x>0 else -2)],grass,z,lambda a:[(W,x,y,z) for y in range(1,5)]),.33)
    for y in [1,4]:
        walk('Rear sill' if y==1 else 'Rear lintel',[3,7,-17],[0,2,-4.5],
             across(range(-5,6),grass,-6,lambda x:[(W,x,y,-4)]),.25)
    walk('Twin rear mullions',[0,5,-12],[0,2,-4],across([-2,2],grass,-6,lambda x:[(D,x,y,-4) for y in (2,3)]),.32)
    for x in (-6,6):
        walk('Cedar posts  /  4 high',[x*2.35,5,4],[x,2,-1],
             along([-3,1],x*4/3,grass,lambda z:[(O,x,y,z) for y in range(1,5)]),.26)
        walk('Black lintel  /  3 across',[x*2.45,5,-4],[x,2,-1],
             along(range(0,-3,-1),x*4/3,grass,lambda z:[(B,x,4,z)]),.34)
    walk('Rear glass  /  two rows',[4,5,-15],[0,2,-4],
         across([x for x in range(-5,6) if abs(x)!=2],grass,-6,lambda x:[(G,x,y,-4) for y in (2,3)]),.17)
    for x in (-6,6):
        walk('Side glass  /  3 by 3',[x*2.25,3.4,3],[x,2,-1],
             along(range(-2,1),x*4/3,grass,lambda z:[(G,x,y,z) for y in range(1,4)]),.19)
    walk('Entrance  /  leave 1 clear',[4,4,10],[0,2,2],across([-1,1],grass,4,
         lambda x:[(D,x,y,2) for y in range(1,5)]),.26)
    walk('Cedar fins  /  two columns',[10,3,8],[4,2,2],across([4,5],grass,4,lambda x:[(O,x,y,2) for y in range(1,4)]),.24)
    for xs in [range(-5,-1),range(5,1,-1)]:
        walk('Front lintel  /  4 across',[xs[0],5,12],[xs[1],2,2],across(xs,grass,4,lambda x:[(B,x,4,2)]),.33)
    walk('Glass  /  4 wide by 3 high',[-8,4,10],[-3,2,2.7],across(range(-5,-1),grass,4,lambda x:[(G,x,y,2) for y in (1,2,3)]),.21)
    walk('Glass  /  2 wide by 3 high',[6,3,9],[2.5,2,2.7],across(range(3,1,-1),grass,4,lambda x:[(G,x,y,2) for y in (1,2,3)]),.21)
    walk('Porch light',[2,3,10],[0,2,2],across([0],grass,4,lambda x:[(L,x,4,2)]),.4)
    walk('Stair  /  rise one per row',[0,12,0],[3,2,-1],
         along(range(1,-4,-1),2,.51,lambda z:[(D,x,y,z) for y in range(1,3-z) for x in (3,4)]),.163)
    walk('Bookshelves  /  5 plus 3',[-2,9,2],[-3,1,-2],
         across(range(-5,0),.51,0,lambda x:[(A,x,1,-3)]+([(A,x,2,-3)] if -5<x<-1 else [])),.238)
    walk('Reading lamps',[-2,8,1],[-3,1,-2],across([-5,-1],.51,0,lambda x:[(L,x,2,-3)]),.32)
    walk('Sofa  /  4 wide',[-3,10,-1],[-3,1,-.6],
         across(range(-5,-1),.51,1,lambda x:[(F,x,1,-2),(F,x,1,-1),(F,x,2,-2)]),.225)
    # Bridge from the rear wall, leaving an opening over the stair.
    for j,(zs,z,y,eye) in enumerate([((-3,-2,-1),-4,4.51,[-3,18,-9]),
                                    ((0,1,2),-1,5.51,[7,16,11]),
                                    ((3,4),2,5.51,[-5,10,15])]):
        def slab(x):
            return [(W,x,5,k)
                    for k in zs if not (x in (3,4) and k in (-3,-2))]
        walk('Cantilever '+str(j+1),eye,[0,5,z+1],across(range(-6,7) if j!=1 else range(6,-7,-1),y,z,slab),.118)
    walk('Rear roof cap',[5,17,-9],[0,5,-3],across(range(6,-7,-1),5.51,-1,
          lambda x:[(W,x,5,-4)]),.235)
    # Loft, patio access and bedroom.
    walk('Loft posts  /  3 high',[-5,10,-11],[-2,7,-2],across([-5,-1,1],5.51,-4,
         lambda x:[(D,x,y,-2) for y in (6,7,8)]),.22)
    walk('Loft glass',[-4,10,-11],[-2,7,-2],across([-4,-3,-2,0],5.51,-4,
         lambda x:[(G,x,y,-2) for y in (6,7,8)]),.18)
    for x in (-5,1):
        walk('Cedar  /  leave a doorway' if x==1 else 'Cedar and side window',[x+(-8 if x<0 else 8),9,4],[x,7,.1],
             along([-1,1,0],x+(-1 if x<0 else 2),5.51,
                   lambda z:[(O if z!=0 or x==1 else G,x,y,z) for y in (6,7,8) if x<0 or z or y==8]),.24)
    walk('Bedroom  /  2 by 2',[-.5,11,5],[-3,6.3,0],across(range(-4,0),5.51,1,
         lambda x:[(L if x in (-4,-1) else S,x,6,-1)]+([(S,x,6,0)] if x in (-3,-2) else [])),.32)
    walk('Loft frame',[-5,9,12],[-2,7,2.6],across([1,-5],5.51,4,
         lambda x:[(W,x,y,2) for y in (6,7,8)]),.23)
    walk('Upper glazing',[-6,8,11],[-2,7,2.6],across(range(0,-5,-1),5.51,4,
         lambda x:[(G,x,y,2) for y in (6,7,8)]),.16)
    for j,(zs,z,y,eye) in enumerate([((-1,0,1),-2,8.51,[4,21,5]),((2,3),1,9.51,[-8,15,11])]):
        walk('Roof panel '+str(j+1),eye,[-2,9,z+1],across(range(-5,2),y,z,
             lambda x:[(B,x,9,k) for k in zs]),.15)
    walk('Rear coping',[4,12,-11],[-2,9,-2],across(range(1,-6,-1),9.51,0,
         lambda x:[(B,x,9,-2),(B,x,9,-3)]),.17)
    for x in (-6,2):
        walk('Roof edge '+str(x),[x+(-9 if x<0 else 9),13,5],[x,9,0],
             along(range(-2,4),x+(1 if x<0 else -1),9.51,lambda z:[(W,x,9,z)]),.285)
    walk('White roof ribbon',[-6,11,13],[-2,9,3],across(range(-6,3),9.51,2,
         lambda x:[(W,x,9,4)]),.275)
    walk('Balcony rail',[-6,9,12],[-2,6,3.5],across(range(-6,3),5.51,3,
         lambda x:[(T if x not in (-6,2) else L,x,6,4)]),.26)
    walk('Pergola posts',[12,8,9],[4,7,2],across([2,6],5.51,1,
         lambda x:[(O,x,y,3) for y in (6,7,8)] if x in (2,6) else [(H,x,6,3)]),.285)
    walk('Pergola crossbeam',[11,8,1],[4,7,2],across(range(6,1,-1),5.51,1,
         lambda x:[(B,x,9,3)] if x!=2 else []),.43)
    walk('Sun slats',[12,7,-6],[4,8,.4],across(range(6,2,-1),5.51,1,
         lambda x:[(O,x,9,z) for z in (2,1,0,-1)]),.19)
    # Terrace boards and a white pool edge.
    for k in (3,6,9):
        def deck(x):
            return [(P,x,0,z) for z in range(k,min(k+3,11))
                     if not (-5<=x<=0 and 6<=z<=8)]
        if k==6:
            walk('East pool coping',[9,11,11],[3,.5,7],across(range(6,0,-1),grass,9,deck),.155)
            walk('West pool coping',[-11,3,11],[-6,.4,7],across([-6],grass,9,deck),.47)
            continue
        walk('Pool deck '+str(k),{3:[9,9,14],6:[-10,12,15],9:[3,7,21]}[k],
             [0,.3,k+1],across(range(-6,7) if k!=6 else range(6,-7,-1),grass,k+3,deck),.137)
    for x in (-7,7):
        walk('Hedge lights '+str(x),[x*2,6,13],[x,1,5],
             along(range(1,11),x+(-2 if x<0 else 2),grass,lambda z:
                   [(H,x,0,z),(H,x,1,z)]),.15)
    for x in (-7,7):
        walk('Garden lanterns',[x*2,7,12],[x,1.5,5],along([1,5,10],x+(-2 if x<0 else 2),grass,
             lambda z:[(L,x,2,z)]),.35)
    walk('Garden border',[9,4,12],[4,1,6],along(range(4,10),3,.51,
         lambda z:[(H,5,1,z),(H,5,2,z)]),.22)
    walk('Pool water',[-5,5,15],[-2,.3,8],across(range(-5,1),.51,10,
         lambda x:[(U,x,0,z) for z in (8,7,6)]),.192)
    # The editor moves the last take to the opening.
    for label,eye,target,hero,hold,sun in [
        ('Poolside',[-4,2.2,16],[0,3.4,4],[3,.51,7],4.5,.46),
        ('Pergola',[13,10,21],[0,4,2],[2,.51,8],5,.47),
        ('Blue hour',[-10,7,24],[0,4.2,2],[2,.51,9],6,.79),
        ('Arrival',[8,6.2,24],[0,4.4,2],[3,.51,9],4.5,.43)]:
        shots.append(dict(label=label,eye=eye,target=target,hero=hero,hold=hold,sun=sun,weight=hold))
    return dict(title='Solstice House',clicks=clicks,items=dict(Counter(c['item'] for c in clicks)),
                direction=dict(radius=16,shots=shots,grounded=True))

if __name__=='__main__':
    data=plan()
    print(len(data['clicks']),len(data['direction']['shots']))
