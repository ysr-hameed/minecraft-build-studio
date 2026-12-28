"""Original procedural instrumental score for the offline Actions renderer.

Every voice is synthesized from oscillators or filtered noise. No sampled
instruments, song files, transcriptions or remote music services are used.
"""
from functools import lru_cache
import hashlib
import random

def manifest(doc):
    key=doc['daily']['date']+'|'+doc['title']+'|'+str(doc['daily']['shape'])
    return dict(generator='juniper-v1',seed=hashlib.sha256(key.encode()).hexdigest()[:16],
                ai=True,credit='Original music by BlockSaaz · generated in Juniper',
                evidence='Juniper score.py v1, oscillators and generated percussion only')

def arrange(track,rate,entry,short,events):
    import numpy as np
    seed=int(entry['seed'],16)+(1 if short else 0)
    rng=random.Random(seed)
    bpm=rng.randrange(106,122) if short else rng.randrange(78,97)
    beat=60/bpm
    root=rng.randrange(46,54)
    scale=rng.choice([(0,2,4,5,7,9,11),(0,2,3,5,7,9,10),(0,2,4,5,7,9,10)])
    def note(step):
        octv,index=divmod(step,7)
        return root+scale[index]+12*octv
    color=rng.uniform(.18,.65)
    @lru_cache(maxsize=120)
    def tone(voice,midi,length):
        t=np.arange(int(rate*length*beat),dtype=np.float32)/rate
        phase=2*np.pi*(440*2**((midi-69)/12))*t
        attack=.008
        noise=np.random.default_rng(seed+midi)
        if voice=='bass':
            wave=(np.sin(phase)+.22*np.sin(phase*2))*np.exp(-2*t)
        elif voice=='pad':
            attack=.21
            wave=(np.sin(phase)+.53*np.sin(phase*1.002)+.21*np.sin(phase*2))*np.exp(-.52*t)
        elif voice=='pluck':
            wave=(np.sin(phase)+color*np.sin(phase*2)*np.exp(-5*t)+.15*np.sin(phase*3))*np.exp(-4*t)
        elif voice=='kick':
            wave=np.sin(2*np.pi*(47*t+2.3*(1-np.exp(-40*t))))*np.exp(-15*t)
        else:
            wave=np.diff(noise.standard_normal(len(t)+1,dtype=np.float32))*np.exp(-41*t)
        env=np.minimum(1,t/attack)*np.minimum(1,(t[-1]-t)/min(.18,t[-1]/3))
        return (wave*env).astype(np.float32)
    def play(when,voice,degree,length,vol,pan=.5):
        i=round(when*beat*rate)
        if i>=len(track):return
        wave=tone(voice,note(degree),length)[:len(track)-i]
        for ch,f in enumerate((1-pan,pan)):
            track[i:i+len(wave),ch]+=wave*(vol*f**.5)
    bars=int(len(track)/rate/beat/4)+1
    motif=rng.sample([0,2,4,7,9,11],4)
    chord=0
    for bar in range(bars):
        start=bar*4
        if bar%8==0:
            motif=motif[1:]+[rng.choice([0,2,4,7,9,11])]
            rhythm=sorted(rng.sample([0,.5,1,1.5,2,2.5,3,3.5],4 if short else 3))
        chord=0 if bar%8==0 or bar==bars-1 else rng.choice([k for k in (0,1,3,4,5) if k!=chord])
        for degree,pan in zip([0,2,4],[.27,.72,.5]):
            play(start,'pad',chord+degree,4.4,.017,pan)
        play(start,'bass',chord-7,2.8,.05)
        if short or bar%16 not in (0,1,14,15):
            for off in (0,2.5):play(start+off,'kick',0,.5,.042)
            for off in (.5,1.5,2.5,3.5):play(start+off,'hat',0,.25,.012,.65)
        if bar%8!=7:
            for j,off in enumerate(rhythm):
                degree=chord+motif[(j+bar//4)%4]
                play(start+off,'pluck',degree,1.5,rng.uniform(.035,.059),.4)
                play(start+off+.75,'pluck',degree,1,.011,.78)
    tone.cache_clear()
    # Dip just the music under placement sounds without suppressing footsteps.
    gain=np.ones(1+len(track)*100//rate,np.float32)
    for t,_,_ in events:gain[max(0,int(t*100)-4):int(t*100)+17]=.68
    gain=np.convolve(gain,np.ones(12)/12,'same')
    for i in range(0,len(track),rate):
        part=track[i:i+rate]
        part*=np.repeat(gain[i*100//rate:i*100//rate+100],rate//100)[:len(part),None]*(1 if short else .68)
