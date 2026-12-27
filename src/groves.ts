import * as T from 'three'
import type {Occlusion} from './occlusion'

export type Grove=[number,number,number,string,number[][]]
// 不以镜头朝向切换精度，转头时同一棵树始终用同一组枝叶。
export function distant(row:number,x:number,z:number,eye:T.Vector3,compact=false){
 const radius=compact?(row===8?5.5:row===9?8.5:16):(row===8?7.8:row===9?12:25)
 return (x-eye.x)**2+(z-eye.z)**2>radius*radius
}

export function groves(rows:Grove[],texture:T.Texture){
 texture.premultiplyAlpha=true
 const material=new T.RawShaderMaterial({
  glslVersion:T.GLSL3,side:T.DoubleSide,
  uniforms:{leaves:{value:texture},fog:{value:0}},
  vertexShader:`
   precision highp float;
   in vec3 position;
   in vec2 uv;
   in mat4 instanceMatrix;
   uniform mat4 viewMatrix,projectionMatrix;
   uniform vec3 cameraPosition;
   out vec2 st;
   flat out vec4 tile;
   void main(){
    vec3 center=instanceMatrix[3].xyz;
    vec3 view=cameraPosition-center;
    vec2 dir=normalize(view.xz);
    vec3 right=vec3(dir.y,0.,-dir.x);
    vec3 world=center+right*position.x*instanceMatrix[0].x;
    world.y+=position.y*instanceMatrix[1].y;
    float rot=(atan(dir.x,dir.y)+instanceMatrix[0].y)*1.273239545;
    float a=floor(rot);
    st=uv;
    tile=vec4(mod(a,8.),instanceMatrix[0].z,smoothstep(.24,.76,fract(rot)),length(view));
    gl_Position=projectionMatrix*viewMatrix*vec4(world,1.);
   }`,
  fragmentShader:`
   precision highp float;
   in vec2 st;
   flat in vec4 tile;
   uniform sampler2D leaves;
   uniform float fog;
   out vec4 color;
   void main(){
    vec2 uv=vec2(st.x,st.y+9.-tile.y)*vec2(.125,.1);
    vec4 c=texture(leaves,uv+vec2(tile.x*.125,0.));
    vec4 d=texture(leaves,uv+vec2(mod(tile.x+1.,8.)*.125,0.));
    c=mix(c,d,tile.z);
    if(c.a<.38) discard;
    vec3 tint=c.rgb/c.a*vec3(1.18,1.2,1.23);
    color=vec4(mix(tint,vec3(.779,.824,.85),fog*smoothstep(34.,260.,tile.w)),1.);
   }`
 })
 const data:{center:T.Vector3,half:T.Vector3,matrix:T.Matrix4,row:number,street:boolean}[]=[]
 for(const [row,span,mid,region,list] of rows){
  for(const [x,y,z,a,b,c,d,e,f,g,h,i] of list){
   const center=new T.Vector3(x,y+mid*e,z),w=span*Math.hypot(a,g),height=span*e
   const matrix=new T.Matrix4().set(w,0,0,x,Math.atan2(g,a),height,0,center.y,row,0,1,z,0,0,0,1)
   data.push({center,half:new T.Vector3(w/2,height/2,w/2),matrix,row,street:region==='10'})
  }
 }
 const mesh=new T.InstancedMesh(new T.PlaneGeometry(1,1),material,data.length)
 mesh.frustumCulled=false;mesh.renderOrder=3;mesh.instanceMatrix.setUsage(T.DynamicDrawUsage)
 const sphere=new T.Sphere(),ids=new Int32Array(data.length).fill(-1)
 function update(eye:T.Vector3,f:T.Frustum,depth:Occlusion,orbit:boolean,mirror:boolean,compact=false){
  mesh.visible=false
  if(mirror||orbit&&eye.y>42)return
  material.uniforms.fog.value=orbit?0:.84
  let n=0,changed=false
  for(let j=0;j<data.length;j++){
   const {row,center,half,matrix,street}=data[j]
   if(orbit&&street||!distant(row,center.x,center.z,eye,compact))continue
   if(eye.distanceToSquared(center)>(row===8?47:row===9?117:252)**2)continue
   if(!f.intersectsSphere(sphere.set(center,half.length()))||!orbit&&depth.object(center,half))continue
   if(ids[n]!==j){mesh.setMatrixAt(n,matrix);changed=true;ids[n]=j}
   n++
  }
  if(changed)mesh.instanceMatrix.needsUpdate=true
  mesh.count=n;mesh.visible=n>0
 }
 return {mesh,update}
}
