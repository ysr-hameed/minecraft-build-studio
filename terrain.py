# Place hidden build materials before recording. Scenery is counted separately.
base=[(x,-2,z,10174 if x in (-4,-1) and z==6 else 10011) for z in (5,6,7) for x in range(-4,0)]
scenery=[(x,-1,z,10194) for x in (1,2,3) for z in range(6,15)]
for x in [-6,6]:
 for z in [4,10]:scenery.extend([(x,0,z,10020),(x,1,z,16541)])
