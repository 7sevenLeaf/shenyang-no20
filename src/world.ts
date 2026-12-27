import * as T from 'three'
import {groves,distant,type Grove} from './groves'
import {Occlusion} from './occlusion'
import {vertex,depthVertex,fragment} from './shader'
type Entry=[number,string,string,number,boolean,number[][],number]
type Model={
 geometry:number[][], groves:Grove[], walls:number[][], draw:Entry[], sun:number[], volume:number[], maps:string[],
 materials:[string,...number[]][]
}
export async function unzip(name:string){
 const res=await fetch(name+'?v=6')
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
export function detectLowPower(coarse:boolean){
 if(coarse||/Android|Mobile|wv\b/i.test(navigator.userAgent))return true
 try{
  const c=document.createElement('canvas')
  const gl=c.getContext('webgl2',{powerPreference:'high-performance'})
  if(!gl)return false
  const dbg=gl.getExtension('WEBGL_debug_renderer_info')
  const name=dbg?String(gl.getParameter(dbg.UNMASKED_RENDERER_WEBGL)):''
  gl.getExtension('WEBGL_lose_context')?.loseContext()
  return /610M|Radeon\(TM\) Graphics|Intel\(R\) (?:UHD|HD|Iris)|Mali|Adreno|PowerVR|SwiftShader|llvmpipe|Microsoft Basic/i.test(name)
 }catch{return false}
}
const useNormals=new Set([0,1,5,7,8,9,10,11,12,14,15])
async function surfaceMap(count:number,normal:boolean,side:number,aniso:number){
 const pixels=new Uint8Array(side*side*4*count)
 const c=document.createElement('canvas');c.width=c.height=side
 const g=c.getContext('2d',{willReadFrequently:true})!
 for(let first=0;first<count;first+=4){
  await Promise.all(Array.from({length:Math.min(4,count-first)},async(_,j)=>{
   const i=first+j
   if(normal&&!useNormals.has(i)){g.fillStyle='#8080ff';g.fillRect(0,0,side,side)}
   else{
    const img=new Image();img.src='maps/'+i+(normal?'n':'')+'.webp?v=6'
    await img.decode()
    g.clearRect(0,0,side,side);g.setTransform(1,0,0,-1,0,side);g.drawImage(img,0,0,side,side);g.resetTransform()
   }
   pixels.set(g.getImageData(0,0,side,side).data,i*side*side*4)
  }))
 }
 const tex=new T.DataArrayTexture(pixels,side,side,count)
 tex.wrapS=tex.wrapT=T.RepeatWrapping;tex.generateMipmaps=true
 tex.minFilter=T.LinearMipmapLinearFilter;tex.magFilter=T.LinearFilter;tex.anisotropy=aniso;tex.needsUpdate=true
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
 const [data,tex]=await Promise.all([fetch('maps/floor.json?v=6'),new T.TextureLoader().loadAsync('maps/floor.webp?v=6')])
 const atlas:FloorImage=await data.json()
 tex.flipY=false
 const ctx=document.createElement('canvas')
 ctx.width=atlas.size[0];ctx.height=atlas.size[1]
 const g=ctx.getContext('2d',{willReadFrequently:true})!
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
 const [{geos,info},{atlas,map},sky,shadow,volumeData,albedo,normal,prints,leaves]=await Promise.all([getScene(),floors(),
  new T.TextureLoader().loadAsync('maps/sky.webp?v=6'),unzip('sun.bin.gz'),unzip('light.bin.gz'),
  surfaceMap(18,false,small?384:768,small?2:4),surfaceMap(18,true,small?256:512,1),
  new T.TextureLoader().loadAsync('maps/18.webp?v=6'),new T.TextureLoader().loadAsync('maps/crowns.webp?v=6')])
 prints.anisotropy=small?4:8
 const outdoor=atlas.offsets.find(t=>t[3]===3)!,entry=atlas.offsets.find(t=>t[3]===4)!
 const coord=(t:number[])=>new T.Vector4(t[0],t[1],1/t[8],0),rect=(t:number[])=>new T.Vector4(t[4],t[5],t[6],t[7])
 const mirrorX=43.3655
 const uniforms={
  materials:{value:materialTable(info)},prints:{value:prints},
  outsideBase:{value:coord(outdoor)},outsideRect:{value:rect(outdoor)},
  entryBase:{value:coord(entry)},entryRect:{value:rect(entry)},
  wall:{value:null as T.Texture|null},wallX:{value:mirrorX},wallPass:{value:0},
  floorMap:{value:map},floorBase:{value:new T.Vector4()},floorRect:{value:new T.Vector4()},
  reflected:{value:null as T.Texture|null},viewSize:{value:new T.Vector2()},mirrorPass:{value:0},reflectFade:{value:1},
  sunBasis:{value:new T.Matrix3().fromArray(info.sun)},
  sunCenter:{value:new T.Vector3().fromArray(info.sun,9)},
  shadowSize:{value:info.sun[12]},extent:{value:info.sun[13]},
  volumeOrigin:{value:new T.Vector3().fromArray(info.volume,3)},
  volumeSpan:{value:new T.Vector3().fromArray(info.volume).multiplyScalar(info.volume[6])},
  shade:{value:null as T.DataTexture|null},volume:{value:null as T.Data3DTexture|null},
  sky:{value:null as T.Texture|null},rangeFog:{value:0},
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

 }
 sky.colorSpace=T.SRGBColorSpace;sky.wrapS=T.RepeatWrapping
 uniforms.sky.value=sky
 const scene=new T.Scene(),mats:T.RawShaderMaterial[]=[]
 const orbitBg={value:0}
 const horizon=new T.Mesh(new T.PlaneGeometry(2,2),new T.RawShaderMaterial({
  uniforms:{sky:uniforms.sky,orbitBg},glslVersion:T.GLSL3,depthWrite:false,depthFunc:T.LessEqualDepth,
  vertexShader:`precision highp float;
  uniform mat4 viewMatrix,projectionMatrix;
  in vec3 position;
  out vec3 ray;
  out vec2 screen;
  void main(){
   gl_Position=vec4(position.xy,1.,1.);
   screen=position.xy;
   ray=vec3(position.x/projectionMatrix[0][0],position.y/projectionMatrix[1][1],-1.)*mat3(viewMatrix);
  }`,
  fragmentShader:`precision highp float;
  in vec3 ray;
  in vec2 screen;
  uniform sampler2D sky;
  uniform float orbitBg;
  out vec4 color;
  void main(){
   if(orbitBg>.5){
    float d=clamp(length((screen-vec2(0.,.2))*vec2(.85,1.1)),0.,1.);
    color=vec4(mix(vec3(1.,1.,.984),vec3(.875,.906,.886),d),1.);
    return;
   }
   vec3 v=normalize(ray);
   vec2 uv=vec2(.5+.159154943*atan(v.z,v.x),.5+.318309886*asin(clamp(v.y,-1.,1.)));
   vec3 c=texture(sky,uv).rgb;
   color=vec4(mix(12.92*c,1.055*pow(c,vec3(1./2.4))-.055,step(vec3(.0031308),c)),1.);
  }`
 }))
 horizon.frustumCulled=false;horizon.renderOrder=5;scene.add(horizon)
 const makeMat=(defines:Record<string,number>,transparent=false)=>{
  const m=new T.RawShaderMaterial({uniforms,glslVersion:T.GLSL3,vertexShader:vertex,fragmentShader:fragment,
   defines,side:T.DoubleSide,transparent,depthWrite:!transparent})
  m.forceSinglePass=true;return m
 }
 for(let j=0;j<5;j++){
  const defines:Record<string,number>={}
  if((j&1)||j===4)defines.INSTANCED=1
  if(j===4)defines.FOLIAGE=1
  if(j&2)defines.GLASS=1
  mats.push(makeMat(defines,!!(j&2)))
 }
 // 只有楼板与镜墙等静态结构会采样反射贴图，家具与灯具始终走精简着色器。
 const reflectMat=makeMat({REFLECT:1})
 const mirrorMats=[makeMat({MIRROR:1}),makeMat({INSTANCED:1,MIRROR:1})]

 type Inst={o:T.InstancedMesh,plant:number,centers:T.Vector3[],sizes:T.Vector3[],ids:Int32Array,xs:T.Matrix4[],radius:number,dist:number,region:string,kind:string,fixed:boolean,groupBox:T.Box3,groupCenter:T.Vector3,groupRadius:number}
 // 楼板、墙体与细部保留各自的可见性，实体和玻璃各合为一次批量绘制。
 const dynamic:Inst[]=[],staticItems:{batch:T.BatchedMesh,id:number,bound:T.Sphere,box:T.Box3,dist:number,region:string}[]=[]
 for(const glass of [false,true]){
  const rows=info.draw.filter(v=>v[2]==='structure'&&v[4]===glass)
  if(!rows.length)continue
  const count=(offset:number)=>rows.reduce((n,row)=>n+info.geometry[row[0]][offset],0)
  const batch=new T.BatchedMesh(rows.length,count(1),count(2),mats[glass?2:0])
  batch.frustumCulled=batch.perObjectFrustumCulled=false
  for(const [index,region,,dist] of rows){
   const geo=geos[index],id=batch.addInstance(batch.addGeometry(geo))
   staticItems.push({batch,id,bound:geo.boundingSphere!,box:geo.boundingBox!,dist,region})
  }
  scene.add(batch)
 }
 const plants=groves(info.groves,leaves)
 scene.add(plants.mesh)
 for(const [index,region,kind,distance,glass,transforms,plant] of info.draw){
  if(kind==='structure')continue
  const geo=geos[index],m=mats[glass?3:plant>=0?4:1]
  const o=new T.InstancedMesh(geo,m,transforms.length)
  if(plant>=0)o.renderOrder=2
  o.frustumCulled=false
  const centers:T.Vector3[]=[],sizes:T.Vector3[]=[],xs:T.Matrix4[]=[],ids=new Int32Array(transforms.length).fill(-1)
  const groupBox=new T.Box3()
  let radius=0
  for(let j=0;j<transforms.length;j++){
   const [x,y,z,a,b,c,d,e,f,g,h,i]=transforms[j]
   const matrix=new T.Matrix4().set(a,b,c,x,d,e,f,y,g,h,i,z,0,0,0,1)
   const bounds=geo.boundingBox!.clone().applyMatrix4(matrix)
   groupBox.union(bounds)
   centers.push(bounds.getCenter(new T.Vector3()));sizes.push(bounds.getSize(new T.Vector3()).multiplyScalar(.5));xs.push(matrix)
   radius=Math.max(radius,geo.boundingSphere!.radius*matrix.getMaxScaleOnAxis())
  }
  const groupCenter=groupBox.getCenter(new T.Vector3())
  const groupRadius=groupBox.getSize(new T.Vector3()).length()*.5
  const fixed=plant<0&&(transforms.length===1||(transforms.length<=12&&groupRadius<4.5))
  o.instanceMatrix.setUsage(fixed?T.StaticDrawUsage:T.DynamicDrawUsage)
  if(fixed){
   for(let j=0;j<transforms.length;j++)o.setMatrixAt(j,xs[j])
   o.count=transforms.length;o.instanceMatrix.needsUpdate=true
  }
  scene.add(o);dynamic.push({o,plant,centers,sizes,ids,xs,radius,dist:distance,region,kind,fixed,groupBox,groupCenter,groupRadius})
 }
 scene.matrixWorldAutoUpdate=false
 const occlusion=new Occlusion(info.walls)
 const frustum=new T.Frustum(),vp=new T.Matrix4(),sphere=new T.Sphere()
 let floorY=0,indoors=false,fast=false,reflectBlend=1,exposureScale=1,highDetail=false
 function update(cam:T.PerspectiveCamera,orbit:boolean,mirror=false){
  const p=cam.position
  const library=p.z>151&&p.x>-37.5&&p.x<12&&floorY<5
  const tall=p.z>28&&p.z<70&&(Math.abs(p.x)<10||p.x>42&&p.x<55.3)||p.x>11.9&&p.z>150
  const hi=library?8.62:tall?12.85:floorY+4.64
  const lo=library?.21:floorY-.31
  cam.updateMatrixWorld();frustum.setFromProjectionMatrix(vp.multiplyMatrices(cam.projectionMatrix,cam.matrixWorldInverse))
  const cull=!orbit
  if(cull)occlusion.prepare(cam,uniforms.mirrorPass.value<0?floorY+.026:-Infinity,uniforms.wallPass.value<0?mirrorX+.008:-Infinity)
  uniforms.rangeFog.value=orbit?0:.84
  orbitBg.value=orbit?1:0
  horizon.visible=true
  uniforms.exposure.value=(orbit?.78:.79)*exposureScale
  const compact=(small&&!highDetail)||fast
  for(const {batch,id,bound,box,dist,region} of staticItems){
   const max=mirror?Math.min(dist,uniforms.wallPass.value<0?30:22):dist
   const show=(!(orbit||mirror)||region!=='10')&&
    p.distanceToSquared(bound.center)<(max+bound.radius)**2&&
    (!mirror||((uniforms.wallPass.value!==0||box.max.y>floorY+.022)&&box.min.y<=hi+1))&&
    frustum.intersectsBox(box)&&(!cull||!occlusion.box(box))
   batch.setVisibleAt(id,show)
  }
  plants.update(p,frustum,occlusion,orbit,mirror,compact)
  for(const item of dynamic){
   const {o,plant,centers,sizes,ids,xs,radius,dist,region,kind,fixed,groupBox,groupCenter,groupRadius}=item
   if((orbit||mirror)&&region==='10'){o.visible=false;continue}
   const furniture=kind==='detail'||kind==='ceiling'||kind==='字'&&region!=='04'&&region!=='02'
   if((mirror&&(kind==='tree'||kind==='字'&&uniforms.wallPass.value===0||dist<=11||(uniforms.mirrorPass.value<0&&kind==='detail'&&dist<20)))||(orbit&&furniture&&p.y>42)){
    o.visible=false;continue
   }
   let range=dist
   if(compact&&plant<0){
    if(kind==='detail'&&dist<80)range*=.68
    else if(dist<80&&kind!=='字')range*=.82
    else if(kind==='字'&&dist<40)range*=.75
   }
   if(plant>=0)range=Math.min(range,compact?18:26)
   if(mirror)range=Math.min(range,uniforms.wallPass.value<0?32:20)
   const gmax=range+groupRadius
   if(p.distanceToSquared(groupCenter)>gmax*gmax||!frustum.intersectsBox(groupBox)){o.visible=false;continue}
   if(fixed){
    if(indoors&&furniture&&(groupBox.max.y<lo-1.2||groupBox.min.y>hi)){o.visible=false;continue}
    o.visible=!cull||!occlusion.box(groupBox)
    continue
   }
   const max=range+radius,max2=max*max
   let count=0,first=Infinity,last=-1
   for(let j=0;j<centers.length;j++){
    const center=centers[j]
    if(indoors&&furniture&&(center.y<lo-1.2||center.y>hi))continue
    if(p.distanceToSquared(center)>max2)continue
    if(plant>=0&&distant(plant,xs[j].elements[12],xs[j].elements[14],p,compact))continue
    if(!frustum.intersectsSphere(sphere.set(center,radius)))continue
    if(cull&&occlusion.object(center,sizes[j]))continue
    if(ids[count]!==j){
     ids[count]=j;o.setMatrixAt(count,xs[j]);first=Math.min(first,count);last=count
    }
    count++
   }
   o.count=count;o.visible=count>0
   if(last>=0){o.instanceMatrix.clearUpdateRanges();o.instanceMatrix.addUpdateRange(first*16,(last-first+1)*16);o.instanceMatrix.needsUpdate=true}
  }
 }
 uniforms.albedos.value=albedo;uniforms.normals.value=normal
 // 先用极简顶点着色器写深度，减少室内外桌椅与墙体叠加时的无效片元计算。
 const [depth,depthInstanced]=mats.slice(0,2).map(m=>new T.RawShaderMaterial({
  glslVersion:T.GLSL3,side:T.DoubleSide,colorWrite:false,
  vertexShader:depthVertex,defines:m.defines,
  fragmentShader:`precision highp float;out vec4 color;void main(){color=vec4(0.);}`
 }))
 const solid=staticItems.find(item=>!(item.batch.material as T.Material).transparent)!.batch
 const opaque=dynamic.filter(({o})=>o.material===mats[1])
 solid.layers.enable(1)
 for(const {o} of opaque)o.layers.enable(1)
 function setOpaqueMaterial(staticMat:T.Material,instMat:T.Material){
  solid.material=staticMat
  for(const {o} of opaque)o.material=instMat
 }
 const mirrorCamera=new T.PerspectiveCamera()
 const planeInView=new T.Plane(),clip=new T.Vector4(),corner=new T.Vector4()
 // 把反射平面当作虚拟相机的近裁面，避免为地板背后的房间逐像素计算材质。
 function clipMirror(x:number,y:number,d:number){
  mirrorCamera.updateMatrixWorld()
  planeInView.setComponents(x,y,0,-d).applyMatrix4(mirrorCamera.matrixWorldInverse)
  const n=planeInView.normal,e=mirrorCamera.projectionMatrix.elements
  clip.set(n.x,n.y,n.z,planeInView.constant)
  corner.set(Math.sign(n.x)/e[0],Math.sign(n.y)/e[5],-1,(1+e[10])/e[14])
  const dot=clip.dot(corner)
  if(dot<=0)return false
  clip.multiplyScalar(2/dot)
  e[2]=clip.x;e[6]=clip.y;e[10]=clip.z+1;e[14]=clip.w
  return true
 }
 const mirrorWall=new T.Box3(new T.Vector3(mirrorX-.055,1.19,40.515),new T.Vector3(mirrorX,3.81,68.124))
 const mirrorTarget=new T.WebGLRenderTarget(256,144,{minFilter:T.LinearMipmapLinearFilter,generateMipmaps:true})
 const wallTarget=new T.WebGLRenderTarget(512,288)
 function render(r:T.WebGLRenderer,cam:T.PerspectiveCamera,orbit:boolean,height:number,lightweight:boolean,brightness=1,high=false){
  const {x,z}=cam.position
  fast=lightweight;floorY=height;exposureScale=brightness;highDetail=high
  indoors=!orbit&&height>.197&&z>.41&&(z<62.99||z>151.65||x>57.24||x>=42.85&&z<68.95)
  let plane:number[]|undefined
  if(!orbit&&height>.204){
   plane=atlas.offsets.find(([a,b,h,zone,u,v,w,d,unit])=>zone<3&&Math.abs(height-h)<.067&&x>=a&&x<=a+w*unit&&z>=b&&z<=b+d*unit)
  }
  uniforms.mirrorPass.value=0;uniforms.reflected.value=null
  uniforms.wallPass.value=0;uniforms.wall.value=null
  const allowReflect=(!small||highDetail)&&!fast
  const wantFloor=!!plane&&allowReflect&&cam.rotation.x<.45&&cam.position.y>plane[2]+.19
  reflectBlend+=((wantFloor?1:0)-reflectBlend)*(wantFloor?.25:.18)
  if(reflectBlend<.02)reflectBlend=0
  else if(reflectBlend>.98)reflectBlend=1
  if(plane){
   const [a,b,h,,u,v,w,d,unit]=plane
   uniforms.floorBase.value.set(a,b,h,1/unit)
   uniforms.floorRect.value.set(u,v,w,d)
   if(wantFloor||((!small||highDetail)&&reflectBlend>0&&cam.rotation.x<.45&&cam.position.y>h+.19)){
    const size=r.getDrawingBufferSize(uniforms.viewSize.value)
    const ratio=Math.min(.36,256/Math.max(size.x,size.y))
    mirrorTarget.setSize(Math.max(64,Math.ceil(size.x*ratio)),Math.max(64,Math.ceil(size.y*ratio)))
    mirrorCamera.copy(cam)
    mirrorCamera.position.y=2*h-cam.position.y
    mirrorCamera.rotation.x=-cam.rotation.x
    if(clipMirror(0,1,h+.026)){
     uniforms.mirrorPass.value=-1
     update(mirrorCamera,false,true)
     setOpaqueMaterial(mirrorMats[0],mirrorMats[1])
     r.setRenderTarget(mirrorTarget)
     r.render(scene,mirrorCamera)
     r.setRenderTarget(null)
     uniforms.mirrorPass.value=1;uniforms.reflected.value=mirrorTarget.texture;uniforms.reflectFade.value=reflectBlend
    }
   }
  }else uniforms.floorBase.value.set(0,0,-50,0)
  if(!orbit&&x>mirrorX&&x<55.2&&z>40.39&&z<69.04&&height>.5){
   // 乒乓球馆的镜墙独立于地板，朝镜面翻转位置与偏航角。
   cam.updateMatrixWorld()
   frustum.setFromProjectionMatrix(vp.multiplyMatrices(cam.projectionMatrix,cam.matrixWorldInverse))
   if(frustum.intersectsBox(mirrorWall)){
    const size=r.getDrawingBufferSize(uniforms.viewSize.value)
    const ratio=Math.min(.75,((small&&!highDetail)||fast?512:768)/Math.max(size.x,size.y))
    wallTarget.setSize(Math.max(64,Math.ceil(size.x*ratio)),Math.max(64,Math.ceil(size.y*ratio)))
    mirrorCamera.copy(cam)
    mirrorCamera.position.x=2*mirrorX-x
    mirrorCamera.rotation.y=-cam.rotation.y
    if(clipMirror(1,0,mirrorX+.008)){
     uniforms.wallPass.value=-1
     update(mirrorCamera,false,true)
     setOpaqueMaterial(mats[0],mats[1])
     r.setRenderTarget(wallTarget)
     r.render(scene,mirrorCamera)
     r.setRenderTarget(null)
     uniforms.wallPass.value=1;uniforms.wall.value=wallTarget.texture
    }
   }
  }
  const hasReflect=uniforms.mirrorPass.value>0||uniforms.wallPass.value>0
  const mainStatic=hasReflect?reflectMat:mats[0]
  const mainInst=mats[1]
  update(cam,orbit)
  if(!orbit){
   const mask=cam.layers.mask
   cam.layers.set(1);setOpaqueMaterial(depth,depthInstanced)
   r.render(scene,cam)
   cam.layers.mask=mask;setOpaqueMaterial(mainStatic,mainInst)
   mainStatic.depthWrite=mainInst.depthWrite=false
   r.autoClear=false
   r.render(scene,cam)
   r.autoClear=true
   mainStatic.depthWrite=mainInst.depthWrite=true
  }else{
   setOpaqueMaterial(mats[0],mats[1])
   r.render(scene,cam)
  }
 }
 async function prepare(r:T.WebGLRenderer,cam:T.PerspectiveCamera){
  // 首次进入时完成全部着色器变体编译、纹理上传与反射目标预分配，避免走动中途卡顿。
  for(const tex of [albedo,normal,prints,leaves,map,sky,uniforms.materials.value,uniforms.shade.value!,uniforms.volume.value!])r.initTexture(tex)
  const jobs:Promise<unknown>[]=[r.compileAsync(scene,cam)]
  setOpaqueMaterial(depth,depthInstanced)
  jobs.push(r.compileAsync(scene,cam))
  if(!small){
   setOpaqueMaterial(reflectMat,mats[1])
   jobs.push(r.compileAsync(scene,cam))
   setOpaqueMaterial(mirrorMats[0],mirrorMats[1])
   jobs.push(r.compileAsync(scene,cam))
  }
  await Promise.all(jobs)
  setOpaqueMaterial(mats[0],mats[1])
  // 预分配离屏反射目标，避免首次走进走廊或球馆时触发帧缓冲创建卡顿。
  const prev=r.getRenderTarget()
  if(!small){r.setRenderTarget(mirrorTarget);r.clear()}
  r.setRenderTarget(wallTarget);r.clear()
  r.setRenderTarget(prev)
 }
 return {render,prepare}
}
