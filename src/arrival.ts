import {Campus,Point,clamp,eye,heading,look} from './walk'

export type View={feet:Point,yaw:number,pitch:number}
export const gate=13
export const flightSeconds=6.6
export function stationView(campus:Campus,index:number):View{
 const feet=campus.spawn(index)
 if(index===gate){
  const entry=campus.spawn(7)
  return {feet,yaw:heading(entry[0]-feet[0],entry[1]-feet[1]),pitch:.152}
 }
 const [,at,target]=campus.data.stations[index-7]
 const [yaw,pitch]=look(at,target)
 return {feet,yaw,pitch}
}

// 影片与实时镜头共用同一落点。超宽视窗按 object-fit:cover 裁掉的高度收窄垂直视角。
export const cuts=[
 {name:'arrival-portrait',width:936,height:1440,fov:77,narrow:1},
 {name:'arrival-tablet',width:1392,height:1200,fov:70,narrow:.7},
 {name:'arrival',width:2112,height:1000,fov:64,narrow:0}
]
export const cutFor=(aspect:number)=>cuts.find(c=>aspect<=c.width/c.height)??cuts[2]
export function walkFov(aspect:number){
 const cut=cutFor(aspect)
 return 360/Math.PI*Math.atan(Math.tan(cut.fov*Math.PI/360)*Math.min(1,cut.width/cut.height/aspect))
}

// 首尾速度为零。水平移动提早收束，让镜头越过临街屋顶后沿校门前的空地降下。
export function arrival(t:number,aspect:number,landing:View){
 const progress=clamp(t,0,1),s=1-progress*progress*(3-2*progress)
 const {narrow}=cutFor(aspect)
 const [gx,gy,h]=landing.feet,gz=h+eye
 const at:Point=[
  gx-(79-51*narrow)*s**2.22,
  gy-(95-69*narrow)*s**2.8,
  gz+(174+76*narrow)*s**1.7
 ]
 const reach=23
 const aim:Point=[
  gx+reach*Math.sin(landing.yaw)+3*s*s,
  gy+reach*Math.cos(landing.yaw)+(45+19*narrow)*s**1.86,
  gz+reach*Math.tan(landing.pitch)+3*s
 ]
 const [yaw,pitch]=look(at,aim)
 const end=walkFov(aspect)
 const start=360/Math.PI*Math.atan(narrow===1?.968:narrow?.688:.433)
 return {at,yaw,pitch,fov:end+(start-end)*s}
}
