local function tex(s) return 'jun_'..s..'.png' end
local function node(id,t)
 core.override_item("default:"..id,{tiles={tex(t)}})
end
for id,t in pairs({silver_sandstone_block='chalk',tinblock='linen',obsidian_block='slate',steelblock='zinc',stone='rock',stonebrick='stonebrick',cobble='cobble',brick='brick',goldblock='gilt',mossycobble='lichen',copperblock='copper',sand='sand',sandstone='sand',dirt='earth',wood='oak',pine_wood='pine',junglewood='walnut',acacia_wood='cedar',aspen_wood='birch',meselamp='lantern',leaves='leaf',aspen_leaves='leaf2',pine_needles='needle'}) do node(id,t) end
core.override_item('default:dirt_with_grass',{tiles={tex('meadow'),tex('earth'),tex('edge')},overlay_tiles={}})
for id,t in pairs({glass='glass',obsidian_glass='lagoon'}) do
 core.override_item("default:"..id,{drawtype="glasslike",tiles={tex(t)},use_texture_alpha="blend"})
end
for id,t in pairs({red='clay',cyan='mint',grey='frost',dark_grey='basalt'}) do core.override_item('wool:'..id,{tiles={tex(t)}}) end
for _,kind in ipairs({'pick','axe','sword','shovel'}) do
 for _,mat in ipairs({'wood','stone','steel','bronze','mese','diamond'}) do
  local item=kind..'_'..mat
  core.override_item('default:'..item,{inventory_image=tex(item),wield_image=tex(item)})
 end
end
local outfits={scout=true,ranger=true,artisan=true,surveyor=true}
local function outfit(p)
 local key=p:get_meta():get_string("juniper:outfit")
 return outfits[key] and key or "scout"
end
core.register_on_joinplayer(function(p)
 player_api.set_textures(p,{tex(outfit(p))})
 if core.is_creative_enabled(p:get_player_name()) and p:get_inventory():get_size("main")<36 then p:get_inventory():set_size("main",36) end
 p:hud_set_hotbar_itemcount(9)
 p:hud_set_hotbar_image(tex('belt'))
 p:hud_set_hotbar_selected_image(tex('focus'))
end)

-- Creative catalogue. A normal sfinv page keeps the original game's search accessible.
local function allowed(p) return core.is_creative_enabled(p:get_player_name()) end
local palette={
 {"Build","wood pine_wood aspen_wood junglewood acacia_wood tree pine_tree aspen_tree silver_sandstone_block tinblock obsidian_block steelblock stone stonebrick cobble brick sandstone copperblock goldblock glass obsidian_glass meselamp bookshelf ladder_wood"},
 {"Colour","wool:white wool:grey wool:dark_grey wool:black wool:red wool:orange wool:yellow wool:green wool:dark_green wool:cyan wool:blue wool:violet wool:magenta wool:pink wool:brown coral_skeleton coral_orange coral_brown coral_cyan coral_green coral_pink obsidian mese diamondblock"},
 {"Garden","dirt_with_grass dirt sand gravel clay mossycobble leaves aspen_leaves jungleleaves acacia_leaves pine_needles cactus papyrus grass_3 junglegrass dry_shrub flowers:rose flowers:tulip flowers:geranium flowers:dandelion_yellow flowers:dandelion_white apple sapling bucket:bucket_water"},
 {"Tools",""},
 {"Mine","stone_with_coal stone_with_copper stone_with_iron stone_with_tin stone_with_gold stone_with_mese stone_with_diamond stone coal_lump copper_lump iron_lump tin_lump gold_lump mese_crystal diamond obsidian_shard clay_lump clay_brick steel_ingot tin_ingot copper_ingot bronze_ingot gold_ingot flint"}
}
for _,kind in ipairs({"pick","axe","shovel","sword"}) do
 for _,m in ipairs({"wood","stone","bronze","steel","mese","diamond"}) do
  palette[4][2]=palette[4][2].." "..kind.."_"..m
 end
end
for _,tab in ipairs(palette) do
 local list={}
 for item in tab[2]:gmatch("%S+") do
  local n=item:find(":") and item or "default:"..item
  if core.registered_items[n] then list[#list+1]=n end
 end
 tab[2]=list
end
local stock={"pick_diamond","axe_bronze","wood","tinblock","obsidian_block","obsidian_glass","leaves","meselamp","sword_steel"}
local function stockbelt(p)
 if not allowed(p) then return end
 local bag=p:get_inventory(); if bag:get_size("main")<36 then bag:set_size("main",36) end
 local inv=p:get_inventory()
 for i,id in ipairs(stock) do
  local name="default:"..id
  if inv:get_stack("main",i):is_empty() then inv:set_stack("main",i,ItemStack(name.." "..math.min(64,core.registered_items[name].stack_max))) end
 end
end
core.register_on_newplayer(function(p) stockbelt(p) end)
local base=sfinv.get_homepage_name
function sfinv.get_homepage_name(p)
 return allowed(p) and "juniper:bench" or base(p)
end
local function workshop(p,ctx)
 local tab=ctx.jun or 1
 local t={"formspec_version[6]size[13.4,10.4]no_prepend[]bgcolor[#0616249A;true]box[0,0;13.4,10.4;#D5D8D7FF]box[0,0;13.4,0.07;#F2F4F4]image[0.34,0.25;0.66,0.66;jun_mark.png]style_type[label;textcolor=#2C2824;font=bold]label[1.15,0.59;Creative inventory]style_type[button;border=false;bgcolor=#343D3E;textcolor=#FFFFFF;bgcolor_hovered=#676960]box[10.65,0.24;1.75,0.66;#343D3E]button[10.65,0.24;1.75,0.66;more;All items]style_type[button_exit;border=false;bgcolor=#343D3E;textcolor=#FFFFFF]button_exit[12.55,0.24;0.57,0.66;exit;×]"}
 local function add(s) t[#t+1]=s end
 for i,label in ipairs({"Blocks","Colors","Plants","Tools","Ores","Craft"}) do
  add(("box[%.2f,1.18;2.02,0.68;%s]"):format(.38+(i-1)*2.12,i==tab and "#ACDEB5" or "#424C4C"))
  if i==tab then add("style[t"..i..";bgcolor=#ACDEB5;textcolor=#162020]") end
  add(("button[%.2f,1.18;2.02,0.68;t%d;%s]"):format(.38+(i-1)*2.12,i,label))
 end
 add("listcolors[#838C8C;#A9C1B3;#343D3E;#10212AF8;#FFFFFF]style_type[list;size=0.86,0.86;spacing=0.12,0.12]")
 if tab<6 then
  for i,id in ipairs(palette[tab][2]) do
   local x=.40+(i-1)%8*1.115
   local y=2.12+math.floor((i-1)/8)*1.11
   add(("box[%.3f,%.3f;1.02,1.02;#828988]"):format(x,y))
   add(("style[m%d;border=false;bgcolor=#717B7B;bgcolor_hovered=#A9C1B3]item_image_button[%.3f,%.3f;1.02,1.02;%s;m%d;]"):format(i,x,y,id,i))
  end
 else
  add("label[.58,2.54;Crafting]label[.58,3.15;Put items]label[.58,3.52;in the grid.]list[current_player;craft;3.78,2.3;3,3;]label[6.97,3.66;>]list[current_player;craftpreview;7.62,3.28;1,1;]")
 end
 add("box[9.51,2.12;3.48,3.24;#B4BCBC]model[9.7,2.26;3.1,2.48;scout;character.b3d;"..tex(outfit(p))..";-6,165;false;false;0,79;25]")
 for i,key in ipairs({"ranger","artisan","surveyor"}) do
  local x=9.6+(i-1)*1.13
  add(("box[%.2f,4.73;1.04,.52;%s]button[%.2f,4.73;1.04,.52;%s;%s]"):format(x,
      outfit(p)==key and "#22634D" or "#39404A",x,key,({"Pine","Clay","Tide"})[i]))
 end
 add("box[0.4,5.63;12.6,0.035;#707979]label[.45,6.06;Inventory]style_type[label;font=normal;textcolor=#39342D]")
 add("label[.46,6.59;Drag to arrange]label[.46,6.99;your items.]label[.46,9.34;Hotbar]list[current_player;main;3.54,6.0;9,3;9]")
 add("box[3.44,8.99;8.91,1.05;#586263]list[current_player;main;3.54,9.08;9,1;]box[.46,7.73;2.31,.70;#343D3E]button[.46,7.73;2.31,.70;kit;Fill empty slots]listring[current_player;main]listring[current_player;craft]")
 return table.concat(t)
end
sfinv.register_page("juniper:bench",{
 title="Juniper",is_in_nav=function(self,p) return allowed(p) end,
 get=function(self,p,ctx) return workshop(p,ctx) end,
 on_player_receive_fields=function(self,p,ctx,f)
  if f.quit or not allowed(p) then return end
  if f.more then sfinv.set_page(p,"creative:all");return true end
  if f.kit then stockbelt(p) end
  for key in pairs(outfits) do
   if f[key] then
    p:get_meta():set_string("juniper:outfit",key)
    player_api.set_textures(p,{tex(key)})
    sfinv.set_player_inventory_formspec(p,ctx)
    return true
   end
  end
  for i=1,6 do if f["t"..i] then ctx.jun=i;sfinv.set_player_inventory_formspec(p,ctx);return true end end
  if (ctx.jun or 1)<6 then
   for i,id in ipairs(palette[ctx.jun or 1][2]) do
    if f["m"..i] then
     local inv=p:get_inventory()
     local stack=ItemStack(id);stack:set_count(math.min(64,stack:get_stack_max()))
     if inv:room_for_item("main",stack) then inv:add_item("main",stack)
     else core.chat_send_player(p:get_player_name(),"Your inventory is full.") end
     return true
    end
   end
  end
 end
})
for _,id in ipairs({'tree','pine_tree','aspen_tree','acacia_tree','jungletree'}) do
 core.override_item('default:'..id,{tiles={tex(id..'_top'),tex(id..'_top'),tex(id)}})
end
for _,id in ipairs({'steel_ingot','gold_ingot','copper_ingot','bronze_ingot','tin_ingot','clay_brick','diamond','mese_crystal','obsidian_shard','coal_lump','gold_lump','copper_lump','tin_lump','iron_lump','clay_lump','flint'}) do
 core.override_item('default:'..id,{inventory_image=tex(id),wield_image=tex(id)})
end
for _,id in ipairs({'diamond','mese','coal','iron','copper','gold','tin'}) do node('stone_with_'..id,'ore_'..id) end

-- Keep the selected materials when exporting a playable world.
local grove=io.open(core.get_modpath('juniper')..'/textures/jun_shelf.png','rb')
if grove then
 grove:close()
 core.override_item('default:bookshelf',{tiles={tex('oak'),tex('oak'),tex('shelf')}})
 for _,name in ipairs({'blue','white','black','green','yellow','orange'}) do
  core.override_item('wool:'..name,{tiles={tex(name)}})
 end
end
