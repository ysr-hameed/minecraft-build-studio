-- A continuous set below and behind the build. Real lava, water and emissive nodes.
local V=vector.new
return function(plan,off,resolve,shift,lift)
    shift=shift or 0
    local dim=off~=0
    off=off+(lift or 0)
    local biome=dim and "nether" or plan.biome
    local hot=dim or biome=="caldera"
    local wet=biome=="ocean"
    local sky=biome=="sky"
    local vm=VoxelManip()
    local r=dim and 47 or 83
    local base=dim and -6 or plan.surface
    local lo,hi=vm:read_from_map(V(shift-r,off+math.min(-17,base-3),-r),V(shift+r,off+51,r))
    local area=VoxelArea:new{MinEdge=lo,MaxEdge=hi}
    local data=vm:get_data()
    local cache={}
    local function id(m)
        if not cache[m] then cache[m]=core.get_content_id(resolve(m)) end
        return cache[m]
    end
    -- Leave the foreground clear of scenery. Only terrain is clipped here,
    -- before the planned blocks, paths and portal are placed.
    local ceiling={}
    local function sightline(eye,target,pad)
        for n=0,48 do
            local t=n/48
            local function at(i) return math.floor(eye[i]+(target[i]-eye[i])*t+.5) end
            local x,y,z=at(1),at(2),at(3)
            for u=-pad,pad do for v=-pad,pad do
                local key=(x+u)*256+z+v
                -- Keep the ground intact, even when the builder stands at its edge.
                ceiling[key]=math.max(base,math.min(ceiling[key] or 64,y-1))
            end end
        end
    end
    local function reveal(view)
        if not view then return end
        -- The camera runs from -travel/2 to +travel/2. Protect its full width.
        sightline(view[1],view[2],2+math.ceil(math.abs(view[4] or 0)/2))
    end
    local function work_views(row,w)
        local view,first=w.cam,1
        for j,k in ipairs(w.ids) do
            local change=w.angles and w.angles[tostring(j)]
            if change then view,first=change,j end
            local eye=view.eye
            if view.slide then
                local offset=2*(j-first+.5)/view.count-1
                eye={}
                for i=1,3 do eye[i]=view.eye[i]+offset*view.slide[i] end
            end
            sightline(eye,row.blocks[k],1)
            sightline(eye,w.steps[j],1)
        end
    end
    if not dim then
        reveal(plan.hero)
        for _,view in ipairs(plan.poses or {}) do reveal(view) end
        for _,row in ipairs(plan.shots) do
            reveal(row.cam)
            local w=row.work
            while w do
                work_views(row,w)
                w=w.next
            end
        end
    end
    local function fill(x,z,y,h,m)
        local cap=ceiling[x*256+z]
        if cap then h=math.min(h,cap) end
        local pos=area:index(x+shift,y+off,z)
        local val=id(m)
        for j=y,h do data[pos]=val;pos=pos+area.ystride end
    end
    local floor=math.floor
    local rand=PseudoRandom(931+plan.seed%198161)
    local colors=hot and {"basalt","blackstone","deepslate","basalt_smooth","deepslate_cobbled"} or
        {"stone","andesite","stone","stone","cobble"}
    local heights={}
    local level=hot and -7 or base
    local deep=math.min(-14,base-3)
    for z=-r,r do for x=-r,r do
        local a=math.abs(x)
        local d=math.sqrt(x*x+z*z)
        local w=math.sin(x*.17+1.2)*math.cos(z*.18)+.6*math.sin(z*.23+x*.31)+.28*math.cos(x*.8-z*.4)
        local ridge=math.max(0,math.min(1,(d-(dim and 17 or 38))/23))
        local h=floor(level-3+ridge*(13+w*7)+w*1.35)
        if dim then
            h=floor(-11+ridge*(28+w*9))
            if a<=5 and math.abs(z)<21 then h=-1 end
            if z>25 or z< -25 then h=math.max(h,math.floor(18+w*6)) end
        elseif hot then
            if z< -28 then h=math.min(h,floor(-4+w)) end
            if a<17 and z>=-16 and z<17 then h=math.max(h,math.min(-1,floor(7+w-d*.55))) end
            if a<9 and z<-9 then h=math.min(h,-8) end
            if plan.kind=="portal" and z<=-29 and a<13+math.sin(z*.8)*2 then
                h=math.min(0,floor(6-a*.55+w*.5))
            end
        elseif not wet then
            h=math.max(h,base)
            if d<30 then h=base end
        end
        h=math.max(deep,math.min(38,h))
        heights[x*256+z]=h
        if not sky or d>37 then
            local mat=colors[1+math.abs(floor(x*.37+z*.19+w*2))%#colors]
            fill(x,z,deep,h,mat)
            if h<level then
                fill(x,z,h+1,level,dim and "nether_lava_source" or (hot and "lava_source" or "water_source"))
            elseif not hot then
                fill(x,z,h,h,biome=="desert" and "sandstone" or "dirt_with_grass")
            elseif h>level and rand:next(1,19)==1 then fill(x,z,h,h,"magma") end
        end
    end end
    -- Mark the flat worksite before the first plank. The pale stakes are
    -- five blocks apart. The building covers the whole layout grid.
    if not dim and plan.surface==-1 and plan.shots[1].work and plan.shots[1].work.min_z then
        local first=plan.shots[1]
        local x0,x1,z0,z1=r,-r,r,-r
        for _,b in ipairs(first.blocks) do
            x0,x1=math.min(x0,b[1]),math.max(x1,b[1])
            z0,z1=math.min(z0,b[3]),math.max(z1,b[3])
        end
        for _,b in ipairs(first.blocks) do
            local x,z=b[1],b[3]
            local col=(x-x0)%5==0 or x==x1
            local row=(z1-z)%5==0 or z==z0
            if col or row then fill(x,z,-1,-1,col and row and "stripped_oak" or "blackstone") end
        end
        if plan.kind=="hollow" then
            -- Two lines of cherry trees flank the meadow. Keep the roofs,
            -- camera aisle, flower beds and approach clear on both sides.
            for _,side in ipairs({-1,1}) do
                for _,z in ipairs({-10,0,11}) do
                    local x=side*(z==0 and 22 or 21)
                    local top=(z==0 and 9 or 7)
                    for j=0,4 do
                        local width=({2,4,4,3,2})[j+1]
                        for u=-width,width do for v=-width,width do
                            if u*u+v*v<=width*width and math.abs(x+u)>17 then
                                fill(x+u,z+v,top-j,top-j,"leaves_cherry_blossom")
                            end
                        end end
                    end
                    fill(x,z,0,top-1,"tree_cherry_blossom")
                end
            end
        end
    end
    if plan.kind=="chalet" then
        -- Timberline follows the ridge. Keep the working platform and door sightline clear.
        for i=1,96 do
            local x=rand:next(-24,24)
            local z=rand:next(-16,23)
            if (math.abs(x)>8 or z>9) and x*x+z*z>124 then
                local height=rand:next(0,2)
                fill(x,z,0,height,rand:next(1,4)==1 and "mossycobble" or "leaves_azalea_flowering")
                if height==2 then
                    fill(x+1,z,0,1,"leaves_azalea_flowering")
                    fill(x,z+1,0,1,"leaves_azalea_flowering")
                end
            end
        end
        for _,a in ipairs({{-17,-5,11},{16,-8,11},{-20,9,8},{12,15,10},
                            {-26,16,15},{5,21,13},{-4,28,15},{23,19,14}}) do
            local x,z,h=a[1],a[2],a[3]
            fill(x,z,-1,h-1,"tree_spruce")
            for j=0,h-4 do
                local w=math.min(4,1+math.floor(j/2))-(j%3==2 and 1 or 0)
                for u=-w,w do for v=-w,w do
                    if u*u+v*v<=w*w and (u~=0 or v~=0 or j==0) then
                        fill(x+u,z+v,h-j,h-j,"leaves_spruce")
                    end
                end end
            end
        end
        for z=-26,-13 do for x=-1,1 do fill(x,z,-1,-1,"cobble") end end
    end
    if plan.compact then
        for _,x in ipairs({-13,-8,7,13}) do
            local z=math.abs(x)>10 and 5 or 12
            local h=math.abs(x)>10 and 8 or 6
            for j=0,3 do
                local w=({2,3,3,2})[j+1]
                for a=-w,w do for b=-w,w do
                    if a*a+b*b<=w*w then fill(x+a,z+b,h-j,h-j,"leaves_cherry_blossom") end
                end end
            end
            fill(x,z,0,h-1,"tree_cherry_blossom")
        end
        for z=-16,-4 do for x=-1,1 do
            fill(x,z,-1,-1,rand:next(1,4)==1 and "mossycobble" or "cobble")
        end end
    end
    -- Treelines and dunes have distinct profiles. Keep the camera side clear.
    if biome=="mountain" or biome=="garden" then
        local blossom=biome=="garden" and plan.kind~="chalet"
        for i=1,92 do
            local x,z=rand:next(-66,66),rand:next(8,57)
            if math.abs(x)>31 or z>31 then
                local y=heights[x*256+z]
                local h=rand:next(5,blossom and 10 or 16)
                for j=0,math.floor(h*.65) do
                    local width=blossom and (j==0 and 2 or 4) or (j%4==3 and 1 or math.min(4,1+math.floor(j/2)))
                    for a=-width,width do for b=-width,width do
                        if a*a+b*b<=width*width then
                            fill(x+a,z+b,y+h-j,y+h-j,blossom and "leaves_cherry_blossom" or "leaves_spruce")
                        end
                    end end
                end
                fill(x,z,math.min(base,y),y+h-1,blossom and "tree_cherry_blossom" or "tree_spruce")
            end
        end
    end
    -- Irregular basalt spires at the perimeter. Never plant between lens and subject.
    for i=1,(dim and 55 or (hot and 83 or 0)) do
        local x=rand:next(-r+5,r-5)
        local z=rand:next(-r+5,r-5)
        if (dim and math.abs(x)>9) or (not dim and (z>32 or (math.abs(x)>42 and z>-22))) then
            local h=rand:next(6,dim and 31 or 34)
            local b=rand:next(2,5)
            for dx=-b,b do for dz=-b,b do
                local dist=math.sqrt(dx*dx+dz*dz)
                if dist<=b then
                    local top=h-floor(dist*rand:next(1,4))
                    fill(x+dx,z+dz,level-1,top,colors[rand:next(1,#colors)])
                    if hot and dx==0 and dz==-b and i%3==1 then
                        fill(x+dx,z+dz,level,top,dim and "nether_lava_source" or "lava_source")
                    end
                end
            end end
        end
    end
    ceiling={}
    if dim then
        for x=-r,r do for z=-r,r do
            local h=math.floor(24+3*math.sin(x*.5)+2*math.cos(z*.7))
            fill(x,z,h,h+3,"netherrack")
            if (x*x+z*z)%43==5 then fill(x,z,h-1,h,"glowstone") end
        end end
        for z=-20,20 do for x=-4,4 do
            fill(x,z,-1,0,math.abs(x)==4 and "blackstone_gilded" or "blackstone_brick_polished")
            if math.abs(x)==4 and z%5==0 then
                fill(x,z,1,3,"nether_brick")
                fill(x,z,4,4,"shroomlight")
            end
        end end
        for z=-16,16,8 do if z~=0 then
            for x=-7,7 do
                local h=12-math.max(0,math.abs(x)-3)
                fill(x,z,math.abs(x)==7 and -6 or h,h,math.abs(x)==3 and "glowstone" or "red_nether_brick")
            end
        end end
        for x=-3,3 do for y=0,7 do
            fill(x,0,y,y,(math.abs(x)==3 or y==0 or y==7) and "obsidian" or "air")
        end end
    elseif plan.kind=="portal" then
        for z=-50,-30 do
            for x=-2,2 do fill(x,z,0,0,x==0 and "blackstone_chiseled_polished" or "deepslate_tiles") end
        end
    end
    vm:set_data(data)
    vm:write_to_map()
    vm:update_map()
end
