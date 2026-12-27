import * as T from 'three'
import {OrbitControls} from 'three/addons/controls/OrbitControls.js'
import {Campus,Point,WorldData,clamp,look,eye} from './walk'
import {TourWalk,tours} from './tours'
import {advance,floorPath} from './approach'
import {worldModel} from './world'
import {FrameBudget,stillPixels,motionSeconds} from './timing'
import {cutFor,flightSeconds,gate,stationView,View,walkFov} from './arrival'
import {CampusMap} from './map'

const $=<E extends HTMLElement=HTMLButtonElement>(id:string)=>document.getElementById(id) as E
const main=$<HTMLElement>('stage'),poster=$<HTMLImageElement>('poster'),cover=$<HTMLElement>('cover')
const statusBar=$('status'),joystick=$('joystick')
const reduced=matchMedia('(prefers-reduced-motion:reduce)')
const coarse=matchMedia('(pointer:coarse)').matches
const aerials:[string,Point,Point,number][]=[
 ['校园鸟瞰',[-144,221,-202],[-5,4,77],43],['北五马路校门',[4.976,1.889,-23.364],[1.986,5.673,-2],19.96],
 ['操场与礼堂',[-8,6.1,145],[-1,5.63,55],30],['蓝瓦红楼',[53,50,-110],[2,6,13],37.4],
 ['南楼与体育馆',[32,8.7,70],[-16,8.23,154],33],['校园平面',[-5,390,77.01],[-5,0,77],46],['东南鸟瞰',[143,216,303],[-4,3,89],41]]
const names=aerials.map(a=>a[0])
const cam=new T.PerspectiveCamera(60,1,.043,590)
const pano=new T.Scene(),panoCam=new T.Camera()
const sphere=new T.ShaderMaterial({
 uniforms:{sky:{value:null as T.Texture|null},h:{value:0},v:{value:0},aspect:{value:1},f:{value:.6}},
 vertexShader:`varying vec2 plane;
 void main(){plane=position.xy;gl_Position=vec4(plane,0.,1.);}`,
 fragmentShader:`uniform sampler2D sky;
 uniform float h,v,aspect,f;
 varying vec2 plane;
 void main(){
  vec3 p=normalize(vec3(plane.x*f*aspect,plane.y*f,-1.));
  p.yz=mat2(cos(v),sin(v),-sin(v),cos(v))*p.yz;
  vec2 uv=vec2(.5+atan(p.x,-p.z)/6.28318531-h/6.28318531,.5+asin(clamp(p.y,-1.,1.))/3.14159265);
  gl_FragColor=vec4(texture2D(sky,uv).rgb,1.);
 }`})
const panel=new T.Mesh(new T.PlaneGeometry(2,2),sphere);panel.frustumCulled=false;pano.add(panel)
type Mode='orbit'|'walk'|'pano'|'photo'
let r:T.WebGLRenderer,c:OrbitControls,campus:Campus,model:Awaited<ReturnType<typeof worldModel>>|undefined
let loading:ReturnType<typeof worldModel>|undefined
let mode:Mode='walk',current=gate,aerial=0,stamp=0,ready=false,failed=false
let yaw=0,pitch=0,offset=0,feet:Point=[0,0,0],alt=0,fov=64
let map:CampusMap,flight:ReturnType<typeof flyIn>|undefined
let approach:Point[]=[]
let walker:TourWalk|undefined,moving=false
let frame=0,previous=0,queued=0,quietTimer=0
const budget=new FrameBudget()
function pixelRatio(limit:number){
 const target=Math.min(devicePixelRatio,coarse?1.65:1.5,Math.sqrt(limit/(innerWidth*innerHeight)))
 if(Math.abs(r.getPixelRatio()-target)>.035)r.setPixelRatio(target)
}
const pressed=new Set<string>(),pointers=new Map<number,[number,number]>()
let joyX=0,joyY=0,joyId=-1
const source=(i:number)=>i+'.webp?v=6'
function message(s=''){statusBar.hidden=!s;statusBar.textContent=s}

function saveLocation(){
 // 主页停在校门时保留原网址，刷新仍能从全校鸟瞰进入。地点和参观分享链接直接到达。
 if(mode==='walk'&&current===gate&&!walker&&!location.hash)return
 const addr=walker?'#tour/'+tours.indexOf(walker.tour):'#'+mode+'/'+(mode==='orbit'?aerial:current)
 if(addr!==location.hash)history.replaceState(null,'',addr)
}
function title(label:string){
 const name=label+' · 沈阳市第二十中学北五马路老校区'
 if(document.title!==name)document.title=name
}
function trackName(){
 const [index,label]=campus.place(feet)
 if(current!==index){current=index;saveLocation()}
 title(label)
}
function stopTour(){
 walker=undefined;moving=false;approach=[];saveLocation()
}
function getWorld(){
 if(!loading)loading=worldModel(coarse).then(async m=>{
  // 资源和影片一起下载，纹理上传和着色器编译留到镜头减速后。
  if(flight)await flight.settling
  await m.prepare(r,cam)
  return model=m
 }).catch(e=>{loading=undefined;throw e})
 return loading
}
function orbitHome(){
 const [,p,target,lens]=aerials[aerial]
 cam.position.fromArray(p);c.target.fromArray(target)
 const scale=Math.max(1,1.36/cam.aspect)
 cam.fov=T.MathUtils.radToDeg(2*Math.atan(12/lens))
 if([0,5,6].includes(aerial))cam.position.sub(c.target).multiplyScalar(scale).add(c.target)
 else cam.fov=Math.min(86,cam.fov*Math.sqrt(scale))
 cam.updateProjectionMatrix();c.update()
}
function revealMap(){
 map.show({feet,yaw,pitch},mode==='photo'&&failed)
}
// 视频只在首次从主页进入时播放。到站后保留末帧，直至校门的实时画面就绪。
function flyIn(){
 const cut=cutFor(innerWidth/innerHeight)
 const path='maps/'+cut.name
 poster.src=path+'.webp?v=7';poster.alt='校园鸟瞰'
 const video=document.createElement('video')
 video.muted=true;video.playsInline=true
 video.disablePictureInPicture=true;video.disableRemotePlayback=true
 video.setAttribute('aria-hidden','true')
 video.poster=poster.src
 video.src=path+'.mp4?v=7'
 cover.append(video)
 let finish:()=>void,settle:()=>void
 const done=new Promise<void>(resolve=>{finish=resolve})
 const settling=new Promise<void>(resolve=>{settle=resolve})
 let stopped=false
 function stop(){
  if(stopped)return
  stopped=true
  video.pause()
  document.body.classList.remove('playing')
  settle();finish()
 }
 function skip(){
  if(stopped)return
  stop()
  if(!ready){showPhoto(gate);video.remove()}
 }
 video.ontimeupdate=()=>{if(video.currentTime>=flightSeconds-1.1)settle()}
 video.onplaying=()=>{if(!stopped)document.body.classList.add('playing')}
 video.onwaiting=()=>document.body.classList.remove('playing')
 video.onended=stop
 video.onerror=skip
 video.play().catch(skip)
 return {cut,done,settling,skip,openMap:false,get ended(){return stopped},dispose(fade=false){
  stop()
  if(fade)window.setTimeout(()=>video.remove(),260)
  else video.remove()
 }}
}
function draw(settled=false){
 if(!ready||failed||mode==='photo')return
 const dynamic=mode!=='pano'&&!settled
 const {lite,pixels}=dynamic?budget.sample(performance.now()):{lite:false,pixels:stillPixels}
 clearTimeout(quietTimer)
 if(dynamic&&(lite||pixels<stillPixels*.85))quietTimer=window.setTimeout(()=>{
  if(!frame&&!queued){budget.reset();draw(true)}
 },550)
 pixelRatio(pixels)
 if(mode==='pano'){
  const u=sphere.uniforms
  u.h.value=yaw-offset;u.v.value=pitch;u.f.value=Math.tan(fov*Math.PI/360);u.aspect.value=cam.aspect
  r.render(pano,panoCam)
 }else if(model){
  if(mode==='walk'){
   cam.near=.043;cam.far=447;cam.fov=fov
   cam.position.set(feet[0],alt+eye,feet[1])
   cam.rotation.set(pitch,Math.PI+yaw,0,'YXZ')
  }else{
   cam.near=Math.max(.062,cam.position.distanceTo(c.target)*.015);cam.far=2800
  }
  cam.updateProjectionMatrix();model.render(r,cam,mode==='orbit',feet[2],lite)
 }
 if(mode!=='orbit')map.update(feet,yaw,pitch)
}
function requestDraw(){
 if(!queued&&!frame)queued=requestAnimationFrame(()=>{
  queued=0
  if(!frame)draw()
 })
}
function resize(){
 if(!r||!innerWidth||!innerHeight)return
 budget.resize(innerWidth*innerHeight*Math.min(devicePixelRatio,coarse?1.65:1.5)**2)
 const previousAspect=cam.aspect
 r.setSize(innerWidth,innerHeight);cam.aspect=innerWidth/innerHeight
 if(mode==='walk'){
  if(flight&&flight.cut!==cutFor(cam.aspect))flight.skip()
  fov=clamp(fov*walkFov(cam.aspect)/walkFov(previousAspect),23,93)
 }
 if(mode==='orbit'&&ready)orbitHome()
 requestDraw()
}
function clearMotion(){
 pressed.clear();pointers.clear();joyX=joyY=0;joyId=-1;approach=[]
 joystick.hidden=true
}
function showPhoto(idx:number){
 const src=source(idx)
 poster.src=src;poster.alt=names[idx]??'北五马路校门'
 cover.style.opacity='1'
}
async function enter(next:Mode,idx:number,auto=-1,view?:View,opening=false){
 const id=++stamp
 if(!opening){flight?.dispose();flight=undefined}
 const instant=!!model&&(next==='orbit'||next==='walk')&&!failed
 clearMotion();ready=false;map.hide()
 cancelAnimationFrame(frame);cancelAnimationFrame(queued);clearTimeout(quietTimer)
 frame=queued=0
 walker=auto>=0&&!failed?new TourWalk(campus,tours[auto]):undefined
 moving=!!walker
 mode=failed?'photo':next
 if(mode==='orbit')aerial=idx
 else current=idx
 const spot=view??stationView(campus,idx<7?gate:idx)
 ;({yaw,pitch,feet}=spot)
 alt=feet[2];fov=walkFov(innerWidth/innerHeight)
 document.body.classList.toggle('orbit',idx<7)
 title(names[idx]);saveLocation();message()
 if(c)c.enabled=false
 if(!instant){
  document.body.classList.toggle('loading',mode!=='photo')
  if(!flight)showPhoto(idx)
  if(r)r.domElement.hidden=true
 }
 if(mode==='photo'){
  let open=false
  if(flight){
   await flight.done
   if(id!==stamp)return
   open=flight.openMap
   flight.dispose();flight=undefined
   showPhoto(idx)
  }
  ready=true;revealMap()
  if(open)map.toggle()
  return
 }
 // 网络较慢时允许先看地图或另选地点，不必等整个模型载入。
 flight?.done.then(()=>{
  if(id!==stamp)return
  revealMap()
  if(flight?.openMap)map.toggle()
 })
 try{
  if(mode==='pano'){
   const [,loc,to]=campus.data.stations[idx-7]
   ;[yaw,pitch]=look(loc,to)
   offset=yaw;fov=cam.aspect<.92?74:idx===gate?61:55
   const tex=await new T.TextureLoader().loadAsync('pano/'+idx+'.webp?v=6')
   if(id!==stamp){tex.dispose();return}
   tex.wrapS=T.RepeatWrapping;tex.minFilter=T.LinearFilter;tex.generateMipmaps=false
   sphere.uniforms.sky.value?.dispose();sphere.uniforms.sky.value=tex
  }else{
   await getWorld()
   if(id!==stamp)return
   sphere.uniforms.sky.value?.dispose();sphere.uniforms.sky.value=null
   if(mode==='orbit')orbitHome()
  }
  budget.reset()
  ready=true
  if(mode==='walk')trackName()
  c.enabled=mode==='orbit'
  r.domElement.hidden=false
  cancelAnimationFrame(queued);queued=0
  draw(true)
  if(!instant){
   await new Promise(requestAnimationFrame)
   if(id!==stamp)return
  }
  if(flight){
   await flight.done
   if(id!==stamp)return
  }
  cover.style.opacity='0'
  flight?.dispose(true);flight=undefined
  document.body.classList.remove('loading')
  revealMap()
  if(moving)run()
 }catch(error){
  if(id!==stamp)return
  console.error(error)
  flight?.dispose();flight=undefined
  walker=undefined;moving=false;mode='photo';ready=true
  showPhoto(idx);r.domElement.hidden=true
  document.body.classList.remove('loading')
  map.show({feet,yaw,pitch},true)
  message('三维画面未能载入，当前显示地点照片')
 }
}
function teleport(view:View,idx?:number){
 const i=idx??campus.place(view.feet)[0]
 enter('walk',i,-1,view)
}
function manual(){
 if(walker)stopTour()
 approach=[]
}
function footstep(dx:number,dy:number){
 feet=campus.move(feet,dx,dy)
}
function run(){
 if(!frame){previous=performance.now();frame=requestAnimationFrame(update)}
}
function update(now:number){
 frame=0
 if(!ready||failed||mode==='photo'||mode==='orbit')return
 const dt=motionSeconds((now-previous)/1000);previous=now
 const turns=Number(pressed.has('KeyL'))-Number(pressed.has('KeyJ'))
 const tilt=Number(pressed.has('KeyI'))-Number(pressed.has('KeyK'))
 const x=Number(pressed.has('KeyD')||pressed.has('ArrowRight'))-Number(pressed.has('KeyA')||pressed.has('ArrowLeft'))+joyX
 const y=Number(pressed.has('KeyW')||pressed.has('ArrowUp'))-Number(pressed.has('KeyS')||pressed.has('ArrowDown'))+joyY
 yaw-=dt*(turns+(mode==='pano'?x:0))*1.35;pitch=clamp(pitch+dt*(tilt+(mode==='pano'?y:0))*1.23,-1.4,1.4)
 if(mode==='walk'){
  if(moving&&walker){
   ;({feet,yaw,pitch}=walker.step(feet,yaw,pitch,dt))
   if(walker.done)stopTour()
  }else if(approach.length){
   feet=advance(campus,feet,approach,dt*2.18)
  }else if(x||y){
   const gain=dt*(pressed.has('ShiftLeft')||pressed.has('ShiftRight')?4.46:2.495)/Math.max(1,Math.hypot(x,y))
   footstep((Math.sin(yaw)*y-Math.cos(yaw)*x)*gain,(Math.cos(yaw)*y+Math.sin(yaw)*x)*gain)
  }
  alt+=(feet[2]-alt)*(1-Math.exp(-dt*14.7))
  trackName()
 }
 draw()
 if(pressed.size||joyX||joyY||moving||approach.length||Math.abs(alt-feet[2])>.001)frame=requestAnimationFrame(update)
}


function pause(){
 moving=false;clearMotion()
}
function toggleTour(){
 if(failed)return
 if(!walker){visit(0);return}
 if(moving)pause()
 else{moving=true;run()}
}
function visit(i:number){enter('walk',tours[i].from,i)}
function zoom(factor:number){
 if(!ready||failed||mode==='photo')return
 if(mode==='orbit'){
  const v=cam.position.clone().sub(c.target)
  v.setLength(clamp(v.length()*factor,c.minDistance,c.maxDistance))
  cam.position.copy(c.target).add(v);c.update()
 }else fov=clamp(fov*factor,23,93)
 requestDraw()
}
function goHere(x:number,y:number){
 if(mode!=='walk'||!ready)return
 const v=new T.Vector3(x/innerWidth*2-1,1-y/innerHeight*2,.5).unproject(cam).sub(cam.position).normalize()
 approach=floorPath(campus,feet,alt,[v.x,v.z,v.y])
 if(approach.length)run()
}
function keyboard(){
 const actions=['KeyW','KeyA','KeyS','KeyD','KeyJ','KeyL','KeyI','KeyK','ArrowUp','ArrowLeft','ArrowDown','ArrowRight','ShiftLeft','ShiftRight']
 window.addEventListener('keydown',e=>{
  if(e.altKey||e.metaKey||e.ctrlKey)return
  if(e.code==='KeyM'&&!e.repeat){
   if(flight&&!flight.ended){flight.openMap=true;flight.skip()}
   else map?.toggle()
   return
  }
  if(map?.openNow)return
  if(flight&&!flight.ended&&(['Escape','Space','Enter'].includes(e.code)||actions.includes(e.code))){
   flight.skip();e.preventDefault()
   if(!actions.includes(e.code))return
  }
  if(!ready)return
  if(e.code==='Escape'){if(moving)pause();else manual();clearMotion();return}
  if(e.code==='Space'&&!(e.target instanceof HTMLButtonElement)){
   e.preventDefault();if(!e.repeat)toggleTour();return
  }
  if(e.code==='Equal'||e.code==='Minus'){zoom(e.code==='Equal'?.925:1.081);return}
  if(mode==='orbit'||mode==='photo'||!actions.includes(e.code))return
  if(!e.code.startsWith('Shift')){manual();e.preventDefault()}
  pressed.add(e.code);run()
 })
 window.addEventListener('keyup',e=>pressed.delete(e.code))
 window.addEventListener('blur',pause)
 document.addEventListener('visibilitychange',()=>{if(document.hidden)pause()})
}
function gestures(){
 let tap:[number,number]|null=null,stickOrigin:[number,number]=[0,0]
 const span=()=>{
  const [a,b]=pointers.values()
  return Math.max(1,Math.hypot(a[0]-b[0],a[1]-b[1]))
 }
 main.addEventListener('pointerdown',e=>{
  if(e.button!==0)return
  if(flight){flight.skip();return}
  if(!ready||mode==='orbit'||mode==='photo')return
  if(moving)pause()
  approach=[]
  main.setPointerCapture(e.pointerId)
  const pt:[number,number]=[e.clientX,e.clientY]
  tap=!pointers.size&&joyId===-1?pt:null
  if(e.pointerType==='touch'&&mode==='walk'&&joyId===-1&&e.clientX<innerWidth*.46){
   joyId=e.pointerId;stickOrigin=pt
   return
  }
  pointers.set(e.pointerId,pt)
 })
 main.addEventListener('pointermove',e=>{
  if(e.pointerId===joyId){
   const dx=e.clientX-stickOrigin[0],dy=e.clientY-stickOrigin[1],r=Math.hypot(dx,dy)
   if(r<6&&joystick.hidden)return
   if(joystick.hidden){
    manual();tap=null
    joystick.style.left=stickOrigin[0]+'px';joystick.style.top=stickOrigin[1]+'px'
    joystick.hidden=false
   }
   joyX=dx/Math.max(33,r);joyY=-dy/Math.max(33,r)
   joystick.firstElementChild!.setAttribute('style','transform:translate('+joyX*31+'px,'+-joyY*31+'px)')
   run()
   return
  }
  const last=pointers.get(e.pointerId)
  if(!last)return
  const before=pointers.size===2?span():0
  pointers.set(e.pointerId,[e.clientX,e.clientY])
  if(before){zoom(before/span());return}
  if(tap&&Math.hypot(e.clientX-tap[0],e.clientY-tap[1])>5)tap=null
  const scale=fov/Math.max(490,innerHeight)*Math.PI/180*1.28
  yaw+=(e.clientX-last[0])*scale
  pitch=clamp(pitch+(e.clientY-last[1])*scale,-1.52,1.52)
  requestDraw()
 })
 function release(e:PointerEvent){
  if(e.pointerId===joyId){
   joyId=-1;joyX=joyY=0;joystick.hidden=true
  }else if(!pointers.delete(e.pointerId))return
  if(e.type==='pointerup'&&tap&&mode==='walk'&&!walker)goHere(e.clientX,e.clientY)
  tap=null
 }
 main.addEventListener('pointerup',release)
 main.addEventListener('pointercancel',release)
 // 阻止移动端快速滑动触发浏览器惯性滚动，避免随后轻点小地图被吞掉。
 main.addEventListener('touchmove',e=>e.preventDefault(),{passive:false})
 main.addEventListener('wheel',e=>{
  if(mode==='orbit'||mode==='photo'||flight)return
  e.preventDefault();zoom(Math.exp(clamp(e.deltaY*(e.deltaMode===1?16:1)*.0012,-.26,.26)))
 },{passive:false})
}
function address(){
 const [,kind,num]=/^#(walk|pano|orbit|photo|tour)\/(\d+)$/.exec(location.hash)||[]
 const i=Number(num)
 if(kind==='tour'&&tours[i]){visit(i);return}
 if(kind==='orbit'&&aerials[i])return enter('orbit',i)
 if(kind==='photo'&&names[i])return enter('photo',i)
 if((kind==='pano'||kind==='walk')&&i>=7&&names[i])return enter(kind,i)
 return enter('walk',gate,-1,undefined,true)
}
async function initialize(){
 if(!location.hash&&!reduced.matches)flight=flyIn()
 keyboard();gestures()
 reduced.addEventListener('change',()=>{if(reduced.matches)flight?.skip()})
 const data=await fetch('walk.json?v=6')
 if(!data.ok)throw Error('没有下载到地点数据')
 const nav:WorldData=await data.json()
 campus=new Campus(nav);names.push(...nav.stations.map(s=>s[0]))
 map=new CampusMap(campus,pause,teleport)
 try{
  r=new T.WebGLRenderer({alpha:true,antialias:true,powerPreference:'high-performance'})
  pixelRatio(stillPixels)
  r.domElement.hidden=true;main.append(r.domElement)
  c=new OrbitControls(cam,r.domElement);c.enabled=false
  c.minDistance=2.4;c.maxDistance=1300;c.maxPolarAngle=Math.PI*.496
  c.rotateSpeed=.58;c.zoomSpeed=1.17;c.addEventListener('change',requestDraw)
  resize();window.addEventListener('resize',resize)
 }catch(e){
  console.warn(e);failed=true
 }
 window.addEventListener('hashchange',address)
 await address()
}
initialize().catch(e=>{
 flight?.dispose();flight=undefined
 console.error(e)
 document.body.classList.remove('loading')
 message('加载未完成，请刷新重试')
})
