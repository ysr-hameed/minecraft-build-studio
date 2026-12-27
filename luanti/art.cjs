// Original pixel tiles and sprites for Juniper. Node 22.2+.
if(!require("node:zlib").crc32) require("node:zlib").crc32=buf=>{let c=-1;for(const b of buf){c^=b;for(let i=0;i<8;i++)c=(c>>>1)^((c&1)?0xedb88320:0)}return (c^-1)>>>0}
const fs=require('fs'), z=require('zlib')
const dir=__dirname+'/juniper/textures/'
fs.mkdirSync(dir,{recursive:true})
let seed=73
function R(n){seed=(Math.imul(seed,1664525)+1013904223)>>>0;return Math.floor(seed*n/4294967296)}
function img(n,w,h,fn){
 let stride=1+w*4,raw=Buffer.alloc(h*stride)
 function px(x,y,c,d=0,a=255){
  if(x<0||x>=w||y<0||y>=h)return
  let t=y*stride+x*4+1
  for(let i=0;i<3;i++)raw[t+i]=Math.max(0,Math.min(255,((c>>(16-i*8))&255)+d))
  raw[t+3]=a
 }
 function rect(x,y,l,m,c,d=0,a=255){for(let i=x;i<x+l;i++)for(let j=y;j<y+m;j++)px(i,j,c,d,a)}
 fn(px,rect)
 const int=v=>{let b=Buffer.alloc(4);b.writeUInt32BE(v);return b}
 function chunk(name,b){let r=Buffer.concat([Buffer.from(name),b]);return Buffer.concat([int(b.length),r,int(z.crc32(r))])}
 fs.writeFileSync(dir+'jun_'+n+'.png',Buffer.concat([Buffer.from('89504e470d0a1a0a','hex'),chunk('IHDR',Buffer.concat([int(w),int(h),Buffer.from([8,6,0,0,0])])),chunk('IDAT',z.deflateSync(raw)),chunk('IEND',Buffer.alloc(0))]))
}
function tile(n,c,fn,grain=8){img(n,16,16,(p,b)=>{b(0,0,16,16,c);for(let i=0;i<95;i++)b(R(16),R(16),1+R(3),1+R(2),c,R(grain*2)-grain);if(fn)fn(p,b)})}
for(let [n,c] of Object.entries({chalk:0xf2eee0,linen:0xfff9ed,slate:0x27323e,zinc:0x8998a4,clay:0xb95d47,basalt:0x404756,sand:0xefcd93,rock:0x80828a,earth:0x926047,mint:0x2a969a,copper:0xd07c50,frost:0xc1d3d9}))tile(n,c,(p,b)=>{b(0,0,16,1,c,5);b(0,15,16,1,c,-7);b(15,1,1,14,c,-4)},n==='earth'||n==='rock'?17:6)
for(let [n,c] of Object.entries({cedar:0xba7141,oak:0xd1995e,pine:0xa7693e,birch:0xeac690,walnut:0x6b4130}))tile(n,c,(p,b)=>{
 for(let y=0;y<16;y+=4){b(0,y,16,1,c,-29);b(0,y+1,16,1,c,12);b(y*2%16,y,1,4,c,-30);for(let i=0;i<7;i++)b(R(16),y+1+R(3),2+R(6),1,c,R(36)-18)}
})
for(let [n,c] of Object.entries({brick:0xbb6043,stonebrick:0x94989a,cobble:0x77787c}))tile(n,c,(p,b)=>{
 for(let y=0;y<16;y+=4)for(let x=y%8?-4:0;x<16;x+=8){b(x,y,8,1,c,-36);b(x,y,1,4,c,-34);b(x+1,y+1,7,1,c,17);b(x+1,y+2,1,2,c,7);b(x+2,y+2,6,2,c,R(27)-14)}
})
for(let [n,c] of Object.entries({leaf:0x4a934c,leaf2:0x80b243,meadow:0x78b649,needle:0x33775b})){
 tile(n,c,(p,b)=>{for(let i=0;i<52;i++){let x=R(16),y=R(16);b(x,y,R(3)+1,1,c,R(44)-20);if(n!='meadow'){p(x,y+1,c,-24);p(x+1,y,c,18)}}},15)
}
tile('edge',0x936348,(p,b)=>{for(let x=0;x<16;x++){let h=3+R(4);b(x,0,1,h+1,0x774930);b(x,0,1,h,0x74ad43,R(24)-12);b(x,0,1,2,0x91c553,R(14)-7)}},20)
for(let [n,c] of [['glass',0x9bdfef],['lagoon',0x52b9d6]])img(n,16,16,(p,b)=>{
 b(0,0,16,16,c,0,n=='glass'?40:100)
 for(let j=0;j<16;j++){p(j,0,c,24,219);p(0,j,c,6,205);p(j,15,c,-20,198);p(15,j,c,-25,180)}
 for(let i=2;i<6;i++){p(i,7-i,0xedffff,0,173);p(i+9,22-i-3,0xedffff,0,122)}
})
tile('lantern',0xf7a947,(p,b)=>{for(let [i,c] of [[0,0x6b402b],[1,0xd98936],[2,0xffdc77],[3,0xfff5bd]])b(i,i,16-i*2,16-i*2,c)
 for(let i of [1,13])for(let j of [1,13])b(i,j,2,2,0x8b492b)
 for(let i=0;i<4;i++)b(7-i,4+i,2+i*2,8-i*2,0xffcc52)
 b(7,6,2,4,0xffffff)
})
for(const outfit of ['scout','ranger','artisan','surveyor'])img(outfit,64,32,(p,b)=>{
 const style=outfit==='scout'?process.env.JUNIPER_SKIN:outfit
 const hair=0x432a2b,skin=0xc98357,coat=style==="ranger"?0x27664d:style==="artisan"?0x93422f:0x106b78,navy=0x20344a,orange=style==="artisan"?0xe3b84c:style==="surveyor"?0x43d4c6:0xf58625
 b(0,0,32,16,hair);b(8,8,8,8,skin);b(8,8,8,2,hair);b(8,10,1,2,hair);b(15,10,1,2,hair)
 for(let x of [9,13]){b(x,11,2,1,0xfff2d5);p(x+1,11,0x142637);b(x,13,2,1,0xae5641)}
 b(11,14,2,1,hair);b(0,0,32,9,orange);b(0,8,32,1,0xffb52c);b(11,8,2,1,0xffedac);b(40,9,8,1,0xffb834)
 b(0,16,16,16,navy);b(0,28,16,1,0xb97139);b(0,29,16,3,0x382936);b(0,31,16,1,0x191e2b);b(4,22,3,3,0x355270)
 b(16,16,24,16,coat);b(40,16,16,16,coat);b(40,24,16,2,orange);b(40,26,16,3,skin);b(40,29,16,3,0x5c3329)
 b(16,29,24,3,navy);b(21,20,1,6,navy);b(26,20,1,6,navy);b(21,24,6,5,0x284660);b(22,25,4,2,0x3e5e78);b(23,20,2,1,skin)
 b(32,21,8,8,navy);b(33,22,6,6,0xb45c2e);b(34,23,4,2,0xe48739);b(35,24,2,2,0xffda73);b(16,29,24,1,0x814325);b(23,29,2,1,0xffbe53)
})
let tools={pick:["....aaaaa...","...abbbbba..","..abbccccba.",".abc....cbb.","..c....hcbb.","......hh.ab.",".....hh..ab.","....hh....a.","...hh.....a.","..hh........",".hh.........",".h.........."],
 axe:[".....aa.....","....abbaa...","...abbcbba..","..abbcccbaa.",".abbccb.hh..","..abcb.hh...","...ab.hh....",".....hh.....","....hh......","...hh.......","..hh........",".hh........."],
 sword:["..........aa",".........aba","........abca",".......abca.","......abca..","..g..abca...","..ggabca....","...ggca.....","...hgg......","..hh.gg.....",".hh...g.....",".g.........."],
 shovel:["........aaaa",".......abbba","......abbcca","......abccca","......accca.",".....hhaaa..","....hh......","...hh.......","..hh........",".hhh........",".hh.........","............"]}
for(let [n,c] of Object.entries({wood:0xb67949,stone:0x898b99,steel:0xd5e0e0,bronze:0xe58942,mese:0xffce32,diamond:0x47ded7}))for(let [id,rows] of Object.entries(tools))img(id+'_'+n,16,16,(p,b)=>{
 for(let pass of [0,1])rows.forEach((row,y)=>[...row].forEach((m,x)=>{if(m=='.')return;if(!pass)b(x+1,y+1,3,3,0x152238);else p(x+2,y+2,m=='h'?0xad5c34:m=='g'?0xf7ac3e:c,({a:-47,b:32,c:-5,h:(x%2)*22,g:0})[m])}))
})
img('belt',540,62,(p,b)=>{b(0,0,540,62,0x0b1926,0,233);for(let i=0;i<9;i++){let x=i*60;b(x+2,2,56,57,0x456073);b(x+3,4,54,54,0x1c303e);b(x+3,55,54,3,0x102330)}})
img('focus',64,64,(p,b)=>{for(let i=0;i<4;i++){let c=i==0?0x302b27:i==1?0xffed99:0xffb538
 for(let j of [i,63-i]){b(j,i,1,64-2*i,c);b(i,j,64-2*i,1,c)}}b(26,0,12,5,0xffe9a4)})
img('mark',24,24,(p,b)=>{b(2,5,20,16,0xf4a63e);b(4,3,16,3,0xffdd82);b(5,8,14,10,0x123443);b(7,12,2,4,0x68d6bd);b(11,9,2,7,0x68d6bd);b(15,12,2,4,0x68d6bd)})
for(let [n,c] of Object.entries({tree:0x795036,pine_tree:0x634132,aspen_tree:0xebe7d8,acacia_tree:0x82584b,jungletree:0x694736})){
 tile(n,c,(p,b)=>{for(let i=0;i<42;i++)b(R(16),R(16),1+R(2),1+R(8),c,R(48)-24)
 if(n=='aspen_tree')for(let j=0;j<8;j++)b(R(16),R(16),R(4)+1,1,0x503b35)})
 tile(n+'_top',c,(p,b)=>{for(let i=2;i<=7;i++)b(i,i,16-i*2,16-i*2,0xc9955d,i%2?7:27)})
}
for(let [n,c] of Object.entries({steel_ingot:0xb5c5cf,gold_ingot:0xffc12b,copper_ingot:0xd77d4b,bronze_ingot:0xe8a351,tin_ingot:0x8299a9,clay_brick:0xba593a})){
 img(n,16,16,(p,b)=>{for(let i=0;i<4;i++){b(1+i,7-i,11,6,0x1e2c36);b(2+i,8-i,9,4,c,-50);b(2+i,8-i,9,1,c,15)}b(5,5,8,1,c,66);b(2,9,8,2,c,-16);b(3,8,2,1,0xfffbdb)})
}
for(let [n,c] of Object.entries({diamond:0x29cfcb,mese_crystal:0xffb831,obsidian_shard:0x7764bd,coal_lump:0x374355,gold_lump:0xe49e2d,copper_lump:0xc0704a,tin_lump:0x8297a5,iron_lump:0xae9389,clay_lump:0xa6a6ae,flint:0x69778e})){
 img(n,16,16,(p,b)=>{for(let y=1;y<15;y++){let k=n.includes('lump')?Math.floor(Math.sqrt(43-(y-8)**2)+R(2)):(y<5?y:y<9?5:14-y)
 if(!Number.isFinite(k))continue
 let x=7+(y<6?1:0);b(x-k-1,y,2*k+3,1,0x14253a)
 if(y>1&&y<14){b(x-k,y,2*k+1,1,c,-35);b(x-k,y,k+2,1,c,20);b(x-k,y,1,1,c,48)}}b(5,5,2,2,0xfffcce)})
}
for(let [n,c] of Object.entries({diamond:0x33d6d4,mese:0xffdc60,coal:0x313543,iron:0xc4a399,copper:0xd48358,gold:0xf3b344,tin:0xc1d1d0}))tile('ore_'+n,0x7f8088,(p,b)=>{
 for(let [x,y] of [[2,2],[6,5],[12,2],[2,11],[12,10],[7,12]]){b(x-1,y-1,4,4,0x5e6267);b(x,y,3,2,c,-31);b(x,y,2,1,c,37);p(x+1,y+1,c)}
},15)
// Quarry finish. Staggered joints, knots, mineral flecks and hand-cut rims.
for(const [name,c] of Object.entries({oak:0xc9965b,pine:0x9b6138,birch:0xe0c08b,cedar:0xaa5632,walnut:0x693922})){
 tile(name,c,(p,b)=>{
  for(let j=0;j<4;j++){
   const x=(j*7+2)%16,y=j*4,u=R(13)-6
   b(0,y,16,1,c,-48); b(0,y+1,16,1,c,12+u);b(0,y+3,16,1,c,-12+u)
   for(let k=0;k<7;k++)b(R(16),y+1+R(3),1+R(4),1,c,R(34)-19)
   b(x,y,1,4,c,-41);b(x+1,y+1,1,2,c,21);p((x+13)%16,y+2,c,-34)
  }
 },12)
}
for(const [name,c] of Object.entries({chalk:0xedeade,linen:0xf4f4ef,slate:0x253345})){
 tile(name,c,(p,b)=>{b(0,0,16,1,c,7);b(0,0,1,16,c,4);b(15,0,1,16,c,-10);b(0,15,16,1,c,-15)
  for(let j=0;j<12;j++)p(1+R(14),1+R(14),c,R(18)-9)
 },4)
}
tile('meadow',0x6eac43,(p,b)=>{for(let i=0;i<88;i++){let x=R(16),y=R(16);p(x,y,0x619936,R(30)-13);p(x+1,y-1,0x85be4b,R(22)-6)}},16)
tile('edge',0x92603c,(p,b)=>{for(let x=0;x<16;x++){let d=3+R(4);b(x,0,1,d+1,0x5b542b);b(x,0,1,d,0x609733,R(32)-14);b(x,0,1,2,0x82b84c,R(30)-12)}},22)
for(let [name,c] of [['glass',0xb3e4eb],['lagoon',0x6ecbd7]])img(name,16,16,(p,b)=>{
 b(0,0,16,16,c,0,name=='glass'?30:78)
 for(let i=0;i<16;i++){p(i,0,c,23,210);p(0,i,c,11,178);p(i,15,c,-28,186);p(15,i,c,-24,156)}
 for(let i=2;i<6;i++){p(i,7-i,0xf0ffff,0,170);p(i+7,14-i,0xf0ffff,0,113)}
})
tile('lantern',0xffdda0,(p,b)=>{
 for(let j=0;j<3;j++){let c=[0x6a4835,0xcc8848,0xffcf79][j];b(j,j,16-j*2,16-j*2,c)}
 b(3,3,10,10,0xfff5cc)
 for(let i of [2,12])for(let j of [2,12])b(i,j,2,2,0xa56632)
 for(let x=4;x<12;x++){p(x,7,0xffce77);p(7,x,0xffce77)}b(6,6,4,4,0xffeaac)
})
img('belt',540,62,(p,b)=>{b(0,0,540,62,0x201f20,0,200);for(let i=0;i<9;i++){
 let x=i*60;b(x+1,1,58,59,0xbbbab0);b(x+2,3,56,56,0x514c46);b(x+5,6,50,50,0x333230,0,223);b(x+5,55,50,2,0x827b70)}})
img('focus',64,64,(p,b)=>{for(let j=0;j<5;j++){let c=[0x342b21,0xfff6cd,0xffffff,0xe9ce90,0x81674b][j]
 for(let k of [j,63-j]){b(k,j,1,64-2*j,c);b(j,k,64-2*j,1,c)}}})
// Hammered copper plates, gold leaf, and moss creeping through stone.
for (const [name,base,shadow,shine] of [['copper',0xcd6b3f,0x85432d,0xffb870],['gilt',0xe9a52b,0xb56121,0xffea93]]) {
 tile(name,base,(p,b)=>{
  b(0,0,16,1,shine);b(0,1,1,14,shine);b(0,15,16,1,shadow);b(15,1,1,14,shadow)
  for(let x of [2,12])for(let y of [2,12]){b(x,y,2,2,shadow);p(x,y,shine)}
  for(let k=0;k<8;k++)b(4+R(6),4+R(7),2+R(3),1,base,R(26)-13)
 },8)
}
tile('lichen',0x798578,(p,b)=>{
 for(let y=0;y<16;y+=4){b(0,y,16,1,0x414f48);for(let x=(y%8?4:0);x<16;x+=8)b(x,y,1,4,0x414f48)}
 for(let i=0;i<22;i++)b(R(16),R(16),R(3)+1,R(3)+1,0x55753c,R(40)-20)
},13)

// Woodland is a separate original 16px palette. Generate the base set first so
// switching back in the same checkout restores every overridden sprite.
if(process.env.JUNIPER_STYLE==='woodland'){
 seed=4812
 const flecks=(n,c,light,dark)=>tile(n,c,(p,b)=>{
  for(let i=0;i<42;i++)b(R(16),R(16),1+R(3),1+R(2),i%3?dark:light,R(16)-8)
 },11)
 flecks('meadow',0x75af42,0x93be54,0x65983e)
 flecks('earth',0x865939,0xaa7951,0x694533)
 flecks('rock',0x828280,0x939494,0x727272)
 tile('edge',0x865939,(p,b)=>{
  for(let i=0;i<65;i++)b(R(16),R(16),1+R(3),1,i%3?0x714a33:0xa47853,R(22)-11)
  for(let x=0;x<16;x++){let d=3+R(3)+(x%7==2?2:0)
   b(x,0,1,d+1,0x553828);b(x,0,1,d,0x4f812f,R(24)-12);b(x,0,1,d-1,0x76aa41,R(25)-12)
   p(x,0,0x94bf52,R(26)-13)}
 },17)
 for(const [n,c] of Object.entries({leaf:0x488532,leaf2:0x71a337,needle:0x346346})){
  img(n,16,16,(p,b)=>{
   b(0,0,16,16,c,-28)
   for(let i=0;i<84;i++){
    let x=R(16),y=R(16),u=R(45)-19
    b(x,y,2+R(2),2,c,u);b(x+1,y-1,2,1,c,u+19);p(x,y+2,c,-33)
   }
   for(let i=0;i<26;i++)b(R(16),R(16),1+R(2),1,c,0,0)
  })
 }
 for(const [n,c] of Object.entries({oak:0xc0975e,pine:0x956438,birch:0xe3cc92,walnut:0x66422c,cedar:0xb55c36})){
  tile(n,c,(p,b)=>{
   for(let j=0;j<4;j++){
    let y=j*4,x=[4,12,1,9][j]
    b(0,y,16,1,c,-47);b(0,y+1,16,1,c,19)
    for(let k=0;k<9;k++)b(R(16),y+1+R(3),2+R(5),1,c,R(34)-18)
    b(x,y+1,1,3,c,-41);p(x+1,y+1,c,26);p(x+2,y+2,c,-29)
   }
  },10)
 }
 for(const [n,c,h] of [['stonebrick',0x888886,8],['brick',0xa85743,4],['slate',0x34323a,8]]){
  tile(n,c,(p,b)=>{
   for(let y=0;y<16;y+=h){
    b(0,y,16,1,c,-43);b(0,y+1,16,1,c,17);b(0,y+h-1,16,1,c,-18)
    for(let x=(y/h)%2?4:0;x<16;x+=(h===8?16:8)){
     b(x,y,1,h,c,-42);b(x+1,y+1,1,h-2,c,13);p(x+2,y+2,c,-19)
    }
   }
  },14)
 }
 tile('clay',0xae3830,(p,b)=>{for(let i=0;i<38;i++)b(R(16),R(16),2,1,0xc24635,R(17)-14)},12)
 for(const [n,c,a] of [['glass',0xd8f5fa,9],['lagoon',0x8acddd,42]])img(n,16,16,(p,b)=>{
  b(0,0,16,16,c,0,a)
  for(let j of [0,15]){b(j,0,1,16,c,-10,168);b(0,j,16,1,c,-10,168)}
  for(let j of [2,3,4,6,10,11,12,13])p(j,15-j,0xf8ffff,0,190)
  for(let j of [3,4,9,10])p(j,17-j,0xd6fbff,0,154)
 })
 // Forest guide with a red scarf, rolled cuffs and a cross-body satchel.
 img('scout',64,32,(p,b)=>{
  b(0,0,32,16,0x422a25);b(8,8,8,8,0xce895d);b(8,8,8,2,0x422a25)
  for(let x of [8,9,12,15])b(x,9,1,x===8?4:2,0x4f3026)
  for(let x of [9,13]){b(x,11,2,1,0xfff1d1);p(x+(x===9?1:0),11,0x203435)}
  b(11,12,2,1,0xb56b45);b(10,14,4,1,0x733e32);b(0,15,32,1,0x812727)
  b(0,16,16,16,0x38415c);b(0,26,16,2,0x2c344a);b(0,28,16,4,0x553327)
  b(0,29,16,1,0x835237);b(0,31,16,1,0x2c2123)
  b(16,16,40,16,0x24736b);b(16,20,24,2,0xc7442a);b(23,22,2,2,0xe56636)
  b(16,29,24,3,0x38415c);b(16,28,24,1,0x543323);b(23,28,2,1,0xffbe55)
  for(let i=0;i<7;i++){b(20+i,21+i,2,1,0x633925);b(37-i,21+i,2,1,0x633925)}
  b(32,24,5,5,0x573423);b(32,25,5,3,0xa45e2a);p(34,26,0xffdf71)
  b(40,24,16,2,0x55aa91);b(40,26,16,6,0xce895d);b(40,29,16,1,0x894424)
 })
 img('belt',540,62,(p,b)=>{
  b(0,0,540,62,0x211f21,0,214)
  for(let x=0;x<540;x+=60){b(x+1,1,58,60,0xaba89f);b(x+3,4,54,55,0x484343)
   b(x+5,6,50,51,0x282724,0,176);b(x+5,55,50,2,0x69635d)}
 })
 img('focus',64,64,(p,b)=>{
  for(let j=0;j<5;j++)for(let k of [j,63-j]){
   const ink=[0x201b1b,0xfffbe9,0xf1eee5,0xccc9c1,0x77736f][j]
   b(k,j,1,64-2*j,ink);b(j,k,64-2*j,1,ink)
  }
 })
}

// A 64 × 32 Luanti player atlas. The worker and Workshop share jun_scout.
const builder=process.env.JUNIPER_BUILDER||'ember'
if(builder==='custom'){
 const src=__dirname+'/skins/custom.png'
 const atlas=fs.readFileSync(src)
 if(atlas.length>262144||atlas.subarray(0,8).toString('hex')!=='89504e470d0a1a0a'||
    atlas.readUInt32BE(16)!==64||atlas.readUInt32BE(20)!==32)
  throw Error('Provide your own 64 × 32 Luanti skin at luanti/skins/custom.png')
 fs.writeFileSync(dir+'jun_scout.png',atlas)
}else if(builder!=='original'){
 if(!['ember','glacier'].includes(builder))throw Error('Unknown builder')
 img('scout',64,32,(p,b)=>{
  const [coat,trim,scarf,lit]=builder==='ember'
    ?[0x243057,0x368e97,0xd94b28,0xffbc46]:[0x192f41,0x5177b6,0x20bdb8,0xb7ffee]
  const hair=0x251c2a,lock=0x51303a,skin=0xc7845a,boot=0x432835
  b(0,0,32,16,hair)
  for(let i of [0,3,9,15,19,24,29])b(i,3,2,5,lock,-9)
  b(8,8,8,8,skin);b(8,8,8,2,hair);b(8,10,1,3,lock);b(15,10,1,2,hair)
  b(9,10,2,1,hair);p(11,10,lock);p(14,10,hair)
  for(let x of [9,13]){b(x,11,2,1,0xffeed5);p(x===9?10:13,11,0x143043)}
  p(11,12,0xad6447);b(11,13,2,1,0x783e37)
  b(0,8,32,1,0x8d4625);b(0,14,32,2,scarf);b(0,14,32,1,scarf,26)
  for(let x of [8,12]){
   b(x,8,4,2,lit);b(x+1,8,2,2,0x204358);p(x+1,8,0x85f2ee);p(x+2,9,0x4787a1)
  }
  b(0,16,16,16,0x28324a);b(4,20,1,8,0x394261);b(5,25,3,1,trim)
  b(0,27,16,5,boot);b(0,28,16,1,0x97512e);b(0,31,16,1,0x211b2e);p(5,28,lit)
  b(16,16,40,16,coat);b(16,20,40,2,trim);b(16,20,24,2,scarf)
  b(21,22,6,1,scarf,20);b(22,23,3,1,scarf);p(23,24,lit)
  for(let x of [20,27])b(x,22,1,7,trim)
  b(16,29,24,2,0x784029);b(23,29,2,2,lit);b(17,28,2,3,0x9e633b)
  b(40,24,16,2,trim);b(40,26,16,3,skin);b(40,29,16,3,boot);b(40,29,16,1,lit)
  b(32,22,8,8,coat,-12)
  // A rising sun above a pair of ridges, readable from a rear camera.
  const crest=['...oo...','..oyyo..','.oyyyyo.','..yy..y.','...t.t..','..ttttt.','.tt..ttt','tt....tt']
  crest.forEach((r,y)=>[...r].forEach((v,x)=>{if(v!=='.')p(32+x,22+y,{t:trim,o:scarf,y:lit}[v])}))
 })
}

// The shelf marks an installed Grove pack, including in standalone Play saves.
if(process.env.JUNIPER_STYLE==='grove')require('./grove.cjs')(img)
else {
 for(const name of ['shelf','white','blue','black','green','yellow','orange'])
  fs.rmSync(dir+'jun_'+name+'.png',{force:true})
}
