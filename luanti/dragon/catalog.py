"""Resolve real material identities from a live registry. Reject ambiguous aliases."""
from collections import defaultdict
from pathlib import Path
import json
HIDDEN={'mcl_fire:eternal_fire','mcl_lanterns:lantern_ceiling','mcl_core:lava_source','mcl_core:water_source'}

class Catalog:
    def __init__(self,path):
        self.nodes=json.loads(Path(path).read_text())
        self.lookup=defaultdict(list)
        for k in self.nodes:self.lookup[k.split(':')[-1]].append(k)
    def resolve(self,m,p=0):
        if m in self.nodes:k=m
        elif len(self.lookup.get(m,()))==1:k=self.lookup[m][0]
        else:raise ValueError('Unknown material '+m)
        v=self.nodes[k]
        if v['hidden'] and k not in HIDDEN:raise ValueError('Not buildable '+k)
        if not isinstance(p,int) or not 0<=p<=255:raise ValueError('Bad orientation')
        if p and v['param'] not in ('facedir','4dir','wallmounted','color','colorfacedir','color4dir') and not k.startswith('mcl_trees:leaves'):raise ValueError(k)
        if v['param']=='facedir' and p>23:raise ValueError(k)
        return k
    def materials(self,plan):
        return {(m,p):self.resolve(m,p) for m,p in set((b[3],b[4]) for s in plan['shots'] for b in s['blocks'])}
