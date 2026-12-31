"""Original BlockSaaz pixel materials. Build the world atlas at recorder start."""
import math
import random
from PIL import Image

WOODS={'oak':(191,142,83),'spruce':(131,82,48),'dark_oak':(81,47,35)}
BRICKS={'stonebrick':(142,148,151),'brick_block':(173,83,57),
        'deepslate_bricks':(66,68,82),'deepslate_tiles':(53,55,68),
        'blackstone_brick_polished':(60,52,68),'nether_brick':(76,34,43),
        'red_nether_brick':(118,38,39),'prismarine_brick':(92,171,156)}

def tint(base,value):
    return tuple(max(0,min(255,round(c+k*value))) for c,k in zip(base,(1,.95,.86)))


def tile(name):
    rnd=random.Random('studio-grain-v1/'+name)
    jitter=lambda n:rnd.randint(-n,n)
    img=Image.new('RGB',(32,32))
    data=img.load()
    if name in WOODS:
        for band in range(4):
            offset=(5,22,11,28)[band]
            base=tint(WOODS[name],jitter(9))
            for v in range(8):
                for start in range(0,32,4):
                    shift=jitter(10)
                    for u in range(start,start+4):
                        tone=shift+jitter(4)+[16,8,0,3,0,-2,-9,-35][v]
                        if u==0:tone-=24
                        if u==1 and v<7:tone+=9
                        data[(u+offset)%32,band*8+v]=tint(base,tone)
            for _ in range(6):
                x,y=rnd.randrange(2,23),rnd.randrange(1,6)
                d=jitter(17)
                for a in range(rnd.randrange(2,9)):
                    data[(x+a+offset)%32,y+band*8]=tint(base,d)
            if band in (0,3):
                for x,y,t in ((0,0,-20),(1,0,-27),(2,0,-15),(0,1,12),(1,1,14),(-1,0,-12),(2,-1,-8)):
                    data[(offset+10+x)%32,band*8+3+y]=tint(base,t)
    elif name in ('bark','stripped','rings'):
        offsets=[jitter(13) for i in range(16)]
        for y in range(32):
            for x in range(32):
                if name=='rings':
                    r=max(abs(x-15.5),abs(y-15.5))
                    color=(86,51,32) if r>13 else (177,118,69)
                    value=(-22 if int(r)%4==0 else 10 if int(r)%4==1 else 0)+jitter(7)
                else:
                    color=(98,59,36) if name=='bark' else (197,149,89)
                    u=(x+round(math.sin(y*math.pi/16+x*.23)*.65))%32
                    value=offsets[u//2]+jitter(5)
                    if name=='bark':value+=(-28,9,1,4,-12,2,7,-3)[u%8]
                data[x,y]=tint(color,value)
    else:
        color=BRICKS[name]
        h=8 if name in ('brick_block','deepslate_tiles','nether_brick','red_nether_brick') else 16
        for band in range(32//h):
            for k in range(2):
                base=tint(color,jitter(9))
                facets=[[jitter(6) for i in range(4)] for j in range(4)]
                for y in range(h):
                    for x in range(16):
                        d=jitter(4)+facets[y//4][x//4]
                        if x==15 or y==h-1:d+=-32
                        elif y==0 or x==0:d+=16
                        elif y==h-2 or x==14:d-=10
                        if name=='brick_block' and (x==15 or y==h-1):
                            rgb=tint((199,164,128),jitter(9))
                        else:rgb=tint(base,d)
                        data[(k*16+x+8*(band%2))%32,band*h+y]=rgb
    return img


def write(textures):
    for name in (*WOODS,*BRICKS,'bark','stripped','rings'):
        tile(name).save(textures/('bs_'+name+'.png'))
