-- The camera remains a separate player. The visible builder uses the studio's
-- original 64x32 skin on six articulated cuboids, in world space.
local V=vector.new
local up=V(0,1,0)
local kind="portalstage:builder"
core.register_entity(kind,{
    initial_properties={physical=false,pointable=false,collide_with_objects=false,
        static_save=false,visual="cube",textures={"bs_worker.png"},glow=5},
})
local function skin(x,y,w,h,d)
    local function crop(a,b,u,v)
        return ("[combine:%dx%d:%d,%d=bs_worker.png"):format(u,v,-x-a,-y-b)
    end
    return {visual_size=V(w/16,h/16,d/16),textures={
        crop(d,0,w,d),crop(d+w,0,w,d),crop(0,d,d,h),crop(d+w,d,d,h),
        crop(2*d+w,d,w,h),crop(d,d,w,h)}}
end
-- Luanti inherits the parent's visual scale on attachment. A unit pivot
-- preserves the atlas proportions in all three axes, including the hand.
local blank="bs_worker.png^[opacity:0"
local pivot={visual_size=V(1,1,1),textures={blank,blank,blank,blank,blank,blank},use_texture_alpha=true}
local shirt=skin(16,16,8,12,4)
local head=skin(0,0,8,8,8)
local arm=skin(40,16,4,12,4)
local leg=skin(0,16,4,12,4)

return function(normal,portrait)
    local right=V(-normal.z,0,normal.x)
    local parts={}
    local body,hand
    local item
    local function attach(obj,x,y,z,pitch)
        obj:set_attach(body,"",V(x,y,z)*10,V(-pitch,0,0))
    end
    local function spawn(pos,props)
        local obj=assert(core.add_entity(pos,kind),"Missing builder")
        parts[#parts+1]=obj
        obj:set_properties(props)
        return obj
    end
    local function pose(p,phase,step,material)
        local pos=p-right*.98+normal*.99+up*(.44+.06*math.sin(phase*math.pi))
        if not body then
            body=spawn(pos,pivot)
            body:set_yaw(core.dir_to_yaw(right-normal*.22))
            attach(spawn(pos,head),0,.63,0,-12)
            spawn(pos,arm);spawn(pos,arm)
            spawn(pos,leg);spawn(pos,leg)
            hand=spawn(pos,{visual="wielditem",visual_size=V(.31,.31,.31),
                textures={material},wield_item=material})
            attach(spawn(pos,shirt),0,0,0,0)
            item=material
        end
        if item~=material then
            hand:set_properties({textures={material},wield_item=material})
            item=material
        end
        body:move_to(pos,true)
        local function limb(i,x,y,angle)
            local a=math.rad(angle)
            attach(parts[i],x,y-.37*math.cos(a),.37*math.sin(a),angle)
        end
        local stride=math.sin(math.pi*(step+phase))
        local reach=math.sin(math.pi*math.min(1,phase/.94))
        local swing=21+52*reach
        limb(3,-.38,.36,swing)
        limb(4,.38,.36,7+19*stride)
        limb(5,-.13,-.375,-25*stride)
        limb(6,.13,-.375,25*stride)
        local a=math.rad(swing)
        attach(hand,-.38,.36-.9*math.cos(a),.9*math.sin(a),swing-70)
    end
    local function lens(p,progress)
        local center=p-right*.36+normal*.54+up*.36
        local sweep=progress-.5
        return center+normal*(portrait and 4.42 or 5.05)+right*(2.65+sweep*.9)+up*(1.52-sweep*.68),center
    end
    local function clear()
        for i=#parts,1,-1 do parts[i]:remove() end
    end
    return pose,lens,clear
end
