// 三维校园的实时材质。和全景使用相同的颜色、纹理及几何尺寸。
export const vertex=`
precision highp float;
precision highp int;
in vec3 position;
in vec3 normal;
in vec2 uv;
in float matId;
in float ambient;
uniform mat4 viewMatrix,projectionMatrix;
#ifdef INSTANCED
in mat4 instanceMatrix;
#endif
out vec3 wPos;
out vec3 wNormal;
out vec2 tex;
flat out int material;
out float ao;
void main(){
  #ifdef INSTANCED
    wPos=(instanceMatrix*vec4(position,1.)).xyz;
    mat3 rotation=mat3(instanceMatrix);
    vec3 len=vec3(dot(rotation[0],rotation[0]),dot(rotation[1],rotation[1]),dot(rotation[2],rotation[2]));
    wNormal=normalize(rotation*(normal/len));
  #else
    wPos=position;
    wNormal=normal;
  #endif
  material=int(matId+.1);
  tex=uv;
  ao=ambient;
  gl_Position=projectionMatrix*viewMatrix*vec4(wPos,1.);
}`
export const fragment=`
precision highp float;
precision highp int;
precision highp sampler2DArray;
precision highp sampler3D;
uniform vec3 cameraPosition;
uniform sampler2D materials;
uniform sampler2D floorMap;
uniform vec4 floorBase,floorRect,outsideBase,outsideRect,entryBase,entryRect;
uniform sampler2D wall;
uniform float wallX,wallPass;
uniform sampler2D reflected;
uniform vec2 viewSize;
uniform float mirrorPass;
uniform sampler2DArray albedos;
uniform sampler2DArray normals;
uniform sampler3D volume;
uniform highp usampler2D shade;
uniform sampler2D sky;
uniform mat3 sunBasis;
uniform vec3 sunCenter;
uniform float extent;
uniform float shadowSize;
uniform vec3 volumeOrigin;
uniform vec3 volumeSpan;
uniform float exposure;
uniform float rangeFog;
uniform float mapped;
uniform float baked;
in vec3 wPos;
in vec3 wNormal;
in vec2 tex;
flat in int material;
in float ao;
out vec4 color;
vec3 srgb(vec3 value){
 return mix(value*12.92,1.055*pow(max(value,vec3(.00001)),vec3(1./2.4))-.055,step(vec3(.0031308),value));
}
vec3 curve(vec3 c){
 vec3 f=clamp((c*(2.51*c+.03))/(c*(2.43*c+.59)+.14),0.,1.);
 return srgb(mix(f,clamp(c,0.,1.),.24));
}
vec3 skies(vec3 v){
 vec2 coord=vec2(atan(v.z,v.x)*.159154943+.5,asin(clamp(v.y,-1.,1.))*.318309886+.5);
 return texture(sky,coord).rgb;
}
float shadows(vec3 p,vec3 normal){
 vec3 light=sunBasis[0];
 vec3 rel=p-sunCenter+normal*.055;
 vec2 c=vec2(dot(rel,sunBasis[1]),dot(rel,sunBasis[2]))/extent+.5;
 float depth=189.-dot(rel,light)-.056;
 if(min(c.x,c.y)<.005||max(c.x,c.y)>.995)return 1.;
 float sh=0.;
 vec2 pixel=c*shadowSize-.5,base=floor(pixel),t=fract(pixel);
 for(int y=-1;y<=1;y++){
  for(int x=-1;x<=1;x++){
   vec2 off=vec2(float(x),float(y));
   float z=float(texelFetch(shade,ivec2(base+off),0).r)/173.;
   float w=(1.-abs(t.x-.5-off.x)*.465)*(1.-abs(t.y-.5-off.y)*.465);
   sh+=w*smoothstep(-.057,.033,z-depth);
  }
 }
 vec2 norm=vec2(3.)-.465*(vec2(2.)+abs(t-.5));
 return sh/(norm.x*norm.y);
}
vec3 detail(vec3 N,vec3 mapN,float weight){
 vec3 dp1=dFdx(wPos),dp2=dFdy(wPos);
 vec2 st1=dFdx(tex),st2=dFdy(tex);
 vec3 q2=cross(dp2,N),q1=cross(N,dp1);
 vec3 t=q2*st1.x+q1*st2.x,b=q2*st1.y+q1*st2.y;
 float s=inversesqrt(max(1e-12,max(dot(t,t),dot(b,b))));
 return normalize(N+(t*mapN.x+b*mapN.y)*s*weight);
}
void main(){
 if(mirrorPass<-.5&&wPos.y<floorBase.z+.026)discard;
 if(wallPass<-.5&&wPos.x<wallX+.008)discard;
 vec4 base=texelFetch(materials,ivec2(0,material),0);
 vec4 props=texelFetch(materials,ivec2(1,material),0);
 vec4 tint=texelFetch(materials,ivec2(2,material),0);
 vec3 n=normalize(wNormal)*(gl_FrontFacing?1.:-1.);
 vec3 V=cameraPosition-wPos;
 float distanceToEye=length(V);V/=distanceToEye;
 if(dot(n,V)<0.)n=-n;
 vec3 L=sunBasis[0];
 bool floorZone=abs(wPos.y-floorBase.z)<.036&&n.y>.94&&mirrorPass>=0.;
 float contact=1.;
 if(wPos.y>-.15&&wPos.y<.104&&n.y>.93){
  vec2 q=(wPos.xz-outsideBase.xy)*outsideBase.z;
  if(min(q.x,q.y)>=0.&&all(lessThan(q,outsideRect.zw))){
   vec2 dims=vec2(textureSize(floorMap,0));
   float a=texture(floorMap,(q+outsideRect.xy)/dims).r;
   vec2 t=(wPos.xz-entryBase.xy)*entryBase.z;
   vec2 border=min(t,entryRect.zw-t);
   if(min(border.x,border.y)>0.){
    float b=texture(floorMap,(t+entryRect.xy)/dims,.45).r;
    a=mix(a,b,smoothstep(0.,13.,min(border.x,border.y)));
   }
   contact=pow(a,2.13);
  }
 }
 if(floorZone){
  vec2 q=(wPos.xz-floorBase.xy)*floorBase.w;
  if(min(q.x,q.y)>=0.&&all(lessThan(q,floorRect.zw))){
   vec2 uvFloor=(q+floorRect.xy)/vec2(textureSize(floorMap,0));
   float shadeAtFoot=texture(floorMap,uvFloor,.57).r;
   contact=pow(shadeAtFoot,1.83);
  }
 }
 vec3 pos=(wPos+n*.36-volumeOrigin)/volumeSpan+.5/vec3(textureSize(volume,0));
 vec2 vi=texture(volume,pos).rg;
 if(any(greaterThan(pos,vec3(1.)))||any(lessThan(pos,vec3(0.))))vi=vec2(.78,1.);
 float fill=mix(.81,vi.r*1.47,baked);
 float day=smoothstep(.75,1.27,fill);
 vec3 env=mix(vec3(1.04,.981,.909),vec3(.76,.845,1.07),day);
 float ndotl=max(0.,dot(n,L));
 float direct=ndotl>.0?mix(.52,shadows(wPos,n),baked):0.;
 vec3 diffuse=base.rgb;
 if(props.w>=0.&&mapped>.5){
  vec3 st=vec3(tex,props.w);
  vec4 layer=texture(albedos,st);
  vec3 col=layer.rgb;
  if(props.w>=15.5){
   if(layer.a<mix(.43,.255,smoothstep(17.,75.,distanceToEye)))discard;
   col=min(vec3(1.),col/max(.56,layer.a));
   fill*=.81;
   direct=mix(direct,.42,.36);
  }
  diffuse=pow(max(col,vec3(.001)),vec3(2.2))*tint.rgb;
  if(distanceToEye<52.&&tint.a>0.)n=detail(n,texture(normals,st).rgb*2.-1.,tint.a);
 }
 float rough=base.a,metal=props.x,lum=props.y,glass=props.z;
 float f=pow(1.-clamp(dot(n,V),.001,1.),4.);
 vec3 reflection=reflect(-V,n);
 float alpha=1.;
 float sun=max(0.,dot(n,L))*direct;
 vec3 skyColor=skies(reflection);
 vec3 outcolor;
 #ifdef GLASS
  alpha=min(.76,.12+glass*.29+f*.36);
  outcolor=mix(diffuse,skyColor,.47+.37*f)*(.676+.34*fill);
 #else
  float occlusion=ao*mix(1.,vi.g,baked);
  float orient=.788+.16*n.y-.053*n.x+.024*n.z;
  vec3 indirect=env*fill*orient*occlusion*contact;
  vec3 skylight=vec3(1.24,1.146,1.029)*sun;
  vec3 lit=diffuse*(indirect+skylight*mix(1.,contact,.57));
  if(props.w>=15.5)lit+=diffuse*vec3(.44,.403,.31)*max(0.,dot(-n,L));
  vec3 H=normalize(L+V);
  float spec=pow(clamp(dot(n,H),0.,1.),mix(162.,7.,rough*rough))*direct;
  vec3 F0=mix(vec3(.042),diffuse,metal);
  vec3 environmentLight=mix(env*fill,skyColor,day)*(F0+f*(1.-F0))*pow(1.-rough,.87);
  outcolor=lit*(1.-metal*.433)+(environmentLight*.53+spec*F0*(1.82-rough))*occlusion*contact+diffuse*lum;
 #endif
 vec3 result=curve(outcolor*exposure);
 #ifndef GLASS
 if(wallPass>.5&&metal>.94&&rough<.06){
  vec2 uv=gl_FragCoord.xy/viewSize;
  result=mix(result,texture(wall,vec2(1.-uv.x,uv.y)).rgb,vec3(.888,.904,.914));
 }
 if(floorZone&&mirrorPass>.5&&rough<.48&&wallPass>=0.){
  vec2 uv=gl_FragCoord.xy/viewSize;
  uv.y=1.-uv.y;
  vec2 drift=n.xz*vec2(.14,.12);
  float blur=clamp(.9+rough*3.6+distanceToEye*.031,1.,3.4);
  vec3 reflectedFloor=textureLod(reflected,clamp(uv+drift,vec2(.005),vec2(.995)),blur).rgb;
  float gloss=clamp(.14+.34*f-.36*(rough-.2),.028,.51);
  result=mix(result,reflectedFloor,gloss*contact);
 }
 #endif
 float fog=rangeFog*smoothstep(34.,260.,distanceToEye);
 color=vec4(mix(result,vec3(.779,.824,.85),fog),alpha);
}`
