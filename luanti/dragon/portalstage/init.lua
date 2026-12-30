local V=vector.new
local dir=core.get_worldpath().."/"
local function mark(s)
    local f=assert(io.open(dir.."timeline.log","a"))
    f:write(core.get_us_time().." "..s.."\n")
    f:close()
end
local player
local function hide()
    player:hud_set_flags({hotbar=false,healthbar=false,crosshair=false,wielditem=false,breathbar=false,minimap=false,basic_debug=false,chat=false,hud=false})
    player:set_physics_override({gravity=0,speed=0,jump=0})
end
local function camera(eye,target)
    hide()
    local dir=vector.direction(eye,target)
    player:set_pos(eye-V(0,1.625,0))
    player:set_look_horizontal(core.dir_to_yaw(dir))
    player:set_look_vertical(-math.asin(dir.y))
end
local function inventory()
    local catalog={}
    for name,def in pairs(core.registered_nodes) do
        if name~="ignore" and name~="air" then
            catalog[name]={description=core.strip_colors(core.get_translated_string("en", def.description or "")),
                param=def.paramtype2,draw=def.drawtype,light=def.light_source,solid=def.walkable,
                hidden=(def.groups.not_in_creative_inventory or 0)>0, liquid=def.liquidtype, shape=def.node_box and def.node_box.type}
        end
    end
    local f=assert(io.open(dir.."catalog.json","w"))
    f:write(core.write_json(catalog)); f:close()
end
local function test()
    inventory()
    local ny=mcl_vars.mg_nether_min+63
    mark("ready "..ny)
    for _,y in ipairs({0,ny}) do
        core.load_area(V(-17,y-6,-24),V(17,y+23,18))
        for x=-12,12 do for z=-15,12 do
            core.set_node(V(x,y-1,z),{name="mcl_core:stonebrick"})
        end end
        for x=-5,5 do for i=0,13 do
            local edge=math.abs(x)==5 or i==0 or i==13
            core.set_node(V(x,y+i,0),{name=edge and "mcl_core:obsidian" or "air"})
        end end
    end
    camera(V(2,6,-19),V(0,6,0))
    core.after(7,function()
        assert(mcl_portals.light_nether_portal(V(0,ny+1,0)))
        assert(mcl_portals.light_nether_portal(V(0,1,0)))
        mark("lit")
    end)
    local function enter(y,dim,then_do)
        camera(V(0,y+2.15,0),V(0,y+2,5))
        mark("enter "..dim)
        local function wait(t)
            local pos=player:get_pos()
            if mcl_worlds.pos_to_dimension(pos)==dim then
                mark("arrived "..dim.." "..tostring(pos))
                camera(V(0,math.floor(pos.y)+3,-12),V(0,math.floor(pos.y)+5,0))
                core.after(6,then_do)
            elseif t>140 then error("No transition "..tostring(pos))
            else core.after(.1,wait,t+1) end
        end
        wait(0)
    end
    core.after(12,function()
        enter(0,"nether",function()
            enter(ny,"overworld",function() mark("DONE") end)
        end)
    end)
end
core.register_on_joinplayer(function(p)
    player=p
    core.set_timeofday(.38)
    core.after(5,test)
end)
