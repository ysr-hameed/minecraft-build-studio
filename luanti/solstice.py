"""Solstice House. Coordinates are x, elevation, depth toward the pool.
Each camera covers a single continuous work path on already built ground.
"""
from collections import Counter

W,G,T,D,O,P,L,H,B,A,F,U,S = (
    'white_concrete','light_blue_stained_glass','glass','dark_oak_planks',
    'acacia_planks','oak_planks','sea_lantern','oak_leaves','black_concrete',
    'bookshelf','cyan_concrete','water_bucket','smooth_quartz')

def plan():
    clicks=[]; shots=[]
    # Keep the original group boundaries for the timed lesson text. Camera and
    # worker positions now come from the same solver as every other build.
    def group(values,blocks):
        first=len(clicks)+1
        for value in values:
            for kind,x,y,z in blocks(value):
                clicks.append(dict(item=kind,place=[x,y,z]))
        shots.append(dict(first=first,last=len(clicks)))

    # Outline first. Count the four corners only once.
    group(range(-6,7), lambda x:[(W,x,0,2)])
    group(range(1,-5,-1), lambda z:[(W,6,0,z)])
    group(range(5,-7,-1), lambda x:[(W,x,0,-4)])
    group(range(-3,2), lambda z:[(W,-6,0,z)])
    for j in range(5):
        z=j-3
        group(range(-5,6) if j%2==0 else range(5,-6,-1), lambda x:[(P,x,0,z)])
    # Stone uprights before timber, beams and uninterrupted panes.
    for x,z in [(-6,2),(-6,-4),(6,-4),(6,2)]:
        group([x], lambda x:[(W,x,y,z) for y in range(1,5)])
    for y in [1,4]:
        group(range(-5,6), lambda x:[(W,x,y,-4)])
    group([-2,2], lambda x:[(D,x,y,-4) for y in (2,3)])
    for x in (-6,6):
        group([-3,1], lambda z:[(O,x,y,z) for y in range(1,5)])
        group(range(0,-3,-1), lambda z:[(B,x,4,z)])
    group([x for x in range(-5,6) if abs(x)!=2], lambda x:[(G,x,y,-4) for y in (2,3)])
    for x in (-6,6):
        group(range(-2,1), lambda z:[(G,x,y,z) for y in range(1,4)])
    group([-1,1], lambda x:[(D,x,y,2) for y in range(1,5)])
    group([4,5], lambda x:[(O,x,y,2) for y in range(1,4)])
    for xs in [range(-5,-1),range(5,1,-1)]:
        group(xs, lambda x:[(B,x,4,2)])
    group(range(-5,-1), lambda x:[(G,x,y,2) for y in (1,2,3)])
    group(range(3,1,-1), lambda x:[(G,x,y,2) for y in (1,2,3)])
    group([0], lambda x:[(L,x,4,2)])
    group(range(1,-4,-1), lambda z:[(D,x,y,z) for y in range(1,3-z) for x in (3,4)])
    group(range(-5,0), lambda x:[(A,x,1,-3)]+([(A,x,2,-3)] if -5<x<-1 else []))
    group([-5,-1], lambda x:[(L,x,2,-3)])
    group(range(-5,-1), lambda x:[(F,x,1,-2),(F,x,1,-1),(F,x,2,-2)])
    # Bridge from the rear wall, leaving an opening over the stair.
    for j,zs in enumerate([(-3,-2,-1),(0,1,2),(3,4)]):
        def slab(x):
            return [(W,x,5,k)
                    for k in zs if not (x in (3,4) and k in (-3,-2))]
        group(range(-6,7) if j!=1 else range(6,-7,-1), slab)
    group(range(6,-7,-1), lambda x:[(W,x,5,-4)])
    # Loft, patio access and bedroom.
    group([-5,-1,1], lambda x:[(D,x,y,-2) for y in (6,7,8)])
    group([-4,-3,-2,0], lambda x:[(G,x,y,-2) for y in (6,7,8)])
    for x in (-5,1):
        group([-1,1,0], lambda z:[(O if z!=0 or x==1 else G,x,y,z) for y in (6,7,8) if x<0 or z or y==8])
    group(range(-4,0), lambda x:[(L if x in (-4,-1) else S,x,6,-1)]+([(S,x,6,0)] if x in (-3,-2) else []))
    group([1,-5], lambda x:[(W,x,y,2) for y in (6,7,8)])
    group(range(0,-5,-1), lambda x:[(G,x,y,2) for y in (6,7,8)])
    for zs in [(-1,0,1),(2,3)]:
        group(range(-5,2), lambda x:[(B,x,9,k) for k in zs])
    group(range(1,-6,-1), lambda x:[(B,x,9,-2),(B,x,9,-3)])
    for x in (-6,2):
        group(range(-2,4), lambda z:[(W,x,9,z)])
    group(range(-6,3), lambda x:[(W,x,9,4)])
    group(range(-6,3), lambda x:[(T if x not in (-6,2) else L,x,6,4)])
    group([2,6], lambda x:[(O,x,y,3) for y in (6,7,8)] if x in (2,6) else [(H,x,6,3)])
    group(range(6,1,-1), lambda x:[(B,x,9,3)] if x!=2 else [])
    group(range(6,2,-1), lambda x:[(O,x,9,z) for z in (2,1,0,-1)])
    # Terrace boards and a white pool edge.
    for k in (3,6,9):
        def deck(x):
            return [(P,x,0,z) for z in range(k,min(k+3,11))
                     if not (-5<=x<=0 and 6<=z<=8)]
        if k==6:
            group(range(6,0,-1), deck)
            group([-6], deck)
            continue
        group(range(-6,7), deck)
    for x in (-7,7):
        group(range(1,11), lambda z:
                   [(H,x,0,z),(H,x,1,z)])
    for x in (-7,7):
        group([1,5,10], lambda z:[(L,x,2,z)])
    group(range(4,10), lambda z:[(H,5,1,z),(H,5,2,z)])
    group(range(-5,1), lambda x:[(U,x,0,z) for z in (8,7,6)])
    # A lesson may now include multiple camera cuts.
    from lessons import lessons
    from route import stage
    starts = [(k,label,note) for k,label,note in lessons if k<=len(shots)]
    chapters=[]
    for i,(k,label,note) in enumerate(starts,1):
        first=shots[k-1]['first']-1
        end=shots[starts[i][0]-1]['first']-1 if i<len(starts) else len(clicks)
        phase = ('foundation' if k<10 else 'shell' if k<31 else 'access' if k==31
                 else 'interior' if k<35 or k==43 else 'upper' if k<46
                 else 'roof' if k<52 else 'exterior' if k<65 else 'water')
        chapters.append(dict(chapter=i,phase=phase,guide=note,label=label,end=end,**{'from':first}))
        for c in clicks[first:end]:
            c['chapter']=i
    return stage(dict(title='Solstice House',clicks=clicks,shots=chapters,
                      items=dict(Counter(c['item'] for c in clicks))))

if __name__=='__main__':
    data=plan()
    print(len(data['clicks']),len(data['direction']['shots']))
