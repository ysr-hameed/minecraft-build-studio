"""Sync material and walking sounds from the pinned game to the edit."""
from pathlib import Path
import subprocess,wave
import numpy as np
from functools import lru_cache
RATE=48000
ROOT=Path(__file__).resolve().parent/'.runtime/games/minetest_game/mods/default/sounds'
@lru_cache(maxsize=40)
def sample(name):
    path=ROOT/('default_'+name+'.ogg')
    return np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-i',path,
        '-ac','1','-ar',str(RATE),'-f','f32le','pipe:1']),np.float32)
def mix(events,steps,duration,dest,*,doc=None,edit=None):
    track=np.zeros((int(RATE*duration),2),np.float32)
    media=(doc or {}).get('media',{})
    procedural=(media.get('track') or {}).get('generator')=='juniper-v1'
    if procedural:
        import os
        from score import arrange
        arrange(track,RATE,media['track'],os.getenv('JUNIPER_LAYOUT')=='portrait',events)
    rng=np.random.default_rng(89)
    def hit(t,name,gain,x):
        sound=sample(name)
        start=round(t*RATE)
        sound=sound[:len(track)-start]
        pan=np.clip(.5+x/40,.24,.76)
        track[start:start+len(sound)]+=sound[:,None]*np.sqrt([1-pan,pan])*gain
    last=-1
    for t,item,x in events:
        if t-last<.104:continue
        last=t
        n=str(rng.integers(1,3))
        name='place_node_hard.'+n
        if item=='dig':name='dug_node.'+n
        elif 'glass' in item:name='glass_footstep'
        elif 'planks' in item or 'shelf' in item:name='place_node.'+n
        elif 'leaves' in item:name='grass_footstep.'+n
        elif item=='water_bucket':name='water_footstep.'+n
        hit(t,name,rng.uniform(.34,.51),x)
    for t,ground,x in steps:
        hit(t,ground+'_footstep.'+str(rng.integers(1,3)),.19,x)
    if media.get('track') and not procedural:
        from media import approved
        entry=media['track']
        song=Path(__file__).parent/'audio'/entry['file']
        approved(song,entry)
        # One bar of equal-power overlap at 120 BPM keeps the loop on the beat.
        bed=np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-i',
            song,'-ac','2','-ar',str(RATE),
            '-f','f32le','pipe:1']),np.float32).reshape(-1,2)
        import os
        short=os.getenv('JUNIPER_LAYOUT')=='portrait'
        overlap=RATE*2
        hop=len(bed)-overlap
        if hop<=overlap:raise ValueError('Music must exceed four seconds')
        bar=np.linspace(0,np.pi/2,overlap,dtype=np.float32)[:,None]
        loop=bed[:-overlap].copy()
        loop[:overlap]=bed[-overlap:]*np.cos(bar)+bed[:overlap]*np.sin(bar)
        offset=RATE*(12 if short else 2)
        duck=np.ones(duration*100,np.float32)
        for t,_,_ in events:
            a=max(0,int(100*t)-3)
            duck[a:a+22]=.72
        gain=np.convolve(duck,np.ones(16)/16,'same')
        for i in range(0,len(track),RATE):
            j=(offset+i)%hop
            music=loop[j:j+RATE]
            if len(music)<RATE:music=np.concatenate([music,loop[:RATE-len(music)]])
            volume=np.repeat(gain[i//480:i//480+100],480)
            track[i:i+RATE]+=music*(.67 if short else .49)*volume[:,None]
    if media.get('voice')=='slt' and edit is not None:
        from narration import speak
        speak(track,RATE,doc,edit)
    track[:RATE//8]*=np.linspace(0,1,RATE//8)[:,None]
    track[-RATE:]*=np.linspace(1,0,RATE)[:,None]
    with wave.open(str(dest),'wb') as f:
        f.setparams((2,2,RATE,0,'NONE','NONE'))
        f.writeframes((np.tanh(track*1.6)*31000).astype('<i2').tobytes())
