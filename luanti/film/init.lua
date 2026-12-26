-- A Luanti worldmod for newly generated, private movie worlds.
local home = core.get_worldpath()
local function read(s)
 local f=assert(io.open(home.."/"..s,"r"))
 local t=f:read("*a");f:close();return t
end
local plan=core.parse_json(read("take.json"))
local config=core.parse_json(read("shot.json"))
local function mark(text)
 local f=assert(io.open(home.."/timeline.log","a"))
 f:write(core.get_us_time().." "..text.."\n");f:close()
end
local V=vector.new
local function loc(q) return V(q[1],q[2],-q[3]) end
local names={
 white_concrete="default:silver_sandstone_block",black_concrete="default:obsidian_block",gray_concrete="wool:dark_grey",light_gray_concrete="wool:grey",cyan_concrete="wool:cyan",red_concrete="wool:red",yellow_concrete="wool:yellow",
 smooth_quartz="default:tinblock",quartz_block="default:silver_sandstone_block",sandstone="default:sandstone",oak_planks="default:wood",birch_planks="default:aspen_wood",spruce_planks="default:pine_wood",dark_oak_planks="default:junglewood",acacia_planks="default:acacia_wood",
 glass="default:glass",light_blue_stained_glass="default:obsidian_glass",sea_lantern="default:meselamp",glowstone="default:meselamp",oak_leaves="default:leaves",birch_leaves="default:aspen_leaves",
 iron_block="default:steelblock",bookshelf="default:bookshelf",white_wool="wool:white",blue_wool="wool:blue",red_wool="wool:red",green_wool="wool:green",orange_wool="wool:orange",
 stone="default:stone",stone_bricks="default:stonebrick",cobblestone="default:cobble",bricks="default:brick",polished_blackstone="default:obsidian_block",prismarine_bricks="wool:cyan",gold_block="default:goldblock",moss_block="default:mossycobble",cut_copper="default:copperblock",water_bucket="default:water_source"
}
for id in pairs(plan.items) do assert(core.registered_nodes[names[id]],id) end
-- No target outline on the invisible camera.
for _,n in pairs(names) do core.override_item(n,{pointable=false}) end
local scenery=config.radius
local function site()
 local rng=PseudoRandom(6934)
 local vm=VoxelManip()
 local p1,p2=vm:read_from_map(V(-86,-8,-86),V(86,41,86))
 local area=VoxelArea:new({MinEdge=p1,MaxEdge=p2})
 local v=vm:get_data()
 local ids={}
 local function set(x,y,z,n)
  if not ids[n] then ids[n]=core.get_content_id(n) end
  v[area:index(x,y,z)]=ids[n]
 end
 local trees={}
 local flora={'flowers:rose','flowers:dandelion_yellow','flowers:dandelion_white','flowers:tulip','flowers:geranium'}
 for x=-85,85 do for z=-85,85 do
  local d=math.sqrt(x*x+z*z)
  local field=math.max(math.abs(x),math.abs(z))<=scenery
  local dist=d-scenery+math.sin(x*.3)+math.cos(z*.23)
  local y=-1
  if not field then
   y=math.floor(math.min(1,(dist-23)/20)*(10+5*math.sin(x*.16)+5*math.cos(z*.11)+3*math.sin((x+z)*.29)))-2
   y=math.max(-6,y)
   if dist<=6 then y=-1 end
   if dist>6 and dist<9 then y=-2 end
  end
  local shore=(not field and dist>5 and dist<=9)
  for iy=-7,y-1 do set(x,iy,z,iy<y-3 and 'default:stone' or 'default:dirt') end
  set(x,y,z,(shore or y< -2) and 'default:sand' or 'default:dirt_with_grass')
  for iy=y+1,-3 do set(x,iy,z,'default:water_source') end
  if field and (math.abs(x)>scenery-4 or math.abs(z)>scenery-3) and rng:next(1,7)==1 then
   set(x,y+1,z,flora[rng:next(1,#flora)])
  end
  if not field and not shore and y>=-1 then
   if (dist>25 and rng:next(1,32)==1) or (dist<=4 and z> -7 and rng:next(1,29)==1) then
    table.insert(trees,{x=x,y=y,z=z})
   elseif rng:next(1,9)==1 then set(x,y+1,z,flora[rng:next(1,#flora)])
   elseif rng:next(1,4)==1 then set(x,y+1,z,'default:grass_'..rng:next(1,4)) end
  end
 end end
 vm:set_data(v);vm:write_to_map()
 local base=core.get_modpath("default").."/schematics/"
 local tnames={'apple_tree','aspen_tree','pine_tree','small_pine_tree'}
 for _,pos in ipairs(trees) do
  if math.abs(pos.x)<80 and math.abs(pos.z)<80 then
   core.place_schematic(pos,base..tnames[rng:next(1,#tnames)]..".mts","random",nil,false,"place_center_x,place_center_z")
  end
 end
 core.fix_light(V(-80,-7,-80),V(80,40,80))
end
core.register_entity('film:worker',{
 initial_properties={physical=false,collide_with_objects=false,pointable=false,static_save=false,
 visual="mesh",mesh="character.b3d",textures={"jun_scout.png"},visual_size={x=1.08,y=1.08},glow=3,
 collisionbox={-.3,0,-.3,.3,1.85,.3},makes_footstep_sound=true}
})
core.register_entity('film:held',{
 initial_properties={physical=false,pointable=false,static_save=false,visual="wielditem",
 wield_item="default:wood",visual_size={x=.36,y=.36},glow=2,textures={'default:wood'}}
})
local player,worker,held,lastitem
local function camera(eye,center)
 local dir=vector.direction(eye,center)
 player:set_pos(vector.subtract(eye,V(0,1.47,0)))
 player:set_look_horizontal(core.dir_to_yaw(dir))
 player:set_look_vertical(-math.asin(dir.y))
end
local drift
core.register_globalstep(function(dt)
 if not drift or not player or not player:is_player() then return end
 drift.t=math.min(drift.t+dt/drift.hold,1)
 local k=drift.t*drift.t*(3-2*drift.t)
 camera(drift.eye+V(2.4*k,-.55*k,0),drift.center)
end)
local function equip(id)
 if lastitem==id then return end
 lastitem=id
 local n=names[id]
 if id=="water_bucket" then n="bucket:bucket_water" end
 held:set_properties({wield_item=n,textures={n}})
end
local function act(i,immediate)
 local c=plan.clicks[i]
 local pos=loc(c.eye)-V(0,1.62,0)
 local target=loc(c.place)
 if target.y==0 and pos.y>0 then
  local p=vector.round(pos)
  pos.y=core.get_node(V(p.x,0,p.z)).name=="air" and -.48 or .52
 elseif target.y==1 and pos.y>1 then pos.y=.55 end
 if immediate or c.cut then worker:set_pos(pos) else worker:move_to(pos,true) end
 worker:set_yaw(core.dir_to_yaw(target-pos))
 equip(c.item)
end
local function place(i)
 local c=plan.clicks[i];local p=loc(c.place)
 local n=names[c.item]
 if c.item=="water_bucket" then
  core.set_node(p,{name=n})
 else
  local pointing={type='node',under=loc(c.anchor),above=p}
  core.item_place_node(ItemStack(n),worker,pointing,0)
  if core.get_node(p).name~=n then error("Placement failed at "..i.." "..core.pos_to_string(p)) end
 end
end
local function shoot()
 local clicks=plan.clicks
 worker=core.add_entity(V(0,1,0),"film:worker")
 held=core.add_entity(V(0,1,0),"film:held")
 held:set_attach(worker,"Arm_Right",V(0,5,1),V(0,0,0))
 worker:set_animation({x=200,y=219},38,0,true)
 local index=1
 if config.preroll then for j=1,config.preroll do place(j) end end
 
 local function take()
  local shot=config.shots[index]
  if not shot then
   mark("DONE")
   core.after(1,function() core.request_shutdown("Completed",false,0) end)
   return
  end
  drift=nil
  camera(loc(shot.eye),loc(shot.target))
  local i=shot.first
  if not i then
   worker:set_animation({x=0,y=79},30,0,true)
   local hero=loc(shot.hero)
   worker:set_pos(hero)
   worker:set_yaw(core.dir_to_yaw(loc(shot.eye)-hero))
   equip('oak_planks')
   core.after(.75,function()
    drift={t=0,hold=shot.hold,eye=loc(shot.eye),center=loc(shot.target)}
    mark('SHOT '..index)
    core.after(shot.hold,function()mark("END "..index);index=index+1;take()end)
   end)
   return
  end
  act(i,true)
  local function step()
   place(i)
   mark("BLOCK "..i)
   if i>=shot.last then
    core.after(.32,function() mark("END "..index);index=index+1;take()end)
    return
   end
   i=i+1
   act(i,false)
   core.after(shot.dt,step)
  end
  core.after(.65,function()
   mark('SHOT '..index)
   core.after(.18,step)
  end)
 end
 act(1,true)
 camera(loc(config.shots[1].eye),loc(config.shots[1].target))
 core.after(3,take)
end
core.register_on_joinplayer(function(p)
 player=p
 core.set_timeofday(.43)
 player:hud_set_flags({hotbar=false,healthbar=false,crosshair=false,wielditem=false,breathbar=false,minimap=false,basic_debug=false,chat=false})
 player:set_physics_override({gravity=0,speed=0,jump=0})
 player:set_pos(V(0,12,-18))
 player:set_lighting({shadows={intensity=.46}})
 core.emerge_area(V(-86,-8,-86),V(86,41,86),function(_,_,remaining)
  if remaining==0 then
   core.after(.2,function()site();mark("READY");core.after(2,shoot)end)
  end
 end)
end)
