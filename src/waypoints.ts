import {Campus,Point,angle,flat} from './walk'
import {View} from './arrival'

// 对应 plan.py 的正射相机。网页纵轴和校园的 y 轴都朝操场。
export const plan={x:-4,y:78,side:336}
export const percent=(v:number)=>50+v*100/plan.side
export function project([x,y]:Point){
 return [percent(x-plan.x),percent(y-plan.y)]
}
export function unproject(u:number,v:number){
 return [plan.x+(u-.5)*plan.side,plan.y+(v-.5)*plan.side]
}
export const compass=(yaw:number)=>angle(Math.PI-yaw)

export type Waypoint=View&{name:string}
export function sameSpot(a:View,b:View){
 return flat(a.feet,b.feet)<.28&&Math.abs(a.feet[2]-b.feet[2])<.2
}

// 俯视图点选只落到地面或首层。高层由真实站位保存，不能穿过楼板挪到别的楼层。
export function pickGround(campus:Campus,x:number,y:number):Point|null{
 const z=campus.support(x,y,0,1.95)
 if(!Number.isFinite(z))return null
 return campus.step([x,y,z],x,y)
}
export function readPins(campus:Campus,raw:string|null):Waypoint[]{
 if(!raw)return []
 let entries:unknown
 try{entries=JSON.parse(raw)}catch{return []}
 if(!Array.isArray(entries))return []
 return entries.filter(p=>{
  if(!p||typeof p.name!=='string'||!p.name.trim()||!Array.isArray(p.feet)||p.feet.length!==3||
   !p.feet.every(Number.isFinite)||!Number.isFinite(p.yaw)||!Number.isFinite(p.pitch)||Math.abs(p.pitch)>1.52)return false
  const [x,y,z]=p.feet,q=campus.step(p.feet,x,y)
  return q&&Math.abs(q[2]-z)<.01
 })
}
