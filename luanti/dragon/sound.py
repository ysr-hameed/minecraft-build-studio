"""Use the project's offline Juniper score with fresh placement and transition Foley."""
import numpy as np, sys, wave, hashlib
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import score
def soundtrack(path,plan,edl,short):
    rate=48000
    seed=hashlib.sha256((plan['title']+'|'+str(plan['seed'])).encode()).hexdigest()[:16]
    rng=np.random.default_rng(int(seed,16))
    track=np.zeros((sum(s['frames'] for s in edl)*(rate//25),2),np.float32)
    now=0;events=[]
    def fx(when,seconds,hz,strength,air,pan=.5,mode='hit'):
        idx=round(when*rate)
        if idx>=len(track):return
        n=min(len(track)-idx,round(seconds*rate))
        t=np.arange(n)/rate
        noise=rng.normal(size=n)
        wind=np.convolve(noise,np.ones(14)/6,'same')
        if mode=='hit':
            body=np.sin(2*np.pi*(hz*t+1.7*(1-np.exp(-42*t))))*.78
            signal=(body+air*wind*.55+noise*.35*np.exp(-80*t))*np.exp(-8*t/seconds)
        elif mode=='sweep':
            signal=(wind*.48+np.sin(2*np.pi*(hz*t+hz*.22*t*t))*.49)*np.sin(np.pi*t/seconds)**2
        else:
            signal=(np.sin(2*np.pi*hz*t)+np.sin(2*np.pi*hz*1.005*t)+wind*.4)*np.sin(np.pi*t/seconds)*.32
        signal*=np.minimum(1,t*900)*np.minimum(1,(t[-1]-t)*700)
        for i,p in enumerate((1-pan,pan)):track[idx:idx+n,i]+=strength*np.sqrt(p)*signal
    for cut in edl:
        d=cut['frames']/25;key=cut['key']
        if 'hits' in cut:
            for t in cut['hits']:
                events.append((now+t,None,None))
                fx(now+t,.19,rng.uniform(110,185),.22,.78,rng.uniform(.4,.6))
        elif cut['n']:
            row=plan['shots'][cut['n']-1]
            count=len(row['blocks'])
            for t in np.arange(.06,d-.35,max(.14,min(.28,d/count))):
                if rng.random()<.16:continue
                events.append((now+t,None,None))
                fx(now+t,.18,rng.uniform(100,210),rng.uniform(.09,.18),.85,rng.uniform(.24,.76))
        if key in ('ignite','reveal','finish','nether','mouth') or key.startswith('travel'):
            at=now+(1.15 if key=='ignite' else 0)
            fx(at,.86,64,.33,.8)
            fx(at,min(2.65,d),52,.16,.55,mode='bed')
            fx(max(0,at-.28),.72,98,.13,1,mode='sweep')
        elif cut['n']%3==1 or key=='approach':
            fx(max(0,now-.25),.5,88,.085,1,mode='sweep')
        now+=d
    music=np.zeros_like(track)
    score.arrange(music,rate,dict(seed=seed),short,events)
    track+=music*1.14
    # Control transients, leave headroom and taper the final ring-out.
    track*=.085/max(.001,float(np.mean(track**2)**.5))
    track[-rate:]*=np.linspace(1,0,rate)[:,None]
    with wave.open(str(path),'wb') as out:
        out.setparams((2,2,rate,0,'NONE',''))
        out.writeframes((np.tanh(track)*28900).astype('<i2').tobytes())
