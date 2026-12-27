import * as T from 'three'
import {clamp} from './walk'

export type Quality='auto'|'low'|'high'
export interface Settings {
 fov:number|null
 sensitivity:number
 invertY:boolean
 gyro:boolean
 gyroSensitivity:number
 walkSpeed:number
 floatingPad:boolean
 quality:Quality
 brightness:number
 showMinimap:boolean
 showFps:boolean
}

export const defaultSettings:Readonly<Settings>={
 fov:null,
 sensitivity:1,
 invertY:false,
 gyro:false,
 gyroSensitivity:1,
 walkSpeed:1,
 floatingPad:true,
 quality:'auto',
 brightness:1,
 showMinimap:true,
 showFps:false
}

const storeKey='shenyang-no20.settings.v1'
const num=(v:unknown,min:number,max:number,fallback:number)=>
 typeof v==='number'&&Number.isFinite(v)?clamp(v,min,max):fallback
const bool=(v:unknown,fallback:boolean)=>typeof v==='boolean'?v:fallback

export function readSettings(raw:string|null):Settings{
 if(!raw)return {...defaultSettings}
 let data:Record<string,unknown>
 try{
  const parsed=JSON.parse(raw)
  if(!parsed||typeof parsed!=='object'||Array.isArray(parsed))return {...defaultSettings}
  data=parsed as Record<string,unknown>
 }catch{
  return {...defaultSettings}
 }
 const q=data.quality==='low'||data.quality==='high'||data.quality==='auto'?data.quality:defaultSettings.quality
 const fov=data.fov===null?null:typeof data.fov==='number'&&Number.isFinite(data.fov)?Math.round(clamp(data.fov,50,95)):null
 return {
  fov,
  sensitivity:Math.round(num(data.sensitivity,.3,2.5,defaultSettings.sensitivity)*20)/20,
  invertY:bool(data.invertY,defaultSettings.invertY),
  gyro:bool(data.gyro,defaultSettings.gyro),
  gyroSensitivity:Math.round(num(data.gyroSensitivity,.3,2.5,defaultSettings.gyroSensitivity)*20)/20,
  walkSpeed:Math.round(num(data.walkSpeed,.6,1.8,defaultSettings.walkSpeed)*10)/10,
  floatingPad:bool(data.floatingPad,defaultSettings.floatingPad),
  quality:q,
  brightness:Math.round(num(data.brightness,.7,1.3,defaultSettings.brightness)*20)/20,
  showMinimap:bool(data.showMinimap,defaultSettings.showMinimap),
  showFps:bool(data.showFps,defaultSettings.showFps)
 }
}

export function loadSettings():Settings{
 try{return readSettings(localStorage.getItem(storeKey))}
 catch{return {...defaultSettings}}
}

export function saveSettings(value:Settings){
 try{localStorage.setItem(storeKey,JSON.stringify(value))}
 catch{/* 隐私浏览或存储受限时仍保留当前会话内设置。 */}
}

const deg=Math.PI/180
const zee=new T.Vector3(0,0,1)
const qCam=new T.Quaternion(-Math.SQRT1_2,0,0,Math.SQRT1_2)

/**
 * 基于设备姿态四元数计算相对相机坐标系的偏航/俯仰增量，
 * 避免竖屏与横屏左右翻转时的万向节死锁与角度跳变。
 */
export class GyroTracker {
 private prev:T.Quaternion|null=null
 private curr=new T.Quaternion()
 private inv=new T.Quaternion()
 private delta=new T.Quaternion()
 private qOrient=new T.Quaternion()
 private euler=new T.Euler()

 reset(){this.prev=null}

 sample(alphaDeg:number,betaDeg:number,gammaDeg:number,screenDeg:number):[number,number]{
  if(!Number.isFinite(alphaDeg)||!Number.isFinite(betaDeg)||!Number.isFinite(gammaDeg))return [0,0]
  this.euler.set(betaDeg*deg,alphaDeg*deg,-gammaDeg*deg,'YXZ')
  this.curr.setFromEuler(this.euler)
  this.curr.multiply(qCam)
  this.qOrient.setFromAxisAngle(zee,-screenDeg*deg)
  this.curr.multiply(this.qOrient)
  if(!this.prev){
   this.prev=this.curr.clone()
   return [0,0]
  }
  this.inv.copy(this.prev).invert()
  this.delta.copy(this.inv).multiply(this.curr)
  this.prev.copy(this.curr)
  let {x,y,z,w}=this.delta
  if(w<0){x=-x;y=-y;z=-z;w=-w}
  const sinHalf=Math.hypot(x,y,z)
  if(sinHalf<1e-7)return [0,0]
  const angle=2*Math.atan2(sinHalf,w)
  if(angle>.55)return [0,0]
  const scale=angle/sinHalf
  const dpitch=x*scale
  const dyaw=y*scale
  const dead=.00035
  return [Math.abs(dyaw)<dead?0:dyaw,Math.abs(dpitch)<dead?0:dpitch]
 }
}

const $=<E extends HTMLElement=HTMLElement>(id:string)=>document.getElementById(id) as E
const input=(id:string)=>document.getElementById(id) as HTMLInputElement
const pct=(v:number)=>Math.round(v*100)+'%'
function paintRange(el:HTMLInputElement){
 const min=Number(el.min),max=Number(el.max),val=Number(el.value)
 const ratio=max>min?clamp((val-min)/(max-min),0,1):0
 el.style.setProperty('--fill',(ratio*100).toFixed(2)+'%')
}

export interface SettingsCallbacks {
 defaultFov:()=>number
 onBeforeOpen:()=>void
 onChange:(next:Settings,key:keyof Settings|'reset')=>void
 onGyroToggle:(want:boolean)=>Promise<boolean>
}

export class SettingsPanel {
 private trigger=$<HTMLButtonElement>('settings')
 private dialog=$<HTMLDialogElement>('options')
 private body=$('optionsBody')
 private fovRange=input('optFov')
 private fovVal=$('optFovVal')
 private sensRange=input('optSens')
 private sensVal=$('optSensVal')
 private invertBtn=$<HTMLButtonElement>('optInvert')
 private gyroBtn=$<HTMLButtonElement>('optGyro')
 private gyroRow=$('optGyroSensRow')
 private gyroSensRange=input('optGyroSens')
 private gyroSensVal=$('optGyroSensVal')
 private speedRange=input('optSpeed')
 private speedVal=$('optSpeedVal')
 private padRow=$('optPadRow')
 private padBtn=$<HTMLButtonElement>('optPad')
 private brightRange=input('optBright')
 private brightVal=$('optBrightVal')
 private miniBtn=$<HTMLButtonElement>('optMinimap')
 private fpsBtn=$<HTMLButtonElement>('optFps')
 private qualityBtns=Array.from(document.querySelectorAll<HTMLButtonElement>('#optQuality button'))
 private resetBtn=$<HTMLButtonElement>('resetOptions')
 private note=$('optionsNote')
 private noteTimer=0
 private value:Settings

 constructor(initial:Settings,touchUI:boolean,private cb:SettingsCallbacks){
  this.value={...initial}
  this.padRow.hidden=!touchUI
  this.trigger.onclick=()=>this.toggle()
  $('closeOptions').onclick=()=>this.close()
  this.dialog.onclick=e=>{
   if(e.target!==this.dialog)return
   const b=this.dialog.getBoundingClientRect()
   if(e.clientX<b.left||e.clientX>b.right||e.clientY<b.top||e.clientY>b.bottom)this.close()
  }
  this.dialog.onclose=()=>{
   $('stage').focus({preventScroll:true})
  }
  this.fovRange.oninput=()=>{
   const v=Math.round(Number(this.fovRange.value))
   this.value={...this.value,fov:v}
   this.commit('fov')
  }
  this.sensRange.oninput=()=>{
   this.value={...this.value,sensitivity:Number(this.sensRange.value)/100}
   this.commit('sensitivity')
  }
  this.invertBtn.onclick=()=>{
   this.value={...this.value,invertY:!this.value.invertY}
   this.commit('invertY')
  }
  this.gyroBtn.onclick=async()=>{
   const want=!this.value.gyro
   this.gyroBtn.disabled=true
   try{
    const ok=await this.cb.onGyroToggle(want)
    this.value={...this.value,gyro:want?ok:false}
    this.commit('gyro')
   }finally{
    this.gyroBtn.disabled=false
   }
  }
  this.gyroSensRange.oninput=()=>{
   this.value={...this.value,gyroSensitivity:Number(this.gyroSensRange.value)/100}
   this.commit('gyroSensitivity')
  }
  this.speedRange.oninput=()=>{
   this.value={...this.value,walkSpeed:Number(this.speedRange.value)/100}
   this.commit('walkSpeed')
  }
  this.padBtn.onclick=()=>{
   this.value={...this.value,floatingPad:!this.value.floatingPad}
   this.commit('floatingPad')
  }
  for(const b of this.qualityBtns){
   b.onclick=()=>{
    const q=b.dataset.quality as Quality
    if(q===this.value.quality)return
    this.value={...this.value,quality:q}
    this.commit('quality')
   }
  }
  this.brightRange.oninput=()=>{
   this.value={...this.value,brightness:Number(this.brightRange.value)/100}
   this.commit('brightness')
  }
  this.miniBtn.onclick=()=>{
   this.value={...this.value,showMinimap:!this.value.showMinimap}
   this.commit('showMinimap')
  }
  this.fpsBtn.onclick=()=>{
   this.value={...this.value,showFps:!this.value.showFps}
   this.commit('showFps')
  }
  this.resetBtn.onclick=()=>{
   const hadGyro=this.value.gyro
   this.value={...defaultSettings}
   if(hadGyro)void this.cb.onGyroToggle(false)
   this.commit('reset')
   this.hint('已恢复默认设置')
  }
  this.sync()
 }

 private commit(key:keyof Settings|'reset'){
  saveSettings(this.value)
  this.sync()
  this.cb.onChange(this.value,key)
 }

 sync(){
  const v=this.value
  const fov=v.fov??this.cb.defaultFov()
  this.fovRange.value=String(fov)
  this.fovVal.textContent=fov+'°'
  paintRange(this.fovRange)

  this.sensRange.value=String(Math.round(v.sensitivity*100))
  this.sensVal.textContent=pct(v.sensitivity)
  paintRange(this.sensRange)

  this.invertBtn.setAttribute('aria-checked',String(v.invertY))
  this.gyroBtn.setAttribute('aria-checked',String(v.gyro))
  this.gyroRow.classList.toggle('muted',!v.gyro)
  this.gyroSensRange.disabled=!v.gyro
  this.gyroSensRange.value=String(Math.round(v.gyroSensitivity*100))
  this.gyroSensVal.textContent=pct(v.gyroSensitivity)
  paintRange(this.gyroSensRange)

  this.speedRange.value=String(Math.round(v.walkSpeed*100))
  this.speedVal.textContent=pct(v.walkSpeed)
  paintRange(this.speedRange)

  this.padBtn.setAttribute('aria-checked',String(v.floatingPad))

  for(const b of this.qualityBtns){
   b.setAttribute('aria-checked',String(b.dataset.quality===v.quality))
  }

  this.brightRange.value=String(Math.round(v.brightness*100))
  this.brightVal.textContent=pct(v.brightness)
  paintRange(this.brightRange)

  this.miniBtn.setAttribute('aria-checked',String(v.showMinimap))
  this.fpsBtn.setAttribute('aria-checked',String(v.showFps))
 }

 setGyroState(active:boolean,tip?:string){
  if(this.value.gyro!==active){
   this.value={...this.value,gyro:active}
   saveSettings(this.value)
   this.sync()
   this.cb.onChange(this.value,'gyro')
  }
  if(tip)this.hint(tip)
 }

 hint(text:string){
  clearTimeout(this.noteTimer)
  this.note.textContent=text
  this.note.hidden=false
  this.noteTimer=window.setTimeout(()=>{this.note.hidden=true},2400)
 }

 get current(){return this.value}
 get openNow(){return this.dialog.open}
 show(){this.trigger.hidden=false}
 hide(){this.trigger.hidden=true;this.close()}
 open(){
  if(this.trigger.hidden||this.openNow)return
  this.cb.onBeforeOpen()
  this.sync()
  this.dialog.showModal()
  this.body.scrollTop=0
 }
 close(){if(this.openNow)this.dialog.close()}
 toggle(){if(this.openNow)this.close();else this.open()}
}
