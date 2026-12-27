"""Measured detail drawings for the tutorial. Each square is one actual cell."""
import csv, re, textwrap
from collections import Counter
from lessons import cue, stamp, lessons
from supplies import NODES, name

def insert(ordered,duration):
    groups={}
    for s in ordered:
        if 'first' not in s or s['label']=='Dig':continue
        key=s.get('chapter') or max(i for i,_,_ in lessons if i<=s['index'])
        groups.setdefault(key,[]).append(s)
    if len(groups)<3:return duration
    chosen={}
    for k,g in groups.items():
        s=g[0]
        note=s.get('guide') or next(x[2] for x in lessons if x[0]==k)
        phase=s['label'].lower()
        if not chosen:label='Starting outline'
        elif phase=='access' or 'stairs' in phase:label='Stair profile'
        elif re.search(r'moon lantern|skylight|telescope|beacon|archway|waterfall',note,re.I):label='Feature detail'
        elif phase=='upper' or 'upper deck' in phase:label='Upper floor'
        elif phase=='roof' or 'canopy' in phase:label='Roof course'
        elif re.search(r'pond|basin|pool coping',note,re.I):label='Water garden'
        elif phase=='shell' or 'corner posts' in phase:label='Wall layout'
        else:continue
        if label=='Water garden' and not re.search(r'outline|coping|basin',note,re.I):continue
        if label=='Roof course' and 'hip roof' in note and 'hip roof' not in chosen.get(label,(None,''))[1]:
            chosen[label]=(g,note)
        chosen.setdefault(label,(g,note))
    factor=sum(s['weight'] for s in ordered)/duration
    for j,(label,(g,note)) in enumerate(chosen.items(),1):
        pos=ordered.index(g[0])
        plate=dict(ordered[0],plate=j,label=label,events=[],index=-100-j,
                   begin=g[0]['first'],through=g[-1]['last'],note=note,weight=5*factor)
        ordered.insert(pos,plate)
        duration+=5
    return duration

def drawing(doc,s):
    cells=[(c['place'],NODES[c['item']]) for c in doc['clicks'][s['begin']-1:s['through']]]
    xs,ys,zs=zip(*(p for p,_ in cells))
    w,h,d=[max(a)-min(a)+1 for a in (xs,ys,zs)]
    if d==1 and h>1:
        view='Front elevation'
        def project(x,y,z):return x-min(xs),max(ys)-y
    elif w==1 and h>1:
        view='Side elevation'
        def project(x,y,z):return max(zs)-z,max(ys)-y
    else:
        view='Top view'
        def project(x,y,z):return x-min(xs),max(zs)-z
    grid={}
    for p,node in sorted(cells,key=lambda c:c[0][1]):
        key=project(*p)
        grid[key]=(node,grid.get(key,(None,0))[1]+1)
    return view,grid,(w,h,d),Counter(n for _,n in cells),min(ys)

def render(doc,edit,dest):
    art=[]
    ink='F3F6FD'
    mint='C2E982'
    gold='74CFFF'
    quiet='CBBBA8'
    palette=[gold,mint,'F4B883','9981FE','EEA9C3','8DE6FE']
    def event(layer,content):
        art.append(f'Dialogue: {layer},{cue(start)},{cue(end)},Text,,0,0,0,,'+r'{\fad(90,90)}'+content)
    def box(x,y,w,h,c,layer=7):
        event(layer,r'{\pos(%d,%d)\p1\1c&H%s&}m 0 0 l %d 0 %d %d 0 %d'%(x,y,c,w,w,h,h))
    def label(x,y,t,size=26,color=ink,align=7):
        clean=re.sub(r'[{}\\\r\n]',' ',str(t))
        event(9,r'{\an%d\pos(%d,%d)\fs%d\1c&H%s&}'%(align,x,y,size,color)+clean)
    times=[]
    with (dest/'Details.csv').open('w',newline='') as f:
        out=csv.writer(f)
        out.writerow(['Time','Detail','View','Width','Height','Depth','First action','Last action'])
        for s in edit:
            if 'plate' not in s:continue
            start=s['at']
            end=start+s['frames']/25
            title=s['label']
            times.append((stamp(start),title))
            view,grid,(w,h,d),materials,level=drawing(doc,s)
            out.writerow([stamp(start),title,view,w,h,d,s['begin'],s['through']])
            cols,rows=[max(a)+1 for a in zip(*grid)]
            cell=min(74,525//cols,367//rows)
            x0=375-cols*cell//2
            y0=346-rows*cell//2
            box(50,44,1180,632,'261B10')
            box(50,44,1180,5,mint)
            box(80,136,590,435,'362818')
            label(84,81,'DETAIL   %02d     /     %s'%(s['plate'],view.upper()),23,mint)
            label(1190,81,'ACTIONS   %03d – %03d'%(s['begin'],s['through']),21,quiet,9)
            ranked=materials.most_common()
            colors={node:palette[min(i,5)] for i,(node,_) in enumerate(ranked)}
            for j in range(rows):
                for i in range(cols):
                    node,n=grid.get((i,j),(None,0))
                    a,b=x0+i*cell,y0+j*cell
                    box(a,b,cell-1,cell-1,colors.get(node,'4C3924'),8)
                    if n>1 and cell>=16:label(a+cell/2,b+cell/2,n,min(cell-2,23),'291B0E',5)
            label(375,547,'FRONT EDGE' if view=='Top view' else ('FRONT  →  BACK' if view=='Side elevation' else 'BASE'),18,quiet,5)
            label(714,146,title,39)
            label(714,205,f'{w} wide    ×    {d} deep    ×    {h} high',26,gold)
            label(714,252,f'Base level  {level}     /     {sum(materials.values())} actions',22,quiet)
            for i,line in enumerate(textwrap.wrap(s['note'],32)[:4]):label(714,302+32*i,line,26)
            for i,(node,num) in enumerate(ranked[:4]):
                y=460+i*35
                box(716,y+4,17,17,colors[node],8)
                label(753,y,name(node),23)
                label(1180,y,'× '+str(num),23,ink,9)
            if len(ranked)>4:label(714,606,'More materials in the step list',18,quiet)
            stacked=any(n>1 for _,n in grid.values())
            note='One square per block. Leave dark squares clear in this step.'
            if stacked:note='Numbers count blocks along the viewing direction.' if view!='Top view' else 'Numbers show stack heights. Colour shows the top block.'
            label(83,619,note,21,mint)
    with (dest/'Guide.ass').open('a') as f:f.write('\n'.join(art)+'\n')
    chapters=dest/'Chapters.txt'
    lines=chapters.read_text().splitlines()
    lines.extend(f'{t}  Detail • {title}' for t,title in times)
    lines.extend(f"{stamp(s['at'])}  Materials • page {s['page']+1}" for s in edit if 'page' in s)
    chapters.write_text('\n'.join(sorted(lines,key=lambda line:line.split()[0]))+'\n')
