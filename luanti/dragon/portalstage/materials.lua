-- Preserve node shape, light, param2 and placement semantics. Only face art changes.
local art={}
for _,species in ipairs({"oak","spruce","dark_oak"}) do
    for _,prefix in ipairs({"wood_","slab_","stair_"}) do
        art[prefix..species]={"bs_"..species..".png"}
    end
end
art.tree_spruce={"bs_rings.png","bs_rings.png","bs_bark.png"}
art.stripped_oak={"bs_rings.png","bs_rings.png","bs_stripped.png"}
for _,name in ipairs({"stonebrick","brick_block","blackstone_brick_polished","deepslate_bricks",
                        "deepslate_tiles","nether_brick","red_nether_brick","prismarine_brick"}) do
    for _,prefix in ipairs({"","slab_","stair_"}) do
        art[prefix..name]={"bs_"..name..".png"}
    end
end
core.register_on_mods_loaded(function()
    local n=0
    for id,_ in pairs(core.registered_nodes) do
        local mod,localname=id:match("^([^:]+):(.+)$")
        if (mod=="mcl_trees" or mod=="mcl_core" or mod=="mcl_stairs" or mod=="mcl_blackstone"
            or mod=="mcl_deepslate" or mod=="mcl_nether" or mod=="mcl_ocean") and art[localname] then
            core.override_item(id,{tiles=table.copy(art[localname])})
            n=n+1
        end
    end
    core.log("action","BlockSaaz materials active: "..n)
end)
