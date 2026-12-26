import * as T from 'three'
import {vertex,fragment} from './shader'
type Entry=[number,string,string,number,boolean,number[][]]
type Model={
 geometry:number[][], draw:Entry[], sun:number[], volume:number[], maps:string[],
 materials:[string,...number[]][]
}
export async function unzip(name:string){
 const res=await fetch(name+'?v=5')
 if(!res.ok)throw Error('下载失败 '+res.status+' '+name)
 let buf=await res.arrayBuffer()
 if(new Uint8Array(buf)[0]===31)
  buf=await new Response(new Blob([buf]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer()
 return buf
}
export async function getScene(){
 const data=await unzip('campus.gz')
 const head=new Uint32Array(data,0,3)
 if(head[0]!==0x30325953||head[1]!==3)throw Error('模型版本发生变化')
 const info:Model=JSON.parse(new TextDecoder().decode(new Uint8Array(data,12,head[2])))
 const base=12+head[2]
 function read(row:number[]){
  const [off,n,count,x,y,z,w,h,d]=row
  const g=new T.BufferGeometry()
  let ptr=base+off
  const advance=(n:number)=>{const pos=ptr;ptr+=n;ptr=(ptr+3)&~3;return pos}
  const pos=new Uint16Array(data,advance(n*6),n*3)
  const coords=new Float32Array(n*3)
  for(let j=0;j<coords.length;j+=3){
   coords[j]=x+pos[j]*w/65535
   coords[j+1]=y+pos[j+1]*h/65535
   coords[j+2]=z+pos[j+2]*d/65535
  }
  g.setAttribute('position',new T.BufferAttribute(coords,3))
  g.setAttribute('normal',new T.BufferAttribute(new Int8Array(data,advance(n*3),n*3),3,true))
  g.setAttribute('matId',new T.BufferAttribute(new Uint8Array(data,advance(n),n),1))
  g.setAttribute('ambient',new T.BufferAttribute(new Uint8Array(data,advance(n),n),1,true))
  const uv=new Int16Array(data,advance(n*4),n*2)
  g.setAttribute('uv',new T.BufferAttribute(Float32Array.from(uv,i=>i/256),2))
  g.setIndex(new T.BufferAttribute(n<65536?new Uint16Array(data,ptr,count):new Uint32Array(data,ptr,count),1))
  g.computeBoundingBox();g.computeBoundingSphere()
  return g
 }
 return {info,geos:info.geometry.map(read)}
}
const useNormals=new Set([0,1,5,7,8,9,10,11,12,14,15])
async function surfaceMap(count:number,normal:boolean,side:number){
 const pixels=new Uint8Array(side*side*4*count)
 const c=document.createElement('canvas');c.width=c.height=side
 const g=c.getContext('2d',{willReadFrequently:true})!
 for(let first=0;first<count;first+=4){
  await Promise.all(Array.from({length:Math.min(4,count-first)},async(_,j)=>{
   const i=first+j
   if(normal&&!useNormals.has(i)){g.fillStyle='#8080ff';g.fillRect(0,0,side,side)}
   else{
    const img=new Image();img.src='maps/'+i+(normal?'n':'')+'.webp?v=5'
    await img.decode()
    g.clearRect(0,0,side,side);g.setTransform(1,0,0,-1,0,side);g.drawImage(img,0,0,side,side);g.resetTransform()
   }
   pixels.set(g.getImageData(0,0,side,side).data,i*side*side*4)
  }))
 }
 const tex=new T.DataArrayTexture(pixels,side,side,count)
 tex.wrapS=tex.wrapT=T.RepeatWrapping;tex.generateMipmaps=true
 tex.minFilter=T.LinearMipmapLinearFilter;tex.magFilter=T.LinearFilter;tex.anisotropy=4;tex.needsUpdate=true
 return tex
}
function materialTable(info:Model){
 const vals=new Float32Array(info.materials.length*12)
 info.materials.forEach(([name,r,g,b,rough,metal,emit,glass,layer,n,x,y,z],i)=>{
  vals.set([r,g,b,rough,metal,emit,glass,layer,x,y,z,useNormals.has(layer)?n:0],i*12)
 })
 const tex=new T.DataTexture(vals,3,info.materials.length,T.RGBAFormat,T.FloatType)
 tex.needsUpdate=true;return tex
}
type FloorImage={size:[number,number],offsets:number[][]}
async function floors(){
 const [data,tex]=await Promise.all([fetch('maps/floor.json?v=5'),new T.TextureLoader().loadAsync('maps/floor.webp?v=5.1')])
 const atlas:FloorImage=await data.json()
 tex.flipY=false
 const ctx=document.createElement('canvas')
 ctx.width=atlas.size[0];ctx.height=atlas.size[1]
 const g=ctx.getContext('2d')!
 g.drawImage(tex.image,0,0)
 const mono=new Uint8Array(ctx.width*ctx.height)
 for(let y=0;y<ctx.height;y+=256){
  const rgba=g.getImageData(0,y,ctx.width,Math.min(256,ctx.height-y)).data
  for(let p=0;p<rgba.length;p+=4)mono[y*ctx.width+p/4]=rgba[p]
 }
 const map=new T.DataTexture(mono,ctx.width,ctx.height,T.RedFormat)
 map.magFilter=T.LinearFilter;map.minFilter=T.LinearMipmapLinearFilter;map.generateMipmaps=true;map.needsUpdate=true
 ctx.width=ctx.height=1;tex.dispose()
 return {atlas,map}
}
export async function worldModel(small:boolean){
 const [{geos,info},{atlas,map},sky,shadow,volumeData,albedo,normal]=await Promise.all([getScene(),floors(),
  new T.TextureLoader().loadAsync('maps/sky.webp?v=5'),unzip('sun.bin.gz'),unzip('light.bin.gz'),
  surfaceMap(18,false,small?384:768),surfaceMap(18,true,small?256:512)])
 const outdoor=atlas.offsets.find(t=>t[3]===3)!,entry=atlas.offsets.find(t=>t[3]===4)!
 const coord=(t:number[])=>new T.Vector4(t[0],t[1],1/t[8],0),rect=(t:number[])=>new T.Vector4(t[4],t[5],t[6],t[7])
 const mirrorX=43.3655
 const uniforms={
  materials:{value:materialTable(info)},
  outsideBase:{value:coord(outdoor)},outsideRect:{value:rect(outdoor)},
  entryBase:{value:coord(entry)},entryRect:{value:rect(entry)},
  wall:{value:null as T.Texture|null},wallX:{value:mirrorX},wallPass:{value:0},
  floorMap:{value:map},floorBase:{value:new T.Vector4()},floorRect:{value:new T.Vector4()},
  reflected:{value:null as T.Texture|null},viewSize:{value:new T.Vector2()},mirrorPass:{value:0},
  sunBasis:{value:new T.Matrix3().fromArray(info.sun)},
  sunCenter:{value:new T.Vector3().fromArray(info.sun,9)},
  shadowSize:{value:info.sun[12]},extent:{value:info.sun[13]},
  volumeOrigin:{value:new T.Vector3().fromArray(info.volume,3)},
  volumeSpan:{value:new T.Vector3().fromArray(info.volume).multiplyScalar(info.volume[6])},
  shade:{value:null as T.DataTexture|null},volume:{value:null as T.Data3DTexture|null},
  sky:{value:null as T.Texture|null},mapped:{value:0},baked:{value:0},rangeFog:{value:0},
  albedos:{value:null as T.DataArrayTexture|null},normals:{value:null as T.DataArrayTexture|null},exposure:{value:.69}
 }

 {
  const a=shadow,b=volumeData
  const count=info.sun[12],heights=new Uint16Array(a)
  for(let j=0;j<count;j++)for(let i=1;i<count;i++){const k=j*count+i;heights[k]+=heights[k-1]}
  const sunTex=new T.DataTexture(heights,count,count,T.RedIntegerFormat,T.UnsignedShortType)
  sunTex.internalFormat='R16UI';sunTex.needsUpdate=true;uniforms.shade.value=sunTex
  const [x,y,z]=info.volume
  const volume=new T.Data3DTexture(new Uint8Array(b),x,y,z)
  volume.format=T.RGFormat;volume.magFilter=volume.minFilter=T.LinearFilter;volume.needsUpdate=true
  uniforms.volume.value=volume
  uniforms.baked.value=1
 }
 sky.colorSpace=T.SRGBColorSpace;sky.wrapS=T.RepeatWrapping
 sky.mapping=T.EquirectangularReflectionMapping;uniforms.sky.value=sky
 const scene=new T.Scene(),mats:T.RawShaderMaterial[]=[]
 for(let j=0;j<4;j++){
  const defines:Record<string,number>={}
  if(j&1)defines.INSTANCED=1
  if(j&2)defines.GLASS=1
  const m=new T.RawShaderMaterial({uniforms,glslVersion:T.GLSL3,vertexShader:vertex,fragmentShader:fragment,
   defines,side:T.DoubleSide,transparent:!!(j&2),depthWrite:!(j&2)})
  m.forceSinglePass=true;mats.push(m)
 }
 type Inst={o:T.InstancedMesh,centers:T.Vector3[],xs:T.Matrix4[],radius:number,dist:number,region:string,kind:string}
 const dynamic:Inst[]=[],staticItems:{o:T.Mesh,dist:number,region:string}[]=[]
 for(const [index,region,kind,distance,glass,transforms] of info.draw){
  const geo=geos[index],inst=kind!=='structure'
  const m=mats[(glass?2:0)+(inst?1:0)]
  if(!inst){
   const o=new T.Mesh(geo,m)
   scene.add(o);staticItems.push({o,dist:distance,region});continue
  }
  const o=new T.InstancedMesh(geo,m,transforms.length)
  o.frustumCulled=false;o.instanceMatrix.setUsage(T.DynamicDrawUsage)
  const centers:T.Vector3[]=[],xs:T.Matrix4[]=[]
  let radius=0
  for(const tr of transforms){
   const [x,y,z,a,b,c,d,e,f,g,h,i]=tr
   const matrix=new T.Matrix4().set(a,b,c,x,d,e,f,y,g,h,i,z,0,0,0,1)
   centers.push(geo.boundingSphere!.center.clone().applyMatrix4(matrix));xs.push(matrix)
   radius=Math.max(radius,geo.boundingSphere!.radius*matrix.getMaxScaleOnAxis())
  }
  scene.add(o);dynamic.push({o,centers,xs,radius,dist:distance,region,kind})
 }
 const frustum=new T.Frustum(),vp=new T.Matrix4(),sphere=new T.Sphere()
 let floorY=0,indoors=false,fast=false
 function update(cam:T.PerspectiveCamera,orbit:boolean,mirror=false){
  const p=cam.position
  const library=p.z>151&&p.x>-37.5&&p.x<12&&floorY<5
  const tall=p.z>28&&p.z<70&&(Math.abs(p.x)<10||p.x>42&&p.x<55.3)||p.x>11.9&&p.z>150
  const hi=library?8.62:tall?12.85:floorY+4.64
  const lo=library?.21:floorY-.31
  cam.updateMatrixWorld();frustum.setFromProjectionMatrix(vp.multiplyMatrices(cam.projectionMatrix,cam.matrixWorldInverse))
  uniforms.rangeFog.value=orbit?0:.84
  scene.background=orbit?null:sky
  uniforms.exposure.value=orbit?.78:.79
  for(const {o,dist,region} of staticItems){
   if((orbit||mirror)&&region==='10'){o.visible=false;continue}
   const bound=o.geometry.boundingSphere!
   const max=mirror?Math.min(dist,26):dist
   o.visible=p.distanceToSquared(bound.center)<(max+bound.radius)**2
   if(o.visible){
    const box=o.geometry.boundingBox!
    if(mirror&&((uniforms.wallPass.value===0&&box.max.y<=floorY+.022)||box.min.y>hi+1))o.visible=false
    else if(!orbit&&(fast||indoors)&&!frustum.intersectsBox(box))o.visible=false
   }
  }
  for(const {o,centers,xs,radius,dist,region,kind} of dynamic){
   if((orbit||mirror)&&region==='10'){o.visible=false;continue}
   const furniture=kind==='detail'||kind==='ceiling'||kind==='字'&&region!=='04'&&region!=='02'
   if((mirror&&(kind==='tree'||kind==='字'&&uniforms.wallPass.value===0||dist<=11))||(orbit&&furniture&&p.y>42)){
    o.visible=false;continue
   }
   let range=dist
   if((fast||small)&&dist<80&&kind!=='字')range*=kind==='tree'?.65:.8
   if(kind==='tree'&&indoors)range=Math.min(range,fast?35:69)
   if(mirror)range=Math.min(range,uniforms.wallPass.value<0?34:24)
   const max=range+radius
   let count=0
   for(let j=0;j<centers.length;j++){
    const center=centers[j]
    if(indoors&&furniture&&(center.y<lo-1.2||center.y>hi))continue
    if(p.distanceToSquared(center)>max*max)continue
    if(!frustum.intersectsSphere(sphere.set(center,radius)))continue
    o.setMatrixAt(count++,xs[j])
   }
   o.count=count;o.visible=count>0
   if(count){o.instanceMatrix.clearUpdateRanges();o.instanceMatrix.addUpdateRange(0,count*16);o.instanceMatrix.needsUpdate=true}
  }
 }
 uniforms.albedos.value=albedo;uniforms.normals.value=normal;uniforms.mapped.value=1
 const mirrorCamera=new T.PerspectiveCamera()
 const mirrorTarget=new T.WebGLRenderTarget(1,1,{minFilter:T.LinearMipmapLinearFilter,generateMipmaps:true})
 const wallTarget=new T.WebGLRenderTarget(1,1)
 function render(r:T.WebGLRenderer,cam:T.PerspectiveCamera,orbit:boolean,height:number,lightweight:boolean){
  const {x,z}=cam.position
  fast=lightweight;floorY=height
  indoors=!orbit&&height>.197&&z>.41&&(z<62.99||z>151.65||x>57.24||x>=42.85&&z<68.95)
  let plane:number[]|undefined
  if(!orbit&&height>.204){
   plane=atlas.offsets.find(([a,b,h,zone,u,v,w,d,unit])=>zone<3&&Math.abs(height-h)<.067&&x>=a&&x<=a+w*unit&&z>=b&&z<=b+d*unit)
  }
  uniforms.mirrorPass.value=0;uniforms.reflected.value=null
  uniforms.wallPass.value=0;uniforms.wall.value=null
  if(plane){
   const [a,b,h,,u,v,w,d,unit]=plane
   uniforms.floorBase.value.set(a,b,h,1/unit)
   uniforms.floorRect.value.set(u,v,w,d)
   if(!small&&!fast&&cam.rotation.x<.45&&cam.position.y>h+.19){
    const size=r.getDrawingBufferSize(uniforms.viewSize.value)
    const ratio=Math.min(.5,476/Math.max(size.x,size.y))
    mirrorTarget.setSize(Math.ceil(size.x*ratio),Math.ceil(size.y*ratio))
    mirrorCamera.copy(cam)
    mirrorCamera.position.y=2*h-cam.position.y
    mirrorCamera.rotation.x=-cam.rotation.x
    uniforms.mirrorPass.value=-1
    update(mirrorCamera,false,true)
    r.setRenderTarget(mirrorTarget)
    r.render(scene,mirrorCamera)
    r.setRenderTarget(null)
    uniforms.mirrorPass.value=1;uniforms.reflected.value=mirrorTarget.texture
   }
  }else uniforms.floorBase.value.set(0,0,-50,0)
  if(!orbit&&x>mirrorX&&x<55.2&&z>40.39&&z<69.04&&height>.5){
   // 乒乓球馆的镜墙独立于地板，朝镜面翻转位置与偏航角。
   const size=r.getDrawingBufferSize(uniforms.viewSize.value)
   const ratio=Math.min(.75,(small||fast?336:820)/Math.max(size.x,size.y))
   wallTarget.setSize(Math.ceil(size.x*ratio),Math.ceil(size.y*ratio))
   mirrorCamera.copy(cam)
   mirrorCamera.position.x=2*mirrorX-x
   mirrorCamera.rotation.y=-cam.rotation.y
   uniforms.wallPass.value=-1
   update(mirrorCamera,false,true)
   r.setRenderTarget(wallTarget)
   r.render(scene,mirrorCamera)
   r.setRenderTarget(null)
   uniforms.wallPass.value=1;uniforms.wall.value=wallTarget.texture
  }
  update(cam,orbit);r.render(scene,cam)
 }
 return {render}
}
