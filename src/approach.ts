import {Campus,Point,flat,eye} from './walk'

type Step={p:Point,cost:number,estimate:number,key:number,prev?:Step}
const spacing=.169
const directions=[[-1,0],[1,0],[0,-1],[0,1],[-1,-1],[1,-1],[-1,1],[1,1]]
// 在点到的地面附近找通道。所有直线段都要逐步经过与键盘行走相同的楼板和墙体检查。
export function routeTo(c:Campus,start:Point,goal:Point):Point[]{
 if(flat(start,goal)<.08||c.solid(...goal))return []
 if(c.straight(start,goal))return [goal]
 const open:Step[]=[],best=new Map<number,number>()
 const limit=flat(start,goal)+5.5
 const index=(x:number,y:number,h:number)=>Math.round((x-start[0])/spacing)+Math.round((y-start[1])/spacing)*256+Math.round(h*4)*65536
 function add(p:Point,cost:number,prev?:Step){
  const key=index(...p)
  if((best.get(key)??Infinity)<=cost)return
  const distance=flat(p,goal)
  if(cost+distance>limit)return
  best.set(key,cost)
  const estimate=cost+1.2*distance+.86*Math.abs(goal[2]-p[2])
  let k=open.length
  for(;k&&open[(k-1)>>1].estimate>estimate;k=(k-1)>>1)open[k]=open[(k-1)>>1]
  open[k]={p,cost,estimate,key,prev}
 }
 function take(){
  const first=open[0],last=open.pop()!
  if(open.length){
   let i=0
   while(2*i+1<open.length){
    let j=2*i+1
    if(j+1<open.length&&open[j+1].estimate<open[j].estimate)j++
    if(open[j].estimate>=last.estimate)break
    open[i]=open[j];i=j
   }
   open[i]=last
  }
  return first
 }
 add(start,0)
 for(let count=0;open.length&&count<3100;count++){
  const here=take(),from=here.p
  if(here.cost>best.get(here.key)!)continue
  if(flat(from,goal)<spacing*2&&c.straight(from,goal)){
   const nodes=[goal],out:Point[]=[]
   for(let n:Step|undefined=here;n;n=n.prev)nodes.push(n.p)
   for(let j=nodes.length-1;j>0;){
    let end=0
    while(end<j-1&&!c.straight(nodes[j],nodes[end]))end++
    out.push(nodes[end]);j=end
   }
   return out
  }
  for(const [u,v] of directions){
   const x=from[0]+u*spacing,y=from[1]+v*spacing
   const cost=here.cost+(u&&v?Math.SQRT2:1)*spacing
   const q=c.step(from,x,y)
   if(!q||(best.get(index(...q))??Infinity)<=cost)continue
   if(c.straight(from,q))add(q,cost+(c.solid(...q,.255)?.136:0),here)
  }
 }
 return []
}

// 射线与水平楼板、斜向楼梯求交。可越过视线下的石球，不能隔着墙选中另一间屋。
export function floorPath(c:Campus,feet:Point,alt:number,ray:Point){
 const [dx,dy,dz]=ray,origin=alt+eye
 const limit=14
 let hit=Infinity
 for(const [x0,y0,x1,y1,a,b,axis] of c.data.ground){
  const slope=a===b?0:(b-a)/(axis?y1-y0:x1-x0)
  const down=slope*(axis?dy:dx)-dz
  if(down<.0001)continue
  const t=(origin-a-slope*(axis?feet[1]-y0:feet[0]-x0))/down
  if(t<=0||t>=hit)continue
  const x=feet[0]+t*dx,y=feet[1]+t*dy
  if(x>=x0-.006&&x<=x1+.006&&y>=y0-.006&&y<=y1+.006)hit=t
 }
 if(!Number.isFinite(hit))return []
 let t=Math.min(hit,limit)
 for(const [a,b,x,y,lo,hi] of c.data.obstacles){
  const slabX=(dx||1e-10),slabY=(dy||1e-10),slabZ=(dz||1e-10)
  const left=(a-feet[0])/slabX,right=(x-feet[0])/slabX
  const front=(b-feet[1])/slabY,back=(y-feet[1])/slabY
  const top=(hi-origin)/slabZ,bottom=(lo-origin)/slabZ
  const near=Math.max(Math.min(left,right),Math.min(front,back),Math.min(top,bottom))
  if(near<=0||near>=t||near>Math.min(Math.max(left,right),Math.max(front,back),Math.max(top,bottom)))continue
  t=near
 }
 const targetHeight=origin+dz*t
 if(targetHeight>feet[2]+1.34&&t<hit-.01)return []
 for(let step=t;step>Math.max(.11,t-1.9);step-=.079){
  const x=feet[0]+dx*step,y=feet[1]+dy*step
  const support=c.support(x,y,Math.min(targetHeight,feet[2]+2.35),t<hit-.01?1.38:.39)
  if(!Number.isFinite(support)||c.solid(x,y,support))continue
  return routeTo(c,feet,[x,y,support])
 }
 return []
}

export function advance(c:Campus,p:Point,path:Point[],budget:number){
 while(path.length&&budget>.00001){
  const node=path[0],distance=flat(p,node)
  if(distance<.00001){path.shift();continue}
  const amount=Math.min(distance,.036,budget)
  const next=c.step(p,p[0]+(node[0]-p[0])*amount/distance,p[1]+(node[1]-p[1])*amount/distance)
  if(!next){path.length=0;break}
  budget-=amount;p=next
  if(distance<=amount+.00001)path.shift()
 }
 return p
}
