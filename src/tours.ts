import {Campus,Point,angle,clamp,flat,heading,look,eye} from './walk'
type Node=[number,number,number?,Point?,number?]
export type Tour={title:string,from:number,to:number,face?:Point,points:Node[]}
export type Waypoint={p:Point,at?:number,focus?:Point,hold?:number}
const board:Point=[-22.35,16.55,2.51],shelves:Point=[-27.29,6.32,4.83]
export const tours:Tour[]=[
 {title:'从校门走进教室',from:13,to:9,face:board,points:[
  [1.07,-16.9],[-.463,-14],[-.463,-10.83],[0,-6.229],[0,-2.113],[0,1.41,7],
  [0,7.946],[-.632,9.343],[-2.098,9.94],[-11.614,9.94],[-19.223,9.765,8],
  [-20.286,9.851],[-20.951,10.207],[-21.281,10.84],[-21.299,12.208],[-21.431,12.813],[-21.909,13.34],[-22.057,14.465],
  [-22.042,18.81],[-21.78,19.596],[-21.21,20.162],[-20.517,20.407],[-15.828,20.401],[-14.745,20.371],[-14.341,20.32],[-14.294,19.918],[-14.312,19.19,9]
 ]},
 {title:'上楼去图书角',from:7,to:10,face:shelves,points:[
  [-.23,6.551],[-1.25,8.986],[-2.871,9.834],[-5.875,9.831],[-6.649,9.189],
  [-6.682,7.839],[-6.682,4.582],[-7.221,3.862],[-8.382,3.816],[-10.968,3.849],
  [-13.52,4.211],[-15.402,5.49],[-17.037,6.172],[-18.894,6.231,10],[-22.267,6.291],[-23.631,6.225]
 ]},
 {title:'去二楼教室',from:11,to:12,points:[
  [6.686,7.824],[6.686,4.33],[7.43,3.827],[8.207,3.867],[8.9,4.682],[8.9,8.673],
  [8.414,9.572],[6.911,9.95],[5.388,10.542],[5.38,12.514],[5.715,13.963],[5.889,16.376,12]
 ]},
 {title:'穿过报告厅到操场',from:7,to:15,points:[
  [0,10.14],[0,21.706],[.34,24.935],[1.387,26.582],[4.326,27.564],[5.972,28.416],
  [5.986,31.716],[5.617,32.472],[4.968,33.064],[4.968,34.374,17],[4.968,53.619],
  [5.166,55.953],[6.489,56.196],[7.467,56.432],[7.54,59.852],[7.236,61.416],
  [6.17,61.634],[3.859,61.674],[3.116,61.833],[1.883,62.213],[1.883,63.712],[3.953,64.176],
  [6.232,64.926],[8.19,64.926],[11.471,64.926],[12.626,68.299],[10.734,72.289],
  [6.416,79.508],[-2.768,89.774],[-6.39,92.868,15]
 ]},
 {title:'去南楼图书馆',from:15,to:23,points:[
  [-6.417,104.384],[-9.68,120.587],[-12.104,136.511],[-13.57,143.209],[-16.428,147.226],
  [-16.446,150.537],[-16.446,153.914],[-16.703,155.784],[-16.795,158.285,23]
 ]},
 {title:'从图书馆去阅览室',from:23,to:24,points:[
  [-14.099,162.133],[-12.829,165.381],[-12.131,167.23],[-11.546,167.906],[-10.713,168.362],
  [-8.016,168.553],[-4.064,168.542],[3.318,168.305,24]
 ]},
 {title:'从阅览室到实验室',from:24,to:25,points:[
  [.07,168.425],[-24.146,168.415],[-35.93,168.082],[-37.714,166.521],[-46.188,164.737],
  [-47.08,163.845],[-47.786,163.821,25]
 ]},
 {title:'从阅览室走进篮球馆',from:24,to:26,points:[
  [8.846,168.226],[9.812,167.839],[10.997,166.572],[11.351,165.62],[11.356,164.615],
  [11.691,163.962],[13.997,163.056],[38.238,156.929],[42.631,156.23,26]
 ]},
 {title:'从操场进高二楼',from:21,to:22,points:[
  [48.208,90.494],[53.419,93.735],[55.842,94.659],[57.33,94.831],[59.377,94.515,22]
 ]},
 {title:'去乒乓球馆',from:21,to:20,points:[
  [43.766,76.348],[45.628,72.456],[46.296,70.726],[46.31,68.302],[45.942,66.756],[45.12,65.148,20]
 ]},
 {title:'走上领操台',from:15,to:18,points:[
  [-9.963,74.138],[-11.184,67.229],[-10.181,66.331],[-5.831,66.215,18]
 ]},
 {title:'从田径场去球场',from:15,to:16,points:[
  [-28.152,91.866],[-49.585,89.723],[-66.522,88.312,16]
 ]}
]
const trail=(i:number,start=0,end?:number)=>tours[i].points.slice(start,end)
const back=(i:number,start=0,end=-1):Node[]=>trail(i,start,end).reverse().map(([x,y])=>[x,y])
const pauseAt=(i:number,focus?:Point,hold=2.4):Node=>{
 const t=tours[i],[x,y]=t.points[t.points.length-1]
 return [x,y,t.to,focus??t.face,hold]
}
const garden:Node[]=[
 [-7.018,65.704],[-7.781,65.077],[-10.592,65.026],[-11.477,64.364],[-13.938,58.788],
 [-14.442,56.724],[-18.431,50.455],[-22.58,45.154,31]
]
const studio:Node[]=[
 [-18.431,50.455],[-14.442,56.724],[-14.14,60.284],[-14.226,65.682],[-14.591,67.486],
 [-16.622,68.816],[-18.841,70.104],[-25.631,70.421],[-31.131,70.234],[-33.488,69.631],
 [-34.223,68.983],[-34.372,67.929],[-34.345,65.725],[-34.063,64.973],[-33.391,64.414],
 [-32.362,64.369],[-30.055,64.736,30]
]
const easels:Node[]=[[-32.424,64.301],[-34.727,64.336],[-39.596,64.334],[-44.628,64.158],[-48.222,63.712,28]]
const recording:Node[]=[[-50.546,64.271],[-51.792,64.327],[-52.639,64.517,29]]
const lounge:Node[]=[[-19.111,158.41],[-21.634,158.511],[-22.382,158.278],[-22.792,157.497],[-24.768,155.879,32]]
const stacks:Node[]=[[-23.143,157.411],[-22.639,158.147],[-21.075,158.698],[-18.368,158.928],[-17.114,159.645],[-15.788,160.841]]
const wing:Node[]=[
 [46.614,64.315],[47.788,63.076],[48.342,61.244],[48.438,52.861],[48.412,45.478],
 [47.638,43.385],[47.451,41.69],[47.451,39.854],[47.035,39.381],[46.312,39.124],
 [44.493,39.147],[43.648,38.769],[43.179,38.018],[43.112,32.354],[43.11,22.375],
 [43.129,14.11],[42.947,11.593],[42.396,10.42],[41.347,9.915],[35.136,9.932],[23.629,9.91],
 [10.057,9.925],[2.127,9.997],[.738,9.409],[0,8.274],[0,1.41,7]
]
// 一条首尾相接的实走路线。每个转弯都经过同一份墙体和台阶检查。
const circuit:Node[]=[
 ...trail(0,0,-1),pauseAt(0,board,3.1),
 [-14.307,13.61],[-14.589,12.433],[-14.681,11.32],[-14.327,10.465],[-13.517,9.961],
 [-7.977,9.888],[-7.076,9.473],[-6.682,8.883,11],
 ...trail(1,5,-1),pauseAt(1,shelves,2.9),...back(1,8),
 [-8.967,3.98],[-8.901,8.321],[-8.186,9.753],[-6.729,9.935],[3.744,9.932],
 [4.714,10.122],[5.269,10.632],...trail(2,9,-1),pauseAt(2,undefined,2.8),
 ...back(2),[6.608,9.041],[5.648,9.885],[1.874,9.992],[.714,10.069],[0,11.321],
 ...trail(3,1,9),[4.968,34.374,17,[0,59.9,4.843],2.8],...trail(3,10,21),
 [1.445,64.751],[.944,65.164],[-.051,65.7],[-1.662,65.951],pauseAt(10),
 ...garden.slice(0,-1),[-22.58,45.154,31,undefined,2.7],
 ...studio.slice(0,-1),[-30.055,64.736,30,undefined,2.65],
 ...easels.slice(0,-1),[-48.222,63.712,28,undefined,2.85],
 ...recording.slice(0,-1),[-52.639,64.517,29,undefined,2.65],
 [-51.834,64.348],[-46.581,64.339],[-39.445,64.342],[-35.849,64.494],
 [-34.879,64.831],[-34.496,65.806],[-34.485,69.129],[-36.071,70.451],[-42.94,75.662],
 [-49.585,81.921],pauseAt(11,[-67.21,111.26,3.22]),
 [-49.585,89.723],[-28.152,91.866],pauseAt(3,[0,56.79,5.796],3.1),
 [4.038,117.65,27,[-9.415,154.231,7.432],2.3],[-10.854,141.798],
 ...trail(4,4,-1),pauseAt(4,undefined,3.3),...lounge.slice(0,-1),[-24.768,155.879,32,undefined,2.66],
 ...stacks,...trail(5,0,-1),pauseAt(5),
 ...trail(6,0,-1),pauseAt(6),...back(6),[3.318,168.305],...trail(7,0,-1),pauseAt(7),
 [41.714,153.69],[40.942,149.87],[40.707,106.51],[40.518,85.339,21,[57.7,99.922,6.048],2.7],
 ...trail(8,0,-1),pauseAt(8),[59.327,88.945,22,[59.3,72.816,1.96],1.7],
 [59.08,93.721],[58.797,94.23],[57.33,94.831],[55.842,94.659],[53.419,93.735],
 [48.4,84.641],...trail(9,0,-1),pauseAt(9),
 [45.942,66.756],[46.31,68.302],[46.3,70.422],[45.095,70.872],[34.121,69.942],
 [21.095,61.69],[20.489,60.404],[19.533,58.935],[18.125,58.596],[14.444,43.143,19,[23.042,25.861,4.225],2.4],
 [10.248,30.182],[9.871,27.038],[9.149,25.851],[5.933,25.792],
 [2.382,24.815],[.562,23.407],[0,21.706],[0,10.044],[0,1.41],[0,-2.113],[0,-6.229,14],
 [-.463,-10.83],[-.463,-14],[1.07,-16.9],[2.306,-21.806,13]
]
export const circuitId=tours.length
tours.push({title:'走遍老校区',from:13,to:13,points:circuit})
tours.push(
 {title:'沿礼堂走到陀螺园',from:18,to:31,points:garden},
 {title:'从陀螺园去演播厅',from:31,to:30,points:studio},
 {title:'从演播厅去美术教室',from:30,to:28,points:easels},
 {title:'去录播教室',from:28,to:29,points:recording},
 {title:'去图书馆休息区',from:23,to:32,points:lounge},
 {title:'穿过乒乓球馆回红楼',from:20,to:7,points:wing}
)
export function pathFor(campus:Campus,t:Tour){
 let p=campus.spawn(t.from)
 const path:Waypoint[]=[{p}]
 for(const [x,y,at,focus,hold] of t.points){
  const n=Math.ceil(Math.hypot(x-p[0],y-p[1])/.041),start=p
  for(let i=1;i<=n;i++){
   const u=start[0]+(x-start[0])*i/n,v=start[1]+(y-start[1])*i/n
   const q=campus.step(p,u,v)
   if(!q)throw new Error(t.title+' 行进受阻 '+[u,v,p[2]].map(a=>a.toFixed(2))+' '+JSON.stringify(campus.solid(u,v,p[2]))+' '+campus.support(u,v,p[2]))
   p=q
  }
  if(n===0)throw new Error(t.title+' 有重复的路线节点 '+[x,y])
  path.push({p,at,focus,hold})
 }
 return path
}

// 视线沿前方的折线移动，遇到楼梯和小半径转弯先减速，走到门口前就转向门内。
export class TourWalk{
 readonly path:Waypoint[]
 segment=1
 holding=0
 done=false
 constructor(readonly campus:Campus,readonly tour:Tour){
  this.path=pathFor(campus,tour)
 }
 private aim(i:number,from:Point){
  const node=this.path[i],target=node.at??this.tour.to
  const [,spot,to]=this.campus.data.stations[target-7]
  const focus=node.focus??(i===this.path.length-1?this.tour.face:undefined)
  return focus?look([from[0],from[1],from[2]+eye],focus):look(spot,to)
 }
 private ahead(p:Point,range:number){
  for(let j=this.segment;j<this.path.length;j++){
   const node=this.path[j],q=node.p,d=flat(p,q)
   if(d>=range){
    const f=range/d
    return [p[0]+(q[0]-p[0])*f,p[1]+(q[1]-p[1])*f,p[2]+(q[2]-p[2])*f] as Point
   }
   if(node.hold)return q
   p=q;range-=d
  }
  return p
 }
 step(feet:Point,yaw:number,pitch:number,dt:number){
  // 低帧率时也按小步检查碰撞，转向速度以秒为单位。
  while(dt>1e-7&&!this.done){
   const f=Math.min(.025,dt)
   dt-=f
   if(this.segment===this.path.length||this.holding>0){
    const [h,v]=this.aim(this.segment-1,feet)
    const dyaw=angle(h-yaw)
    yaw+=clamp(dyaw*(1-Math.exp(-f*4.3)),-f*1.19,f*1.19)
    pitch+=(v-pitch)*(1-Math.exp(-f*3.6))
    if(Math.abs(dyaw)<.04&&Math.abs(v-pitch)<.025){
     if(this.segment===this.path.length)this.done=true
     else this.holding=Math.max(0,this.holding-f)
    }
    continue
   }
   const node=this.path[this.segment],next=node.p,d=flat(feet,next)
   const outside=feet[1]>67.4&&feet[1]<148&&feet[2]<.19
   const gaze=this.ahead(feet,outside?3.9:1.76)
   const dyaw=angle(heading(gaze[0]-feet[0],gaze[1]-feet[1])-yaw)
   yaw+=clamp(dyaw*(1-Math.exp(-f*5.1)),-f*1.41,f*1.41)
   const slope=(gaze[2]-feet[2])/Math.max(.14,flat(gaze,feet))
   const v=-.044+clamp(slope*.446,-.399,.218)
   pitch+=(v-pitch)*(1-Math.exp(-f*3.9))
   const nextHeading=heading(next[0]-feet[0],next[1]-feet[1])
   const turn=Math.max(Math.abs(dyaw),Math.min(1.1,Math.abs(angle(nextHeading-yaw))))
   const stride=clamp((1.31-turn)*1.01,.0,1)
   const stair=Math.abs(slope)>.14||Math.abs(next[2]-feet[2])>.215&&d<3.62
   const speed=stair?1.036:outside?2.64:d>11?2.11:1.628
   const pace=(node.hold||this.segment===this.path.length)?clamp(d+.38,.39,1):1
   const amt=Math.min(d,speed*stride*pace*f)
   if(amt>=d-.00001){
    feet=next;this.segment++;this.holding=node.hold??0
   }else if(amt>.000001){
    const x=feet[0]+(next[0]-feet[0])*amt/d,y=feet[1]+(next[1]-feet[1])*amt/d
    const p=this.campus.step(feet,x,y)
    if(!p)throw Error(this.tour.title+' 在第 '+this.segment+' 段碰到障碍 '+[x,y,feet[2]].join(','))
    feet=p
   }
  }
  return {feet,yaw,pitch}
 }
}
