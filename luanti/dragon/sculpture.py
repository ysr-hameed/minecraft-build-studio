"""Reusable constructive geometry, in world coordinates. +Y up, front toward -Z."""
import itertools, math, random, hashlib
from collections import Counter
from math import cos, sin, pi, sqrt, ceil, floor, dist
from itertools import product

def lerp(a,b,t):
    return tuple(x+(y-x)*t for x,y in zip(a,b))

def line(a,b):
    n=max(1,ceil(dist(a,b)*2))
    return dict.fromkeys(tuple(map(round,lerp(a,b,i/n))) for i in range(n+1))

def bounds(points):
    return [[min(v),max(v)] for v in zip(*points)]

class Scene:
    def __init__(self,kind,title,hook,biome,seed):
        self.kind,self.title,self.hook,self.biome,self.seed=kind,title,hook,biome,seed
        self.rng=random.Random(seed)
        self.blocks={}
        self.chapters=[]
        self.portal=None
        self.custom=[]
        self.poses=[]
        self.surface=-1
        self.flows=[]
        self.hero=None
    def step(self,title,note,angle=0,tilt=16,order='up',focus=None):
        self.chapters.append(dict(title=title,note=note,angle=angle,tilt=tilt,order=order,focus=focus))
    def put(self,m,x,y,z,p=0):
        key=round(x),round(y),round(z)
        if m is None:
            self.blocks.pop(key,None)
            return
        if isinstance(m,(tuple,list)):m=self.rng.choice(m)
        self.blocks[key]=(len(self.chapters)-1,m,p)
    def box(self,m,x,y,z,X,Y,Z,p=0):
        for i,j,k in product(*[range(min(a,b),max(a,b)+1) for a,b in [(x,X),(y,Y),(z,Z)]]):
            self.put(m,i,j,k,p)
    def ball(self,m,x,y,z,a,b,c,hollow=0):
        for i in range(ceil(x-a),floor(x+a)+1):
            for j in range(ceil(y-b),floor(y+b)+1):
                r=1-((i-x)/a)**2-((j-y)/b)**2
                if r<0: continue
                d=sqrt(r)*c
                for k in range(ceil(z-d),floor(z+d)+1):
                    if not hollow or (min(a,b,c)>hollow and
                        ((i-x)/(a-hollow))**2+((j-y)/(b-hollow))**2+((k-z)/(c-hollow))**2>=1):
                        self.put(m,i,j,k)
    def tube(self,m,*anchors):
        """Variable radius spine. Each anchor = x,y,z,radius."""
        for a,b in zip(anchors,anchors[1:]):
            n=ceil(dist(a[:3],b[:3])*1.7) or 1
            for i in range(n+1):
                x,y,z,r=lerp(a,b,i/n)
                if r<.84:self.put(m,x,y,z)
                else:self.ball(m,x,y,z,r,r,r)
    def rod(self,m,*pts):
        for a,b in zip(pts,pts[1:]):
            for x,y,z in line(a,b):self.put(m,x,y,z)
    def sail(self,m,a,b,c):
        for i in range(ceil(dist(a,b)*2)+1):
            self.rod(m,lerp(a,b,i/max(1,ceil(dist(a,b)*2))),c)
    def loop(self,m,c,r,u=(1,0,0),v=(0,0,1),thick=.5):
        pts=[tuple(round(c[j]+r*(u[j]*cos(i*pi/60)+v[j]*sin(i*pi/60))) for j in range(3)) for i in range(121)]
        if thick<.84: self.rod(m,*pts)
        else: self.tube(m,*[(*p,thick) for p in pts])
    def groups(self):
        groups=[[] for _ in self.chapters]
        for (x,y,z),(i,m,p) in self.blocks.items():groups[i].append((x,y,z,m,p))
        for row,g in zip(self.chapters,groups):
            if not g: raise ValueError('Empty lesson '+row['title'])
            g.sort(key=lambda a:{'up':(a[1],a[2],abs(a[0])),'out':(abs(a[0]),a[1],a[2]),
                'in':(-abs(a[0]),a[1],a[2]),'bridge':(-a[2],a[1],a[0]),'down':(-a[1],a[2],a[0])}[row['order']])
        return groups
