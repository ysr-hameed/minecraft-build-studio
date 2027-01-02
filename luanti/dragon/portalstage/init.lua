dofile(core.get_modpath("portalstage").."/materials.lua")
local V=vector.new
local dir=core.get_worldpath().."/"
local function mark(s)
    local f=assert(io.open(dir.."timeline.log","a"))
    f:write(core.get_us_time().." "..s.."\n")
    f:close()
end
local player
local shift=0
-- Move flat ground away from the seam between two 16-node mesh layers.
local lift=0
local function set_origin(scene)
    lift=(scene.surface==-1) and 8 or 0
end
local function hide()
    player:hud_set_flags({hotbar=false,healthbar=false,crosshair=false,wielditem=false,breathbar=false,minimap=false,basic_debug=false,chat=false,hud=false})
    player:set_physics_override({gravity=0,speed=0,jump=0})
end
local function camera(eye,target)
    hide()
    local dir=vector.direction(eye,target)
    player:set_pos(eye+V(shift,lift-1.625,0))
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
local worker=dofile(core.get_modpath("portalstage").."/worker.lua")
local landscape=dofile(core.get_modpath("portalstage").."/land.lua")
local file=assert(io.open(dir.."program.json"))
local plan=core.parse_json(file:read("*a"));file:close()
local ny=mcl_vars.mg_nether_min+63
local portal=plan.portal and #plan.portal>0
local lookup={}
local function resolve(m)
    if not lookup[m] and core.registered_nodes[m] then return m end
    assert(lookup[m],"Missing or ambiguous material "..m)
    return lookup[m]
end
local function index()
    for n,def in pairs(core.registered_nodes) do
        local k=n:match(":(.+)$")
        if k then
            if lookup[k]==nil then lookup[k]=n elseif lookup[k]~=n then lookup[k]=false end
        end
    end
    for _,row in ipairs(plan.shots) do
        for _,b in ipairs(row.blocks) do
            local name=resolve(b[4])
            local def=core.registered_nodes[name]
            if b[5]~=0 then assert(def.paramtype2=="facedir" or def.paramtype2=="4dir" or name:match("^mcl_trees:leaves"),name) end
        end
    end
end
local function vec(x) return V(x[1],x[2],x[3]) end
local function ease(t) return t*t*(3-2*t) end
local timeline={}
local function add(name,seconds,cam,action,init,wait)
    timeline[#timeline+1]={name=name,len=seconds,cam=cam,run=action,init=init,wait=wait}
end
local function point(cam,t)
    local a,b=vec(cam[1]),vec(cam[2])
    local d=b-a
    local right=vector.normalize(V(d.z,0,-d.x))
    camera(a+right*cam[4]*(t-.5)+d*(t*.044),b)
end
local function shoot()
    local function take(i)
        local s=timeline[i]
        if not s then mark("DONE");return end
        if s.offset and not s.ready then
            local x=s.offset
            core.emerge_area(V(x-84,-18,-84),V(x+84,53,84),function(_,action,n)
                assert(action~=core.EMERGE_CANCELLED and action~=core.EMERGE_ERRORED,"Showcase loading failed")
                if n==0 then s.ready=true;core.after(.2,take,i) end
            end)
            return
        end
        if s.init then s.init() end
        if s.cam then
            player:set_fov(s.cam[3],false,0)
            point(s.cam,0)
        end
        core.after(s.wait or 1.2,function()
            local start=core.get_us_time()
            mark("SHOT "..s.name)
            local function tick()
                local t=math.min(1,(core.get_us_time()-start)/1e6/s.len)
                if s.cam then point(s.cam,t) end
                local pending=s.run and s.run(t)==false
                if t==1 and not pending then
                    core.after(s.name:match("^work") and 1.15 or .55,function()
                        mark("END "..s.name)
                        core.after(.32,take,i+1)
                    end)
                else core.after(.035,tick) end
            end
            tick()
        end)
    end
    take(1)
end
local function daylight()
    core.set_timeofday(.445)
    player:set_lighting({shadows={intensity=.34,tint={r=48,g=59,b=78}},
        bloom={intensity=.14,strength_factor=1.4,radius=1.8},saturation=1.09})
end
local function gallery()
    daylight()
    inventory()
    mark("READY")
    local function showcase(entry,x)
        add("demo_"..entry.kind,3.4,entry.hero,nil,function()
            shift=x
            plan=entry
            set_origin(plan)
            index()
            landscape(plan,0,resolve,shift,lift)
            for _,row in ipairs(plan.shots) do for _,b in ipairs(row.blocks) do
                core.set_node(vec(b)+V(shift,lift,0),{name=resolve(b[4]),param2=b[5]})
            end end
            mark("SCENE "..entry.kind)
        end,5.4)
        -- Never reuse the client's cached map blocks from another subject.
        timeline[#timeline].offset=x
    end
    for i,entry in ipairs(plan.gallery) do showcase(entry,(i-1)*288) end
    core.after(2,shoot)
end
local function stage()
    if plan.gallery then gallery();return end
    core.set_timeofday(.39)
    player:set_lighting({shadows={intensity=.53,tint={r=26,g=38,b=65}},
        bloom={intensity=.16,strength_factor=1.6,radius=1.8},saturation=1.04})
    inventory()
    index()
    if portal then
        landscape(plan,ny,resolve)
        assert(mcl_portals.light_nether_portal(V(0,ny+1,0)))
    end
    set_origin(plan)
    landscape(plan,0,resolve,0,lift)
    mark("READY")
    local function shot(row,i)
        local placed={}
        local function position(id) return vec(row.blocks[id])+V(0,lift,0) end
        local function put(id)
            local b=row.blocks[id]
            if plan.continuous then
                local p=position(id)
                local function solid(delta)
                    local node=core.get_node(p+delta)
                    local def=core.registered_nodes[node.name]
                    return node.name~="air" and node.name~="ignore" and def and def.liquidtype=="none"
                end
                local ok=solid(V(0,-1,0))
                if b[4]=="lantern_ceiling" then ok=solid(V(0,1,0))
                elseif not ok and b[4]~="lantern_floor" then
                    ok=solid(V(0,1,0)) or solid(V(1,0,0)) or solid(V(-1,0,0))
                        or solid(V(0,0,1)) or solid(V(0,0,-1))
                end
                assert(ok,"No attachment at "..core.pos_to_string(p))
            end
            core.set_node(position(id),{name=resolve(b[4]),param2=b[5]})
        end
        local function stage_layer(work)
            if plan.continuous then
                if not work then assert(#placed==#row.blocks,"Incomplete course") end
                return
            end
            local reserve={}
            if work then for _,id in ipairs(work.ids) do reserve[id]=true end end
            for id,b in ipairs(row.blocks) do
                if not placed[id] and not reserve[id] and (not work or (b[2]<=work.level and (not work.min_z or b[3]>=work.min_z))) then
                    put(id)
                    placed[id]=true
                end
            end
        end
        local clear
        local function observer(work,label)
            local ids=work.ids
            local pose,remove=worker(vec(work.heading),work.upright)
            local k,contact,clock,last,written=1,false,nil,0,0
            local eye,aim=vec(work.cam.eye),vec(work.cam.target)
            local view,first
            local function frame(q)
                if work.angles then
                    local change=work.angles[tostring(k)]
                    if change then
                        view,first=change,k
                        player:set_fov(view.fov,false,0)
                    end
                    if view.slide then
                        local t=(k-first+q)/view.count
                        local offset=vec(view.slide)*(2*t-1)
                        camera(vec(view.eye)+offset,vec(view.target)+offset)
                    elseif change then
                        camera(vec(view.eye),vec(view.target))
                    end
                elseif #ids>=6 and (not portal or plan.continuous) then
                    local pull=(work.min_z and .14 or .065)*(1-(k-1+q)/#ids)
                    camera(eye+(eye-aim)*pull,aim)
                end
                -- Move across the previous block and
                -- settle before the arm connects with the next one.
                local current=vec(work.steps[k])
                local prev=vec(work.steps[math.max(1,k-1)])
                local target=prev+(current-prev)*ease(math.min(1,q/.52))
                pose(target+V(0,lift,0),q,k,resolve(row.blocks[ids[k]][4]),
                     work.directions and vec(work.directions[k]))
            end
            local function prepare()
                if clear then clear() end
                clear=remove
                stage_layer(work)
                player:set_fov(work.cam.fov,false,0)
                camera(vec(work.cam.eye),vec(work.cam.target))
                frame(0)
            end
            add("work"..label,#ids*work.beat+.2,nil,function()
                if k>#ids then return true end
                local now=core.get_us_time()
                clock=clock or now
                local q=math.min(1,(now-clock)/1e6/work.beat)
                frame(q)
                local group=work.groups and work.groups[k] or {ids[k]}
                -- Sweep the strip in smaller writes as the builder moves.
                -- The last block always lands on the hand contact.
                local hit=not contact and q>=.48 and now-last>=210000
                local count=hit and #group or math.min(#group-1,math.floor(#group*q/.48))
                while written<count do
                    written=written+1
                    local id=group[written]
                    assert(not placed[id],"Repeated block")
                    put(id)
                    placed[id]=true
                end
                if hit then
                    last=now
                    if plan.continuous then mark("COURSE "..label.." "..table.concat(group,",")) end
                    mark("CONTACT "..label.." "..ids[k])
                    contact=true
                elseif contact and q==1 then
                    k=k+1
                    written=0
                    contact=false
                    clock=now
                end
                return k>#ids
            end,prepare,1.65)
        end
        local work=assert(row.work)
        observer(work,tostring(i))
        if work.next then observer(work.next,i.."b") end
        local function complete()
            clear()
            stage_layer(nil)
        end
        if plan.continuous and plan.portrait then
            add("reset"..i,.04,nil,nil,complete,.01)
            return
        end
        local review=plan.portrait and 1.35 or math.max(3.5,row.seconds-#work.ids*work.beat)
        if plan.continuous then review=row.seconds end
        add("build"..i,review,row.cam,nil,complete)
    end
    for i,row in ipairs(plan.shots) do shot(row,i) end
    local fast=plan.fast
    local function locked()
        local total=0
        for i,row in ipairs(plan.shots) do for _,b in ipairs(row.blocks) do
            local node=core.get_node(vec(b)+V(0,lift,0))
            if node.name==resolve(b[4]) then total=total+1
            else mark("MISSING "..b[4].." "..node.name) end
        end end
        mark("BUILT "..total)
        daylight()
        if plan.flows and #plan.flows>0 then
            local running=core.find_nodes_in_area(V(-7,0,-24),V(7,22,-4),{"mcl_core:lava_flowing"})
            mark("FLOWING "..#running)
        end
    end
    add("inspect",fast and 2 or 5,plan.hero,nil,locked)
    for i,p in ipairs(plan.poses or {}) do add("detail"..i,fast and 2 or 5,p) end
    if portal then
        local lit=false
        add("ignite",4,{{0,2.23,-3.5},{0,1.4,0},69,0},function(t)
            if t>.32 and not lit then
                local tool=ItemStack("mcl_fire:flint_and_steel")
                tool:get_definition().on_place(tool,player,{type="node",under=V(0,0,0),above=V(0,1,0)})
                local total=0
                for i,r in ipairs(plan.portal) do for x=-r,r do
                    assert(core.get_node(V(x,i,0)).name=="mcl_portals:portal","Unlit portal")
                    total=total+1
                end end
                lit=true
                mark("IGNITED "..total)
            end
        end)
        add("reveal",fast and 3 or 7,plan.hero)
        add("mouth",5,{{-6,4,-29},{0,9,-2},plan.portrait and 57 or 43,11})
        add("approach",fast and 2 or 5,nil,function(t)
            local z=-22+t*20.95
            camera(V(0,2.18,z),V(0,3+6*(1-t),0))
        end,function() player:set_fov(66,false,0);camera(V(0,2.18,-22),V(0,9,0)) end)
        local function pass(y,dim)
            local arrived=false
            local dir=dim=="nether" and 1 or -1
            local landing=nil
            add("travel_"..dim,5,nil,function(t)
                local p=player:get_pos()
                if not arrived and mcl_worlds.pos_to_dimension(p)==dim then
                    assert(math.abs(p.x)<2 and math.abs(p.z)<2,"Wrong exit")
                    mark("ARRIVED "..dim.." "..tostring(p))
                    arrived=true
                    landing=math.floor(p.y)
                end
                if arrived then
                    assert(mcl_worlds.pos_to_dimension(p)==dim,"Unexpected re-entry")
                    -- The native cool-down expires in four seconds. Walk outside the landing plane immediately.
                    local z=dir*(.85+math.min(1,t*1.4)*7)
                    camera(V(0,landing+2.16,z),V(0,landing+3,dir*17))
                end
                if t==1 then assert(arrived,"Portal transit failed") end
            end,function()
                camera(V(0,y+2.14,0),V(0,y+3,dir*7))
                mark("ENTER "..dim)
            end,.01)
        end
        pass(0,"nether")
        add("nether",fast and 3 or 6,{{3,ny+5,12},{0,ny+3.5,0},56,-5})
        add("exit",3,{{0,ny+2.14,10},{0,ny+3,0},63,0},function(t)
            camera(V(0,ny+2.14,10-9*t),V(0,ny+3,0))
        end)
        pass(ny,"overworld")
    end
    add("finish",fast and 3 or 7,plan.hero,nil,function()
        local lit=false
        for _,row in ipairs(plan.shots) do for _,b in ipairs(row.blocks) do
            if (core.registered_nodes[resolve(b[4])].light_source or 0)>=12 then lit=true end
        end end
        player:set_lighting({shadows={intensity=.48,tint={r=26,g=38,b=65}},saturation=1.05})
        core.set_timeofday(plan.compact and .815 or (lit and .757 or .312))
    end,3.2)
    camera(V(0,20,-33),V(0,11,0))
    core.after(5,shoot)
end
core.register_on_joinplayer(function(p)
    player=p
    core.set_timeofday(.37)
    hide()
    local function main()
        core.emerge_area(V(-84,-18,-84),V(84,53,84),function(_,_,n)
            if n==0 then core.after(.2,stage) end
        end)
    end
    if portal then
        core.emerge_area(V(-48,ny-18,-48),V(48,ny+53,48),function(_,_,n)
            if n==0 then core.after(.2,main) end
        end)
    else main() end
end)
