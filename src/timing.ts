// 按设备图形能力设定初始分辨率上限，并在连续帧耗时超过 60 帧预算时平稳降档。
// 避免在静止与移动之间反复重建帧缓冲。
const budgets=[2073600,1440000,1080000,829440,691200,552960,460800]
export const stillPixels=budgets[0]
export type QualityMode='auto'|'low'|'high'
export class FrameBudget{
 private index=0
 private floorIndex=0
 private last=0
 private count=0
 private elapsed=0
 private stable=0
 private lighter=false
 private limit=stillPixels
 private lowPower=false
 private quality:QualityMode='auto'
 configure(lowPower:boolean,mobile:boolean){
  this.lowPower=lowPower
  this.floorIndex=mobile?4:lowPower?3:0
  this.index=Math.max(this.index,this.floorIndex)
  this.lighter=lowPower||mobile
 }
 setQuality(mode:QualityMode){
  this.quality=mode
  if(mode==='low'){
   this.index=Math.max(this.floorIndex,4)
   this.lighter=true
  }else if(mode==='high'){
   this.index=0
   this.lighter=false
  }else{
   this.index=this.floorIndex
   this.lighter=this.lowPower
  }
  this.reset()
 }
 reset(){
  this.last=this.count=this.elapsed=this.stable=0
 }
 resize(pixels:number){
  this.limit=Math.min(stillPixels,pixels)
  if(this.quality==='low'){
   this.index=Math.max(this.floorIndex,4)
   this.lighter=true
  }else if(this.quality==='high'){
   this.index=0
   this.lighter=false
  }else{
   this.index=this.floorIndex
   this.lighter=this.lowPower
  }
  this.reset()
 }
 get pixels(){
  if(this.quality==='high')return this.limit
  if(this.quality==='low')return Math.min(this.limit,budgets[4])
  return Math.min(this.limit,budgets[this.index])
 }
 get lite(){
  if(this.quality==='high')return false
  if(this.quality==='low')return true
  return this.lighter
 }
 sample(now:number){
  if(this.quality!=='auto'){
   this.last=now
   return {lite:this.lite,pixels:this.pixels}
  }
  const gap=now-this.last
  if(this.last>0&&gap>=2&&gap<=250){
   this.elapsed+=Math.min(gap,55)
   this.count++
   if(this.count===12){
    const avg=this.elapsed/this.count
    this.count=this.elapsed=0
    const high=this.pixels<=691200?26:21
    if(avg>high){
     if(!this.lighter&&avg>22)this.lighter=true
     if(avg>25||this.stable<0){
      const max=this.pixels*.94
      while(this.index<budgets.length-1&&budgets[this.index]>=max)this.index++
      if(avg>34&&this.index<budgets.length-1)this.index++
     }
     this.stable=-1
    }else if(avg<13.5){
     this.stable=Math.max(0,this.stable)+1
     if(this.stable>=8){
      if(this.index>this.floorIndex&&this.pixels<this.limit)this.index--
      else if(!this.lowPower)this.lighter=false
      this.stable=0
     }
    }else this.stable=0
   }
  }else if(gap>250)this.reset()
  this.last=now
  return {lite:this.lighter,pixels:this.pixels}
 }
}

export function motionSeconds(dt:number){
 // 偶发慢帧时限制单帧位移，避免沿途突然跳过门槛和转角。
 return Math.max(.001,Math.min(.083,dt))
}
