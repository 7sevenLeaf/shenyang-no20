// 漫游坐标与建模脚本一致，x 沿主楼，y 指向操场，z 为脚下标高。
export type Point = [number,number,number]
export type Surface = [number,number,number,number,number,number,number]
export type Solid = [number,number,number,number,number,number]
export type Place = [string,Point,Point,number,number,number,string]
export interface WorldData {ground: Surface[],obstacles: Solid[],stations: Place[]}
export const eye=1.605
const size=5
const key=(x:number,y:number)=>x+256*y
class Cells<T extends Solid|Surface> {
 private grid=new Map<number,T[]>()
 constructor(boxes:T[]){
  for(const r of boxes){
   for(let i=Math.floor((r[0]-.51)/size);i<=Math.floor((r[2]+.51)/size);i++)
    for(let j=Math.floor((r[1]-.51)/size);j<=Math.floor((r[3]+.51)/size);j++){
     const k=key(i,j)
     if(!this.grid.has(k))this.grid.set(k,[])
     this.grid.get(k)!.push(r)
    }
  }
 }
 at(x:number,y:number){return this.grid.get(key(Math.floor(x/size),Math.floor(y/size)))??[]}
}
export const clamp=(x:number,a:number,b:number)=>Math.min(b,Math.max(a,x))
export const heading=(dx:number,dy:number)=>Math.atan2(dx,dy)
export const angle=(a:number)=>Math.atan2(Math.sin(a),Math.cos(a))
export const flat=(a:Point,b:Point)=>Math.hypot(a[0]-b[0],a[1]-b[1])
export const look=(p:Point,q:Point)=>[heading(q[0]-p[0],q[1]-p[1]),Math.atan2(q[2]-p[2],flat(p,q))]
export class Campus {
 private floors:Cells<Surface>
 private walls:Cells<Solid>
 constructor(readonly data:WorldData){
  this.floors=new Cells(data.ground)
  this.walls=new Cells(data.obstacles)
 }
 support(x:number,y:number,last:number,step=.226){
  let best=-Infinity
  for(const [a,b,c,d,z,t,axis] of this.floors.at(x,y)){
   if(x<a-.055||y<b-.055||x>c+.055||y>d+.055)continue
   const level=z===t?z:z+(t-z)*clamp(axis?(y-b)/(d-b):(x-a)/(c-a),0,1)
   if(level>last+step){
    if(level<last+1.78)return -Infinity
    continue
   }
   if(level>best&&level>=last-step)best=level
  }
  return best
 }
 headroom(x:number,y:number,z:number,r=.18){
  let ceil=Infinity
  for(const [a,b,c,d,s0,s1,axis] of this.floors.at(x,y)){
   if(x<a-r||y<b-r||x>c+r||y>d+r)continue
   const level=s0===s1?s0:s0+(s1-s0)*clamp(axis?(y-b)/(d-b):(x-a)/(c-a),0,1)
   if(level>z+1.55&&level<ceil)ceil=level
  }
  for(const b of this.walls.at(x,y)){
   if(b[4]<=z+1.2||b[4]>=ceil)continue
   const dx=x-clamp(x,b[0],b[2]),dy=y-clamp(y,b[1],b[3])
   if(dx*dx+dy*dy<r*r)ceil=b[4]
  }
  return ceil
 }
 solid(x:number,y:number,z:number,r=.18){
  for(const b of this.walls.at(x,y)){
   if(z+.132>=b[5]||z+1.716<=b[4])continue
   const dx=x-clamp(x,b[0],b[2]),dy=y-clamp(y,b[1],b[3])
   if(dx*dx+dy*dy<r*r)return b
  }
 }
 spawn(i:number):Point{
  const [x,y,e]=this.data.stations[i-7][1]
  const z=this.support(x,y,e-eye,.41)
  if(!Number.isFinite(z)||this.solid(x,y,z))throw Error('视点不在可行走区域 '+i)
  return [x,y,z]
 }
 step(from:Point,x:number,y:number):Point|null{
  const z=this.support(x,y,from[2])
  if(!Number.isFinite(z)||this.solid(x,y,z))return null
  return [x,y,z]
 }
 move(p:Point,dx:number,dy:number){
  const k=Math.ceil(Math.hypot(dx,dy)/.047)
  for(let i=0;i<k;i++){
   const x=p[0]+dx/k,y=p[1]+dy/k
   const q=this.step(p,x,y)??this.step(p,x,p[1])??this.step(p,p[0],y)
   if(q)p=q
  }
  return p
 }
 straight(a:Point,b:Point){
  let p=a
  const n=Math.ceil(flat(a,b)/.039)
  for(let j=1;j<=n;j++){
   const q=this.step(p,a[0]+(b[0]-a[0])*j/n,a[1]+(b[1]-a[1])*j/n)
   if(!q)return false
   p=q
  }
  return Math.abs(p[2]-b[2])<.137
 }

 // 优先使用建筑的房间范围。入口台阶可以同时落在操场和门廊里。
 place([x,y,z]:Point):[number,string]{
  const a=Math.abs(x)
  const here=(i:number,label?:string):[number,string]=>[i,label||this.data.stations[i-7][0]]
  const level=(base:number,h:number)=>Math.max(1,1+Math.round((z-base)/h))
  if(y< -9.6)return here(13)
  if(y<0&&a<=7.5)return here(14)
  if(x>=57.18&&x<72.29&&y>=64.7&&y<=143.3){
   const f=level(.337,4.031)
   if(x>63.5&&x<68.2&&y>97.3&&y<103.2)return here(22,'高二楼楼梯')
   if(x>61.32&&(y<92.96||y>109.28))return here(22,'高二楼教室')
   return here(22,f===1?'高二走廊':'高二楼 '+f+' 层')
  }
  if(y>=151.2&&y<=176.52&&x>=-71.18&&x<47.83&&z>.24){
   if(x>12.02)return here(26)
   const f=level(.337,4.034)
   if(x>=-34.35&&x< -29.67&&y>=156.12&&y<162.24)return here(23,'南楼楼梯')
   if(x< -37.34&&f<=2&&(y<164.305||y>167.3)){
    if(f===1||x> -48.53&&y<164.3)return here(25)
   }
   if(f>2||x< -37.34)return here(23,'南楼 '+f+' 层')
   if(y>=167)return here(24)
   if(f===1&&x>-29.48&&x<=-21.56&&y>155.55&&y<165.64)return here(32)
   return here(23)
  }
  if(x>=42.78&&x<55.16&&y>40.39&&y<69.03&&z>.5)return here(20)
  if(x>=-69&&x< -15&&y>56.8&&y<65.72&&z>.5){
   if(z<2){
    if(x>-51.68&&x< -39.492)return here(28)
    if(x>-62.098&&x< -51.68)return here(29)
    if(x>-32.814&&x< -22.267)return here(30)
   }
   return here(x< -51.68?29:x> -32.814?30:28,z>2?'蓝瓦楼二层':'西侧蓝瓦楼')
  }
  if(x>=-40.83&&x<=-18.82&&y>24.4&&y<51.54&&z<.26)return here(31)
  if(a<=9.3&&y>=30&&y<=62.88&&z>.5)return here(17)
  if(a<10.51&&y>62.88&&y<67.2&&z>.21)return here(18)
  if(z>.86&&a<=54.57&&y<51){
   const f=level(1.08,4.22)
   if(y>21.6&&a<7.75)return here(7,'连接厅')
   if(a>40.88&&y>21.6)return here(8,x<0?'西翼楼':'东翼楼')
   if(a>5.52&&a<10.07&&y>=2.716&&y<9.137)return here(11)
   if(z>2.85&&z<3.67&&a>=10.04&&a<27.89&&y>2.7&&y<8.06)return here(10)
   if(a>4.01&&a<=41.21&&y>11.589&&y<21.61)return here(f===2?12:9,f===3?'三楼教室':undefined)
   if(a>4.66&&y>=8.1&&y<=11.59||a>41.21&&a<44.79&&y>=11.59)return here(8,f===1?undefined:f===2?'二楼走廊':'三楼走廊')
   if(a>41.2||a>10.07&&a<=18.51&&y<8.1)return here(8,'红楼侧厅')
   return here(7,f===1?undefined:f===2?'二楼中厅':'三楼中厅')
  }
  if(y< -1.4)return here(14,'校门前')
  if(y<67.5)return here(19)
  if(x< -52.3&&y<131.95)return here(16)
  if(x>36&&y<144.8)return here(21)
  if(y>=126||y>=116&&x<8)return here(27)
  return here(15)
 }

}

export const jumpSpeed=4.65
export const gravity=14.2
export const bodyHeight=1.72
export class Jump {
 z=0
 vz=0
 air=false
 reset(floor:number){this.z=floor;this.vz=0;this.air=false}
 start(floor:number){
  if(this.air)return false
  this.z=floor;this.vz=jumpSpeed;this.air=true
  return true
 }
 step(campus:Campus,feet:Point,dt:number){
  if(!this.air){this.z=feet[2];return this.z}
  const ceil=campus.headroom(feet[0],feet[1],this.z)-bodyHeight
  this.z+=this.vz*dt-.5*gravity*dt*dt
  this.vz-=gravity*dt
  if(this.z>ceil){
   this.z=Math.max(feet[2],ceil)
   if(this.vz>0)this.vz=0
  }
  if(this.z<=feet[2]){
   this.z=feet[2];this.vz=0;this.air=false
  }
  return this.z
 }
}
