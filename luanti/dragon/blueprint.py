"""An offline, measured, searchable by layer companion to every tutorial."""
import json,html
from collections import Counter
from editorial import inspect
from pathlib import Path

def export(root,path):
    p,_,db=inspect(root)
    mapping={m:[k,db.nodes[k]['description']] for (m,o),k in db.materials(p).items()}
    data=json.dumps(dict(rows=p['shots'],legend=mapping),ensure_ascii=False,separators=(',',':')).replace('<','\\u003c')
    total=sum(len(s['blocks']) for s in p['shots'])
    action=('Light the inside edge of the obsidian with flint and steel in Mineclonia. '
        'Keep the opening clear. Our demo has a second lit frame in the Nether at the same X and Z origin.' if p['portal'] else '')
    template=Path(__file__).with_name('guide.html').read_text()
    path.write_text(template.replace('%%TITLE%%',html.escape(p['title'])).replace('%%TOTAL%%',f'{total:,}').replace('%%ACTION%%',action).replace('%%DATA%%',data))
if __name__=='__main__':
    import sys
    export(*map(Path,sys.argv[1:3]))
