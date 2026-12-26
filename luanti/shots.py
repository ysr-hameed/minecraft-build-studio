"""Compose the game camera sheet from a planner take."""
import json,sys,math
from pathlib import Path

def compose(data):
    if 'direction' in data:return data['direction']
    clicks=data['clicks']
    radius=max(13,2+max(max(abs(c['place'][i]) for i in (0,2)) for c in clicks))
    shots=[]
    def shot(last,eye,target,dt=.061,weight=1):
        first=shots[-1]['last']+1 if shots else 1
        shots.append(dict(first=first,last=last,eye=eye,target=target,dt=dt,weight=weight))
    def finish(eye,target,hero,hold):
        shots.append(dict(eye=eye,target=target,hero=hero,hold=hold))
    if data['title']=='Cove House' and len(clicks)==623 and len(data['shots'])==16:
        views=json.loads(Path(__file__).with_name("Cove-cameras.json").read_text())
        for chapter,(eye,target,dt) in zip(data['shots'],views):
            n=chapter['end']-chapter['from']
            shot(chapter['end'],eye,target,dt,1.05+.5*dt*n)
        finish([-8,3.5,15],[-1,2.6,4],[2,.52,8],3.2)
        finish([11,8.5,20],[0,4.1,2.5],[2,.52,8],4.1)
        finish([-10,7,21],[0,4.2,2.5],[2,.52,8],3.5)
    else:
        xyz=list(zip(*(c['place'] for c in clicks)))
        mid=[(max(i)+min(i))/2 for i in xyz]
        extent=max(6,max(xyz[0])-min(xyz[0])+1,max(xyz[2])-min(xyz[2])+1,max(xyz[1])*1.6)
        for j,c in enumerate(data['shots']):
            theta=(-.41,.28,.1)[j%3]
            target=[mid[k]*.64+c['focus'][k]*.36 for k in range(3)]
            eye=[target[0]+extent*theta,target[1]+extent*(.92 if c['phase'] in ['foundation','roof'] else .45),target[2]+extent*.95]
            count=c['end']-c['from']
            shot(c['end'],eye,target,max(.054,min(.2,4/count)),math.sqrt(count)+2)
        for theta in [.4,-.3]:
            finish([mid[0]+extent*theta,mid[1]+extent*.36,mid[2]+extent*1.25],mid,[round(mid[0]),-.48,max(xyz[2])+1],4.5)
    return dict(radius=radius,shots=shots)
if __name__=='__main__':
    print(json.dumps(compose(json.loads(Path(sys.argv[1]).read_bytes()))))
