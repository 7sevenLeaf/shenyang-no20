// 三维校园的实时材质。和全景使用相同的颜色、纹理及几何尺寸。
// 顶点输出压缩为 2 个 vec4 与 1 个平坦材质号，减少集成显卡参数缓存占用。
export const depthVertex=`
precision highp float;
in vec3 position;
uniform mat4 viewMatrix,projectionMatrix;
#ifdef INSTANCED
in mat4 instanceMatrix;
#endif
void main(){
  #ifdef INSTANCED
    vec3 wPos=(instanceMatrix*vec4(position,1.)).xyz;
  #else
    vec3 wPos=position;
  #endif
  gl_Position=projectionMatrix*viewMatrix*vec4(wPos,1.);
}`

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
out vec4 vPosAo;
out vec4 vNorTex;
flat out int material;
vec2 octEnc(vec3 n){
 n/=abs(n.x)+abs(n.y)+abs(n.z);
 return n.z>=0.?n.xy:(1.-abs(n.yx))*vec2(n.x>=0.?1.:-1.,n.y>=0.?1.:-1.);
}
void main(){
  vec3 wp,wn;
  #ifdef INSTANCED
    wp=(instanceMatrix*vec4(position,1.)).xyz;
    mat3 rotation=mat3(instanceMatrix);
    vec3 len=vec3(dot(rotation[0],rotation[0]),dot(rotation[1],rotation[1]),dot(rotation[2],rotation[2]));
    wn=normalize(rotation*(normal/len));
  #else
    wp=position;
    wn=normalize(normal);
  #endif
  vPosAo=vec4(wp,ambient);
  vNorTex=vec4(octEnc(wn),uv);
  material=int(matId+.1);
  gl_Position=projectionMatrix*viewMatrix*vec4(wp,1.);
}`

export const fragment=`
precision highp float;
precision highp int;
precision highp sampler2DArray;
precision highp sampler3D;
uniform vec3 cameraPosition;
uniform sampler2D materials;
uniform sampler2DArray albedos;
uniform mat3 sunBasis;
uniform float exposure;
uniform float rangeFog;

in vec4 vPosAo;
in vec4 vNorTex;
flat in int material;
out vec4 color;
vec3 octDec(vec2 e){
 vec3 v=vec3(e.xy,1.-abs(e.x)-abs(e.y));
 if(v.z<0.)v.xy=(1.-abs(v.yx))*vec2(v.x>=0.?1.:-1.,v.y>=0.?1.:-1.);
 return normalize(v);
}
vec3 srgb(vec3 value){
 return mix(value*12.92,1.055*pow(max(value,vec3(.00001)),vec3(1./2.4))-.055,step(vec3(.0031308),value));
}
vec3 curve(vec3 c){
 vec3 f=clamp((c*(2.51*c+.03))/(c*(2.43*c+.59)+.14),0.,1.);
 return srgb(mix(f,clamp(c,0.,1.),.24));
}
vec3 toLin(vec3 col){
 return col*(col*(col*.305306+.682171)+.012523);
}
#ifdef FOLIAGE
void main(){
 vec4 props=texelFetch(materials,ivec2(1,material),0);
 vec4 tint=texelFetch(materials,ivec2(2,material),0);
 vec3 wPos=vPosAo.xyz;
 vec2 tex=vNorTex.zw;
 vec3 n=octDec(vNorTex.xy)*(gl_FrontFacing?1.:-1.);
 vec3 V=cameraPosition-wPos;
 float distanceToEye=length(V);
 if(dot(n,V)<0.)n=-n;
 vec3 L=sunBasis[0];
 if(props.w>=15.5){
  vec4 layer=texture(albedos,vec3(tex,props.w));
  if(layer.a<mix(.43,.255,smoothstep(17.,75.,distanceToEye)))discard;
  vec3 leaf=toLin(clamp(layer.rgb/max(.56,layer.a),0.,1.))*tint.rgb;
  float lit=dot(n,L);
  vec3 c=leaf*(vec3(.51,.57,.53)+vec3(.827,.782,.681)*max(0.,lit)+vec3(.38,.348,.28)*max(0.,-lit));
  float fog=rangeFog*smoothstep(34.,260.,distanceToEye);
  color=vec4(mix(curve(c*exposure),vec3(.779,.824,.85),fog),1.);
  return;
 }
 vec4 base=texelFetch(materials,ivec2(0,material),0);
 vec3 diffuse=props.w>=0.?toLin(texture(albedos,vec3(tex,props.w)).rgb)*tint.rgb:base.rgb;
 float lit=max(0.,dot(n,L));
 float fog=rangeFog*smoothstep(34.,260.,distanceToEye);
 color=vec4(mix(curve(diffuse*(.45+.95*lit)*exposure),vec3(.779,.824,.85),fog),1.);
}
#elif defined(MIRROR)
uniform sampler2D prints;
uniform sampler3D volume;
uniform vec3 volumeOrigin;
uniform vec3 volumeSpan;
void main(){
 vec4 base=texelFetch(materials,ivec2(0,material),0);
 vec4 props=texelFetch(materials,ivec2(1,material),0);
 vec4 tint=texelFetch(materials,ivec2(2,material),0);
 vec3 wPos=vPosAo.xyz;
 float ao=vPosAo.w;
 vec2 tex=vNorTex.zw;
 vec3 n=octDec(vNorTex.xy)*(gl_FrontFacing?1.:-1.);
 vec3 V=cameraPosition-wPos;
 float distanceToEye=length(V);
 if(dot(n,V)<0.)n=-n;
 vec3 L=sunBasis[0];
 vec3 pos=(wPos+n*.36-volumeOrigin)/volumeSpan+.5/vec3(textureSize(volume,0));
 vec2 vi=texture(volume,pos).rg;
 if(any(greaterThan(pos,vec3(1.)))||any(lessThan(pos,vec3(0.))))vi=vec2(.78,1.);
 float fill=vi.r*1.47;
 float day=smoothstep(.75,1.27,fill);
 vec3 env=mix(vec3(1.04,.981,.909),vec3(.76,.845,1.07),day);
 vec3 diffuse=base.rgb;
 if(props.w>17.5){
  diffuse=toLin(texture(prints,tex).rgb);
 }else if(props.w>=0.){
  diffuse=toLin(texture(albedos,vec3(tex,props.w)).rgb)*tint.rgb;
 }
 float occlusion=ao*vi.g;
 float orient=.788+.16*n.y-.053*n.x+.024*n.z;
 float sun=max(0.,dot(n,L))*day;
 vec3 lit=diffuse*(env*fill*orient*occlusion+vec3(.92,.85,.76)*sun)+diffuse*props.y;
 vec3 result=curve(lit*exposure);
 float fog=rangeFog*smoothstep(34.,260.,distanceToEye);
 color=vec4(mix(result,vec3(.779,.824,.85),fog),1.);
}
#else
uniform sampler2D prints;
uniform sampler2D floorMap;
uniform vec4 floorBase,floorRect,outsideBase,outsideRect,entryBase,entryRect;
#ifdef REFLECT
uniform sampler2D wall;
uniform float wallX,wallPass;
uniform sampler2D reflected;
uniform vec2 viewSize;
uniform float mirrorPass,reflectFade;
#endif
uniform sampler2DArray normals;
uniform sampler3D volume;
uniform highp usampler2D shade;
uniform sampler2D sky;
uniform vec3 sunCenter;
uniform float extent;
uniform float shadowSize;
uniform vec3 volumeOrigin;
uniform vec3 volumeSpan;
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
 vec2 pixel=c*shadowSize-.5,base=floor(pixel),t=fract(pixel);
 ivec2 b=ivec2(base);
 float s00=smoothstep(-.057,.033,float(texelFetch(shade,b,0).r)/173.-depth);
 float s10=smoothstep(-.057,.033,float(texelFetch(shade,b+ivec2(1,0),0).r)/173.-depth);
 float s01=smoothstep(-.057,.033,float(texelFetch(shade,b+ivec2(0,1),0).r)/173.-depth);
 float s11=smoothstep(-.057,.033,float(texelFetch(shade,b+ivec2(1,1),0).r)/173.-depth);
 return mix(mix(s00,s10,t.x),mix(s01,s11,t.x),t.y);
}
vec3 detail(vec3 N,vec3 mapN,float weight,vec3 wPos,vec2 tex){
 vec3 dp1=dFdx(wPos),dp2=dFdy(wPos);
 vec2 st1=dFdx(tex),st2=dFdy(tex);
 vec3 q2=cross(dp2,N),q1=cross(N,dp1);
 vec3 t=q2*st1.x+q1*st2.x,b=q2*st1.y+q1*st2.y;
 float s=inversesqrt(max(1e-12,max(dot(t,t),dot(b,b))));
 return normalize(N+(t*mapN.x+b*mapN.y)*s*weight);
}
void main(){
 vec4 base=texelFetch(materials,ivec2(0,material),0);
 vec4 props=texelFetch(materials,ivec2(1,material),0);
 vec4 tint=texelFetch(materials,ivec2(2,material),0);
 vec3 wPos=vPosAo.xyz;
 float ao=vPosAo.w;
 vec2 tex=vNorTex.zw;
 vec3 n=octDec(vNorTex.xy)*(gl_FrontFacing?1.:-1.);
 vec3 V=cameraPosition-wPos;
 float distanceToEye=length(V);V/=distanceToEye;
 if(dot(n,V)<0.)n=-n;
 vec3 L=sunBasis[0];
 #ifdef REFLECT
 bool floorZone=abs(wPos.y-floorBase.z)<.036&&n.y>.94&&mirrorPass>=0.;
 #else
 bool floorZone=abs(wPos.y-floorBase.z)<.036&&n.y>.94;
 #endif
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
   contact=a*a;
  }
 }
 if(floorZone){
  vec2 q=(wPos.xz-floorBase.xy)*floorBase.w;
  if(min(q.x,q.y)>=0.&&all(lessThan(q,floorRect.zw))){
   vec2 uvFloor=(q+floorRect.xy)/vec2(textureSize(floorMap,0));
   float shadeAtFoot=texture(floorMap,uvFloor,.57).r;
   contact=shadeAtFoot*shadeAtFoot;
  }
 }
 vec3 pos=(wPos+n*.36-volumeOrigin)/volumeSpan+.5/vec3(textureSize(volume,0));
 vec2 vi=texture(volume,pos).rg;
 if(any(greaterThan(pos,vec3(1.)))||any(lessThan(pos,vec3(0.))))vi=vec2(.78,1.);
 float fill=vi.r*1.47;
 float day=smoothstep(.75,1.27,fill);
 vec3 env=mix(vec3(1.04,.981,.909),vec3(.76,.845,1.07),day);
 float ndotl=max(0.,dot(n,L));
 float direct=ndotl>.0?shadows(wPos,n):0.;
 vec3 diffuse=base.rgb;
 if(props.w>17.5){
  diffuse=toLin(texture(prints,tex).rgb);
 }else if(props.w>=0.){
  vec3 st=vec3(tex,props.w);
  diffuse=toLin(texture(albedos,st).rgb)*tint.rgb;
  if(distanceToEye<24.&&tint.a>0.)n=detail(n,texture(normals,st).rgb*2.-1.,tint.a,wPos,tex);
 }
 float rough=base.a,metal=props.x,lum=props.y,glass=props.z;
 float f=1.-clamp(dot(n,V),.001,1.);f*=f;f*=f;
 vec3 reflection=reflect(-V,n);
 float alpha=1.;
 float sun=max(0.,dot(n,L))*direct;
 vec3 outcolor;
 #ifdef GLASS
  vec3 skyColor=skies(reflection);
  alpha=min(.76,.12+glass*.29+f*.36);
  outcolor=mix(diffuse,skyColor,.47+.37*f)*(.676+.34*fill);
 #else
  float occlusion=ao*vi.g;
  float orient=.788+.16*n.y-.053*n.x+.024*n.z;
  vec3 indirect=env*fill*orient*occlusion*contact;
  vec3 skylight=vec3(1.24,1.146,1.029)*sun;
  vec3 lit=diffuse*(indirect+skylight*mix(1.,contact,.57));
  vec3 H=normalize(L+V);
  float spec=pow(clamp(dot(n,H),0.,1.),mix(162.,7.,rough*rough))*direct;
  vec3 F0=mix(vec3(.042),diffuse,metal);
  vec3 envRef=day>.01&&rough<.92?mix(env*fill,skies(reflection),day):env*fill;
  vec3 environmentLight=envRef*(F0+f*(1.-F0))*(1.-rough);
  outcolor=lit*(1.-metal*.433)+(environmentLight*.53+spec*F0*(1.82-rough))*occlusion*contact+diffuse*lum;
 #endif
 vec3 result=curve(outcolor*exposure);
 #if !defined(GLASS) && defined(REFLECT)
 if(wallPass>.5&&metal>.94&&rough<.06){
  vec2 uv=gl_FragCoord.xy/viewSize;
  result=mix(result,texture(wall,vec2(1.-uv.x,uv.y)).rgb,vec3(.888,.904,.914));
 }
 if(floorZone&&mirrorPass>.5&&rough<.48&&wallPass>=0.){
  vec2 uv=gl_FragCoord.xy/viewSize;
  uv.y=1.-uv.y;
  vec2 drift=n.xz*vec2(.14,.12);
  float blur=clamp(.15+rough*2.8+distanceToEye*.024,.2,2.4);
  vec3 reflectedFloor=textureLod(reflected,clamp(uv+drift,vec2(.005),vec2(.995)),blur).rgb;
  float gloss=clamp(.14+.34*f-.36*(rough-.2),.028,.51)*reflectFade;
  result=mix(result,reflectedFloor,gloss*contact);
 }
 #endif
 float fog=rangeFog*smoothstep(34.,260.,distanceToEye);
 color=vec4(mix(result,vec3(.779,.824,.85),fog),alpha);
}
#endif`
