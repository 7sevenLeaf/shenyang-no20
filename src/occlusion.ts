import type {Box3,PerspectiveCamera,Vector3} from 'three'

// 用米制实墙生成一张很小的深度图。只测试包围盒，玻璃和门窗洞口不写入深度。
// 墙面按平面网格分桶，每帧仅遍历相机视距与视锥覆盖到的网格。
const width=160,height=96,near=.074,cell=16
export class Occlusion {
 private depth=new Float32Array(width*height)
 private faces:Float32Array
 private cellStart:Int32Array
 private cellEnd:Int32Array
 private cellBounds:Float32Array
 private gridX0=0
 private gridZ0=0
 private gridW=0
 private gridH=0
 private largeStart=0
 private xyw=new Float64Array(12)
 private poly=new Float64Array(18)
 private left=new Float64Array(height)
 private right=new Float64Array(height)
 private zl=new Float64Array(height)
 private zr=new Float64Array(height)
 private m=new Float64Array(12)
 constructor(walls:number[][]){
  const raw=new Float32Array(walls.length*8)
  let minX=Infinity,maxX=-Infinity,minZ=Infinity,maxZ=-Infinity
  for(let k=0;k<walls.length;k++){
   const [axis,plane,u,v,r,t]=walls[k]
   const i=k*8,a=(axis+1)%3,b=(axis+2)%3
   raw[i+axis]=raw[i+axis+3]=plane;raw[i+a]=u;raw[i+a+3]=r;raw[i+b]=v;raw[i+b+3]=t
   raw[i+6]=axis
   raw[i+7]=Math.min(76,Math.min(r-u,t-v)*22)**2
   if(raw[i]<minX)minX=raw[i]
   if(raw[i+3]>maxX)maxX=raw[i+3]
   if(raw[i+2]<minZ)minZ=raw[i+2]
   if(raw[i+5]>maxZ)maxZ=raw[i+5]
  }
  if(!walls.length){
   this.faces=raw;this.cellStart=new Int32Array(0);this.cellEnd=new Int32Array(0);this.cellBounds=new Float32Array(0)
   return
  }
  this.gridX0=Math.floor(minX/cell)*cell
  this.gridZ0=Math.floor(minZ/cell)*cell
  this.gridW=Math.max(1,Math.ceil((maxX-this.gridX0)/cell)+1)
  this.gridH=Math.max(1,Math.ceil((maxZ-this.gridZ0)/cell)+1)
  const totalCells=this.gridW*this.gridH
  const buckets:number[][]=Array.from({length:totalCells},()=>[])
  const large:number[]=[]
  for(let k=0;k<walls.length;k++){
   const i=k*8
   const x0=raw[i],x1=raw[i+3],z0=raw[i+2],z1=raw[i+5]
   if(x1-x0>cell||z1-z0>cell){large.push(k);continue}
   const cx=Math.max(0,Math.min(this.gridW-1,Math.floor(((x0+x1)*.5-this.gridX0)/cell)))
   const cz=Math.max(0,Math.min(this.gridH-1,Math.floor(((z0+z1)*.5-this.gridZ0)/cell)))
   buckets[cz*this.gridW+cx].push(k)
  }
  const f=this.faces=new Float32Array(walls.length*8)
  this.cellStart=new Int32Array(totalCells)
  this.cellEnd=new Int32Array(totalCells)
  this.cellBounds=new Float32Array(totalCells*7)
  let ptr=0
  for(let c=0;c<totalCells;c++){
   this.cellStart[c]=ptr
   const list=buckets[c]
   let bx0=Infinity,by0=Infinity,bz0=Infinity,bx1=-Infinity,by1=-Infinity,bz1=-Infinity,maxD2=0
   for(let j=0;j<list.length;j++){
    const src=list[j]*8
    for(let q=0;q<8;q++)f[ptr+q]=raw[src+q]
    if(f[ptr]<bx0)bx0=f[ptr];if(f[ptr+3]>bx1)bx1=f[ptr+3]
    if(f[ptr+1]<by0)by0=f[ptr+1];if(f[ptr+4]>by1)by1=f[ptr+4]
    if(f[ptr+2]<bz0)bz0=f[ptr+2];if(f[ptr+5]>bz1)bz1=f[ptr+5]
    if(f[ptr+7]>maxD2)maxD2=f[ptr+7]
    ptr+=8
   }
   this.cellEnd[c]=ptr
   const b=c*7
   this.cellBounds[b]=bx0;this.cellBounds[b+1]=by0;this.cellBounds[b+2]=bz0
   this.cellBounds[b+3]=bx1;this.cellBounds[b+4]=by1;this.cellBounds[b+5]=bz1
   this.cellBounds[b+6]=maxD2
  }
  this.largeStart=ptr
  for(let j=0;j<large.length;j++){
   const src=large[j]*8
   for(let q=0;q<8;q++)f[ptr+q]=raw[src+q]
   ptr+=8
  }
 }
 prepare(cam:PerspectiveCamera,clipY=-Infinity,clipX=-Infinity){
  const m=this.m,e=cam.matrixWorldInverse.elements,s=cam.projectionMatrix.elements
  const p=cam.position,x=p.x,y=p.y,z=p.z
  for(let i=0;i<4;i++){
   m[i]=e[i*4]*s[0];m[i+4]=e[i*4+1]*s[5];m[i+8]=-e[i*4+2]
  }
  this.depth.fill(0)
  const f=this.faces
  if(!f.length)return
  const reach=76+cell
  const minCx=Math.max(0,Math.floor((x-reach-this.gridX0)/cell))
  const maxCx=Math.min(this.gridW-1,Math.floor((x+reach-this.gridX0)/cell))
  const minCz=Math.max(0,Math.floor((z-reach-this.gridZ0)/cell))
  const maxCz=Math.min(this.gridH-1,Math.floor((z+reach-this.gridZ0)/cell))
  const cb=this.cellBounds,cs=this.cellStart,ce=this.cellEnd
  const m0=m[0],m1=m[1],m2=m[2],m3=m[3],m4=m[4],m5=m[5],m6=m[6],m7=m[7],m8=m[8],m9=m[9],m10=m[10],m11=m[11]
  for(let cz=minCz;cz<=maxCz;cz++){
   const row=cz*this.gridW
   for(let cx=minCx;cx<=maxCx;cx++){
    const c=row+cx,start=cs[c],end=ce[c]
    if(start===end)continue
    const b=c*7
    const bx0=Math.max(clipX,cb[b]),by0=Math.max(clipY,cb[b+1]),bz0=cb[b+2]
    const bx1=cb[b+3],by1=cb[b+4],bz1=cb[b+5]
    if(bx0>bx1||by0>by1)continue
    const cdx=Math.max(0,bx0-x,x-bx1),cdy=Math.max(0,by0-y,y-by1),cdz=Math.max(0,bz0-z,z-bz1)
    if(cdx*cdx+cdy*cdy+cdz*cdz>cb[b+6])continue
    const bcx=(bx0+bx1)*.5,bcy=(by0+by1)*.5,bcz=(bz0+bz1)*.5
    const bdx=(bx1-bx0)*.5,bdy=(by1-by0)*.5,bdz=(bz1-bz0)*.5
    const bw=m8*bcx+m9*bcy+m10*bcz+m11,bdw=Math.abs(m8)*bdx+Math.abs(m9)*bdy+Math.abs(m10)*bdz
    if(bw+bdw<near)continue
    const bxx=m0*bcx+m1*bcy+m2*bcz+m3,bdx2=Math.abs(m0)*bdx+Math.abs(m1)*bdy+Math.abs(m2)*bdz
    if(bxx-bdx2>bw+bdw||bxx+bdx2<-(bw+bdw))continue
    const byy=m4*bcx+m5*bcy+m6*bcz+m7,bdy2=Math.abs(m4)*bdx+Math.abs(m5)*bdy+Math.abs(m6)*bdz
    if(byy-bdy2>bw+bdw||byy+bdy2<-(bw+bdw))continue
    this.scanRange(start,end,x,y,z,clipY,clipX)
   }
  }
  if(this.largeStart<f.length)this.scanRange(this.largeStart,f.length,x,y,z,clipY,clipX)
 }
 private scanRange(start:number,end:number,x:number,y:number,z:number,clipY:number,clipX:number){
  const f=this.faces,t=this.xyw,m=this.m
  for(let i=start;i<end;i+=8){
   const a=Math.max(clipX,f[i]),b=Math.max(clipY,f[i+1]),c=f[i+2]
   const d=f[i+3],g=f[i+4],h=f[i+5]
   if(a>d||b>g)continue
   const dx=Math.max(0,a-x,x-d),dy=Math.max(0,b-y,y-g),dz=Math.max(0,c-z,z-h)
   if(dx*dx+dy*dy+dz*dz>f[i+7])continue
   const axis=f[i+6],u=axis===0?1:0,v=axis===2?1:2
   const du=axis===0?g-b:d-a,dv=axis===2?g-b:h-c
   const w=a*m[8]+b*m[9]+c*m[10]+m[11],wu=m[u+8]*du,wv=m[v+8]*dv
   if(w+Math.max(0,wu)+Math.max(0,wv)<near)continue
   const xx=a*m[0]+b*m[1]+c*m[2]+m[3],xu=m[u]*du,xv=m[v]*dv
   if(xx-w+Math.min(0,xu-wu)+Math.min(0,xv-wv)>0||xx+w+Math.max(0,xu+wu)+Math.max(0,xv+wv)<0)continue
   const yy=a*m[4]+b*m[5]+c*m[6]+m[7],yu=m[u+4]*du,yv=m[v+4]*dv
   if(yy-w+Math.min(0,yu-wu)+Math.min(0,yv-wv)>0||yy+w+Math.max(0,yu+wu)+Math.max(0,yv+wv)<0)continue
   t[0]=xx;t[1]=yy;t[2]=w
   t[3]=xx+xu;t[4]=yy+yu;t[5]=w+wu
   t[6]=xx+xu+xv;t[7]=yy+yu+yv;t[8]=w+wu+wv
   t[9]=xx+xv;t[10]=yy+yv;t[11]=w+wv
   this.paint()
  }
 }
 private paint(){
  const q=this.poly,t=this.xyw
  let n=0
  for(let j=0,k=9;j<12;k=j,j+=3){
   const a=t[k+2],b=t[j+2]
   if((a<near)!==(b<near)){
    const s=(near-a)/(b-a)
    q[n++]=(1+(t[k]+s*(t[j]-t[k]))/near)*width*.5
    q[n++]=(1+(t[k+1]+s*(t[j+1]-t[k+1]))/near)*height*.5
    q[n++]=1/near
   }
   if(b>=near){
    q[n++]=(1+t[j]/b)*width*.5;q[n++]=(1+t[j+1]/b)*height*.5;q[n++]=1/b
   }
  }
  const l=this.left,r=this.right,zl=this.zl,zr=this.zr,z=this.depth
  let min=height,max=0
  for(let j=0,k=n-3;j<n;k=j,j+=3){
   const y0=q[k+1],y1=q[j+1]
   const first=Math.max(0,Math.ceil(Math.min(y0,y1)-.5)),end=Math.min(height,Math.ceil(Math.max(y0,y1)-.5))
   if(first>=end)continue
   const mx=(q[j]-q[k])/(y1-y0),mz=(q[j+2]-q[k+2])/(y1-y0)
   let x=q[k]+(first+.5-y0)*mx,d=q[k+2]+(first+.5-y0)*mz
   for(let i=first;i<end;i++,x+=mx,d+=mz){
    if(i<min||i>=max){l[i]=r[i]=x;zl[i]=zr[i]=d}
    else if(x<l[i]){l[i]=x;zl[i]=d}
    else if(x>r[i]){r[i]=x;zr[i]=d}
   }
   min=Math.min(min,first);max=Math.max(max,end)
  }
  for(let y=min;y<max;y++){
   const start=Math.max(0,Math.ceil(l[y]-.5)),end=Math.min(width,Math.ceil(r[y]-.5))
   if(start>=end)continue
   const step=(zr[y]-zl[y])/(r[y]-l[y])
   let d=zl[y]+step*(start+.5-l[y])
   for(let i=y*width+start,j=y*width+end;i<j;i++,d+=step)if(z[i]<d)z[i]=d
  }
 }
 box(b:Box3){
  const a=b.min,t=b.max
  return this.hidden((a.x+t.x)*.5,(a.y+t.y)*.5,(a.z+t.z)*.5,(t.x-a.x)*.5,(t.y-a.y)*.5,(t.z-a.z)*.5)
 }
 object(p:Vector3,h:Vector3){
  return this.hidden(p.x,p.y,p.z,h.x,h.y,h.z)
 }
 private hidden(x:number,y:number,z:number,dx:number,dy:number,dz:number){
  const m=this.m
  const w=m[8]*x+m[9]*y+m[10]*z+m[11],dw=Math.abs(m[8])*dx+Math.abs(m[9])*dy+Math.abs(m[10])*dz
  if(w-dw<.8)return false
  const X=m[0]*x+m[1]*y+m[2]*z+m[3],Y=m[4]*x+m[5]*y+m[6]*z+m[7]
  const a=Math.abs(m[0])*dx+Math.abs(m[1])*dy+Math.abs(m[2])*dz,b=Math.abs(m[4])*dx+Math.abs(m[5])*dy+Math.abs(m[6])*dz
  // 在投影外多留一圈像素和深度余量，近处和门框边缘宁可多画。
  const x0=Math.max(0,Math.floor(width*.5*(1+(X-a)/(X<a?w-dw:w+dw))-.75))
  const x1=Math.min(width,Math.ceil(width*.5*(1+(X+a)/(X>-a?w-dw:w+dw))+.75))
  const y0=Math.max(0,Math.floor(height*.5*(1+(Y-b)/(Y<b?w-dw:w+dw))-.75))
  const y1=Math.min(height,Math.ceil(height*.5*(1+(Y+b)/(Y>-b?w-dw:w+dw))+.75))
  if(x1<=x0||y1<=y0)return true
  const cutoff=1/(w-dw-.065),d=this.depth
  if(d[((y0+y1)>>1)*width+((x0+x1)>>1)]<cutoff)return false
  for(let y=y0;y<y1;y++)for(let i=y*width+x0,j=y*width+x1;i<j;i++)if(d[i]<cutoff)return false
  return true
 }
}
