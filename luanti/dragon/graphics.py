"""Render transparent type and measured construction diagrams for the video compositor."""
from PIL import Image, ImageDraw, ImageFont
from functools import lru_cache
from pathlib import Path
from collections import Counter
from audience import label
import math
fonts=Path(__file__).resolve().parent.parent/'fonts'
white='#fffef6'; yellow='#ffda52'; dark='#131424'
@lru_cache(None)
def font(size,heading=False):
    return ImageFont.truetype(str(fonts/('BarlowCondensed_700Bold.ttf' if heading else 'SpaceGrotesk_700Bold.ttf')),size)
def card(shot,plan,short,target,catalog):
    w,h=(1080,1920) if short else (1920,1080)
    img=Image.new('RGBA',(w,h)); d=ImageDraw.Draw(img)
    key=shot['key']
    n=shot['n']
    def txt(x,y,s,size,color=white,heading=False,edge=0,width=w-140,anchor='lt'):
        while size>14 and font(size,heading).getlength(s)>width:size-=1
        ft=font(size,heading)
        if edge:d.text((x+2,y+5),s,font=ft,fill=dark,anchor=anchor,stroke_width=edge,stroke_fill=dark)
        d.text((x,y),s,font=ft,fill=color,anchor=anchor,stroke_width=edge,stroke_fill=dark)
    def badge(x,y,s):
        width=math.ceil(font(25).getlength(s))+36
        d.rounded_rectangle((x,y,x+width,y+44),radius=9,fill=yellow)
        txt(x+18,y+12,s,25,dark)
    if not shot['title']:
        img.save(target);return
    if short:
        y=242 if n else 222
        if n:txt(540,y,shot['badge'],36,yellow,True,3,anchor='mt')
        else:txt(540,y,'FOR MINECRAFT BUILDERS',35,white,True,3,anchor='mt')
        txt(540,y+54,shot['title'].upper(),76 if n else 133,white if n else yellow,True,5,840,'mt')
    else:
        bottom=shot['badge'].startswith('BLOCKSAAZ')
        y=758 if bottom else 64
        for j in range(300):
            o=int(162*(1-j/300)**2)
            t=(h-j-1 if bottom else j)
            d.line((0,t,w,t),fill=(4,7,17,o))
        badge(72,y,shot['badge'])
        txt(70,y+60,shot['title'].upper(),110 if bottom else 71,white,True,3,1350)
        if shot['note']:
            if not bottom:
                for j in range(220):d.line((0,h-1-j,w,h-1-j),fill=(6,6,18,int(210*(1-j/220)**1.55)))
            txt(73,951 if bottom else 968,shot['note'],40,white,False,2,1730)
        if n:
            row=plan['shots'][n-1]
            blocks=row['blocks']
            # Sparse orthographic inlay. It uses the exact final cells of this lesson.
            axes=(0,2) if row['tilt']>=30 else (0,1)
            proj={(b[0],b[axes[1]]):b[3] for b in blocks}
            x0=min(x for x,y in proj);x1=max(x for x,y in proj)
            y0=min(y for x,y in proj);y1=max(y for x,y in proj)
            nx,ny=x1-x0+1,y1-y0+1
            d.rounded_rectangle((1608,60,1850,278),radius=17,fill=(10,15,29,214))
            scale=min(193/nx,128/ny)
            common=Counter(b[3] for b in blocks).most_common(1)[0][0]
            for (x,y),m in proj.items():
                a=1729+(x-x0-nx/2)*scale
                b=147+(y1-y-ny/2)*scale
                col=white if m==common else yellow
                d.rectangle((a,b,a+scale-.48,b+scale-.48),fill=col)
            txt(1729,234,f'{nx} × {ny}   '+('TOP' if axes[1]==2 else 'FRONT'),24,white,anchor='mt')
            mat=label(common,catalog)
            amount=sum(b[3]==common for b in blocks)
            material=f'{amount:,} × {mat}'
            d.rounded_rectangle((70,875,108+font(29).getlength(material),929),radius=11,fill=(10,15,29,212))
            txt(89,889,material,29,yellow)
            d.rectangle((0,1072,w,1080),fill=(6,6,18,165))
            d.rectangle((0,1072,w*n/len(plan['shots']),1080),fill=yellow)
    img.save(target,compress_level=1)
