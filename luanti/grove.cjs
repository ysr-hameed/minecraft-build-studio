// Grove. Original 64px materials for the Juniper mod. No downloaded assets.
module.exports = function grove(img) {
  const {sin,cos,hypot,PI,abs,min,max,floor,round}=Math
  const clamp=v=>max(0,min(1,v))
  const channel=v=>round(clamp(v/255)*255)
  const rgb=(r,g,b)=>(channel(r)<<16)|(channel(g)<<8)|channel(b)
  const mix=(a,b,t)=>{t=clamp(t);return rgb(...[16,8,0].map(i=>((a>>i)&255)*(1-t)+((b>>i)&255)*t))}
  const mod=(x,n)=>(x%n+n)%n
  function hash(x,y,k=0) {
    let a=Math.imul(x+719,1231333)^Math.imul(y+813,3812519)^Math.imul(k+1,15485863)
    a=Math.imul(a^(a>>>16),0x7feb352d)
    a=Math.imul(a^(a>>>15),0x846ca68b)
    return ((a^(a>>>16))>>>0)/4294967296
  }
  // Periodic value noise. Vary the scale and direction for each material.
  function noise(x,y,s=8,t=s,k=0) {
    const i=floor(x/s),j=floor(y/t)
    const n=(u,v)=>hash(mod(i+u,64/s),mod(j+v,64/t),k)
    const lerp=(a,b,v)=>a+(b-a)*v*v*(3-2*v)
    return lerp(lerp(n(0,0),n(1,0),x/s-i),lerp(n(0,1),n(1,1),x/s-i),y/t-j)-.5
  }
  function tile(name,fn,detail) {
    img(name,64,64,(p,b)=>{
      for(let y=0;y<64;y++)for(let x=0;x<64;x++)fn(x,y,(...args)=>p(x,y,...args))
      if(detail)detail(p,b)
    })
  }
  const grit=(x,y)=>noise(x,y,2)*9+noise(x,y,1)*7
  for(const [id,base] of Object.entries({pine:0xa86a3a,oak:0xd59854,cedar:0xa94d31,walnut:0x68402f,birch:0xe4bf8b})) {
    tile(id,(x,y,p)=>{
      const row=y>>4,u=mod(x-[8,42,19,55][row],64),v=y%16
      const r=hypot(u-32,(v-8)*2.65),knot=row===1||row===3
      const wave=2.1*sin(x*PI/32+row)+1.2*noise(x,y,16,8)
      const w=y+wave+(knot?(v-8)*1.8*Math.exp(-r*r/130):0)
      const grain=noise(x,w,16,2)*14+noise(x,w,8,1)*10+sin(w*2.6)*3
      const light=[5,-7,-3,8][row]+grain+noise(x,y,8,4)*9+grit(x,y)*.6
      const edge=v===0?-54:v===1?23:v===15?-20:v===14?-6:0
      const seam=u===0?-43:u===1?13:u===63?-13:0
      const mark=knot&&r<11?(r<3?-30:cos(1.8*r)*14)*(1-r/12):0
      p(base,light+mark+min(26,max(-58,edge+seam)))
    })
  }
  function stone(name,base,mortar,w,h) {
    tile(name,(x,y,p)=>{
      const row=floor(y/h),shift=(row%2)*w/2
      const col=floor(mod(x+shift,64)/w),u=mod(x+shift,w),v=y%h
      const cloud=21*noise(x,y,32)+17*noise(x,y,8,4)+12*noise(x,y,4)+grit(x,y)
      const rough=1.5*noise(x,y,4)+.7*noise(x,y,2)
      const a=min(u,v),b=min(w-u-1,h-v-1)
      const corner=max(0,3-min(u,w-u-1)-min(v,h-v-1))
      const rim=min(a,b)-rough-corner
      if(rim<.8)return p(mortar,cloud*.38)
      const bevel=(a<b?1:-1)*(rim<2?26:rim<3?17:rim<5?6:0)
      const gritColor=mix(base,0xeac299,.12+noise(x,y,16)*.26)
      const moss=name==='lichen'?clamp(.32+noise(x,y,8)*1.8+noise(x,y,2)*.5):0
      p(mix(gritColor,0x658536,moss),cloud+bevel+23*(hash(col,row)-.5))
    })
  }
  stone('stonebrick',0x768490,0x444f59,64,32)
  stone('slate',0x364358,0x202535,32,16)
  stone('cobble',0x78818a,0x3b4250,16,16)
  stone('lichen',0x848677,0x394835,16,16)
  stone('brick',0xa44932,0x674234,32,16)
  for(const [id,c] of Object.entries({rock:0x777e89,earth:0x845a44,sand:0xedcb98,chalk:0xeae4da,linen:0xf4f1db,zinc:0xa3b9c1})) {
    tile(id,(x,y,p)=>{
      const fleck=hash(x>>1,y>>1)
      const relief=noise(x,y,16)*23+noise(x,y,8,4)*14+grit(x,y)+(fleck>.94?12:fleck<.04?-14:0)
      p(c,relief*(['chalk','linen','zinc'].includes(id) ? .35 : 1))
    })
  }
  for(const [id,c] of Object.entries({leaf:0x4e8a42,leaf2:0x91ad49,needle:0x2b6957,meadow:0x599642})) {
    const grass=id==='meadow'
    tile(id,(x,y,p)=>p(c,(grass?noise(x,y,4)*22:29*noise(x,y,16)-39)+grit(x,y)),(p,b)=>{
      for(let i=0;i<(grass?720:149);i++){
        const cx=floor(hash(i,5)*64),cy=floor(hash(i,6)*64),flip=hash(i,7)<.5?1:-1
        const delta=(hash(i,8)-.5)*(grass?54:38)+(grass?noise(cx,cy,4)*9:noise(cx,cy,16)*32)
        const ink=mix(c,0xb5ca4b,hash(i,11)*(grass ? .12 : .18))
        const l=grass?2+floor(hash(i,9)*3):5+floor(hash(i,9)*7)
        for(let v=0;v<l;v++){
          const half=grass?0:round(sin(v/l*PI)*l*.29)
          for(let u=-half;u<=half;u++){
            const x=mod(cx+u+flip*floor(v*.55),64),y=mod(cy+v,64)
            const d=grass?delta-v*3:delta+(u===0?15:u<0?6:-9)-v*2+(v===0?23:0)
            p(x,y,ink,d,!grass&&i%14===0?0:255)
          }
        }
      }
    })
  }
  tile('edge',(x,y,p)=>{
    const h=14+noise(x,0,8)*10+noise(x,0,2)*4-y
    if(h>=0)p(0x65963f,noise(x,y,2,8)*33+min(0,h-6)*6+grit(x,y))
    else p(0x8a5841,noise(x,y,8,4)*31+grit(x,y)-max(0,5+h)*8)
  })
  for(const [id,c] of Object.entries({copper:0xc66536,gilt:0xe8a331})){
    tile(id,(x,y,p)=>{
      const u=min(x,63-x),v=min(y,63-y),rim=min(u,v)
      const bolt=hypot(u-6,v-6)
      const light=6*sin((x+y)*PI/32)+grit(x,y)+noise(x,y,8)*7
      if(bolt<3)return p(bolt<2?0xfabe6f:0x753b28,bolt<2?(12-u-v)*34:0)
      p(c,light+(rim===0?-68:rim===1?41:rim===2?16:rim===3?-19:0))
    })
  }
  for(const [id,c] of Object.entries({glass:0xc7ebf3,lagoon:0x73c2d5})){
    tile(id,(x,y,p)=>{
      const e=min(x,y,63-x,63-y),streak=mod(x+y,64)
      const alpha=e===0?165:e===1?79:streak<3||streak===7?91:id==='glass'?9:50
      p(c,streak<8?48:0,alpha)
    })
  }
  tile('lantern',(x,y,p)=>{
    const u=abs(x-31.5),v=abs(y-31.5),e=31.5-max(u,v),r=hypot(u,v)
    const brass=0xb36128,iron=0x472b22
    const gleam=24*sin((x+y)*.25)+grit(x,y)
    if(e<2||e>4&&e<7)return p(iron,gleam*.5)
    if(e<4||e<9||abs(u+v-37)<1.6)return p(brass,gleam+18)
    if(r<4||abs(max(u,v)+min(u,v)*2.5-19)<2)return p(0xffb337,gleam*.45)
    p(mix(0xfffcdc,0xff9d20,(r/31)**2),grit(x,y)*.4)
  })
  tile('shelf',(x,y,p)=>{
    const v=y%32
    if(x<3||x>60||v>26)return p(0x94502b,v===27?37:v===31?-33:grit(x,y))
    const slot=floor((x-3)/7),row=y>>5,i=slot+row*9
    const top=4+floor(hash(i,12)*9),u=(x-3)%7
    if(v<top||u===0)return p(0x35242a)
    const color=[0x9b3933,0x27515d,0x426945,0xb67d37,0x634362,0x5a7684][floor(hash(i,11)*6)]
    p(v===top+3||v===23?0xf7bd64:color,(u===1?20:u>4?-23:0)-max(0,v-24)*15)
  })
  for(const [id,c] of Object.entries({blue:0x256084,white:0xe8dfc8,black:0x28303c,green:0x448755,yellow:0xe9b432,orange:0xd67435,clay:0xb43932,mint:0x228580,basalt:0x505462,frost:0xbac6ce})){
    tile(id,(x,y,p)=>{
      const d=min(x,y,63-x,63-y),stitch=mod(x+y,16)===0||mod(x-y,16)===0
      p(c,(d<2?-20:d===2?15:stitch?-10:0)+noise(x,y,4)*7+((x+y)%2?3:-3))
    })
  }
}
