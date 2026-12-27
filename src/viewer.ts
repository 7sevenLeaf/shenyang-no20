import * as T from 'three'
import {OrbitControls} from 'three/addons/controls/OrbitControls.js'
import {Campus,Jump,Point,WorldData,clamp,look,eye} from './walk'
import {advance,floorPath} from './approach'
import {detectLowPower,worldModel} from './world'
import {FrameBudget,motionSeconds} from './timing'
import {cutFor,flightSeconds,gate,stationView,View,walkFov} from './arrival'
import {CampusMap} from './map'
import {GyroTracker,Settings,SettingsPanel,loadSettings} from './settings'

declare global{interface Window{__sy20Back?:()=>boolean}}
const $=<E extends HTMLElement=HTMLButtonElement>(id:string)=>document.getElementById(id) as E
const main=$<HTMLElement>('stage'),poster=$<HTMLImageElement>('poster'),cover=$<HTMLElement>('cover')
const statusBar=$('status'),pad=$<HTMLElement>('pad'),jumpBtn=$('jump'),fpsEl=$<HTMLElement>('fps')
const reduced=matchMedia('(prefers-reduced-motion:reduce)')
const coarse=matchMedia('(pointer:coarse)').matches
const touchUI=coarse||/Android|Mobile|wv\b/i.test(navigator.userAgent)
const lowPower=detectLowPower(coarse)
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
let map:CampusMap,settings:SettingsPanel,flight:ReturnType<typeof flyIn>|undefined
let prefs:Settings=loadSettings()
const gyro=new GyroTracker()
let gyroListening=false,gyroGotSignal=false,gyroProbeTimer=0
let fpsLast=0,fpsFrames=0,fpsElapsed=0,fpsProbe=0
let approach:Point[]=[]
const jump=new Jump()
let frame=0,previous=0,queued=0
const budget=new FrameBudget()
budget.configure(lowPower,touchUI)
budget.setQuality(prefs.quality)
const defaultFov=()=>clamp(Math.round(walkFov(innerWidth/Math.max(1,innerHeight))),50,95)
const dprCap=()=>prefs.quality==='high'?2:prefs.quality==='low'?1.15:touchUI?1.5:lowPower?1.25:1.5
function pixelRatio(limit:number){
 const target=Math.min(devicePixelRatio,dprCap(),Math.sqrt(limit/(innerWidth*innerHeight)))
 if(Math.abs(r.getPixelRatio()-target)>.035)r.setPixelRatio(target)
}
const pressed=new Set<string>(),pointers=new Map<number,[number,number]>()
let joyX=0,joyY=0,joyId=-1,joyMag=0
const source=(i:number)=>i+'.webp?v=6'
let msgTimer=0
function message(s=''){clearTimeout(msgTimer);statusBar.hidden=!s;statusBar.textContent=s}
function flashMessage(s:string){message(s);msgTimer=window.setTimeout(()=>message(),2400)}
function updateControls(show:boolean){
 const visible=show&&touchUI&&mode==='walk'&&!failed
 pad.hidden=jumpBtn.hidden=!visible
}

function saveLocation(){
 // 主页停在校门时保留原网址，刷新仍能从全校鸟瞰进入。地点分享链接直接到达。
 if(mode==='walk'&&current===gate&&!location.hash)return
 const addr='#'+mode+'/'+(mode==='orbit'?aerial:current)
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
function getWorld(){
 if(!loading)loading=worldModel(lowPower).then(async m=>{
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
function updateFpsVisibility(){
 fpsEl.hidden=!prefs.showFps||!ready||failed||mode==='photo'
}
function sampleFps(now:number){
 if(!prefs.showFps)return
 if(fpsLast>0){
  const gap=now-fpsLast
  if(gap>=2&&gap<=250){
   fpsFrames++;fpsElapsed+=gap
   if(fpsElapsed>=320||(fpsProbe===0&&fpsFrames>=6)){
    fpsEl.textContent=Math.round(fpsFrames*1000/fpsElapsed)+' FPS'
    fpsFrames=0;fpsElapsed=0
   }
  }else if(gap>250){fpsFrames=0;fpsElapsed=0}
 }
 fpsLast=now
}
function screenAngle(){
 return screen.orientation?.angle??(window as {orientation?:number}).orientation??0
}
function onDeviceOrientation(e:DeviceOrientationEvent){
 if(e.alpha===null||e.beta===null||e.gamma===null)return
 gyroGotSignal=true
 if(!ready||failed||mode==='photo'||mode==='orbit'||map?.openNow||settings?.openNow||document.hidden){
  gyro.reset();return
 }
 const [dyaw,dpitch]=gyro.sample(e.alpha,e.beta,e.gamma,screenAngle())
 if(dyaw||dpitch){
  yaw+=dyaw*prefs.gyroSensitivity
  pitch=clamp(pitch+dpitch*prefs.gyroSensitivity,-1.52,1.52)
  requestDraw()
 }
}
async function toggleGyro(want:boolean){
 clearTimeout(gyroProbeTimer);gyroProbeTimer=0
 if(!want){
  if(gyroListening){window.removeEventListener('deviceorientation',onDeviceOrientation);gyroListening=false}
  gyro.reset()
  return false
 }
 if(typeof DeviceOrientationEvent==='undefined'){
  settings?.hint('当前设备不支持陀螺仪')
  return false
 }
 const req=(DeviceOrientationEvent as unknown as {requestPermission?:()=>Promise<string>}).requestPermission
 if(typeof req==='function'){
  try{
   if(await req()!=='granted'){settings?.hint('未获得陀螺仪权限');return false}
  }catch{
   settings?.hint('未获得陀螺仪权限');return false
  }
 }
 gyroGotSignal=false;gyro.reset()
 if(!gyroListening){window.addEventListener('deviceorientation',onDeviceOrientation);gyroListening=true}
 gyroProbeTimer=window.setTimeout(()=>{
  if(!gyroGotSignal&&gyroListening){
   window.removeEventListener('deviceorientation',onDeviceOrientation)
   gyroListening=false;gyro.reset()
   settings?.setGyroState(false,'未检测到设备陀螺仪')
   if(!settings?.openNow)flashMessage('未检测到设备陀螺仪')
  }
 },1000)
 return true
}
function applySettings(next:Settings,key:keyof Settings|'reset'){
 prefs=next
 map?.setVisible(prefs.showMinimap)
 if(c)c.rotateSpeed=.58*prefs.sensitivity
 if(key==='quality'||key==='reset'){
  budget.setQuality(prefs.quality)
  if(r&&innerWidth&&innerHeight)budget.resize(innerWidth*innerHeight*Math.min(devicePixelRatio,dprCap())**2)
 }
 if((key==='fov'||key==='reset')&&(mode==='walk'||mode==='pano')){
  fov=prefs.fov??(mode==='pano'?(cam.aspect<.92?74:current===gate?61:55):walkFov(innerWidth/Math.max(1,innerHeight)))
 }
 if(key==='floatingPad'&&!prefs.floatingPad&&joyId!==-1)resetPad()
 if(key==='showFps'||key==='reset'){
  fpsLast=fpsFrames=fpsElapsed=0
  updateFpsVisibility()
  if(prefs.showFps&&ready&&!failed&&mode!=='photo'){
   fpsEl.textContent='-- FPS';fpsProbe=24;run()
  }
 }
 if(ready&&!failed&&mode!=='photo')draw(true)
}
function revealMap(){
 map.show({feet,yaw,pitch},mode==='photo'&&failed)
 settings.show()
 updateFpsVisibility()
 if(prefs.showFps&&ready&&!failed&&mode!=='photo'){
  fpsEl.textContent='-- FPS';fpsProbe=24;run()
 }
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
function draw(initial=false){
 if(!ready||failed||mode==='photo')return
 const now=performance.now()
 const {lite,pixels}=mode==='pano'||initial?{lite:budget.lite,pixels:budget.pixels}:budget.sample(now)
 if(!initial)sampleFps(now)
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
  cam.updateProjectionMatrix();model.render(r,cam,mode==='orbit',feet[2],lite,prefs.brightness,prefs.quality==='high')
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
 budget.resize(innerWidth*innerHeight*Math.min(devicePixelRatio,dprCap())**2)
 const previousAspect=cam.aspect
 r.setSize(innerWidth,innerHeight);cam.aspect=innerWidth/innerHeight
 if(mode==='walk'){
  if(flight&&flight.cut!==cutFor(cam.aspect))flight.skip()
  if(prefs.fov===null)fov=clamp(fov*walkFov(cam.aspect)/walkFov(previousAspect),23,95)
 }
 if(mode==='orbit'&&ready)orbitHome()
 if(settings?.openNow)settings.sync()
 requestDraw()
}
function resetPad(){
 joyId=-1;joyX=joyY=joyMag=0
 pad.classList.remove('active','floating')
 pad.style.left=pad.style.top=''
 pad.firstElementChild!.setAttribute('style','')
}
function clearMotion(){
 pressed.clear();pointers.clear();approach=[]
 jumpBtn.classList.remove('pressed')
 resetPad()
}
function showPhoto(idx:number){
 const src=source(idx)
 poster.src=src;poster.alt=names[idx]??'北五马路校门'
 cover.style.opacity='1'
}
async function enter(next:Mode,idx:number,view?:View,opening=false){
 const id=++stamp
 if(!opening){flight?.dispose();flight=undefined}
 const instant=!!model&&(next==='orbit'||next==='walk')&&!failed
 clearMotion();ready=false;map.hide();settings.hide();updateFpsVisibility();updateControls(false)
 cancelAnimationFrame(frame);cancelAnimationFrame(queued)
 frame=queued=0
 mode=failed?'photo':next
 if(mode==='orbit')aerial=idx
 else current=idx
 const spot=view??stationView(campus,idx<7?gate:idx)
 ;({yaw,pitch,feet}=spot)
 alt=feet[2];jump.reset(feet[2]);fov=prefs.fov??walkFov(innerWidth/Math.max(1,innerHeight))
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
   offset=yaw;fov=prefs.fov??(cam.aspect<.92?74:idx===gate?61:55)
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
  revealMap();updateControls(true)
 }catch(error){
  if(id!==stamp)return
  console.error(error)
  flight?.dispose();flight=undefined
  mode='photo';ready=true
  showPhoto(idx);r.domElement.hidden=true
  document.body.classList.remove('loading')
  updateControls(false)
  map.show({feet,yaw,pitch},true)
  settings.show()
  updateFpsVisibility()
  message('三维画面未能载入，当前显示地点照片')
 }
}
function teleport(view:View,idx?:number){
 const i=idx??campus.place(view.feet)[0]
 enter('walk',i,view)
}
function doJump(){
 if(!ready||failed||mode!=='walk'||map?.openNow||settings?.openNow)return
 if(jump.start(feet[2])){
  approach=[]
  run()
 }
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
 const ySign=prefs.invertY?-1:1
 yaw-=dt*(turns+(mode==='pano'?x:0))*1.35*prefs.sensitivity
 pitch=clamp(pitch+dt*(tilt+(mode==='pano'?y:0))*1.23*prefs.sensitivity*ySign,-1.4,1.4)
 if(mode==='walk'){
  if(pressed.has('Space')&&!jump.air)jump.start(feet[2])
  if(approach.length){
   feet=advance(campus,feet,approach,dt*2.18*prefs.walkSpeed)
  }else if(x||y){
   const sprint=pressed.has('ShiftLeft')||pressed.has('ShiftRight')
   const baseSpeed=(sprint?4.46:joyMag>.88?3.65:2.495)*prefs.walkSpeed
   const gain=dt*baseSpeed/Math.max(1,Math.hypot(x,y))
   footstep((Math.sin(yaw)*y-Math.cos(yaw)*x)*gain,(Math.cos(yaw)*y+Math.sin(yaw)*x)*gain)
  }
  if(jump.air){
   alt=jump.step(campus,feet,dt)
  }else{
   alt+=(feet[2]-alt)*(1-Math.exp(-dt*14.7))
  }
  trackName()
 }
 if(fpsProbe>0)fpsProbe--
 draw()
 if(pressed.size||joyX||joyY||approach.length||jump.air||fpsProbe>0||Math.abs(alt-feet[2])>.001)frame=requestAnimationFrame(update)
}

function pause(){
 clearMotion()
 gyro.reset()
}
function zoom(factor:number){
 if(!ready||failed||mode==='photo')return
 if(mode==='orbit'){
  const v=cam.position.clone().sub(c.target)
  v.setLength(clamp(v.length()*factor,c.minDistance,c.maxDistance))
  cam.position.copy(c.target).add(v);c.update()
 }else fov=clamp(fov*factor,23,95)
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
   else{settings?.close();map?.toggle()}
   return
  }
  if(map?.openNow||settings?.openNow)return
  if(flight&&!flight.ended&&(['Escape','Space','Enter'].includes(e.code)||actions.includes(e.code))){
   flight.skip();e.preventDefault()
   if(!actions.includes(e.code))return
  }
  if(!ready)return
  if(e.code==='Escape'){clearMotion();return}
  if(e.code==='Space'&&!(e.target instanceof HTMLButtonElement)){
   if(mode==='walk'){
    e.preventDefault();pressed.add('Space');doJump()
   }
   return
  }
  if(e.code==='Equal'||e.code==='Minus'){zoom(e.code==='Equal'?.925:1.081);return}
  if(mode==='orbit'||mode==='photo'||!actions.includes(e.code))return
  if(!e.code.startsWith('Shift')){approach=[];e.preventDefault()}
  pressed.add(e.code);run()
 })
 window.addEventListener('keyup',e=>pressed.delete(e.code))
 window.addEventListener('blur',pause)
 document.addEventListener('visibilitychange',()=>{if(document.hidden)pause()})
}
function gestures(){
 let tap:[number,number]|null=null,stickOrigin:[number,number]=[0,0],stickFloating=false
 const span=()=>{
  const [a,b]=pointers.values()
  return Math.max(1,Math.hypot(a[0]-b[0],a[1]-b[1]))
 }
 function moveStick(cx:number,cy:number){
  const dx=cx-stickOrigin[0],dy=cy-stickOrigin[1],dist=Math.hypot(dx,dy)
  if(stickFloating&&dist<6&&!pad.classList.contains('active'))return
  if(!pad.classList.contains('active')){
   approach=[];tap=null
   if(stickFloating){
    pad.classList.add('floating')
    pad.style.left=stickOrigin[0]+'px';pad.style.top=stickOrigin[1]+'px'
   }
   pad.classList.add('active')
  }
  const radius=40
  joyX=dx/Math.max(radius,dist);joyY=-dy/Math.max(radius,dist)
  joyMag=Math.min(1,dist/radius)
  const knob=34
  pad.firstElementChild!.setAttribute('style','transform:translate('+joyX*knob+'px,'+-joyY*knob+'px)')
  run()
 }
 pad.addEventListener('pointerdown',e=>{
  if(e.button!==0||!ready||mode!=='walk'||joyId!==-1)return
  e.preventDefault();e.stopPropagation()
  const rect=pad.getBoundingClientRect()
  joyId=e.pointerId;stickFloating=false
  stickOrigin=[rect.left+rect.width/2,rect.top+rect.height/2]
  pad.setPointerCapture(e.pointerId)
  moveStick(e.clientX,e.clientY)
 })
 pad.addEventListener('pointermove',e=>{
  if(e.pointerId===joyId)moveStick(e.clientX,e.clientY)
 })
 const endPad=(e:PointerEvent)=>{if(e.pointerId===joyId)resetPad()}
 pad.addEventListener('pointerup',endPad)
 pad.addEventListener('pointercancel',endPad)
 jumpBtn.addEventListener('pointerdown',e=>{
  if(e.button!==0)return
  e.preventDefault();e.stopPropagation()
  jumpBtn.classList.add('pressed')
  doJump()
 })
 const endJump=()=>jumpBtn.classList.remove('pressed')
 jumpBtn.addEventListener('pointerup',endJump)
 jumpBtn.addEventListener('pointercancel',endJump)
 jumpBtn.addEventListener('pointerleave',endJump)

 main.addEventListener('pointerdown',e=>{
  if(e.button!==0)return
  if(flight){flight.skip();return}
  if(!ready||mode==='orbit'||mode==='photo')return
  approach=[]
  main.setPointerCapture(e.pointerId)
  const pt:[number,number]=[e.clientX,e.clientY]
  tap=!pointers.size&&joyId===-1?pt:null
  if(prefs.floatingPad&&e.pointerType==='touch'&&mode==='walk'&&joyId===-1&&e.clientX<innerWidth*.44){
   joyId=e.pointerId;stickOrigin=pt;stickFloating=true
   return
  }
  pointers.set(e.pointerId,pt)
 })
 main.addEventListener('pointermove',e=>{
  if(e.pointerId===joyId){
   moveStick(e.clientX,e.clientY)
   return
  }
  const last=pointers.get(e.pointerId)
  if(!last)return
  const before=pointers.size===2?span():0
  pointers.set(e.pointerId,[e.clientX,e.clientY])
  if(before){zoom(before/span());return}
  if(tap&&Math.hypot(e.clientX-tap[0],e.clientY-tap[1])>5)tap=null
  const scale=fov/Math.max(490,innerHeight)*Math.PI/180*1.28*prefs.sensitivity
  yaw+=(e.clientX-last[0])*scale
  pitch=clamp(pitch+(e.clientY-last[1])*scale*(prefs.invertY?-1:1),-1.52,1.52)
  requestDraw()
 })
 function release(e:PointerEvent){
  if(e.pointerId===joyId){
   resetPad()
  }else if(!pointers.delete(e.pointerId))return
  if(e.type==='pointerup'&&tap&&mode==='walk')goHere(e.clientX,e.clientY)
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
 const [,kind,num]=/^#(walk|pano|orbit|photo)\/(\d+)$/.exec(location.hash)||[]
 const i=Number(num)
 if(kind==='orbit'&&aerials[i])return enter('orbit',i)
 if(kind==='photo'&&names[i])return enter('photo',i)
 if((kind==='pano'||kind==='walk')&&i>=7&&names[i])return enter(kind,i)
 return enter('walk',gate,undefined,true)
}
async function initialize(){
 if(!location.hash&&!reduced.matches)flight=flyIn()
 keyboard();gestures()
 reduced.addEventListener('change',()=>{if(reduced.matches)flight?.skip()})
 const data=await fetch('walk.json?v=6')
 if(!data.ok)throw Error('没有下载到地点数据')
 const nav:WorldData=await data.json()
 campus=new Campus(nav);names.push(...nav.stations.map(s=>s[0]))
 map=new CampusMap(campus,()=>{pause();settings?.close()},teleport)
 map.setVisible(prefs.showMinimap)
 settings=new SettingsPanel(prefs,touchUI,{
  defaultFov,
  onBeforeOpen:()=>{pause();map?.close()},
  onChange:applySettings,
  onGyroToggle:toggleGyro
 })
 if(prefs.gyro){
  const needGesture=typeof DeviceOrientationEvent==='undefined'||typeof (DeviceOrientationEvent as unknown as {requestPermission?:unknown}).requestPermission==='function'
  if(needGesture)settings.setGyroState(false)
  else void toggleGyro(true)
 }
 window.addEventListener('orientationchange',()=>gyro.reset())
 screen.orientation?.addEventListener('change',()=>gyro.reset())
 window.__sy20Back=()=>{
  if(settings?.openNow){settings.close();return true}
  if(map?.openNow){map.close();return true}
  return false
 }
 try{
  r=new T.WebGLRenderer({alpha:false,antialias:!lowPower,powerPreference:'high-performance'})
  pixelRatio(budget.pixels)
  r.domElement.hidden=true;main.append(r.domElement)
  c=new OrbitControls(cam,r.domElement);c.enabled=false
  c.minDistance=2.4;c.maxDistance=1300;c.maxPolarAngle=Math.PI*.496
  c.rotateSpeed=.58*prefs.sensitivity;c.zoomSpeed=1.17;c.addEventListener('change',requestDraw)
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
