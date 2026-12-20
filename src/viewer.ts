import * as T from 'three'
import {OrbitControls} from 'three/addons/controls/OrbitControls.js'
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js'
const views:[string,number[],number[],number][]=[
 ['全景',[-144,221,-202],[-5,4,77],43],['校门',[7.6,2.34,-30.55],[1.78,6.42,-2],29.3],
 ['操场',[-8,6.1,145],[-1,5.63,55],30],['红楼',[53,50,-110],[2,6,13],37.4],
 ['南楼',[-53,8.7,70],[-6,8.23,154],33],['俯视',[-5,390,77.01],[-5,0,77],46],['东南侧',[143,216,303],[-4,3,89],41]]
const poster=document.querySelector('img')!,mode=document.querySelector('#mode')!,bar=document.querySelector('aside')!,hint=document.querySelector('p')!,nav=document.querySelector('nav')!
let index=0,active=false,ready=false
const scene=new T.Scene(),cam=new T.PerspectiveCamera(40,1,.15,3200)
let r:T.WebGLRenderer,c:OrbitControls
const draw=()=>{if(active){cam.near=Math.max(.1,cam.position.distanceTo(c.target)*.036);cam.updateProjectionMatrix();r.render(scene,cam)}}
function select(i:number){
 index=i
 const [name,pos,to,lens]=views[i]
 buttons.forEach((b,j)=>b.setAttribute('aria-pressed',String(i===j)))
 poster.alt=name;poster.src=i+'.webp'
 if(!ready)return
 cam.position.fromArray(pos);c.target.fromArray(to)
 const aspect=innerWidth/innerHeight
 cam.aspect=aspect
 cam.fov=T.MathUtils.radToDeg(2*Math.atan(12/lens))
 const scale=Math.max(1,1.42/aspect)
 if([0,5,6].includes(i))cam.position.sub(c.target).multiplyScalar(scale).add(c.target)
 else cam.fov=Math.min(83,cam.fov*Math.sqrt(scale))
 cam.updateProjectionMatrix();c.update();draw()
}
const buttons=views.map(([name],i)=>{const b=document.createElement('button');b.textContent=name;b.onclick=()=>select(i);nav.append(b);return b})
const link=document.createElement('a');link.href='https://github.com/7sevenLeaf/shenyang-no20';link.textContent='源码 ↗';link.target='_blank';link.rel='noopener';nav.append(link)
select(0)
function toggle(){
 active=!active
 r.domElement.hidden=!active;poster.hidden=active;bar.hidden=!active
 hint.textContent=active?'拖动旋转 · 滚轮或双指缩放 · 右键或双指平移':'高清渲染图 · 选择下方视角'
 mode.textContent=active?'看高清图':'进入三维';select(index)
}
async function init(){
 const res=await fetch('campus.gz')
 if(!res.ok)throw Error(String(res.status))
 let buf=await res.arrayBuffer()
 if(new Uint8Array(buf)[0]===31)buf=await new Response(new Blob([buf]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer()
 const model=await new GLTFLoader().parseAsync(buf,'')
 scene.add(model.scene)
 r=new T.WebGLRenderer({antialias:true,alpha:true,logarithmicDepthBuffer:true})
 r.setPixelRatio(Math.min(devicePixelRatio,1.65));r.setSize(innerWidth,innerHeight)
 document.querySelector('main')!.append(r.domElement)
 c=new OrbitControls(cam,r.domElement);c.minDistance=1;c.maxDistance=2300;c.maxPolarAngle=Math.PI*.53;c.zoomToCursor=true
 c.addEventListener('change',draw)
 const sun=new T.DirectionalLight(0xfff5df,2.25);sun.position.set(-95,165,-62);sun.target.position.set(0,0,76)
 scene.add(sun,sun.target,new T.HemisphereLight(0xf6fbff,0xe4d9c9,1.88))
 sun.castShadow=true;sun.shadow.mapSize.setScalar(2048);Object.assign(sun.shadow.camera,{left:-150,right:150,top:150,bottom:-150,near:2,far:420});sun.shadow.camera.updateProjectionMatrix();sun.shadow.normalBias=.12;sun.shadow.bias=-.00025
 model.scene.traverse(o=>{if(o instanceof T.Mesh)o.castShadow=o.receiveShadow=true})
 r.shadowMap.enabled=true;r.shadowMap.type=T.PCFSoftShadowMap;r.shadowMap.autoUpdate=false;r.shadowMap.needsUpdate=true
 window.addEventListener('resize',()=>{r.setSize(innerWidth,innerHeight);select(index)})
 bar.querySelectorAll('button').forEach((b,j)=>b.onclick=()=>{
 if(j===2)return select(index)
 cam.position.sub(c.target).multiplyScalar(j===0?.78:1.28).add(c.target);c.update();draw()
 })
 mode.addEventListener('click',toggle);mode.removeAttribute('hidden');ready=true;toggle()
}
init().catch(e=>{console.error(e);poster.hidden=false;bar.hidden=true;mode.setAttribute('hidden','');document.querySelector('canvas')?.remove();hint.textContent='三维加载失败，当前可浏览高清图 · 刷新重试'})


