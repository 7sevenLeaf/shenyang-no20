// 只根据连续画面的耗时调整漫游清晰度，忽略读图、切换地点与停留的时间。
// 在保持画面清晰的前提下平稳换挡，避免慢帧时反复重建帧缓冲。
const budgets=[3145728,2211840,1658880,1296000,1048576,921600,768000]
export const stillPixels=budgets[0]
export class FrameBudget{
 private index=0
 private last=0
 private count=0
 private elapsed=0
 private stable=0
 private lighter=false
 private limit=stillPixels
 reset(){
  this.last=this.count=this.elapsed=this.stable=0
 }
 resize(pixels:number){
  this.limit=Math.min(stillPixels,pixels)
  this.index=0
  this.lighter=false
  this.reset()
 }
 private get pixels(){return Math.min(this.limit,budgets[this.index])}
 sample(now:number){
  const gap=now-this.last
  if(this.last>0&&gap>=2&&gap<=235){
   this.elapsed+=Math.min(gap,48)
   this.count++
   if(this.count===24){
    const avg=this.elapsed/this.count
    this.count=this.elapsed=0
    const high=this.pixels<=1048576?38:30
    if(avg>high){
     if(!this.lighter&&avg>33)this.lighter=true
     if(avg>38||this.stable<0){
      const max=this.pixels*.94
      while(this.index<budgets.length-1&&budgets[this.index]>=max)this.index++
      if(avg>44&&this.index<budgets.length-1&&this.pixels>1296000)this.index++
     }
     this.stable=-1
    }else if(avg<18.5){
     this.stable=Math.max(0,this.stable)+1
     if(this.stable>=5){
      if(this.index&&this.pixels<this.limit)this.index--
      else this.lighter=false
      this.stable=0
     }
    }else this.stable=0
   }
  }else if(gap>235)this.reset()
  this.last=now
  return {lite:this.lighter,pixels:this.pixels}
 }
}

export function motionSeconds(dt:number){
 // 偶发慢帧时限制单帧位移，避免沿途突然跳过门槛和转角。
 return Math.max(.001,Math.min(.083,dt))
}
