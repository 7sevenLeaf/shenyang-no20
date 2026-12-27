import {Campus,Point,flat} from './walk'
import {View,gate,stationView} from './arrival'
import {Waypoint,compass,pickGround,plan,project,readPins,sameSpot,unproject} from './waypoints'

const $=<T extends HTMLElement=HTMLButtonElement>(id:string)=>document.getElementById(id) as T
const storeKey='shenyang-no20.waypoints.v1'
const labels:[number,string,string][]=[
 [13,'校门','right'],[7,'红楼中厅','left'],[12,'二楼教室','right'],
 [31,'陀螺园','top'],[17,'报告厅','right'],[28,'美术教室','left'],
 [20,'乒乓球馆','top'],[16,'球场','bottom'],[15,'操场','bottom'],[22,'高二楼','bottom'],
 [25,'实验室','bottom'],[23,'图书馆','top'],[26,'篮球馆','bottom']
]
const order=[13,14,7,8,9,11,10,12,31,19,17,18,28,29,30,20,15,16,21,22,27,23,32,24,25,26]
const diameter=107
const icon=(name:string)=>'<svg aria-hidden="true"><use href="#'+name+'"/></svg>'
function place(node:HTMLElement,feet:Point){
 const [x,y]=project(feet)
 node.style.left=x+'%';node.style.top=y+'%'
}
function makeButton(className:string,name:string){
 const b=document.createElement('button')
 b.className=className;b.setAttribute('aria-label',name)
 return b
}

export class CampusMap {
 private mini=$('minimap')
 private field=$<HTMLElement>('miniTerrain')
 private arrow=$<HTMLElement>('bearing')
 private dialog=$<HTMLDialogElement>('atlas')
 private survey=$<HTMLElement>('survey')
 private focus=$<HTMLElement>('location')
 private active:View
 private selected?:View
 private pins:Waypoint[]=[]
 private markers=new Map<number,HTMLButtonElement>()
 private timer=0
 private photos=false
 private available=false
 private visible=true
 constructor(private campus:Campus,private pause:()=>void,private jump:(view:View,index?:number)=>void){
  this.active=stationView(campus,gate)
  this.field.style.width=100*plan.side/diameter+'%'
  this.mini.onclick=()=>this.open()
  $('dismiss').onclick=()=>this.close()
  this.dialog.onclose=()=>{
   this.clearSelection()
   $('feedback').hidden=true
   $('stage').focus({preventScroll:true})
  }
  $('saveHere').onclick=()=>this.fix(this.active)
  $('clearPick').onclick=()=>this.clearSelection()
  $('savePick').onclick=()=>{if(this.selected)this.fix(this.selected)}
  $('goPick').onclick=()=>{if(this.selected)this.travel(this.selected)}
  this.survey.onclick=e=>{
   if(this.photos||e.target!==this.survey)return
   const b=this.survey.getBoundingClientRect()
   const [x,y]=unproject((e.clientX-b.left)/b.width,(e.clientY-b.top)/b.height)
   const feet=pickGround(this.campus,x,y)
   if(!feet){
    this.clearSelection()
    this.notify('这里无法落脚，请选一处空地')
    return
   }
   $('feedback').hidden=true
   this.selected={feet,yaw:this.active.yaw,pitch:0}
   $('pickedName').textContent='已选 · '+this.name(feet)
   $('selection').hidden=false
   const target=$('target')
   place(target,feet);target.hidden=false
  }
  for(const [index,label,side] of labels){
   const feet=this.campus.spawn(index),b=makeButton('landmark '+side,'传送到'+this.stationName(index))
   b.innerHTML=icon('diamond')+'<span>'+label+'</span>'
   b.onclick=()=>this.travel(stationView(this.campus,index),index)
   place(b,feet)
   $('landmarks').append(b)
   this.markers.set(index,b)
   const dot=document.createElement('i')
   place(dot,feet);this.field.append(dot)
  }
  try{this.pins=readPins(campus,localStorage.getItem(storeKey))}catch{/* 浏览器禁止读取本机存储时仍可使用校园地点。 */}
  this.pinMarkers()
 }
 private name(feet:Point){
  const [id,label]=this.campus.place(feet)
  return id===gate&&flat(feet,this.campus.spawn(gate))<5?'北五马路校门':label
 }
 private stationName(index:number){return index===gate?'北五马路校门':this.campus.data.stations[index-7][0]}
 private notify(text:string){
  const el=$('feedback')
  clearTimeout(this.timer)
  el.textContent=text;el.hidden=false
  this.timer=window.setTimeout(()=>el.hidden=true,2300)
 }
 private travel(view:View,index?:number){
  this.close()
  this.jump(view,index)
 }
 private clearSelection(){
  this.selected=undefined
  $('selection').hidden=$('target').hidden=true
 }
 private save(next:Waypoint[]){
  try{localStorage.setItem(storeKey,JSON.stringify(next))}
  catch{this.notify('浏览器无法保存传送点');return false}
  this.pins=next
  this.pinMarkers();this.renderPins()
  return true
 }
 private fix(view:View){
  if(this.pins.some(p=>sameSpot(p,view))){this.notify('这里已有传送点');return}
  const base=this.name(view.feet)
  let name=base
  for(let i=2;this.pins.some(p=>p.name===name);i++)name=base+' '+i
  if(!this.save([{...view,name},...this.pins]))return
  this.clearSelection()
  $('roster').scrollTop=0
  this.notify('已固定「'+name+'」')
 }
 private pinMarkers(){
  const group=$('savedMarkers')
  group.replaceChildren()
  this.field.querySelectorAll('.custom').forEach(i=>i.remove())
  for(const pin of this.pins){
   const dot=document.createElement('i')
   dot.className='custom'
   place(dot,pin.feet);this.field.append(dot)
   const b=makeButton('savedMarker','传送到'+pin.name)
   b.innerHTML=icon('flag')
   b.title=pin.name
   b.onclick=()=>this.travel(pin)
   place(b,pin.feet);group.append(b)
  }
 }
 private entry(name:string,view:View,index?:number){
  const b=makeButton('destination','传送到'+name)
  if(index!==undefined){
   const img=document.createElement('img')
   img.alt='';img.loading='lazy';img.src='preview/'+index+'.webp?v=6'
   b.append(img)
  }else b.innerHTML=icon('flag')
  const title=document.createElement('span'),distance=document.createElement('small')
  title.textContent=name
  distance.textContent=Math.round(Math.hypot(flat(this.active.feet,view.feet),this.active.feet[2]-view.feet[2]))+' m'
  b.append(title,distance)
  b.insertAdjacentHTML('beforeend',icon('go'))
  b.onclick=()=>this.travel(view,index)
  if(index!==undefined){
   const marker=this.markers.get(index)
   b.onmouseenter=b.onfocus=()=>marker?.classList.add('highlight')
   b.onmouseleave=b.onblur=()=>marker?.classList.remove('highlight')
  }
  return b
 }
 private renderPins(){
  const list=$('savedList')
  list.replaceChildren()
  $('personal').hidden=!this.pins.length||this.photos
  for(const pin of this.pins){
   const line=document.createElement('div'),remove=makeButton('plain remove','移除传送点'+pin.name)
   remove.title='移除传送点';remove.innerHTML=icon('close')
   remove.onclick=()=>{
    if(this.save(this.pins.filter(p=>p!==pin)))this.notify('已移除「'+pin.name+'」')
   }
   line.append(this.entry(pin.name,pin),remove)
   list.append(line)
  }
  $('saveHere').disabled=this.pins.some(p=>sameSpot(p,this.active))
  $('saveHere').innerHTML=icon('flag')+($('saveHere').disabled?'已固定':'固定当前位置')
 }
 update(feet:Point,yaw:number,pitch:number){
  const last=this.active
  if(last.feet!==feet){
   const [x,y]=project(feet)
   this.field.style.transform='translate('+-x+'%,'+-y+'%)'
  }
  if(yaw!==last.yaw||!this.arrow.style.transform)this.arrow.style.transform='rotate('+compass(yaw)+'rad)'
  this.active={feet,yaw,pitch}
 }
 show(view:View,photos=false){
  this.photos=photos
  this.available=true
  this.update(view.feet,view.yaw,view.pitch)
  this.mini.hidden=!this.visible
 }
 setVisible(show:boolean){
  this.visible=show
  if(this.available)this.mini.hidden=!show
 }
 hide(){this.available=false;this.mini.hidden=true;this.close()}
 get openNow(){return this.dialog.open}
 close(){if(this.openNow)this.dialog.close()}
 toggle(){if(this.openNow)this.close();else this.open()}
 private open(){
  if(!this.available||this.openNow)return
  this.pause()
  const {feet,yaw}=this.active
  $('here').textContent=this.name(feet)
  $('whereLabel').textContent=this.photos?'当前照片':'当前位置'
  $('saveHere').hidden=$('savedMarkers').hidden=this.photos
  place(this.focus,feet)
  this.focus.style.transform='rotate('+compass(yaw)+'rad)'
  this.dialog.querySelector<SVGElement>('.needle')!.style.transform=this.focus.style.transform
  this.focus.setAttribute('aria-label','当前位置，'+this.name(feet))
  for(const [i,b] of this.markers){
   b.classList.remove('highlight')
   b.classList.toggle('near',flat(feet,this.campus.spawn(i))<6)
  }
  this.renderPins()
  const list=$('destinations')
  list.replaceChildren(...order.map(i=>this.entry(this.stationName(i),stationView(this.campus,i),i)))
  this.dialog.showModal()
  $('roster').scrollTop=0
 }
}
