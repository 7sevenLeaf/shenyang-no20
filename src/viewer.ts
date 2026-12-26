import * as T from 'three'
import {OrbitControls} from 'three/addons/controls/OrbitControls.js'
import {Campus,Point,WorldData,clamp,heading,look,eye} from './walk'
import {TourWalk,tours,circuitId} from './tours'
import {advance,floorPath} from './approach'
import {worldModel} from './world'
import {FrameBudget,stillPixels,motionSeconds} from './timing'
const $=<E extends HTMLElement=HTMLButtonElement>(id:string)=>document.getElementById(id) as E
const main=$<HTMLElement>('stage'),poster=$<HTMLImageElement>('poster'),bar=$<HTMLElement>('viewTools')
const statusBar=$('status'),hint=$('hint'),start=$('start'),joystick=$('joystick')
const gallery=$<HTMLDialogElement>('gallery'),routes=$<HTMLDialogElement>('routes'),guide=$<HTMLDialogElement>('guide')
const modeButtons=[...document.querySelectorAll<HTMLButtonElement>('[data-mode]')]
const coarse=matchMedia('(pointer:coarse)').matches
const aerials:[string,Point,Point,number][]=[
 ['校园鸟瞰',[-144,221,-202],[-5,4,77],43],['北五马路校门',[4.976,1.889,-23.364],[1.986,5.673,-2],19.96],
 ['操场与礼堂',[-8,6.1,145],[-1,5.63,55],30],['蓝瓦红楼',[53,50,-110],[2,6,13],37.4],
 ['南楼与体育馆',[32,8.7,70],[-16,8.23,154],33],['校园平面',[-5,390,77.01],[-5,0,77],46],['东南鸟瞰',[143,216,303],[-4,3,89],41]]
const regionGroups:[string,number[]][]=[
 ['北五马路与红楼',[13,14,7,8,9,11,10,12]],
 ['礼堂与操场',[17,18,19,31,15,16]],
 ['教学楼与场馆',[21,22,20,27,23,32,24,25,26]],
 ['专业教室 · 位置与陈设为示意',[28,29,30]]]
const order=regionGroups.flatMap(r=>r[1])
const names=Array.from({length:7},(_,i)=>aerials[i][0])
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
let mode:Mode='pano',current=13,aerial=0,stamp=0,ready=false,failed=false
let yaw=0,pitch=0,offset=0,feet:Point=[0,0,0],alt=0,fov=57
let approach:Point[]=[]
let walker:TourWalk|undefined,moving=false
type SavedView={at:number,feet:Point,yaw:number,pitch:number,alt:number,fov:number,walker?:TourWalk}
let saved:SavedView|undefined
let frame=0,previous=0,hintTimer=0,queued=0,quietTimer=0
const budget=new FrameBudget()
function pixelRatio(limit:number){
 const target=Math.min(devicePixelRatio,coarse?1.65:1.5,Math.sqrt(limit/(innerWidth*innerHeight)))
 if(Math.abs(r.getPixelRatio()-target)>.035)r.setPixelRatio(target)
}
const pressed=new Set<string>(),pointers=new Map<number,[number,number]>()
let joyX=0,joyY=0,joyId=-1
const source=(i:number)=>i+'.webp?v=6'
function message(s=''){statusBar.hidden=!s;statusBar.textContent=s}
function advise(s:string,ms=5500){
 clearTimeout(hintTimer);hint.textContent=s;hint.classList.remove('hide')
 if(ms)hintTimer=window.setTimeout(()=>hint.classList.add('hide'),ms)
}
function saveLocation(){
 const addr=walker?'#tour/'+tours.indexOf(walker.tour):'#'+mode+'/'+(mode==='orbit'?aerial:current)
 if(addr!==location.hash)history.replaceState(null,'',addr)
}
function displayName(locationName?:string){
 const name=locationName||(mode==='orbit'?aerials[aerial][0]:names[current])
 $('placeName').textContent=name
 document.title=name+' · 沈阳市第二十中学北五马路老校区'
}
function trackName(){
 if(mode!=='walk')return
 const [idx,label]=campus.place(feet)
 if(current!==idx){current=idx;saveLocation()}
 if($('placeName').textContent!==label)displayName(label)
}
function tourButtons(){
 const active=!!walker
 start.querySelector('span')!.textContent=moving?'暂停':active?'继续':'自动参观'
 start.querySelector('use')!.setAttribute('href',moving?'#pause':'#play')
 $('end').hidden=!active
 $('route').hidden=active
 $('tour').hidden=failed
 joystick.hidden=mode!=='walk'||!ready||moving
}
function controls(){
 document.body.classList.toggle('orbit',mode==='orbit'||(mode==='photo'&&current<7))
 modeButtons.forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.mode===mode)))
 bar.hidden=mode==='photo'||failed
 $('ahead').hidden=mode==='walk'
 $('ahead').title=mode==='orbit'?'查看高清图':mode==='photo'?'下一张':'下一站'
 $('ahead').setAttribute('aria-label',$('ahead').title)
 $('ahead').querySelector('use')!.setAttribute('href',mode==='orbit'?'#picture':'#next')
 $('still').hidden=mode==='orbit'&&innerWidth>780
 if(c)c.enabled=mode==='orbit'&&ready
 tourButtons();displayName();saveLocation()
}
function stopTour(){
 walker=undefined;moving=false;approach=[];tourButtons();saveLocation()
}
function getWorld(){
 if(!loading)loading=worldModel(coarse).then(async m=>{await m.prepare(r,cam);return model=m}).catch(e=>{loading=undefined;throw e})
 return loading
}
function home(){
 budget.reset()
 if(mode==='orbit'){
  const [,p,target,lens]=aerials[aerial]
  cam.position.fromArray(p);c.target.fromArray(target)
  const scale=Math.max(1,1.36/cam.aspect)
  cam.fov=T.MathUtils.radToDeg(2*Math.atan(12/lens))
  if([0,5,6].includes(aerial))cam.position.sub(c.target).multiplyScalar(scale).add(c.target)
  else cam.fov=Math.min(86,cam.fov*Math.sqrt(scale))
  cam.updateProjectionMatrix();c.update()
 }else if(current>=7){
  const [,loc,to]=campus.data.stations[current-7]
  ;[yaw,pitch]=look(loc,to)
  offset=yaw;feet=campus.spawn(current);alt=feet[2]
  if(current===13&&mode==='walk'){
   const door=campus.spawn(7)
   yaw=heading(door[0]-feet[0],door[1]-feet[1])
   pitch=.096
  }
  fov=mode==='pano'?(cam.aspect<.92?74:current===13?61:55):(cam.aspect<.92?77:64)
  approach=[]
  if(mode==='walk')trackName()
 }
 requestDraw()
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
}
function requestDraw(){
 if(!queued&&!frame)queued=requestAnimationFrame(()=>{
  queued=0
  if(!frame)draw()
 })
}
function resize(){
 if(!r)return
 budget.resize(innerWidth*innerHeight*Math.min(devicePixelRatio,coarse?1.65:1.5)**2)
 r.setSize(innerWidth,innerHeight);cam.aspect=innerWidth/innerHeight
 $('still').hidden=mode==='orbit'&&innerWidth>780
 if(mode==='orbit'&&ready)home()
 requestDraw()
}
function clearMotion(){
 pressed.clear();pointers.clear();joyX=joyY=0;joyId=-1;approach=[]
 joystick.firstElementChild!.removeAttribute('style')
}
function firstFrame(){
 const gl=r.getContext() as WebGL2RenderingContext
 const finished=gl.fenceSync(gl.SYNC_GPU_COMMANDS_COMPLETE,0)
 if(!finished)return
 gl.flush()
 return new Promise<void>(resolve=>{
  function check(){
   if(gl.clientWaitSync(finished!,0,0)===gl.TIMEOUT_EXPIRED)requestAnimationFrame(check)
   else{gl.deleteSync(finished);resolve()}
  }
  requestAnimationFrame(check)
 })
}
async function enter(next:Mode,idx:number,auto=-1,switchView=false){
 const id=++stamp
 if(switchView&&mode==='walk'&&ready)saved={at:current,feet,yaw,pitch,alt,fov,walker}
 if(!switchView||next!=='orbit'&&idx!==saved?.at)saved=undefined
 const restore=next==='walk'?saved:undefined
 const instant=!!model&&(next==='orbit'||next==='walk')&&!failed
 clearMotion();ready=false
 cancelAnimationFrame(frame);cancelAnimationFrame(queued);clearTimeout(quietTimer)
 frame=queued=0
 walker=auto>=0&&!failed?new TourWalk(campus,tours[auto]):restore?.walker
 moving=auto>=0&&!failed
 mode=failed?'photo':next
 if(mode==='orbit')aerial=idx
 else current=idx
 controls()
 poster.alt=names[idx]
 if(!instant){
  poster.src=source(idx);poster.hidden=false
  if(r)r.domElement.hidden=true
 }
 message('')
 clearTimeout(hintTimer);hint.classList.add('hide')
 if(mode==='photo'){
  message('');advise(failed?'当前设备使用高清图浏览':'高清渲染图 · 选择左下角地点切换')
  ready=true;return
 }
 const mt=window.setTimeout(()=>{
  if(id===stamp&&!ready)message(walker?'正在准备「'+walker.tour.title+'」':next==='pano'?'正在载入高清全景':'正在载入三维校园')
 },390)
 try{
  if(mode==='pano'){
   const tex=await new T.TextureLoader().loadAsync('pano/'+idx+'.webp?v=6')
   if(stamp!==id){tex.dispose();return}
   tex.wrapS=T.RepeatWrapping;tex.minFilter=T.LinearFilter;tex.generateMipmaps=false
   sphere.uniforms.sky.value?.dispose();sphere.uniforms.sky.value=tex
  }else{
   await getWorld()
   if(stamp!==id)return
   sphere.uniforms.sky.value?.dispose();sphere.uniforms.sky.value=null
  }
  if(restore){
   ;({feet,yaw,pitch,alt,fov}=restore)
   budget.reset()
  }else home()
  ready=true
  controls();trackName();cancelAnimationFrame(queued);queued=0;draw(!moving)
  if(!instant&&mode!=='pano'){
   await firstFrame()
   if(stamp!==id)return
   budget.reset()
  }
  message('')
  r.domElement.hidden=false;poster.hidden=true
  if(walker){
   advise(walker.tour.title+(moving?' · 随时可暂停':' · 点继续接着走'),3800)
   if(moving)run()
  }else if(restore)advise('已回到刚才的位置',2300)
  else advise(mode==='pano'?'拖动环看 · 选择自由漫游就能走动':mode==='orbit'?'拖动旋转 · 滚轮或双指缩放':coarse?'左侧移动 · 右侧转头 · 点地面前进':'方向键或 WASD 行走 · 拖动转头 · 点地面前进')
 }catch(error){
  if(stamp!==id)return
  console.error(error)
  walker=undefined;moving=false;mode='photo';ready=true;poster.src=source(idx);poster.hidden=false;r.domElement.hidden=true;controls()
  message('');advise('未能载入三维画面，当前显示高清图，可重新选择浏览方式',9000)
 }finally{window.clearTimeout(mt)}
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
   if(walker.done){
    const t=walker.tour
    stopTour()
    advise((t.from===t.to?'已回到':'已到达')+names[t.to]+' · 可以继续自由漫游',4200)
   }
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
 if(moving)hint.classList.add('hide')
 moving=false;clearMotion();tourButtons()
}
function toggleTour(){
 if(failed)return
 if(!walker){visit(0);return}
 if(moving)pause()
 else{moving=true;hint.classList.add('hide');tourButtons();run()}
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
function nextPlace(){
 if(mode==='orbit'){enter('photo',aerial);return}
 const list=current<7?aerials.map((_,i)=>i):order
 enter(mode,list[(list.indexOf(current)+1)%list.length])
}
function selectPlace(i:number){
 if(i<7)enter(mode==='orbit'?'orbit':'photo',i)
 else enter(mode==='walk'||mode==='photo'?mode:'pano',i)
}
function updateChoice(){
 const id=mode==='orbit'?aerial:current
 for(const b of document.querySelectorAll<HTMLElement>('[data-place]')){
  b.setAttribute('aria-current',String(Number(b.dataset.place)===id))
 }
}
function openDialog(box:HTMLDialogElement){
 pause()
 if(box===gallery)updateChoice()
 box.showModal()
 const el=box.querySelector<HTMLElement>('[aria-current=true]')
 if(el)el.scrollIntoView({block:'nearest'})
}
function menus(){
 const list=$('sights')
 const groups:[string,number[]][]=[...regionGroups,['校园全貌',aerials.map((_,i)=>i)]]
 for(const [name,ids] of groups){
  const caption=document.createElement('h3'),grid=document.createElement('div')
  caption.textContent=name;grid.className='grid'
  for(const id of ids){
   const b=document.createElement('button')
   b.className='tile';b.dataset.place=String(id)
   b.innerHTML='<img loading="lazy" src="preview/'+id+'.webp?v=6" alt=""><span></span>'
   b.lastElementChild!.textContent=names[id]
   b.onclick=()=>{gallery.close();selectPlace(id)}
   grid.append(b)
  }
  list.append(caption,grid)
 }
 for(const i of new Set([circuitId,...tours.keys()])){
  const tour=tours[i]
  const b=document.createElement('button')
  b.innerHTML='<img src="preview/'+(i===circuitId?3:tour.to)+'.webp?v=6" alt=""><span></span><svg><use href="#play"/></svg>'
  b.querySelector('span')!.textContent=tour.title+(i===circuitId?' · 约 11 分半':'')
  b.onclick=()=>{routes.close();visit(i)}
  $('paths').append(b)
 }
 for(const dialog of [routes,gallery,guide]){
  dialog.querySelector<HTMLButtonElement>('.close')!.onclick=()=>dialog.close()
  dialog.addEventListener('click',e=>{
   if(e.target!==dialog)return
   const box=dialog.getBoundingClientRect()
   if(e.clientX<box.left||e.clientX>box.right||e.clientY<box.top||e.clientY>box.bottom)dialog.close()
  })
 }
 $('places').onclick=()=>openDialog(gallery)
 $('ahead').onclick=nextPlace
 $('helpBtn').onclick=$('note').onclick=()=>openDialog(guide)
 $('route').onclick=()=>openDialog(routes)
 start.onclick=toggleTour
 $('end').onclick=()=>{stopTour();advise('已结束参观 · 可以自由行走',3000)}
 $('plus').onclick=()=>zoom(.833)
 $('minus').onclick=()=>zoom(1.2)
 $('center').onclick=()=>{stopTour();clearMotion();home()}
 $('still').onclick=()=>enter('photo',mode==='orbit'?aerial:current,-1,true)
 for(const b of modeButtons)b.onclick=()=>{
  const target=b.dataset.mode as Mode
  if(target===mode&&ready){
   if(mode==='walk'&&walker){manual();advise('已切换到自由漫游',2900)}
   return
  }
  if(target==='orbit'&&mode==='photo'&&current<7)aerial=current
  enter(target,target==='orbit'?aerial:current<7?13:current,-1,true)
 }
 const full=$('fullBtn')
 full.hidden=!document.fullscreenEnabled
 full.onclick=async()=>{
  try{
   if(document.fullscreenElement)await document.exitFullscreen()
   else await document.documentElement.requestFullscreen()
  }catch{advise('当前浏览器暂不支持全屏',3500)}
 }
 document.addEventListener('fullscreenchange',()=>{
  full.title=document.fullscreenElement?'退出全屏':'全屏';full.setAttribute('aria-label',full.title)
 })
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
  if(!ready||e.altKey||e.metaKey||e.ctrlKey||document.querySelector('dialog[open]'))return
  if(e.code==='Escape'){if(moving)pause();else manual();clearMotion();return}
  if(e.code==='Space'&&!(e.target instanceof HTMLButtonElement)){
   e.preventDefault();if(!e.repeat)toggleTour();return
  }
  if(e.code==='Equal'||e.code==='Minus'){zoom(e.code==='Equal'?.925:1.081);return}
  if(mode==='photo'){
   if(e.code==='ArrowRight')nextPlace()
   return
  }
  if(mode==='orbit'||!actions.includes(e.code))return
  if(!e.code.startsWith('Shift')){manual();e.preventDefault()}
  pressed.add(e.code);run()
 })
 window.addEventListener('keyup',e=>pressed.delete(e.code))
 window.addEventListener('blur',pause)
 document.addEventListener('visibilitychange',()=>{if(document.hidden)pause()})
}
function gestures(){
 let origin:[number,number]|null=null
 const span=()=>{
  const [a,b]=pointers.values()
  return Math.max(1,Math.hypot(a[0]-b[0],a[1]-b[1]))
 }
 main.addEventListener('pointerdown',e=>{
  if(!ready||mode==='orbit'||mode==='photo'||e.button!==0)return
  if(moving)pause()
  approach=[]
  main.setPointerCapture(e.pointerId)
  pointers.set(e.pointerId,[e.clientX,e.clientY])
  origin=pointers.size===1?[e.clientX,e.clientY]:null
 })
 main.addEventListener('pointermove',e=>{
  const last=pointers.get(e.pointerId)
  if(!last)return
  const before=pointers.size===2?span():0
  pointers.set(e.pointerId,[e.clientX,e.clientY])
  if(before){zoom(before/span());return}
  if(origin&&Math.hypot(e.clientX-origin[0],e.clientY-origin[1])>5)origin=null
  const scale=fov/Math.max(490,innerHeight)*Math.PI/180*1.28
  yaw+=(e.clientX-last[0])*scale
  pitch=clamp(pitch+(e.clientY-last[1])*scale,-1.52,1.52)
  requestDraw()
 })
 main.addEventListener('pointerup',e=>{
  if(!pointers.delete(e.pointerId))return
  if(origin&&mode==='walk'&&!walker)goHere(e.clientX,e.clientY)
  origin=null
 })
 main.addEventListener('pointercancel',e=>{origin=null;pointers.delete(e.pointerId)})
 main.addEventListener('wheel',e=>{
  if(mode==='orbit'||mode==='photo')return
  e.preventDefault();zoom(Math.exp(clamp(e.deltaY*(e.deltaMode===1?16:1)*.0012,-.26,.26)))
 },{passive:false})
 const stick=(e:PointerEvent)=>{
  if(e.pointerId!==joyId)return
  const b=joystick.getBoundingClientRect()
  const dx=(e.clientX-b.left-b.width/2),dy=e.clientY-b.top-b.height/2
  const k=1/Math.max(b.width*.29,Math.hypot(dx,dy))
  joyX=dx*k;joyY=-dy*k
  joystick.firstElementChild!.setAttribute('style','transform:translate('+joyX*b.width*.28+'px,'+-joyY*b.height*.28+'px)')
  run()
 }
 joystick.onpointerdown=e=>{
  if(joyId!==-1||!ready)return
  manual();joyId=e.pointerId;joystick.setPointerCapture(e.pointerId);stick(e)
 }
 joystick.onpointermove=stick
 joystick.onpointercancel=joystick.onpointerup=e=>{
  if(e.pointerId!==joyId)return
  joyId=-1;joyX=joyY=0;joystick.firstElementChild!.removeAttribute('style')
 }
}
function address(){
 const [,kind,num]=/^#(walk|pano|orbit|photo|tour)\/(\d+)$/.exec(location.hash)||[]
 const i=Number(num)
 if(kind==='tour'&&tours[i]){visit(i);return}
 if(kind==='orbit'&&aerials[i])return enter('orbit',i)
 if(kind==='photo'&&names[i])return enter('photo',i)
 if((kind==='pano'||kind==='walk')&&order.includes(i))return enter(kind,i)
 return enter('pano',13)
}
async function initialize(){
 const data=await fetch('walk.json?v=6')
 if(!data.ok)throw Error('没有下载到地点数据')
 const nav:WorldData=await data.json()
 campus=new Campus(nav);names.push(...nav.stations.map(s=>s[0]))
 try{
  r=new T.WebGLRenderer({alpha:true,antialias:true,powerPreference:'high-performance'})
  pixelRatio(stillPixels)
  r.domElement.hidden=true;main.append(r.domElement)
  c=new OrbitControls(cam,r.domElement);c.enabled=false
  c.minDistance=2.4;c.maxDistance=1300;c.maxPolarAngle=Math.PI*.496
  c.rotateSpeed=.58;c.zoomSpeed=1.17;c.addEventListener('change',requestDraw)
  resize();window.addEventListener('resize',resize)
  keyboard();gestures()
 }catch(e){
  console.warn(e);failed=true
  document.querySelector<HTMLElement>('.modes')!.hidden=true
 }
 menus()
 window.addEventListener('hashchange',address)
 await address()
}
initialize().catch(e=>{console.error(e);message('加载未完成，请刷新重试')})
