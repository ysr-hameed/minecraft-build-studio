"""Create timed instructions and measured plans directly from the Solstice take."""
import csv,json,sys,math
from pathlib import Path
from collections import Counter
from PIL import Image,ImageDraw,ImageFont
HEADER='''[Script Info]
ScriptType: v4.00+
PlayResX: 1280
PlayResY: 720
ScaledBorderAndShadow: yes
[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Text,DejaVu Sans,29,&H00FFFFFF,&H00FFFFFF,&H001B1710,&H00000000,-1,0,0,0,100,100,0,0,1,0,0,7,0,0,0,1
[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text'''
palette={
 'white_concrete':('Silver sandstone block','default:silver_sandstone_block','S','ECE5D7'),
 'oak_planks':('Wooden planks','default:wood','W','DDA15E'),
 'dark_oak_planks':('Jungle wood planks','default:junglewood','J','894F35'),
 'acacia_planks':('Acacia planks','default:acacia_wood','A','BA6538'),
 'black_concrete':('Obsidian block','default:obsidian_block','B','344052'),
 'light_blue_stained_glass':('Obsidian glass','default:obsidian_glass','G','78CED3'),
 'sea_lantern':('Mese lamp','default:meselamp','L','FFCE53'),
 'bookshelf':('Bookshelf','default:bookshelf','F','D9806A'),
 'cyan_concrete':('Cyan wool','wool:cyan','C','27968B'),
 'smooth_quartz':('Tin block','default:tinblock','T','B1BCCF'),
 'glass':('Glass','default:glass','P','B3EAFB'),
 'oak_leaves':('Leaves','default:leaves','H','69AE55'),
 'water_bucket':('Water source','default:water_source','~','397EC5')}
# Indices refer to the camera book, never to approximate clock times.
lessons=[
(69,'Solstice House','A 13 × 7 home with a rooftop terrace and a pool'),
(1,'Foundation','Face the entrance. Lay 13 sandstone blocks from the left.'),
(2,'Foundation','Turn at the corner. Add 6 down the right side.'),
(3,'Foundation','Lay 12 across the back, then 5 to close the left side.'),
(5,'Oak floor','Fill the 11 × 5 centre with 55 wooden planks.'),
(7,'Oak floor','Reverse direction after each row. Keep the floor flush.'),
(10,'Corner posts','Raise all four corners 4 blocks above the floor.'),
(14,'Rear frame','Span 11 blocks between posts at heights 1 and 4.'),
(16,'Rear frame','Add two dark uprights, 4 blocks in from each corner.'),
(17,'Side walls','Set a 4-high acacia post just inside each corner.'),
(19,'Side walls','Bridge each 3-wide gap with obsidian at height 4.'),
(21,'Windows','Fill the three rear openings with 18 glass blocks.'),
(22,'Windows','Fill both 3 × 3 side windows with glass.'),
(24,'Entrance','Frame a 1-wide door with two 4-high jungle wood posts.'),
(25,'Entrance','Add two acacia columns inside the right corner.'),
(26,'Entrance','Cap both front windows with 4 obsidian blocks each.'),
(28,'Front glazing','Fill the left 4 × 3 and right 2 × 3 openings.'),
(30,'Entrance','Place a lamp above the doorway.'),
(31,'Stairs','Build 2 wide and 5 deep. Rise 1 block per row.'),
(32,'Reading corner','Place 5 bookshelves in a row and 3 on top. Add lamps at both ends.'),
(34,'Reading corner','Use 8 cyan wool blocks for the seat and 4 for the back.'),
(35,'Upper deck','At height 5, leave a 2 × 2 stairwell at the back right.'),
(36,'Upper deck','Continue across the full 13-block width.'),
(37,'Balcony','Project the floor 2 rows past the front wall.'),
(38,'Upper deck','Close the rear edge with 13 sandstone blocks.'),
(39,'Loft','Set the 7 × 5 loft one block in from the left edge.'),
(40,'Loft','Space the rear posts 3 panes apart, then 1 pane apart.'),
(41,'Loft','Build the sides 3 high. Leave a doorway on the right.'),
(43,'Bedroom','Set a 2 × 2 tin platform between two lamps.'),
(44,'Loft windows','Raise the front posts 3 high. Fill the 5 × 3 opening with glass.'),
(46,'Roof','Build a 7 × 7 obsidian canopy at height 9.'),
(49,'Roof trim','Run 6 sandstone blocks along each side.'),
(51,'Roof trim','Join the ends with a row of 9 white blocks.'),
(52,'Balcony','Place 7 glass blocks between two lamps.'),
(53,'Pergola','Raise two 3-high acacia posts. Leave 3 spaces between.'),
(54,'Pergola','Join the posts with the dark beam. Run 4 rows back.'),
(56,'Pool terrace','Run three rows of 13 planks out from the entrance.'),
(57,'Pool terrace','Leave a 6 × 3 basin, one block in from the left.'),
(59,'Pool terrace','Close the front with 2 rows of 13 planks.'),
(60,'Hedges','Run two 10-block hedges, 2 blocks high.'),
(62,'Garden lights','Put lamps on blocks 1, 5 and 10 of each hedge.'),
(64,'Planter','Add a 6 × 2 hedge along the right side of the deck.'),
(65,'Pool','Pour water into all 18 spaces.'),
(66,'Poolside','The finished deck is 13 blocks wide and 8 deep.')]
chapters=[(69,'Solstice House'),(1,'Outline the 13 × 7 foundation'),(5,'Lay the oak floor'),(10,'Raise the posts and beams'),(21,'Glaze the walls and frame the door'),(31,'Build stairs and furnish the reading corner'),(35,'Leave the stairwell and extend the balcony'),(39,'Build the upper bedroom'),(46,'Cover the roof and fit the glass rail'),(53,'Frame the pergola'),(56,'Build the deck around the pool'),(60,'Plant the hedges and fill the pool'),(66,'Poolside to dusk')]
def stamp(t):return f'{int(t)//60:02}:{int(t)%60:02}'
def cue(t):
    n=round(t*100)
    return f'0:{n//6000:02}:{n//100%60:02}.{n%100:02}'
def sheets(dest,data):
    directory=dest/'Blueprints';directory.mkdir(exist_ok=True)
    bg='#112330'; accent='#78E4C6'; ink='#F6F2E7'; muted='#B2C6CE'
    def f(n,bold=False):return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans'+('-Bold' if bold else '')+'.ttf',n)
    font=f(20,True);axis=f(19);title=f(44,True);sub=f(23);count=f(23,True)
    for level in range(10):
        layer={(x,z):c['item'] for c in data['clicks'] for x,y,z in [c['place']] if y==level}
        img=Image.new('RGB',(1480,1140),bg);d=ImageDraw.Draw(img)
        def line(x,y,s,face=font,c=ink,anchor='lm'):d.text((x,y),s,fill=c,font=face,anchor=anchor)
        line(64,55,'SOLSTICE    /    BUILD PLANS                                        LUANTI     +     JUNIPER',font,accent)
        name=['Foundation, deck and pool','Living room and hedges','Windows and seating','Stairs and door posts','Beams and lintels','Upper deck and stairwell','Bedroom and balcony','Upper glazing','Upper lintels','Canopy and pergola'][level]
        line(64,121,f'{level:02}    {name}',title)
        line(64,177,'One square per block. Read from the front left. The foundation is level 0.',sub,muted)
        x0=122;y0=257;size=50
        for n in range(15):
            line(x0+size*n+25,y0-22,str(n+1),axis,muted,'mm')
            line(x0-30,y0+size*n+25,str(15-n),axis,muted,'mm')
            for m in range(15):
                x=x0+size*n;y=y0+size*m
                key=layer.get((n-7,m-4))
                col='#'+palette[key][3] if key else '#1F3847'
                d.rectangle((x,y,x+47,y+47),fill=col)
                if key:line(x+24,y+24,palette[key][2],font,ink if key in ('dark_oak_planks','black_concrete','water_bucket') else bg,'mm')
        line(496,1055,'FRONT    /    POOL AND ENTRANCE',font,accent,'mm')
        line(940,268,'MATERIALS ON THIS LEVEL',font,accent)
        for i,(key,n) in enumerate(Counter(layer.values()).most_common()):
            label,node,code,c=palette[key];y=329+51*i
            d.rectangle((941,y-16,974,y+16),fill='#'+c)
            line(990,y,code,font,accent);line(1027,y,label,axis);line(1395,y,str(n),font,ink,'rm')
        line(940,897,f'{len(layer)} placements',count)
        line(940,953,'Grid includes both hedge rows.',axis,muted)
        line(940,987,'Row 1 faces the pool. Row 15 is the rear.',axis,muted)
        line(940,1021,'Blank squares stay empty at this level.',axis,muted)
        img.save(directory/f'{level+1:02}-Level-{level}.png')
def guide(data,edit,dest):
    dest.mkdir(parents=True,exist_ok=True)
    shots={s['index']:s for s in edit}
    assert len(shots)==69 and len(data['clicks'])==728
    (dest/'Chapters.txt').write_text(''.join(f"{stamp(shots[i]['at'])}  {name}\n" for i,name in chapters))
    (dest/'Steps.txt').write_text('SOLSTICE HOUSE   /   LUANTI\n\nThe 13 × 7 house is centred on columns 2–14, rows 9–15 of the complete 15 × 15 garden plot. The entrance is at column 8, row 9. Row numbers increase toward the rear.\n\n'+
        ''.join(f"{stamp(shots[i]['at'])}    {label}    {note}\n" for i,label,note in lessons))
    with (dest/'Materials.csv').open('w',newline='') as fp:
        w=csv.writer(fp);w.writerow(['Key','Luanti material','Node','Placements'])
        for k,n in data['items'].items():
            label,node,key,c=palette[k];w.writerow([key,label,node,n])
    with (dest/'Blocks.csv').open('w',newline='') as fp:
        w=csv.writer(fp);w.writerow(['Action','Shot','Level','Column','Row','Luanti x','Luanti y','Luanti z','Node','Player x','Player y','Player z','Shot start (seconds)'])
        for i in range(1,66):
            s=shots[i]
            for k in range(s['first'],s['last']+1):
                c=data['clicks'][k-1];x,y,z=c['place'];u,v,t=c['stride']
                w.writerow([k,i,y,x+8,11-z,x,y,-z,palette[c['item']][1],round(u,3),v,round(-t,3),s['at']])
    sheets(dest,data)
    out=[HEADER]
    for j,(i,label,note) in enumerate(lessons):
        start=shots[i]['at']
        end=shots[lessons[j+1][0]]['at'] if j+1<len(lessons) else shots[67]['at']
        if i==69:
            start+=.45
            end=shots[i]["at"]+shots[i]["frames"]/25
        def event(layer,body):
            out.append(f'Dialogue: {layer},{cue(start)},{cue(end-.05)},Text,,0,0,0,,{{\\fad(100,110)}}'+body)
        w=max(430,int(ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',26).getlength(note))+55)
        event(0,r'{\pos(32,26)\p1\1c&H251C12&\alpha&H1C&}m 0 0 l %d 0 %d 86 0 86'% (w,w))
        event(1,r'{\pos(32,26)\p1\1c&HCBEF77&}m 0 0 l 5 0 5 86 0 86')
        event(2,r'{\pos(54,37)\fs20\fsp2\1c&HCBEF77&}'+label.upper())
        event(2,r'{\pos(53,65)\fs29}'+note)
    (dest/'Guide.ass').write_text('\n'.join(out)+'\n')
if __name__=='__main__':
    root=Path(sys.argv[1])
    guide(json.loads((root/'take.json').read_text()),json.loads((root/'edit.json').read_text()),Path(sys.argv[2]))
