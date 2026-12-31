"""An offline, measured, searchable by layer companion to every tutorial."""
import json,html
from audience import describe,stats,outline,label,OPTIONS
from editorial import inspect
from pathlib import Path

def export(root,path):
    p,_,db=inspect(root)
    from sequence import palette
    names=palette(p)
    mapping={m:[k,names[m].replace('_',' ').title(),OPTIONS.get(m,''),'minecraft:'+names[m]]
             for (m,o),k in db.materials(p).items()}
    data=json.dumps(dict(rows=p['shots'],legend=mapping),ensure_ascii=False,separators=(',',':')).replace('<','\\u003c')
    total=sum(len(s['blocks']) for s in p['shots'])
    action=outline(p)
    _,swaps=stats(p,db)
    if swaps:action+='  Optional Minecraft swaps · '+'  /  '.join(swaps)
    template=Path(__file__).with_name('guide.html').read_text()
    path.write_text(template.replace('%%TITLE%%',html.escape(describe(p)[0])).replace('%%TOTAL%%',f'{total:,}').replace('%%ACTION%%',html.escape(action)).replace('%%DATA%%',data))
if __name__=='__main__':
    import sys
    export(*map(Path,sys.argv[1:3]))
