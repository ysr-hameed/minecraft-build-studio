"""Run after example.py and the portrait render. Recipe graphics over prior gameplay."""
import subprocess as sp
from PIL import Image, ImageDraw, ImageFont
from functools import lru_cache
source='pool-edit/Short.mp4'
out='Crafting-Table.mp4'
@lru_cache(None)
def font(n): return ImageFont.truetype('DejaVuSans-Bold.ttf',n)
ink='#0b1d23'
mint='#75f6cb'
cream='#fff3dd'
def label(x,y,s,size,c=cream):
    assert font(size).getlength(s)<690
    draw.text((x,y),s,fill=c,font=font(size),anchor='mm')
def grid(filled,log=False):
    for i in range(4):
        x=234+(i%2)*128
        y=774+(i//2)*128
        draw.rounded_rectangle([x,y,x+116,y+116],12,'#233942',outline='#42616b',width=2)
        if i>=filled: continue
        if log:
            for j,c in enumerate(['#714126','#dfac67','#ad6e40','#e7b676','#bd8151']):
                k=12+j*10
                draw.rectangle([x+k,y+k,x+116-k,y+116-k],c)
        else:
            for j in range(4):
                a=y+13+23*j
                draw.rectangle([x+12,a,x+104,a+20],['#da9c57','#edb56e'][j%2])
                draw.line((x+12,a,x+104,a),fill='#ffdb97',width=3)
                b=x+35+45*(j%2)
                draw.line((b,a,b,a+20),fill='#94512e',width=3)
dec=sp.Popen(['ffmpeg','-loglevel','error','-ss','1.5','-i',source,'-t','18','-vf','crop=720:660:0:310','-pix_fmt','rgb24','-f','rawvideo','-'],stdout=sp.PIPE)
enc=sp.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s','720x1280','-r','24','-i','-','-ss','1.5','-i',source,'-map','0:v','-map','1:a:0','-t','18','-af','afade=t=out:st=17.6:d=0.4','-c:a','aac','-c:v','libx264','-crf','18','-preset','veryfast','-pix_fmt','yuv420p','-movflags','+faststart',out],stdin=sp.PIPE)
for f in range(432):
    im=Image.new('RGB',(720,1280),ink)
    im.paste(Image.frombytes('RGB',(720,660),dec.stdout.read(720*660*3)),(0,0))
    draw=ImageDraw.Draw(im,'RGBA')
    draw.rounded_rectangle((34,39,638,118),16,(7,24,29,225))
    label(336,79,'ONE LOG  /  CRAFTING TABLE',34,mint)
    draw.rectangle((0,657,round(720*(f+1)/432),663),mint)
    if f<144:
        step='01    /    INVENTORY GRID'
        hint='Place 1 oak log in any slot' if f<84 else 'Take all 4 oak planks'
        grid(1,True)
    elif f<322:
        step='02    /    INVENTORY GRID'
        hint='Put 1 plank in each slot'
        grid(min(4,1+(f-144)//28))
    else:
        step='03    /    TAKE THE OUTPUT'
        hint='Take your crafting table'
        grid(4)
    label(350,715,step,27,mint)
    label(350,1074,hint,38)
    label(350,1133,'Recipe guide   /   Pool house footage',22,'#a8bbc0')
    enc.stdin.write(im.tobytes())
enc.stdin.close()
assert dec.wait()==0 and enc.wait()==0
sp.run(['ffmpeg','-v','error','-xerror','-i',out,'-f','null','-'],check=True)
