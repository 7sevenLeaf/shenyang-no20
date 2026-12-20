"""沈阳市第二十中学 北五马路校区 | Blender 5.3
局部坐标以主楼门廊中线为原点，x 沿北五马路向柳州街，y 朝操场。单位米。
"""
import bpy, math, random, os, sys
from math import sin,cos,pi,sqrt,radians
from mathutils import Vector
from pathlib import Path
bpy.ops.wm.read_factory_settings(use_empty=True)
S=bpy.context.scene
S.unit_settings.system='METRIC'
base=Path(__file__).resolve().parent
random.seed(41)
R=random.uniform
pick=random.choice
def rgb(h):
 return tuple(((int(h[i:i+2],16)/255+.055)/1.055)**2.4 for i in [0,2,4])+(1,)
def material(name,h,rough=.68,metal=0,texture=None):
 m=bpy.data.materials.new(name); m.diffuse_color=rgb(h)
 n=m.node_tree.nodes;link=m.node_tree.links.new;b=n.get("Principled BSDF");p=b.inputs
 p['Base Color'].default_value=rgb(h);p['Roughness'].default_value=rough;p['Metallic'].default_value=metal
 if name.startswith(('窗玻璃','弧幕墙')):
  tc=n.new('ShaderNodeTexCoord');sp=n.new('ShaderNodeSeparateXYZ');link(tc.outputs['Reflection'],sp.inputs[0])
  ra=n.new('ShaderNodeMapRange');link(sp.outputs['Z'],ra.inputs[0]);ra.inputs[1].default_value=-.31;ra.inputs[2].default_value=.41
  cm=n.new('ShaderNodeMixRGB');link(ra.outputs[0],cm.inputs[0]);cm.inputs[1].default_value=rgb(h);cm.inputs[2].default_value=tuple(.53*a+.47*b for a,b in zip(rgb(h),rgb('749ABB' if name.startswith('窗') else '99C9CE')))
  link(cm.outputs[0],p['Base Color']);p['Coat Weight'].default_value=.32;p['Coat Roughness'].default_value=.11
 if texture:
  def node(t,x,y):
   a=n.new('ShaderNode'+t);a.location=(x,y);return a
  co=node('TexCoord',-1200,100).outputs['Object']
  noise=node('TexNoise',-780,-180);link(co,noise.inputs[0]);noise.inputs['Scale'].default_value=texture if type(texture)!=str else .75;noise.inputs['Detail'].default_value=5
  ramp=node('ValToRGB',-480,-180);link(noise.outputs[0],ramp.inputs[0])
  def shade(f):return tuple(v*f for v in rgb(h)[:3])+(1,)
  d=.37 if texture=='brick' else .14 if texture=='pave' or name in ['米色石材','花岗岩','蓝瓦'] else .3
  for e,f,t in zip(ramp.color_ramp.elements,[1-d,1+d],[.24,.77]):e.color=shade(f);e.position=t
  col=ramp.outputs[0];bump=node('Bump',-200,-340);bump.inputs['Strength'].default_value=.26;bump.inputs['Distance'].default_value=.018
  if texture in ('brick','pave'):
   br=node('TexBrick',-700,360);br.offset=.5 if texture=='brick' else 0
   if texture=='brick':
    sep=node('SeparateXYZ',-1030,540);link(co,sep.inputs[0]);mix=node('Math',-880,710);link(sep.outputs[0],mix.inputs[0]);link(sep.outputs[1],mix.inputs[1]);com=node('CombineXYZ',-850,470);link(mix.outputs[0],com.inputs[0]);link(sep.outputs[2],com.inputs[1]);link(com.outputs[0],br.inputs[0])
   else:link(co,br.inputs[0])
   for i,v in enumerate([shade(.8),shade(1.14),shade(1.63 if texture=='brick' else .63),1,.004 if texture=='brick' else .009,.45,0,.253 if texture=='brick' else 1.2,.083 if texture=='brick' else .6]):br.inputs[1+i].default_value=v
   mix=node('MixRGB',-170,290);mix.inputs[0].default_value=.62;link(col,mix.inputs[1]);link(br.outputs[0],mix.inputs[2]);col=mix.outputs[0];link(br.outputs[1],bump.inputs['Height']);bump.invert=True
  else:link(noise.outputs[0],bump.inputs['Height'])
  link(col,p['Base Color']);link(bump.outputs[0],p['Normal'])
 return m
M=material
brick=M('老楼 • 朱砂面砖','994844',texture='brick');darkbrick=M('老楼 • 深色勒脚','743E37',texture='brick');red=M('新楼 • 红砖','954637',texture='brick')
stone=M('米色石材','E2D5BD',texture=3);white=M('象牙白烤漆','F2F1E8',.4);porc=M('灰白瓷砖','D6D8D7',.45);grey=M('花岗岩','949492',texture=5)
pav=M('铺地石材','B6B2A9',texture='pave');black=M('墨色金属','242C34',.38,.45);frame=M('铝合金 • 炭灰','393D40',.32,.53)
glass=[M('窗玻璃 %02d'%i,c,.21,.32) for i,c in enumerate(['455D72','596F83','344556','576A7B','3C5460','344256'])]
aqua=M('弧幕墙 • 湖蓝玻璃','508393',.19,.45);blue=M('蓝瓦','5887AB',.46,.12,5);blue2=M('正脊及收边','365C7E',.44,.28)
silver=M('拉丝不锈钢','BCC4C5',.26,.74);gold=M('校名 • 鎏金','DBB665',.3,.52);scar=M('朱红','BF2025',.45);flag=M('旗帜','DC1B24');plinth=M('黑色磨光石','282929',.26,.14,3)
road=M('沥青','656761',texture=12);grass=M('庭院草坪','7B9752',texture=2);earth=M('树池','5B4A37',texture=6);bark=M('树干','5D4937',texture=2)
leaves=[M('树冠 %02d'%i,c,.78) for i,c in enumerate(['324628','476330','667F3C','819943','5A7A37','405E2D','627F3F','90A34C','19392A','294932','3B5E3E','466236'])]
def group(name):
 global C
 C=bpy.data.collections.new(name);S.collection.children.link(C)
def world(v):return (v[0],-v[1],v[2])
def mesh(name,verts,faces,materials,ids):
 me=bpy.data.meshes.new(name);me.from_pydata(verts,[],faces)
 for m in materials:me.materials.append(m)
 me.polygons.foreach_set('material_index',ids);me.update()
 o=bpy.data.objects.new(name,me);C.objects.link(o);return o
V=[];F=[];I=[];mat={}
def finish(name,bevel=0):
 if not V:return
 o=mesh(name,V,F,list(mat),I);V.clear();F.clear();I.clear();mat.clear()
 if bevel:
  mod=o.modifiers.new('收边','BEVEL');mod.width=bevel;mod.segments=2;mod.harden_normals=True
 return o
def geo(m,vs,fs):
 k=len(V);V.extend(map(world,vs));i=mat.setdefault(m,len(mat))
 for f in fs:F.append(tuple(k+a for a in reversed(f)));I.append(i)
cube=[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
def box(m,x,y,z,w,d,h):
 a=x-w/2;b=x+w/2;c=y-d/2;e=y+d/2;l=z-h/2;t=z+h/2
 geo(m,[(a,c,l),(b,c,l),(b,e,l),(a,e,l),(a,c,t),(b,c,t),(b,e,t),(a,e,t)],cube)
def slab(m,x1,y1,x2,y2,z,h):box(m,(x1+x2)/2,(y1+y2)/2,z+h/2,x2-x1,y2-y1,h)
def prism(m,pts,z,h):
 n=len(pts);geo(m,[(x,y,z+u) for u in (0,h) for x,y in pts],[list(range(n))[::-1],list(range(n,n*2))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)])
def rod(m,a,b,r,n=8,r2=None):
 u=Vector(a);v=Vector(b);d=(v-u).normalized();f=d.orthogonal().normalized();g=d.cross(f)
 vs=[c+t*(f*cos(i*2*pi/n)+g*sin(i*2*pi/n)) for c,t in [(u,r),(v,r if r2 is None else r2)] for i in range(n)]
 geo(m,vs,[list(range(n))[::-1],list(range(n,n*2))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)])
def cyl(m,x,y,z,r,h,n=24):rod(m,(x,y,z),(x,y,z+h),r,n)
def ball(m,x,y,z,a,b,c,n=12,l=8,j=0):
 vs=[]
 for k in range(l+1):
  t=pi*(k/l-.5)
  for i in range(n):
   p=2*pi*i/n;s=(1+R(-j,j)) if j and k and k<l else 1
   vs.append((x+a*s*cos(t)*cos(p),y+b*s*cos(t)*sin(p),z+c*s*sin(t)))
 geo(m,vs,[(k*n+i,k*n+(i+1)%n,(k+1)*n+(i+1)%n,(k+1)*n+i) for k in range(l) for i in range(n)])
def line(m,pts,r=.04,n=7):
 for a,b in zip(pts,pts[1:]):rod(m,a,b,r,n)
def span(a,b,n):return [a+(b-a)*(i+.5)/n for i in range(n)]
font={}
def label(txt,x,y,z,w,h,m=gold,face='N',ft='STXINGKA',thick=.024):
 if ft not in font:font[ft]=bpy.data.fonts.load('C:/Windows/Fonts/'+ft+'.ttf')
 cu=bpy.data.curves.new(txt,'FONT');cu.body=txt;cu.font=font[ft];cu.size=1;cu.align_x='CENTER';cu.align_y='CENTER';cu.extrude=thick;cu.bevel_depth=.006;cu.bevel_resolution=2;cu.resolution_u=7
 o=bpy.data.objects.new(txt,cu);C.objects.link(o);cu.materials.append(m);o.location=world((x,y,z));o.rotation_euler=(pi/2,0,{'N':pi,'S':0,'W':-pi/2,'E':pi/2}[face])
 bpy.context.view_layer.update();a,b=o.dimensions[:2];o.scale=(w/max(a,.001),h/max(b,.001),1)
 bpy.context.view_layer.objects.active=o;o.select_set(True);bpy.ops.object.convert(target='MESH');o.select_set(False)
def star(m,x,y,z,r,rot=0):
 vs=[(x+r*(1 if i%2==0 else .382)*sin(rot+pi*i/5),y,z+r*(1 if i%2==0 else .382)*cos(rot+pi*i/5)) for i in range(10)];geo(m,vs+[(x,y-.035,z)],[(10,(i+1)%10,i) for i in range(10)])
def wall(face,k,u,z,w,d,h,m,off=0):
 s=-1 if face in ('N','W') else 1
 if face in ('N','S'):box(m,u,k+s*off,z,w,d,h)
 else:box(m,k+s*off,u,z,d,w,h)
def win(face,k,u,z,w=1.58,h=2.38,style=0):
 def p(m,x,y,a,b,d,t):wall(face,k,u+x,z+y,a,d,b,m,t)
 trim=stone if style==1 else porc if style==2 else darkbrick
 width=[.07,.22,.085,.05][style]
 p(trim,0,0,w+2*width,h+2*width,.115,.045)
 p(frame,0,0,w+.07,h+.07,.10,.085);p(pick(glass),0,0,w-.08,h-.08,.055,.121)
 if random.random()<.37:p(pick(glass),w*.24,-h*.09,w*.45,h*.70,.018,.148)
 for xx in [-w*.49,0,w*.49]:p(frame,xx,0,.057,h,.074,.153)
 for yy in [-h*.49,h*.145,h*.49]:p(frame,0,yy,w,.06,.065,.154)
 p(trim,0,-h*.5-width*.5,w+width*2+.09,.095,.29,.113)
def ac(face,k,u,z):
 def p(m,x,y,a,b,d,t):wall(face,k,u+x,z+y,a,d,b,m,t)
 p(porc,0,0,.8,.49,.4,.24);p(frame,-.12,0,.41,.392,.025,.449)
 for i in range(7):p(grey,-.12,(i-3)*.052,.4,.018,.018,.472)
 for i in [-.28,.28]:p(black,i,-.28,.05,.05,.45,.22)
def entry(face,k,u,z,w,h):
 wall(face,k,u,z+h/2,w,.17,h,frame,.07)
 for xx in span(u-w/2,u+w/2,4):
  wall(face,k,xx,z+h*.42,w/4-.075,.08,h*.77,glass[2],.145);wall(face,k,xx,z+h*.912,w/4-.075,.07,h*.138,glass[3],.15);wall(face,k,xx+.32*w/4,z+1,.035,.085,.53,silver,.21)

def hip(x,y,w,d,z,h,ma=blue,edge=blue2,axis=False):
 if axis:w,d=d,w
 a=w/2;b=d/2;c=max(a-b*.83,.22)
 def P(u,v,t):return (x+v,y-u,z+t) if axis else (x+u,y+v,z+t)
 vs=[P(-a,-b,0),P(a,-b,0),P(a,b,0),P(-a,b,0),P(-c,0,h),P(c,0,h)]
 geo(ma,vs,[(0,1,5,4),(1,2,5),(2,3,4,5),(3,0,4),(3,2,1,0)])
 for i,j in [(0,4),(1,5),(2,5),(3,4),(4,5)]:rod(edge,vs[i],vs[j],.115)
 for k in [-1,1]:
  for u in span(-a,a,round(w/.32)):
   f=min(1,(a-abs(u))/(a-c));rod(ma,P(u,k*b,.012),P(u,k*b*(1-f),h*f+.012),.028,5)
  for v in span(-b,b,round(d/.32)):
   f=1-abs(v)/b;rod(ma,P(a*k,v,.012),P((a-(a-c)*f)*k,v,h*f+.012),.028,5)
 box(edge,x,y,z-.09,d if axis else w,w if axis else d,.20)
def flat(x,y,w,d,h,m=red):
 box(m,x,y,h/2,w,d,h);box(darkbrick,x,y,.42,w+.15,d+.15,.8)
 box(grey,x,y,h+.03,w+.05,d+.05,.08)
 for i in [-1,1]:
  box(m,x+i*(w-.18)/2,y,h+.32,.36,d,.65);box(m,x,y+i*(d-.18)/2,h+.32,w,.36,.65)
  box(stone,x+i*(w-.18)/2,y,h+.69,.48,d+.1,.105);box(stone,x,y+i*(d-.18)/2,h+.69,w+.1,.48,.105)
 box(stone,x,y,h-.32,w+.12,d+.12,.125)
def steps(x,y,w,n,d=.34,h=.15):
 for i in range(n):box(grey,x,y+(i+.5)*d,(n-i)*h/2,w,d,(n-i)*h)
def pipe(x,y,h):
 cyl(grey,x,y,0,.082,h,12)
 for j in range(1,int(h),2):cyl(frame,x,y,j,.096,.07,10)
group('01  北五马路 · 1921 红楼')
for x,w,y1,y2,H in [(0,109,8,21.6,10.18),(0,37,0,11,14.32),(-48,13,0,10,10.18),(48,13,0,10,10.18)]:
 for m,z,t,e in [(brick,0,H,0),(darkbrick,0,1.36,.09),(stone,H-.85,.87,.14),(stone,H-.95,.16,.26),(stone,H-.1,.2,.4)]:
  box(m,x,(y1+y2)/2,z+t/2,w+e,y2-y1+e,t)
for s in [-1,1]:
 x=s*13
 box(brick,x,-.66,7.2,11,1.36,14.4)
 box(stone,x,-.68,13.97,11.08,1.53,.92)
 for z in [5.22,9.52]:
  box(stone,x,-1.38,z,11.08,.29,.15)
  for u in span(x-5.5,x+5.5,19):box(stone,u,-1.44,z-.16,.14,.21,.23)
 for i,z in enumerate([3.03,7.27,11.63]):
  for u in [-2.35,0,2.35]:win('N',-1.34,x+u,z,1.55,2.55,0)
  if i>0:ac('N',-1.34,x+s*4.02,z-.91)
 for i in [0,1]:
  z=[3.14,7.47][i]
  for u in [21.4,23.76,28.76,31.12,36.11,38.47]:win('N',8,s*u,z,1.51,2.58)
  for u in (45.35,48,50.65):win('N',0,s*u,z)
  for u in span(.4,20.9,7):win('E' if s==1 else 'W',s*54.5,u,z)
  for u in span(10,40,10):win('S',21.6,s*u,z)
 for k,y in [(18.42,-1.53),(41.32,7.77),(53.97,-.18),(30,21.82)]:pipe(k*s,y,14 if k<20 else 10)
 for z in (7.27,11.63):
  for u in [1.46,5.42]:win('N',0,s*u,z,1.72,2.66,1)
 for z in [2.98,7.28,11.62]:
  for u in (1.8,4.35,6.91):win('E' if s==1 else 'W',s*18.5,u,z)
 for u in [20,27.5,35,40.2]:box(brick,s*u,7.93,4.85,.48,.22,9.6)
box(stone,0,-.05,13.97,15.12,.25,1.21)
for z in [13.42,14.39,14.6]:box(stone,0,-.15,z,15.25,.32,.119)
star(scar,0,-.37,14.01,.56)
for x,z in [(-1.57,9.89),(3.45,11.31),(6.94,10.85)]:ac('N',0,x,z)
finish('红楼 · 三层中段、两层侧翼与石窗套',.016)
hip(0,14.8,110.35,14.7,10.32,2.92)
for s in [-1,1]:
 hip(s*48,10.8,14.14,22.7,10.33,2.91,axis=True)
 hip(s*13,5.12,11.9,13.96,14.61,2.32,axis=True)
box(grey,0,5.43,14.42,15.09,11.15,.19)
box(stone,0,10.82,14.76,15.2,.33,.6)
box(brick,0,16.07,12.08,20.36,11.11,3.98)
box(stone,0,16.04,14.22,20.69,11.57,.31)
box(grey,0,16.04,14.41,20.13,10.97,.11)
for x in span(-9.78,9.78,7):win('S',21.625,x,12.52,1.42,1.96)
finish('蓝色坡屋顶 · 屋脊、瓦楞与平顶')
group('02  正门 · 白色门廊和校名墙')
for x in [-5.5,0,5.5]:entry('N',0,x,1.05,3.32 if x==0 else 2.56,3.36)
box(grey,0,-1.7,.55,14.6,3.4,1.09)
for i in range(7):box(stone,0,-3.56-.31*i,(7-i)*.075,10.6,.32,(7-i)*.15)
for x in [-6.55,-2.34,2.34,6.55]:
 for a in [x-.33,x+.33]:
  for m,z,r,h in [(plinth,1,.343,.92),(white,1.92,.267,2.61),(grey,4.52,.286,.44),(porc,4.96,.32,.16)]:
   cyl(m,a,-3,z,r,h,32)
  for j in range(4):cyl(frame,a,-3,4.55+j*.11,.296,.026)
box(frame,0,-1.94,6.21,14.9,3.96,2.34);box(grey,0,-1.94,7.39,14.81,3.93,.07)
for x in span(-7.45,7.45,15):box(white,x,-3.949,6.2,.976,.094,2.18)
for x in (-5.83,-2.24,2.24,5.83):
 line(frame,[(x+.118*sin(j*pi/12),-4.057,6.64+.236*cos(j*pi/12)) for j in range(25)],.018)
 box(frame,x,-4.05,6.64,.019,.026,.5)
for s in [-1,1]:
 box(white,7.46*s,-1.92,6.21,.08,3.94,2.19)
 for u in (1.53,2.93,6.49):
  for x in (u-.087,u+.087):box(frame,s*x,-4.001,6.21,.043,.031,2.2)
 ball(scar,s*4.55,-2.24,4.45,.35,.35,.388,20,12);cyl(gold,s*4.55,-2.24,3.82,.056,.38)
star(scar,0,-4.081,5.98,.39)
line(scar,[(a,-4.058,6.09+.35*math.exp(-a*a*5)) for a in [i*.052 for i in range(-20,21)]],.045)
label('1921',-4.68,-4.031,5.72,1.05,.26,frame,ft='simhei')
finish('白柱门廊 · 星徽和台阶',.017)
box(plinth,6.55,-9.16,1.74,8.86,.64,2.55);box(grey,6.55,-9.16,.31,9.05,.87,.62)
for x in span(2.12,10.98,8):box(plinth,x,-9.49,1.81,1.095,.06,.94)
label('沈 阳 市 第 二 十 中 学',6.55,-9.545,1.78,7.74,.63)
for x in [-5.9,2.04]:box(plinth,x,-9.05,1,.24,.59,2)
for i in range(19):
 x=-5.84+i*.41
 for y in [-9.31,-8.83]:
  line(silver,[(x,y,.1),(x,y,1.64),(x+.09,y,1.73),(x+.32,y,1.73),(x+.41,y,1.64),(x+.41,y,.1)],.032)
  for z in [.2,.91]:
   for u in [0,.41]:rod(silver,(x+u,y-.035,z),(x+.41-u,y-.035,z+.69),.023)
 cyl(black,x,-9.07,.03,.083,.17)
box(silver,-5.34,-9.09,.92,.77,.64,1.78);box(frame,-5.34,-9.43,1.18,.59,.07,.68)
for x in span(-6.4,2.5,6):
 ball(grey,x,-11.91,.29,.285,.285,.285,20,12);cyl(grey,x,-11.91,.04,.17,.1)
flat(-11.06,-6.62,9.46,4.62,3.38,brick)
for u in [-10.26]:win('N',-8.93,u,1.85,2.1,1.51,2)
win('E',-6.33,-6.75,1.89,2.39,1.61,2)
box(white,-11.25,-6.34,3.93,10.7,6.23,.71);cyl(white,-6.78,-7.25,3.575,2.2,.71,48)
# 北五马路路牌及门卫窗弧面
cyl(white,-6.92,-7.38,.1,1.68,3.41,56)
cyl(glass[1],-6.92,-7.38,1.02,1.715,1.99,56)
cyl(porc,-6.92,-7.38,.94,1.756,.15,56)
cyl(porc,-6.92,-7.38,2.98,1.756,.15,56)
cyl(brick,-6.92,-7.38,.02,1.716,.86,56)
for j in range(14):cyl(white,-6.92+1.728*sin(pi*j/14),-7.38+1.728*cos(pi*j/14),1.02,.047,2,9)
navy=M('蓝色路牌','205087')
box(frame,11.62,-11.79,1.67,2.07,.27,3.35)
box(plinth,11.62,-11.79,.19,2.22,.47,.34)
box(scar,11.62,-11.95,1.82,1.81,.076,2.55)
label('文明',11.62,-12.026,2.43,1.13,.46,white,ft='STXINWEI',thick=.01)
label('沈阳',11.62,-12.026,1.88,1.13,.46,white,ft='STXINWEI',thick=.01)
for j in range(3):
 line(gold,[(10.75+t*.087,-12.008,1.15+.096*j+.091*sin(t*.4+j*.46)) for t in range(21)],.022)
for j in [0,.107,.22,.312,.51]:
 line(frame,[(t*5.625-.5,-11.55+j,6.98+j+.00166*(t*5.625)**2) for t in range(-4,5)],.015 if j<.2 else .01)
for s in [-1,1]:
 ball(scar,3.71*s,-2.24,4.45,.35,.35,.388,20,12);cyl(gold,3.71*s,-2.24,3.82,.056,.38)
for u in [-23,22]:
 cyl(grey,u,-11.45,.03,.164,9.6,14);box(black,u,-11.45,7.79,.13,1.63,.13)
 for j in [0,.107,.22,.312,.51]:cyl(frame,u,-11.55+j,7.79,.052,.1+j)
line(frame,[(-5.3,-9.77,2.38),(-5.3,-9.77,2.55),(-8.6,-9.77,2.55)],.06)
for j in [-5.3,-8.6]:cyl(silver,j,-9.77,.18,.058,2.32)
box(glass[0],-6.93,-9.74,1.45,3.1,.073,1.96);box(grey,-6.93,-9.72,2.61,3.76,.85,.12)
for j in [-7.89,-6.91,-5.94]:
 box(porc,j,-9.81,1.41,.54,.043,.78)
 for k in range(5):box(frame,j,-9.84,1.61-.085*k,.36,.012,.019)
for x in (10.86,12.38):cyl(black,x,-11.8,3.22,.044,.45)
box(white,11.62,-11.84,3.91,2.25,.19,.61)
box(navy,11.62,-11.96,4,2.15,.05,.35)
label('北 五 马 路',11.62,-12.01,4,1.41,.238,white,ft='simhei',thick=.009)
label('BEIWU   MALU',11.62,-11.966,3.72,1.37,.103,frame,ft='simhei',thick=.008)
box(grey,6.94,-10.35,.122,9.45,1.51,.24);box(earth,6.94,-10.34,.251,9.25,1.26,.054)
for x in span(2.42,11.27,42):ball(leaves[pick((0,4,5))],x,-10.28,.395,.29,.38,R(.19,.32),9,5,.26)
finish('伸缩门 · 黑石校牌、门房与石球',.012)

group('03  两庭院 · 中轴礼堂与领操台')
for s,end in [(-1,51),(1,40)]:
 x=s*47.4;flat(x,(end+21.6)/2,13.2,end-21.6,10,brick)
 for z in [3.05,7.23]:
  for f,k in [('W',x-6.6),('E',x+6.6)]:
   for v in span(22,end,10 if s<0 else 6):win(f,k,v,z,1.42,2.46)
  for u in span(x-6.5,x+6.5,4):win('S',end,u,z)
 if s<0:
  box(brick,x,34,11.56,13,6,2.17);box(stone,x,34,12.68,13.5,6.3,.21)
 else:
  flat(49,54.5,12,29,8.14,brick)
  for y in span(41,68,9):
   for z in [2.27,6]:win('W',43,y,z,1.62,1.97)
  for y in span(41,68,9):
   for z in [2.27,6]:win('E',55,y,z,1.62,1.97)
  for y in span(53,69,6):box(porc,49,y,8.35,10.9,.25,.34)
  steps(47,69,6.1,6)
  for x in span(43.4,54.8,4):win('S',69,x,6,1.57,2.13)
  entry('S',69,47,.9,3.2,2.73)
  box(stone,47,69.9,3.96,5.92,2.5,.29)
finish('东西翼楼 · 内院窗带及东侧附楼')
slab(brick,-7.7,21.5,7.7,31,0,8.6);hip(0,26,16.1,10,8.7,2)
for s in [-1,1]:
 for v in [23.4,26.2,29]:
  for z in [2.65,6.26]:win('W' if s<0 else 'E',s*7.7,v,z,1.5,2)
box(brick,0,46,5.34,18.5,32,10.68)
hip(0,46,19.14,33,10.71,3.26,grey,frame,True)
for s in [-1,1]:
 for v in span(30.3,61.8,9):
  win('W' if s<0 else 'E',9.25*s,v,6.15,1.68,4.48)
  wall('W' if s<0 else 'E',9.25*s,v,6.16,1.83,.08,.13,stone,.2)
 for v in [30.3+i*3.5 for i in range(10)]:box(brick,9.26*s,v,5.3,.44,.47,10.6)
 box(stone,9.27*s,46,10.42,.43,32,.36)
 box(brick,5.95*s,61.6,5.83,5.95,1.41,11.66)
 box(stone,5.95*s,61.6,11.7,6.37,1.68,.31)
 for x in [5.25,6.82]:
  win('S',62.31,s*x,7.41,1,2.24,1);box(stone,s*x,62.39,4.69,1.42,.22,2.98);box(porc,s*x,62.52,4.75,.95,.06,2.68)
 box(stone,6.1*s,62.4,10.42,.5,.17,.5)
box(brick,0,62,6.64,7.16,1.82,13.28)
box(stone,0,62,13.31,7.38,2.13,.28)
box(stone,0,63,10.69,1.74,.24,1.74)
line(porc,[(.66*sin(t*pi/16),63.158,10.69+.66*cos(t*pi/16)) for t in range(33)],.057);star(porc,0,63.2,10.69,.46)
win('S',62.94,0,7.92,1,2.64,1)
box(stone,0,63.05,5,1.45,.14,3.03)
box(stone,0,64.82,.89,15.06,4.35,1.78);box(grey,0,64.86,1.8,15.46,4.64,.18)
for i in [-1,1]:
 for j in range(10):box(grey,i*(7.86+j*.27),64.97,(10-j)*.094, .29,2.85,(10-j)*.188)
for i in [-1,0,1]:
 x=i*2.02;h=15.55 if i==0 else 14.91
 rod(silver,(x,65,1.9),(x,65,h),.093,16,.049);ball(gold,x,65,h,.115,.115,.115)
 for j in range(24):
  u=j/24;v=(j+1)/24
  def pt(t,b):return (x+t*1.92,65+.15*sin(8*t)+t*.22,h-.19-t*.29+.08*sin(7*t)-b*1.28)
  geo(flag if i<=0 else white,[pt(u,0),pt(v,0),pt(v,1),pt(u,1)],[(0,1,2,3)])
 if i==0:
  for x1,z1,r in [(.32,.31,.18),(.63,.13,.064),(.75,.25,.064),(.75,.43,.064),(.62,.56,.064)]:star(gold,x1,65.25,h-.18-z1,r)
finish('礼堂 · 分级山墙、石饰和三旗台',.012)
box(brick,-42,61.25,4.44,54,8.9,8.88);hip(-42,61.25,55.26,9.96,8.92,2.07)
box(stone,-42,61.25,8.44,54.27,9.24,.89)
box(darkbrick,-42,61.25,.65,54.13,9.04,1.29)
for x in span(-68.5,-15.5,7):
 for dx in [-1.15,1.15]:
  win('S',65.7,x+dx,6.34,1.18,2.39)
  if abs(x+34)>4:win('S',65.7,x+dx,2.93,1.23,2.1)
  for z in (2.94,6.36):win('N',56.8,x+dx,z,1.2,2.21)
steps(-35,65.7,6,10);entry('S',65.71,-35,1.5,4,2.35)
box(frame,-35,67.1,4.15,6,3.2,.23)
finish('西侧红楼 · 临操场蓝瓦双层楼')
group('04  南侧新楼 · 弧形玻璃与柱廊')
flat(-11,164.5,46,24,20.5)
flat(30.6,166,37,21.9,19.65)
flat(10.45,160,10.16,18.72,21.51)
flat(-28.85,157,10.32,11.6,20.6)
for z in [2.21,6.25,10.33,14.37,18.32]:
 for x in span(-16.8,5.46,8):
  win('N',152.5,x,z,1.76,2.21,2)
  if z>9 and random.random()<.2:ac('N',152.5,x+.52,z-1.47)
 for x in [8.22,12.48]:win('N',150.64,x,z,1.57,2.22,2)
 for x in span(15.62,49,11):
  if z>18:z=17.72
  win('N',155.05,x,z,1.92,1.81,2)
  if random.random()<.58:ac('N',155.05,x-1.1,z-.83)
 for u in span(153,176,7):win('W',-34.01,u,z,1.87,2.04,2)
 for u in span(155.3,176.6,7):win('E',49.1,u,z,1.72,1.97,2)
 for u in span(-33.5,48.6,25):win('S',176.5 if u<12 else 176.95,u,z,1.86,1.96,2)
for v in span(-33.6,-24,5):win('N',151.2,v,18.91,1.45,1.72,3)
for x,txt in [(-30.2,'为中华之'),(-27.32,'崛起而读书')]:
 for j,ch in enumerate(txt):label(ch,x,151.12,15.45-j*2.31,1.1,1.14)
for y in [151.1,150.18]:
 for x in span(-21.95,6.14,6):box(porc,x,y,3.45,.89,.92,6.9)
box(white,-8,150.63,7.25,29.41,4.11,1.92)
box(porc,-22.36,149.36,3.32,.84,1.22,6.67)
for x in span(-22.71,6.68,20):box(grey,x,148.55,7.27,.032,.035,1.89)
box(grey,-8,148.55,7.29,29.32,.035,.036)
for x in [-13,-7,-1]:entry('N',152.5,x,.3,4.28,3.61)
steps(-8,149,29,2)
box(grey,-8,151,.15,29.5,4,.33)
for i in range(6):
 h=4.05 if i<5 else 2.35;z=.01+4.05*i
 cyl(aqua,-20.21,152.49,z,3.54,h,56)
 for a in range(29):
  t=a*pi/28;cyl(silver,-20.21+3.53*cos(t),152.49-3.53*sin(t),z,.036,h,6)
 for k in [0,h*.77]:cyl(silver,-20.21,152.49,z+k,3.583,.093,56)
 cyl(red,-20.21,152.49,z+h-.54,3.64,.51,56);cyl(porc,-20.21,152.49,z+h-.61,3.68,.08,56)
cyl(red,-20.21,152.49,22.61,3.62,1.38,56);cyl(stone,-20.21,152.49,24,3.72,.14,56)
for x,w in [(-27,7),(6.3,8)]:flat(x,161,w,7,23.32)
box(grey,-10,166,20.78,21,5.64,.5)
for i in range(20):rod(silver,(-20+i,166,20.99),(-20+i,166,21.73),.065)
box(porc,-10,166,21.56,21,5.4,.15)
for x in (20.4,33,46.51):pipe(x,154.86,19.54)
for z in (4.16,11.96,15.92):box(stone,32.2,154.99,z,33.5,.16,.115)
for x in span(14.9,46,8):
 cyl(silver,x,173,19.7,.216,.84);cyl(grey,x,173,20.53,.317,.14)
for x in [-15.43,-10.16,-4.63,.85]:
 box(grey,x,171,20.93,1.67,1.16,.87)
 for i in range(10):box(frame,x-.7+.14*i,171,21.381,.068,.92,.036)
finish('新教学楼 · 弧形梯间与校训墙')
flat(-52,164,35.7,22.89,9.04,brick)
box(aqua,-52,152.48,5.3,35.7,.39,8.66)
for i in span(-69.86,-34.14,28):box(frame,i,152.23,5.36,.089,.19,8.82)
for z in [1,3.54,6.12,9.62]:box(frame,-52,152.21,z,35.74,.18,.16)
for z in [2.64,6.61]:
 for i in span(-69.86,-34.14,13):win('S',175.445,i,z,1.85,2.19,2)
 for i in span(153,175,7):win('W',-69.85,i,z,1.88,2.22,2)
finish('西南侧 · 玻璃幕墙场馆')
group('05  柳州街 · 东侧楼')
flat(64.4,104,14.4,78.6,16.58)
for i in [-1,1]:
 flat(65.4,104+i*30.95,15.14,16.7,17.78)
for i in range(4):
 z=2.4+i*4.03
 for y in span(65.22,142.9,22):
  if 94<y<105:continue
  win('W',57.2,y,z,2.29,2.06,3)
  if i>0 and random.random()<.2:ac('W',57.2,y+.93,z-1.29)
 for y in span(65,143,22):win('E',71.6 if abs(y-104)<22.6 else 72.97,y,z,1.84,2.13,2)
 for y,f in [(64.7,'N'),(143.3,'S')]:
  for x in span(58,72,4):win(f,y,x,z,1.94,2.02,2)
for y in span(94,105,5):
 box(glass[1],57.14,y,8.92,.21,2.15,14.06)
 box(porc,56.99,y-1,9,.32,.21,14.77)
 for z in range(3,17,2):box(silver,57,y,z,.14,2.14,.07)
entry('W',56.89,99.4,.14,5.25,3.32);box(stone,55.95,99.5,3.76,3.03,9.86,.31)
for y in (77,129):flat(66,y,8,10,19.58)
finish('东侧教学楼 · 中庭竖向窗带')

group('06  操场 · 跑道、足球场及球场')
rubber=M('赭红塑胶','B7634E',texture=9);turf=M('绿茵','579049',texture=4);turf2=M('草坪浅带','77A747',texture=6);green=M('场边缓冲区','608F74',texture=8)
purple=M('球场蓝紫','697FA5',texture=9);peach=M('三秒区','BE7962',texture=7);paint=M('标线','F7F4DF');hoop=M('篮圈','E86530')
def marking(pts,z=.09,width=.105,m=paint):
 for (x,y),(u,v) in zip(pts,pts[1:]):
  t=math.atan2(v-y,u-x);a=sin(t)*width/2;b=cos(t)*width/2
  geo(m,[(x+a,y-b,z),(u+a,v-b,z),(u-a,v+b,z),(x-a,y+b,z)],[(0,1,2,3)])
def arc(x,y,r,t=0,f=360,z=.09,w=.102,m=paint):
 n=max(16,int(abs(f-t)*r*.021));marking([(x+r*cos(radians(t+(f-t)*i/n)),y+r*sin(radians(t+(f-t)*i/n))) for i in range(n+1)],z,w,m)
def outline(x,y,w,d,z=.09,t=.099):
 a=w/2;b=d/2;marking([(x-a,y-b),(x+a,y-b),(x+a,y+b),(x-a,y+b),(x-a,y-b)],z,t)
X=-6.4;Y=102.84;L=23.6
def oval(r):return [(X+s*(L+r*sin(pi*i/90)),Y-s*r*cos(pi*i/90)) for s in (1,-1) for i in range(91)]
prism(rubber,oval(22.45),.023,.018);prism(green,oval(13.65),.042,.01)
for i in range(7):
 a=oval(13.72+1.355*i);marking(a+a[:1],.066,.078)
for s in [-1,1]:
 for x in [X-L,X+L]:marking([(x,Y+s*13.7),(x,Y+s*21.84)],.067)
 for i in range(6):
  r=14.39+1.355*i;t=pi*i*1.35/r
  marking([(X+s*(L+u*sin(t)),Y-s*u*cos(t)) for u in [r-.66,r+.66]],.069)
for i in range(12):slab(turf if i%2==0 else turf2,X-L+i*L/6,Y-13.58,X-L+(i+1)*L/6,Y+13.58,.053,.009)
outline(X,Y,45.4,25.81);marking([(X,Y-12.9),(X,Y+12.9)]);arc(X,Y,3.26)
for s in [-1,1]:
 x=X+s*22.71;arc(x,Y,5.7,90*s,90*s+180)
 for j in [-1,1]:
  rod(white,(x,Y+j*1.6,.08),(x,Y+j*1.6,2.2),.067)
  line(white,[(x,Y+j*1.6,2.2),(x+s*.8,Y+j*1.6,.07),(x,Y+j*1.6,.07)],.046)
 rod(white,(x,Y-1.6,2.2),(x,Y+1.6,2.2),.062)
 for i in range(25):rod(white,(x+s*.79,Y-1.6+i*3.2/24,.07),(x,Y-1.6+i*3.2/24,2.19),.009,4)
 for i in range(16):rod(white,(x+s*.79*(i/15),Y-1.6,2.19-i*.141),(x+s*.79*(i/15),Y+1.6,2.19-i*.141),.008,4)
finish('椭圆跑道与条纹草坪')
def court(x,y):
 box(purple,x,y,.038,27.9,14.82,.043);outline(x,y,27.46,14.48)
 marking([(x,y-7.2),(x,y+7.2)]);arc(x,y,1.8)
 cyl(peach,x,y,.061,1.78,.01,40)
 for s in [-1,1]:
  u=x+s*13.72
  box(peach,u-s*2.85,y,.072,5.7,4.87,.01);outline(u-s*2.85,y,5.7,4.87)
  arc(u-s*5.7,y,1.84);arc(u-s*1.53,y,6.55,90*s,90*s+180)
  box(green,u+s*1.16,y,.31,1.52,1.05,.51)
  line(green,[(u+s*1.42,y,.32),(u+s*.82,y,3.15),(u-s*1.18,y,3.49)],.132)
  box(white,u-s*1.18,y,3.44,.089,1.82,1.11)
  box(aqua,u-s*1.23,y,3.46,.045,1.69,.97)
  box(white,u-s*1.27,y,3.31,.034,.62,.47);box(aqua,u-s*1.29,y,3.31,.034,.5,.35)
  line(hoop,[(u-s*1.505+.23*sin(t*pi/12),y+.23*cos(t*pi/12),3.07) for t in range(25)],.024)
  for t in range(10):rod(white,(u-s*1.505+.23*sin(t*pi/5),y+.23*cos(t*pi/5),3.07),(u-s*1.505+.15*sin((t+1)*pi/5),y+.15*cos((t+1)*pi/5),2.71),.012,5)
box(green,-68.24,103,.025,32.59,37.9,.027)
for y in [94.77,111.48]:court(-68.24,y)
box(green,-2,132.8,.024,88,15.53,.026)
for x in [13.54,28.66]:
 box(purple,x,132.91,.055,11.65,14.27,.023);outline(x,132.91,10.34,13.66);marking([(x-5.17,132.91),(x+5.17,132.91)])
 for s in [-1,1]:
  a=x+s*5.24;rod(green,(a,132.91,0),(a,132.91,2.45),.073)
 for z in [1.63,2.4]:rod(white,(x-5.19,132.91,z),(x+5.19,132.91,z),.033)
 for u in span(-5.19,5.19,65):rod(black,(u+x,132.91,1.63),(u+x,132.91,2.4),.008,4)
 for z in span(1.63,2.4,5):rod(black,(x-5.19,132.91,z),(x+5.19,132.91,z),.009,4)
for x,y in [(-15,132.62),(-5.9,132.62),(16,72),(25.1,72)]:
 outline(x,y,6.1,13.4,.097)
 for d in [-1,1]:
  outline(x,y+3.9*d,5.23,3.87,.096,.076);marking([(x,y+d*2),(x,y+d*6.7)],.098,.072)
 marking([(x-3.04,y),(x+3.04,y)],.098)
finish('篮球架、排球网和场地划线')
group('07  街道、铺装和边界')
site=[(-57,-13.65),(74.7,-13.65),(77,-11.35),(77,179),(-89.5,179),(-89.5,75),(-71,75),(-71,52),(-57,52)]
prism(pav,site,-.75,.764)
prism(grey,[(-57,-23.4),(88,-23.4),(88,-20),(88,179),(-89.5,179),(-89.5,75),(-71,75),(-71,52),(-57,52)],-1.35,.62)
slab(road,-57,-23.4,88,-13.6,-.81,.69);slab(road,77,-14,88,179,-.82,.696)
for x in range(-55,71,6):box(white,x,-18.6,-.113,3,.144,.012)
for y in range(-9,179,6):box(white,82.6,y,-.113,.14,3.56,.018)
for x in span(70,76,9):box(paint,x,-18.56,-.109,.42,9.5,.01)
for y in span(-10,-4,9):box(paint,82.55,y,-.109,10.84,.4,.01)
for x in span(-57,77,134):
 if x<-6.6 or x>2.5:box(grey,x,-13.56,.034,.984,.29,.155)
for y in span(-13,179,192):box(grey,76.86,y,.034,.29,.984,.155)
def fence(x,y,a,b):
 d=math.hypot(a-x,b-y);n=round(d/3.26);f='N' if b==y else 'W';k=y if b==y else x;o=x if b==y else y
 for z,h,w,m in [(.34,.66,.35,brick),(.72,.1,.42,stone),(1,.078,.079,frame),(2,.084,.082,frame)]:wall(f,k,o+d/2,z,d,w,h,m)
 for i in range(n+1):
  u=o+d*i/n;wall(f,k,u,1.13,.456,.451,2.26,brick);wall(f,k,u,2.28,.53,.53,.155,stone)
 for u in span(o,o+d,n*17):wall(f,k,u,1.51,.036,.045,1.48,black)
for pts in [(-56,-9.07,-16,-9.07),(10.99,-9.07,71,-9.07),(71,-9.07,71,62),(74,62,74,178),(-88,178,74,178),(-56,-9,-56,52),(-70,52,-56,52),(-70,52,-70,75),(-88,75,-70,75),(-88,75,-88,178)]:fence(*pts)
finish('北五马路、柳州街与围墙')
def bed(x,y,w,d):
 box(grey,x,y,.112,w,d,.206);box(grass,x,y,.213,w-.34,d-.34,.064)
for s in [-1,1]:
 bed(s*29.47,34.15,17.54,16);bed(s*29.47,1.8,17.38,6.82);bed(s*28.7,-5.56,33,3.52)
bed(28,52.5,18.9,12);bed(62,23,7.9,52);bed(25,148,36.19,2.68);bed(-80.3,148,12.6,51)
for s in [-1,1]:
 for i in range(5):
  x=s*(20.13+i*4.46);box(grey,x,23.28,.42,2.24,.58,.11)
  for dx in (-.84,.84):box(grey,x+dx,23.28,.21,.26,.48,.42)
for z,r,h,m in [(0,2.93,.23,grey),(.23,2.41,.27,stone),(.5,1.22,.39,plinth),(.89,1.03,.27,grey)]:cyl(m,-30,35,z,r,h,44)
rod(silver,(-30,35,1.15),(-30.45,35,3.42),.087,48,1.67)
rod(silver,(-30.45,35,3.42),(-30.51,35,3.85),1.68,48,1.22)
rod(silver,(-30.51,35,3.84),(-30.69,35,4.73),.31,32,.19)
for y in [31,36.4,41.8,47.2,52.6]:
 for x in [-12.82,12.82]:
  cyl(frame,x,y,0,.075,3.34);ball(white,x,y,3.48,.223,.223,.25)
finish('庭院 · 花坛、陀螺雕塑及庭灯')

group('08  行道树、松柏与庭院绿化')
def prototype(i):
 evergreen=i>=5
 rod(bark,(0,0,0),(.16,.05,7.83),.215,9,.068)
 for j in range(21 if evergreen else 16):
  t=j*2.4;h=1.85+j*.31 if evergreen else R(3.7,7.7)
  r=(8.45-h)*.248 if evergreen else R(1,2.38)*(1-.09*max(0,h-6))
  x=r*sin(t);y=r*cos(t);line(bark,[(0,0,max(.71,h-R(1,2.85))),(x*.67,y*.67,h-.76),(x,y,h)],.069,6)
  a=R(.79,1.24) if evergreen else R(1.22,1.84)
  palette=[8,9,9,10,11] if evergreen else [[0,1,1,4,5],[1,2,2,4,6],[1,3,4,4,6],[2,3,4,6,7],[0,1,4,5,6]][i]
  for l in range(10):
   ang=l*2.39;q=a*R(.29,.96);dx=q*sin(ang);dy=q*cos(ang);dz=R(-.47,.63)*a
   k=pick(palette);size=R(.37,.73)*a
   ball(leaves[k],x+dx,y+dy,h+dz,size*.55,size*.55,size*(.35 if evergreen else .57),8,6,.27)
   for b in range(100):
    u=R(0,2*pi);v=R(-1.15,1.2);p=Vector((x+dx,y+dy,h+dz))+Vector((cos(u)*cos(v),sin(u)*cos(v),sin(v)*(.62 if evergreen else 1)))*size*R(.52,1.14)
    A=Vector((R(-.17,.17),R(-.17,.17),R(-.17,.17)));B=Vector((R(-.17,.17),R(-.17,.17),R(-.17,.17)))
    geo(leaves[pick(palette)],[p-A,p+B*.74,p+A,p-B*.74,p+Vector((0,0,.051))],[(0,1,4),(1,2,4),(2,3,4),(3,0,4)])
 return finish('油松' if evergreen else '庭荫树')
trees=[prototype(i) for i in range(8)]
def tree(x,y,h,pine=False):
 src=trees[random.randint(5,7) if pine else random.randint(0,4)];o=bpy.data.objects.new(src.name.split('.')[0],src.data);C.objects.link(o);o.location=world((x,y,.08));o.rotation_euler.z=R(0,2*pi);o.scale=(h/10.6,h/10.6,h/9)
for o in trees:C.objects.unlink(o)
for s in [-1,1]:
 for x in (18.5,24,31,39,46,52):tree(x*s,-5.6,R(6,10),x in [18.5,24])
 for x in (22.4,28.6,35.1):
  tree(x*s,2.37,R(7,11));tree(x*s,28.35,R(6.6,10))
 for x in (22.5,36.78):tree(s*x,39,R(6.5,9.5))
 for y in (31,37,44,51):tree(s*17.5,y,R(5,7),True)
for x in [21,29,35.27]:tree(x,50,R(7.6,10.4))
for x in [-65,-60,-54,-50,-46,-42,-28,-22,-18]:tree(x,68.41,R(4.77,7.9),True)
for y in range(-1,57,7):tree(62,y,R(7,11))
for y in range(-6,178,9):tree(75.15,y,R(5.55,8.36))
for y in range(80,176,8):tree(-85.89,y,R(7,10.43))
for x in range(-78,57,8):
 if x< -70 or x>49:tree(x,175.89,R(5.5,8.4))
for x in [-79,-74,-69,-62,-55,-48,20,28,35,44,53]:tree(x,148,R(5,8.15))
for x in [-48,-41,-31,-23,-15,16.03,24,31.4,39,47,60,69]:
 box(earth,x,-11.87,.033,1.63,1.63,.043);tree(x,-11.87,R(6,9.6));cyl(porc,x,-11.87,.055,.201,1.36,9)
for x,y,w in [(28,55,18),(-30,42,16),(30,42,16),(29,-7.5,31),(-32,-7.5,27),(-30,25.9,16),(30,25.9,16),(26,147,38),(-24,67,17),(-54,67,28)]:
 for xx in span(x-w/2,x+w/2,int(w*2.4)):ball(leaves[pick([1,4,5,6])],xx,y+R(-.25,.25),.61,.57,.55,R(.48,.75),8,5,.24)
finish('常绿树篱及行道树池')
group('09  视角与照明')
def camera(name,loc,target,lens,ortho=0):
 cam=bpy.data.cameras.new(name);cam.lens=lens;cam.clip_end=1600
 o=bpy.data.objects.new(name,cam);C.objects.link(o);o.location=world(loc);o.rotation_euler=(Vector(world(target))-o.location).to_track_quat('-Z','Y').to_euler()
 if ortho:cam.type='ORTHO';cam.ortho_scale=ortho
 return o
cams=[
camera('01  校园鸟瞰',(-144,-202,221),(-14,69,2),43.8),
camera('02  北五马路校门',(7.6,-30.55,2.34),(1.78,-2,6.42),29.3),
camera('03  操场看向礼堂',(-8,145,6.1),(-1,55,5.63),30),
camera('04  蓝瓦红楼',(53,-110,50),(2,13,6),37.4),
camera('05  南侧教学楼',(-53,70,8.7),(-6,154,8.23),33),
camera('06  总平面',(-5,77,370),(-5,77,0),50,324),
camera('07  东南侧全景',(143,303,216),(-5,105,3),38.4)]
cams[0].data.shift_x=-.067
cams[0].data.shift_y=-.028
cams[5].data.shift_x=.01
cams[6].data.shift_x=.035
cams[6].data.shift_y=-.055
S.world=bpy.data.worlds.new('日光');
wn=S.world.node_tree.nodes;wl=S.world.node_tree.links.new
bg=wn['Background'];bg.inputs[0].default_value=rgb('DCE9FF');bg.inputs[1].default_value=.79
sky=wn.new('ShaderNodeTexSky');sky.sky_type='HOSEK_WILKIE';sky.sun_direction=Vector((.35,.49,.81)).normalized();sky.turbidity=2.7
skybg=wn.new('ShaderNodeBackground');wl(sky.outputs[0],skybg.inputs[0]);skybg.inputs[1].default_value=1.22
grad=wn.new('ShaderNodeTexCoord');sep=wn.new('ShaderNodeSeparateXYZ');ramp=wn.new('ShaderNodeValToRGB')
wl(grad.outputs['Normal'],sep.inputs[0]);sub=wn.new('ShaderNodeMath');sub.operation='MULTIPLY';sub.inputs[1].default_value=-1;wl(sep.outputs['Z'],sub.inputs[0]);wl(sub.outputs[0],ramp.inputs[0]);ramp.color_ramp.elements[0].color=rgb('E1EDFB');ramp.color_ramp.elements[1].color=rgb('5594CD');ramp.color_ramp.elements[1].position=.62
wl(ramp.outputs[0],skybg.inputs[0])
mix=wn.new('ShaderNodeMixShader');lp=wn.new('ShaderNodeLightPath');wl(lp.outputs[0],mix.inputs[0]);wl(bg.outputs[0],mix.inputs[1]);wl(skybg.outputs[0],mix.inputs[2]);wl(mix.outputs[0],wn['World Output'].inputs[0])
sun=bpy.data.lights.new('日照','SUN');sun.energy=3.25;sun.color=(1,.89,.76);sun.angle=.103
light=bpy.data.objects.new('日照',sun);C.objects.link(light)
def view(i):
 S.camera=cams[i];light.rotation_euler=Vector((-.55,-.54 if i in (0,1,3,4,5) else .56,-.92)).to_track_quat('-Z','Y').to_euler()
view(0)
S.render.engine='CYCLES'
pref=bpy.context.preferences.addons['cycles'].preferences
try:
 pref.compute_device_type='OPTIX';dev=pref.get_devices_for_type('OPTIX')
 for d in dev:d.use=d.type=='OPTIX'
 if any(d.use for d in dev):S.cycles.device='GPU'
except Exception as err: print(err)
S.cycles.samples=32;S.cycles.use_denoising=True;S.cycles.max_bounces=4;S.cycles.diffuse_bounces=2;S.cycles.sample_clamp_indirect=3
S.render.resolution_x=2400;S.render.resolution_y=1600;S.render.resolution_percentage=100;S.render.image_settings.file_format='PNG';S.render.filepath='//渲染/'
S.view_settings.view_transform='AgX';S.view_settings.look='AgX - Medium High Contrast'
S.render.film_transparent=True
S['校址']='辽宁省沈阳市和平区北五马路41号';S['比例说明']='米制外观复原，北五马路沿局部 X 轴，正北约指向局部 +Y 偏左29°。平面由市文保图和卫星影像估读，高度、遮挡面与庭院为近似。'
doc=bpy.data.texts.new('建模依据与视角')
doc.write("""沈阳市第二十中学   北五马路41号
按 2020 至 2024 年间公开照片中的校园风貌搭建，不对应某一天的现状。相机在第九个集合。按小键盘 0 看当前相机，选择另一台相机后按 Ctrl + 小键盘 0 切换。
主楼轮廓依据沈阳市文保图第22–23页，用图上标注距离和影像像素比例交叉估算。取主楼临街面为前，局部 +X 通向柳州街，局部 +Y 指向北五马路。红楼轴线与真北约相差29度。教学楼层高、屋面背侧、围墙、侧楼、球场划线、绿化、雕塑、装饰文字及材料均有推估，未做室内和周边街区，不可用于工程放样。
沈阳市文化旅游和广播电视局
https://wlgd.shenyang.gov.cn/IGI/DATA/upload/file/2022/07/20/20220720104300475uUl.pdf#page=22
平面辅助参考  Esri World Imagery（仅观察轮廓，未用作贴图）
https://www.arcgis.com/home/item.html?id=10df2279f9684e4a9f6a7f08febac2a9
北五马路校门照片
https://www.sohu.com/a/396275742_120653457
辽宁文明网、央广网操场和南楼照片
https://ln.wenming.cn/zthd/2022wmxyfc/2022czdt/202304/t20230406_6586200.html
https://m.cnr.cn/ln/xw/tp/20220206/t20220206_525734567.html
校园介绍
https://finance.sina.cn/2024-05-31/detail-inawzxzq4306447.d.html""")
for o in list(S.objects):
 if o.type=='MESH' and o.data.users==1 and o.location.length<.001:
  c=sum((Vector(pt) for pt in o.bound_box),Vector())/8
  if c.length>0:
   from mathutils import Matrix
   o.data.transform(Matrix.Translation(-c));o.location=c
for scr in bpy.data.screens:
 for a in scr.areas:
  if a.type=='VIEW_3D':
   v=a.spaces.active;v.clip_end=2500;v.clip_start=.1;v.overlay.show_overlays=False;v.shading.color_type='MATERIAL';v.shading.light='STUDIO';v.shading.show_cavity=True;v.shading.cavity_type='WORLD';v.shading.show_shadows=True;v.shading.show_specular_highlight=False
   v.region_3d.view_location=(0,-77,5);v.region_3d.view_distance=278;v.region_3d.view_rotation=cams[0].rotation_euler.to_quaternion();v.region_3d.view_perspective='CAMERA';v.region_3d.view_camera_zoom=8
for cu in list(bpy.data.curves):
 if cu.users==0:bpy.data.curves.remove(cu)
assert all(o.type!='FONT' for o in S.objects)
for f in font.values():bpy.data.fonts.remove(f,do_unlink=True)
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['2400','32','save']
bpy.context.preferences.filepaths.save_version=0
if 'save' in args:bpy.ops.wm.save_as_mainfile(filepath=str(base/'沈阳市第二十中学·北五马路41号.blend'),compress=True)
S.render.resolution_x=int(args[0]);S.render.resolution_y=int(args[0])*2//3;S.cycles.samples=int(args[1])
for v in args[2:]:
 if not v.isdigit():continue
 i=int(v);view(i);S.render.film_transparent=i in (0,3,5,6);S.render.filepath=str(base/('tmp/test'+v+'.png' if 'draft' in args else ['校园鸟瞰','北五马路校门','操场与礼堂','红楼','南楼','校园平面','东南鸟瞰'][i]+'.png'))
 bpy.ops.render.render(write_still=True)

