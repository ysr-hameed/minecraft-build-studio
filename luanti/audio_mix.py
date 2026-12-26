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
def mix(events,steps,duration,dest):
    track=np.zeros((int(RATE*duration),2),np.float32)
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
        if 'glass' in item:name='glass_footstep'
        elif 'planks' in item or 'shelf' in item:name='place_node.'+n
        elif 'leaves' in item:name='grass_footstep.'+n
        elif item=='water_bucket':name='water_footstep.'+n
        hit(t,name,rng.uniform(.34,.51),x)
    for t,ground,x in steps:
        hit(t,ground+'_footstep.'+str(rng.integers(1,3)),.19,x)
    track[-RATE:]*=np.linspace(1,0,RATE)[:,None]
    with wave.open(str(dest),'wb') as f:
        f.setparams((2,2,RATE,0,'NONE','NONE'))
        f.writeframes((np.tanh(track*1.6)*31000).astype('<i2').tobytes())
