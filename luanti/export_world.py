"""Copy just the playable map, art and welcome mod into a NEW save."""
import json,shutil,sys
from pathlib import Path
def export(world,target):
    target.mkdir(parents=True,exist_ok=False)
    for f in ('map.sqlite','map_meta.txt','env_meta.txt','world.mt'):
        shutil.copyfile(world/f,target/f)
    mods=target/'worldmods'
    shutil.copytree(Path(__file__).resolve().parent/'juniper',mods/'juniper')
    spawn=mods/'juniper_start'
    spawn.mkdir()
    (spawn/'mod.conf').write_text('name = juniper_start\ndepends = juniper\n')
    r=json.loads((world/'shot.json').read_text())['radius']
    (spawn/'init.lua').write_text("""core.register_on_newplayer(function(p)
 local name=p:get_player_name()
 core.after(0.45,function()
  local builder=core.get_player_by_name(name)
  if not builder then return end
  local pos=vector.new(4,0,-%d)
  builder:set_pos(pos)
  builder:set_look_horizontal(core.dir_to_yaw(vector.direction(pos,vector.new(0,3,-2))))
  builder:set_look_vertical(-.18)
 end)
end)
core.register_on_joinplayer(function(p)
 p:set_lighting({shadows={intensity=.46}})
end)
""" % (r+3))
if __name__=='__main__':export(Path(sys.argv[1]),Path(sys.argv[2]))
