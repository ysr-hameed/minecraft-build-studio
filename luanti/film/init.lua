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
local depth=plan.excavation and plan.excavation.depth or 0
local function loc(q) return V(q[1],q[2]-depth,-q[3]) end
local names={
 white_concrete="default:silver_sandstone_block",black_concrete="default:obsidian_block",gray_concrete="wool:dark_grey",light_gray_concrete="wool:grey",cyan_concrete="wool:cyan",red_concrete="wool:red",yellow_concrete="wool:yellow",
 smooth_quartz="default:tinblock",quartz_block="default:silver_sandstone_block",sandstone="default:sandstone",oak_planks="default:wood",birch_planks="default:aspen_wood",spruce_planks="default:pine_wood",dark_oak_planks="default:junglewood",acacia_planks="default:acacia_wood",
 glass="default:glass",light_blue_stained_glass="default:obsidian_glass",sea_lantern="default:meselamp",glowstone="default:meselamp",oak_leaves="default:leaves",birch_leaves="default:aspen_leaves",
 iron_block="default:steelblock",bookshelf="default:bookshelf",white_wool="wool:white",blue_wool="wool:blue",red_wool="wool:red",green_wool="wool:green",orange_wool="wool:orange",
 stone="default:stone",stone_bricks="default:stonebrick",cobblestone="default:cobble",bricks="default:brick",polished_blackstone="default:obsidian_block",prismarine_bricks="wool:cyan",gold_block="default:goldblock",moss_block="default:mossycobble",cut_copper="default:copperblock",water_bucket="default:water_source"
}
for id in pairs(plan.items) do assert(core.registered_nodes[names[id]],id) end
-- Keep blocks pointable for the worker ray. The camera outline is off in view.conf.
-- The recording worker has no inventory. Do not leave piles of dropped
-- dirt in the build or the exported save. The Play world omits this mod.
if depth>0 then
 for _,name in ipairs({"default:dirt","default:dirt_with_grass","default:stone"}) do
  core.override_item(name,{drop=""})
 end
end
local scenery=config.radius
local function site()
 local rng=PseudoRandom(6934)
 local vm=VoxelManip()
 local p1,p2=vm:read_from_map(V(-86,-8-depth,-86),V(86,41,86))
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
  local peak=0
  if config.alpine and z>scenery+2 then
   peak=math.max(0,math.floor(32-1.22*math.sqrt((x+6)^2+(z-39)^2)
     +1.7*math.sin(.47*x)+1.2*math.cos(.56*z)))
   if peak>0 then y=math.max(y,peak) end
  end
  local shore=(not field and dist>5 and dist<=9)
  for iy=-7-depth,y-1 do set(x,iy,z,iy<y-3 and 'default:stone' or 'default:dirt') end
  set(x,y,z,(shore or y< -2) and 'default:sand' or 'default:dirt_with_grass')
  if peak>6 then
   set(x,y,z,peak>20+2*math.sin(x*.6) and 'default:snowblock' or 'default:stone')
  end
  for iy=y+1,-3 do set(x,iy,z,'default:water_source') end
  if field and (math.abs(x)>scenery-4 or math.abs(z)>scenery-3) and rng:next(1,7)==1 then
   set(x,y+1,z,flora[rng:next(1,#flora)])
  end
  if not field and not shore and y>=-1 and peak<8 then
   if (dist>25 and rng:next(1,32)==1) or (dist<=4 and z> -7 and not config.grounded and rng:next(1,29)==1) then
    table.insert(trees,{x=x,y=y,z=z})
   elseif rng:next(1,9)==1 then set(x,y+1,z,flora[rng:next(1,#flora)])
   elseif rng:next(1,4)==1 then set(x,y+1,z,'default:grass_'..rng:next(1,4)) end
  end
 end end
 if not config.alpine and config.mode=="adaptive" then
  -- Keep close foliage outside the working cameras, including portrait angles.
  local r=scenery+3
  for _,s in ipairs(config.scenery_shots or config.shots) do
   if s.first then r=math.max(r,math.ceil(-s.eye[3])+4) end
  end
  for _,offset in ipairs(r<79 and {-8,-3,4,9} or {}) do
   local base_y=0
   while base_y>-6 and v[area:index(offset,base_y,r)]~=ids['default:dirt_with_grass'] do base_y=base_y-1 end
   if base_y>=-1 then table.insert(trees,{x=offset,y=base_y,z=r}) end
  end
 end
 vm:set_data(v);vm:write_to_map()
 local base=core.get_modpath("default").."/schematics/"
 local tnames={'apple_tree','aspen_tree','pine_tree','small_pine_tree'}
 for _,pos in ipairs(trees) do
  if math.abs(pos.x)<80 and math.abs(pos.z)<80 then
   core.place_schematic(pos,base..tnames[rng:next(1,#tnames)]..".mts","random",nil,false,"place_center_x,place_center_z")
  end
 end
 core.fix_light(V(-80,-7-depth,-80),V(80,40,80))
end
core.register_entity('film:worker',{
 initial_properties={physical=false,collide_with_objects=false,pointable=false,static_save=false,
 visual="mesh",mesh="character.b3d",textures={"jun_scout.png"},visual_size={x=1.08,y=1.08},glow=3,
 collisionbox={-.3,0,-.3,.3,1.85,.3},makes_footstep_sound=false}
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
local drift,travel,shutter
-- Cover the unsynchronised client position/rotation changes. The editor
-- detects the black slates in the captured frames, including on slow runners.
local function cover()
 if not config.grounded or shutter then return end
 player:hud_set_flags({hotbar=false,healthbar=false,crosshair=false,wielditem=false,breathbar=false,minimap=false,basic_debug=false,chat=false,hud=true})
 shutter=player:hud_add({type="image",position={x=.5,y=.5},scale={x=-110,y=-110},
     alignment={x=0,y=0},text="jun_slate.png^[colorize:#000000:255",z_index=200})
end
local function uncover()
 if shutter then player:hud_remove(shutter);shutter=nil end
end
core.register_globalstep(function(dt)
 if travel then
  local m=travel
  -- A slow tick may lengthen a flight but must never skip a bend.
  m.elapsed=math.min(m.elapsed+math.min(dt,.06),m.span)
  local k=m.elapsed/m.span
  local t=m.flying and k*k*(3-2*k) or k
  worker:move_to(m.a+(m.b-m.a)*t,true)
  local turn=(m.done+m.elapsed)/m.total
  worker:set_yaw(m.yaw+m.turn*turn*turn*(3-2*turn))
  if k>=1 then
   if #m.rest==0 then travel=nil
   else
    m.done=m.done+m.span
    m.a,m.b,m.elapsed=m.b,table.remove(m.rest,1),0
    m.span=vector.distance(m.a,m.b)*.30
   end
  end
 end
 if not drift or not player or not player:is_player() then return end
 drift.t=math.min(drift.t+dt/drift.hold,1)
 local k=drift.t*drift.t*(3-2*drift.t)
 camera(drift.eye+drift.slide*k,drift.center)
end)
local function equip(id)
 if lastitem==id then return end
 lastitem=id
 local n=names[id]
 if id=="dig" then n="default:shovel_steel" end
 if id=="mine" then n="default:pick_steel" end
 if id=="water_bucket" then n="bucket:bucket_water" end
 held:set_properties({wield_item=n,textures={n}})
end
local function act(i,immediate)
 local c=plan.clicks[i]
 local dest=loc(c.stride)
 local face=loc(c.hit)-loc(c.eye)
 local yaw=core.dir_to_yaw(face)
 local start=c.approach and loc(c.approach[1]) or dest
 if immediate then
  -- Set up behind the slate. Flight itself starts after the shutter opens.
  worker:set_pos(start)
  worker:set_animation({x=0,y=79},25,0,true)
  worker:set_yaw(yaw)
  travel=nil
 else
  local prev=worker:get_pos()
  local current=worker:get_yaw()
  local rest={}
  if c.approach then
   assert(vector.distance(prev,start)<.02,"Wrong flight origin at "..i)
   for j=2,#c.approach do rest[#rest+1]=loc(c.approach[j]) end
  end
  rest[#rest+1]=dest
  local next_pos=table.remove(rest,1)
  local duration=c.approach and c.delay-.24 or c.delay-.20
  travel={a=prev,b=next_pos,rest=rest,done=0,total=duration,flying=c.approach,
          span=c.approach and vector.distance(prev,next_pos)*.30 or duration,
          elapsed=0,yaw=current,turn=(yaw-current+math.pi)%(2*math.pi)-math.pi}
  if not c.approach and not c.flight and vector.distance(prev,dest)>.01 then
   worker:set_animation({x=168,y=187},32,0,true)
  else
   worker:set_animation({x=0,y=79},25,0,true)
  end
 end
 local tilt=math.atan2(face.y,math.sqrt(face.x^2+face.z^2))
 worker:set_bone_override("Head",{rotation={vec=V(tilt*.8,0,0),absolute=false,interpolation=.1}})
 if c.item=="dig" and core.get_node(loc(c.place)).name=="default:stone" then
  equip("mine")
 else equip(c.item) end
end

local function check_pose(c,i)
 local pos=worker:get_pos()
 local eye=pos+V(0,1.62,0)
 local hit=loc(c.hit)
 local support=core.get_node(vector.round(pos-V(0,.51,0))).name
 assert(vector.distance(eye,loc(c.eye))<.02,"Worker off station at "..i)
 assert(core.registered_nodes[support].walkable == (not c.flight),"Wrong footing at "..i)
 for _,height in ipairs({.49,1.49}) do
  local cell=core.get_node(vector.round(pos+V(0,height,0))).name
  assert(not core.registered_nodes[cell].walkable,"Blocked worker at "..i)
 end
 assert(vector.distance(eye,hit)<=4.51,"Out of reach at "..i)
 local ray=core.raycast(eye,hit+vector.direction(eye,hit)*.03,false,false)
 local pointed=ray:next()
 local above=loc(c.place)
 if c.item=="dig" then above.y=above.y+1 end
 assert(pointed and vector.equals(pointed.under,loc(c.anchor)) and vector.equals(pointed.above,above),
        "Blocked face at "..i.." "..core.pos_to_string(loc(c.place)))
end

local function place(i)
 local c=plan.clicks[i];local p=loc(c.place)
 local n=names[c.item]
 if c.item=="dig" then
  local old=core.get_node(p).name
  assert(old=="default:dirt" or old=="default:dirt_with_grass" or old=="default:stone",
         "Unexpected excavation target at "..i.." "..old)
  assert(core.dig_node(p) and core.get_node(p).name=="air","Dig failed at "..i)
 elseif c.item=="water_bucket" then
  core.set_node(p,{name=n})
 else
  local pointing={type='node',under=loc(c.anchor),above=p}
  core.item_place_node(ItemStack(n),worker,pointing,0)
  if core.get_node(p).name~=n then error("Placement failed at "..i.." "..core.pos_to_string(p)) end
 end
end
local settle=#plan.clicks>=650 and .67 or 1.03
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
  travel=nil
  if shot.sun then core.set_timeofday(shot.sun) end
  player:set_fov(shot.fov or 0, false, 0)
  camera(loc(shot.eye),loc(shot.target))
  local function advance()
   mark("END "..index)
   index=index+1
   if not config.shots[index] and config.close_slate then
    cover()
    core.after(.25,take)
    return
   end
   if config.shots[index] and config.grounded then
    cover()
    core.after(.25,take)
   else take() end
  end
  local i=shot.first
  if not i then
   if config.grounded then worker:set_bone_override('Head',{}) end
   worker:set_animation({x=0,y=79},30,0,true)
   local hero=loc(shot.hero)
   worker:set_pos(hero)
   worker:set_yaw(core.dir_to_yaw(loc(shot.eye)-hero))
   equip('oak_planks')
   core.after(config.grounded and 1.12 or .75,function()
    uncover()
    local v=shot.slide
    drift={t=0,hold=shot.hold,eye=loc(shot.eye),center=loc(shot.target),
           slide=v and V(v[1],v[2],-v[3]) or V(2.4,-.55,0)}
    mark('SHOT '..index)
    core.after(shot.hold,advance)
   end)
   return
  end
  act(i,true)
  local function step()
   -- A slow server tick must not place the next block while the worker is
   -- still travelling. Finish the turn, swing, then make contact.
   if travel then core.after(.03,step);return end
   worker:set_animation({x=189,y=198},32,0,false)
   core.after(.13,function()
    check_pose(clicks[i],i)
    place(i)
    mark("BLOCK "..i)
    if i>=shot.last then
     core.after(.24,function() worker:set_animation({x=0,y=79},25,0,true) end)
     -- Allow the last pour to spread across the basin before cutting away.
     local last_pour=clicks[i].item=="water_bucket" and
         (not clicks[i+1] or clicks[i+1].item~="water_bucket")
     core.after(last_pour and 2.6 or .57,advance)
     return
    end
    -- Keep the tool and the contact pose visible before the next move.
    core.after(.07,function()
     i=i+1
     act(i,false)
     core.after(clicks[i].delay-.20,step)
    end)
   end)
  end
  core.after(settle,function()
   uncover()
   mark('SHOT '..index)
   if clicks[i].approach then
    core.after(.16,function()
     act(i,false)
     core.after(clicks[i].delay-.20,step)
    end)
   else core.after(.28,step) end
  end)
 end
 act(config.shots[1].first or 1,true)
 local function ready()
  camera(loc(config.shots[1].eye),loc(config.shots[1].target))
  core.after(3,take)
 end
 if config.scenery_shots and config.preroll>0 then
  -- Load the ground and distant horizons before the overlap. The client
  -- prioritises visible mapblocks even when server culling is disabled.
  camera(V(0,32,-1),V(0,0,0))
  local views={V(-45,1,0),V(0,1,45),V(45,1,0),V(0,1,-45)}
  local function turn(i)
   if not views[i] then ready();return end
   camera(V(0,14,0),views[i])
   core.after(2,function() turn(i+1) end)
  end
  core.after(4,function() turn(1) end)
 else ready() end
end
core.register_on_joinplayer(function(p)
 player=p
 core.set_timeofday(.43)
 player:hud_set_flags({hotbar=false,healthbar=false,crosshair=false,wielditem=false,breathbar=false,minimap=false,basic_debug=false,chat=false})
 player:set_physics_override({gravity=0,speed=0,jump=0})
 player:set_pos(V(0,12,-18))
 player:set_lighting({shadows={intensity=.46}})
 core.emerge_area(V(-86,-8-depth,-86),V(86,41,86),function(_,_,remaining)
  if remaining==0 then
   core.after(.2,function()site();mark("READY");core.after(2,shoot)end)
  end
 end)
end)
