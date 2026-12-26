#!/usr/bin/env node
// Local Java Edition planner, adapted from the original Block Director 5 planner.
// No graphics library, music, Minecraft assets or network required.
const library=Object.create(null),modules=Object.create(null)
function use(id){
 if(!id.startsWith('./'))return require(id)
 if(!modules[id]){let m={exports:{}};modules[id]=m;library[id](m,use)}
 return modules[id].exports
}
library['./plan']=function(module,require){
'use strict'
const ids={
 white_concrete:'concrete',black_concrete:'screen',gray_concrete:'charcoal',light_gray_concrete:'plaster',cyan_concrete:'teal',red_concrete:'red',yellow_concrete:'yellow',
 smooth_quartz:'quartz',quartz_block:'marble',sandstone:'limestone',oak_planks:'ash',birch_planks:'birch',spruce_planks:'oak',dark_oak_planks:'darkoak',acacia_planks:'cedar',
 glass:'glazing',light_blue_stained_glass:'tinted',sea_lantern:'light',glowstone:'glow',oak_leaves:'hedge',birch_leaves:'leaf',
 iron_block:'fridge',bookshelf:'books',white_wool:'linen',blue_wool:'navy',red_wool:'coral',green_wool:'sage',orange_wool:'cream',
 stone:'stone',stone_bricks:'masonry',cobblestone:'cobble',bricks:'brick',polished_blackstone:'blackstone',prismarine_bricks:'aqua',gold_block:'gold',moss_block:'moss',
 cut_copper:'copper',water_bucket:'water'
}
const names={quartz_block:'Block of Quartz',iron_block:'Block of Iron',gold_block:'Block of Gold'}
function name(id){return names[id]||id.replaceAll('_',' ').replace(/\b\w/g,c=>c.toUpperCase())}
const key=(x,y,z)=>((x+96)<<16)|((z+96)<<8)|(y+64)
const phases=['foundation','shell','access','upper','roof','interior','exterior','water']
const views=['rear','first','front','observer']
const assert=(ok,err)=>{if(!ok)throw Error(err)}
const plus=(a,b,k=1)=>a.map((n,i)=>n+k*b[i]),length=a=>Math.hypot(...a)
const faces=[[0,-1,0],[0,0,-1],[-1,0,0],[1,0,0],[0,0,1],[0,1,0]]
const within=(n,a,b)=>Number.isInteger(n)&&n>=a&&n<=b
function free(eye,has){
 let [x,y,z]=eye
 if(y<1.12)return false
 for(let i=Math.round(x-.2999);i<=Math.round(x+.2999);i++)
 for(let k=Math.round(z-.2999);k<=Math.round(z+.2999);k++)
 for(let j=Math.round(y-1.6199);j<=Math.round(y+.1799);j++)if(has(i,j,k))return false
 return true
}
// Trace an open line segment through the voxel grid, stopping just before the selected face.
function clear(a,b,has){
 let cell=a.map(Math.round),v=plus(b,a,-1),step=v.map(Math.sign)
 let next=v.map((n,i)=>n?(cell[i]+.5*step[i]-a[i])/n:Infinity)
 for(let n=0;n<160;n++){
  if(has(...cell))return false
  let i=next.indexOf(Math.min(...next))
  if(next[i]>=.999999)return true
  cell[i]+=step[i];next[i]+=Math.abs(1/v[i])
 }
 return false
}
function plan(p){
 assert(Array.isArray(p.chapters)&&within(p.chapters.length,1,64),'Need 1–64 chapters')
 assert(typeof p.title==='string'&&p.title.length>0&&p.title.length<=90,'Title required')
 const blocks=[],chapters=[],world=new Map(),counts={},pool=new Set()
 const has=(x,y,z)=>y<0||world.has(key(x,y,z))
 let width=1,depth=1,rank=-1,last,visits=0,sourceCount=0
 function click(q,ch){
  let {x,y,z,id}=q,T=[x,y,z],K=key(...T),water=id==='water_bucket'
  let supports=faces.filter(f=>has(...plus(T,f))&&(!water||f[1]===-1))
  if(!supports.length)return false
  let best=null,cost=Infinity
  const candidates=[]
  if(last)candidates.push(last.off)
  for(let [r,h] of [[2.65,2.44],[2.2,1.68],[1.35,2.55],[2.4,1.25],[1.1,.55],[1.35,0],[1.15,-1.1],[1.4,-2.3],[.12,2.8],[.12,-1.2],[1,1.21],[.95,-.35]]){
   for(let angle of [0,42,-42,90,-90,138,-138,180]){
    let t=(ch.side+angle)*Math.PI/180
    candidates.push([r*Math.sin(t),h,r*Math.cos(t)])
   }
  }
  for(let [j,off] of candidates.entries()){
   let eye=plus(T,off)
   if(!free(eye,(x,y,z)=>key(x,y,z)===K||has(x,y,z)))continue
   for(let [i,f] of supports.entries()){
    let hit=plus(T,f,.5),v=plus(eye,hit,-1),reach=length(v)
    if(reach>4.92||v.reduce((s,n,k)=>s+n*f[k],0)>-.045||!clear(eye,hit,has))continue
    let price=j*.13+i*.27
    if(last){
     let d=length(plus(last.eye,eye,-1))
     price+=.17*d+.41*length(plus(off,last.off,-1))+(last.face===f?0:.45)
    }
    if(price<cost){cost=price;best={eye,hit,reach,face:f,off,anchor:plus(T,f)}}
   }
   if(cost<.65||j*.13>cost)break
  }
  if(!best)return false
  let continuous=last&&length(plus(best.eye,last.eye,-1))<1.51&&length(plus(T,last.T,-1))<=1.43
  if(continuous)for(let i=1;i<12;i++)if(!free(plus(last.eye,plus(best.eye,last.eye,-1),i/12),has)){continuous=false;break}
  let b={...q,...best,T,cut:!continuous,m:ids[id],ch:chapters.length,n:counts[id]=(counts[id]||0)+1}
  if(!water)world.set(K,blocks.length)
  else sourceCount++
  blocks.push(b);last=b;return true
 }
 for(let [ci,c] of p.chapters.entries()){
  let n=phases.indexOf(c.phase),label='Chapter '+(ci+1)+'. '
  assert(n>=0&&n>=rank,label+'Phases out of order. Finish the structure before interiors.')
  if(c.phase==='interior')assert(chapters.some(s=>s.phase==='shell')&&chapters.some(s=>s.phase==='roof'),label+'Interiors need walls and a roof first')
  assert(ci||n===0,'Begin with foundation')
  assert(views.includes(c.view)&&Number.isFinite(c.side)&&Math.abs(c.side)<=360,label+'Invalid view or side')
  assert(typeof c.guide==='string'&&c.guide.length<=150&&c.guide.length>0&&!/[\r\n]/.test(c.guide),label+'Use one short caption')
  assert(Array.isArray(c.ops)&&within(c.ops.length,1,180),label+'Need 1–180 brushes')
  rank=n;last=null
  let ch={...c,from:blocks.length},cells=new Map()
  for(let op of c.ops){
   assert(Array.isArray(op)&&op.length===7,label+'Each box needs 7 values')
   let [id,X,Y,Z,w,h,d]=op
   assert(id==='air'||Object.hasOwn(ids,id),label+'Unknown block '+id)
   assert(op.slice(1).every(Number.isInteger)&&w*h*d>0&&w>0&&h>0&&d>0&&X>=-32&&Z>=-32&&Y>=0&&X+w<=33&&Z+d<=33&&Y+h<=40,label+'Invalid box '+op)
   assert((visits+=w*h*d)<=150000,label+'Too many writes')
   if(id==='water_bucket')assert(n===7&&h===1,label+'Use a one-level basin in water')
   else assert(n!==7,label+'Use only water_bucket inside the basin')
   let a=w>=d?w:d,b=w>=d?d:w
   for(let y=Y;y<Y+h;y++)for(let j=0;j<b;j++)for(let l=0;l<a;l++){
    let i=(j+y-Y)%2?a-1-l:l,x=X+(w>=d?i:j),z=Z+(w>=d?j:i),k=key(x,y,z)
    if(id==='air'){cells.delete(k);continue}
    assert(!world.has(k),label+'Already occupied at '+[x,y,z]+'. Cut holes in the earlier chapter.')
    width=Math.max(width,Math.abs(x)*2+1);depth=Math.max(depth,Math.abs(z)*2+1)
    if(id==='water_bucket'){
     assert(!pool.has(k)&&has(x,y-1,z),label+'Basin must sit on solid ground')
     for(let [u,v] of [[-1,0],[1,0],[0,-1],[0,1]]){
      let xx=x+u,zz=z+v
      if(xx<X||xx>=X+w||zz<Z||zz>=Z+d)assert(has(xx,y,zz),label+'Open pool edge '+[xx,y,zz])
     }
     pool.add(k)
     if(j&&i)continue
    }
    cells.set(k,{x,y,z,id})
   }
  }
  assert(cells.size>0&&cells.size+blocks.length<=12000,label+'Need 1–12000 total clicks')
  let queue=[...cells.values()]
  while(queue.length){
   let waiting=[]
   for(let b of queue)if(!click(b,ch))waiting.push(b)
   if(waiting.length===queue.length)throw Error(label+'No exposed support or safe eye position at '+JSON.stringify(waiting[0])+'. Add an adjoining support first or reorder the boxes.')
   queue=waiting
  }
  ch.end=blocks.length;chapters.push(ch)
 }
 const tour=p.tour||[]
 assert(Array.isArray(tour)&&tour.length<=8&&tour.every(a=>a.length===10&&a.every(v=>Number.isFinite(v)&&Math.abs(v)<=360)),'Invalid tour')
 for(let path of tour)for(let i=0;i<=50;i++)assert(!has(...[0,1,2].map(j=>Math.round(path[j]+(path[5+j]-path[j])*i/50))),'Tour enters solid wall '+path)
 return {title:p.title,blocks,chapters,counts,tour,pool:[...pool],width,depth,seed:753,sourceCount}
}
module.exports={plan,ids,name,phases,views,key,clear,free,plus,length}

}
library['./llm']=function(module,require){
'use strict'
const {plan,phases,ids}=require('./plan')
// This walks only the keywords used in the companion schema.
function check(s,value,root=s,path='plan'){
 if(s.$ref)return check(root.$defs[s.$ref.split('/').pop()],value,root,path)
 const must=(ok,reason)=>{if(!ok)throw Error(path+' '+reason)}
 if(s.enum)must(s.enum.includes(value),'must be one of '+s.enum.join(', '))
 if(s.type==='object'){
  must(value!==null&&typeof value==='object'&&!Array.isArray(value),'must be an object')
  for(let k of s.required||[])must(Object.hasOwn(value,k),'needs '+k)
  for(let [k,v] of Object.entries(value)){
   must(Object.hasOwn(s.properties,k),'has unknown field '+k)
   check(s.properties[k],v,root,path+'.'+k)
  }
 }else if(s.type==='array'){
  must(Array.isArray(value)&&value.length>=s.minItems&&value.length<=s.maxItems,'must contain '+s.minItems+' to '+s.maxItems+' entries')
  value.forEach((v,i)=>check(s.prefixItems?.[i]||s.items,v,root,path+'['+i+']'))
 }else if(s.type==='string'){
  must(typeof value==='string'&&[...value].length>=(s.minLength||0)&&[...value].length<=(s.maxLength||10000),'needs text of the permitted length')
  if(s.pattern)must(!/[\r\n]/.test(value),'needs a single line')
 }else if(s.type==='integer'||s.type==='number'){
  must((s.type==='integer'?Number.isInteger(value):Number.isFinite(value))&&value>=s.minimum&&value<=s.maximum,'must be a '+s.type+' in range '+s.minimum+' to '+s.maximum)
 }
}
module.exports={check}
}
const fs=require('node:fs'),path=require('node:path')
const read=f=>JSON.parse(fs.readFileSync(f,'utf8'))
const {plan,name,ids}=use('./plan')
function prepare(){
 let raw=read(process.argv[2]||path.join(__dirname,'Cove.json'))
 use('./llm').check(read(path.join(__dirname,'Build.schema.json')),raw)
 let {title,blocks,counts,chapters,pool}=plan(raw)
 let shots=chapters.map(({from,end,phase,view,guide,side},i)=>{
  let vs=blocks.slice(from,end).map(b=>b.T),mid=[0,1,2].map(k=>(Math.min(...vs.map(a=>a[k]))+Math.max(...vs.map(a=>a[k])))/2)
  return {chapter:i+1,from,end,phase,view,guide,side,focus:mid}
 })
 const clicks=blocks.map(b=>({item:b.id,n:b.n,chapter:b.ch+1,place:b.T,anchor:b.anchor,eye:b.eye,cut:b.cut}))
 const water=pool.map(k=>[(k>>16)-96,(k&255)-64,((k>>8)&255)-96])
 const data={format:1,title,items:Object.fromEntries(Object.keys(counts).map(k=>[k,{name:name(k),total:counts[k]}])),shots,clicks,water}
 const output=path.join(__dirname,'minescript')
 fs.mkdirSync(output,{recursive:true})
 const csv=[['Chapter','Preferred camera','Subject X','Subject Y','Subject Z','Side (deg)','Guide'],...shots.map(x=>[x.chapter,x.view,...x.focus,x.side,x.guide])]
 fs.writeFileSync(path.join(__dirname,'CameraSheet.csv'),csv.map(row=>row.map(x=>'"'+String(x).replaceAll('"','""')+'"').join(',')).join('\n')+'\n')
 let file=path.join(output,'take.json')
 fs.writeFileSync(file+'.tmp',JSON.stringify(data))
 fs.renameSync(file+'.tmp',file)
 console.log(title,clicks.length,'actions across',shots.length,'chapters. Wrote',file)
}
try{prepare()}catch(e){console.error(e.message);process.exitCode=1}
