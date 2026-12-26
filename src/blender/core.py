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
 if bevel and len(o.data.polygons)<9000 and 'web' not in args:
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
def star(m,x,y,z,r,rot=0):
 vs=[(x+r*(1 if i%2==0 else .382)*sin(rot+pi*i/5),y,z+r*(1 if i%2==0 else .382)*cos(rot+pi*i/5)) for i in range(10)];geo(m,vs+[(x,y-.035,z)],[(10,(i+1)%10,i) for i in range(10)])
def wall(face,k,u,z,w,d,h,m,off=0):
 s=-1 if face in ('N','W') else 1
 if face in ('N','S'):box(m,u,k+s*off,z,w,d,h)
 else:box(m,k+s*off,u,z,d,w,h)
def ac(face,k,u,z):
 def p(m,x,y,a,b,d,t):wall(face,k,u+x,z+y,a,d,b,m,t)
 p(porc,0,0,.8,.49,.4,.24);p(frame,-.12,0,.41,.392,.025,.449)
 for i in range(7):p(grey,-.12,(i-3)*.052,.4,.018,.018,.472)
 for i in [-.28,.28]:p(black,i,-.28,.05,.05,.45,.22)
import numpy as np, json, struct, gzip
assets=base/'tmp'/'assets'
(base/'tmp').mkdir(exist_ok=True)
# 共享网格。每件家具可在 Blender 中单独挪动，窗框和搁板的形体不会反复占用内存。
prototypes={}
def template(title,fn,bevel=0,kind='detail'):
 global V,F,I,mat
 old=V,F,I,mat
 V=[];F=[];I=[];mat={}
 fn()
 o=finish(title)
 # 共用同一份倒角结果，避免渲染时对数千个重复构件分别细分。
 if bevel and 'web' not in args and len(o.data.polygons)<950:
  import bmesh
  bm=bmesh.new();bm.from_mesh(o.data)
  edges=[e for e in bm.edges if e.is_manifold and e.calc_face_angle(0)>.62 and e.calc_length()>bevel*2]
  bmesh.ops.bevel(bm,geom=edges,offset=bevel,segments=2,affect='EDGES',clamp_overlap=True)
  bm.to_mesh(o.data);bm.free();o.data.update()
 o['用途']=kind
 C.objects.unlink(o)
 prototypes[title]=o
 V,F,I,mat=old
 return o
def put(obj,x,y,z,angle=0,sx=1,sy=1,sz=1):
 src=prototypes[obj] if isinstance(obj,str) else obj
 o=src.copy();C.objects.link(o)
 o.location=world((x,y,z));o.rotation_euler.z=-angle;o.scale=(sx,sy,sz)
 return o
def line_up(m,x,y,z,r,profile,n=14):
 # 旋转成型的栏杆、灯罩和花盆
 vs=[(x+r*a*cos(j*2*pi/n),y+r*a*sin(j*2*pi/n),z+b) for a,b in profile for j in range(n)]
 fs=[(k*n+j,k*n+(j+1)%n,(k+1)*n+(j+1)%n,(k+1)*n+j) for k in range(len(profile)-1) for j in range(n)]
 geo(m,vs,fs+[list(reversed(range(n))),list(range(len(vs)-n,len(vs)))])
def rounded(m,x,y,z,w,d,h,r=.022,n=4):
 pts=[(x+a*(w/2-r)+r*cos((k+j/n)*pi/2),y+b*(d/2-r)+r*sin((k+j/n)*pi/2)) for k,(a,b) in enumerate([(1,1),(-1,1),(-1,-1),(1,-1)]) for j in range(n+1)]
 prism(m,pts,z-h/2,h)
def anglebox(m,x,y,z,w,d,h,t):
 co=cos(t);si=sin(t)
 prism(m,[(x+a*co-b*si,y+a*si+b*co) for a,b in [(-w/2,-d/2),(w/2,-d/2),(w/2,d/2),(-w/2,d/2)]],z-h/2,h)
def orient(face,k,u,off=0):
 s=-1 if face in ('N','W') else 1
 return (u,k+s*off) if face in ('N','S') else (k+s*off,u)
def yaw(face):return {'S':0,'W':pi/2,'N':pi,'E':-pi/2}[face]
def onwall(src,face,k,u,z,off=0,sx=1,sy=1,sz=1):
 return put(src,*orient(face,k,u,off),z,yaw(face),sx,sy,sz)
texts={}
def label(txt,x,y,z,w,h,m=None,face='N',ft='STXINGKA',thick=.012):
 m=m or gold;key=(txt,ft,m.name,thick)
 if key not in texts:texts[key]=[]
 texts[key].append((C,x,y,z,w,h,face))
def typeset():
 # 同一句话只转网格一次，工程内不依赖用户电脑的字体
 pending=[]
 for (txt,ft,ma,thick),instances in texts.items():
  if ft not in font:font[ft]=bpy.data.fonts.load('C:/Windows/Fonts/'+ft+'.ttf')
  cu=bpy.data.curves.new(txt,'FONT');cu.body=txt;cu.font=font[ft];cu.size=1
  cu.align_x='CENTER';cu.align_y='CENTER';cu.extrude=thick;cu.resolution_u=4
  o=bpy.data.objects.new(txt,cu);C.objects.link(o);cu.materials.append(bpy.data.materials[ma])
  pending.append((o,instances))
 bpy.context.view_layer.update()
 for o,instances in pending:
  me=bpy.data.meshes.new_from_object(o);me.name=o.name
  lo=np.min(o.bound_box,axis=0);hi=np.max(o.bound_box,axis=0)
  from mathutils import Matrix
  me.transform(Matrix.Translation(-Vector((hi+lo)*.5)))
  for coll,x,y,z,w,h,f in instances:
   ob=bpy.data.objects.new(o.name,me);coll.objects.link(ob);ob.location=world((x,y,z))
   side,roll=f if isinstance(f,tuple) else (f,0)
   ob.rotation_euler=(0,0,0) if side=='UP' else (pi/2,0,-yaw(side))
   if roll:ob.rotation_euler.rotate_axis('Z',roll)
   ob.scale=(w/max(hi[0]-lo[0],.001),h/max(hi[1]-lo[1],.001),1)
   ob['用途']='字'
  bpy.data.objects.remove(o,do_unlink=True)
 for cu in list(bpy.data.curves):
  if cu.users==0:bpy.data.curves.remove(cu)
 for f in font.values():bpy.data.fonts.remove(f,do_unlink=True)

# 同一坐标系提供网页使用的楼板、坡道和碰撞轮廓
ground=[];obstacles=[];lights=[];stations=[];destinations=[]
def block(x1,y1,x2,y2,z,h):
 obstacles.append([min(x1,x2),min(y1,y2),max(x1,x2),max(y1,y2),z,z+h])
def stop(x,y,z,w,d,h=2):block(x-w/2,y-d/2,x+w/2,y+d/2,z,h)
def barrier(f,k,u,z,w,d,h=3,off=0):
 x,y=orient(f,k,u,off)
 stop(x,y,z,w if f in 'NS' else d,d if f in 'NS' else w,h)
def floor(x1,y1,x2,y2,z,z2=None,axis=1):
 # z 和 z2 是顺指定轴的行走标高。双跑楼梯按两个方向分别记录。
 if z2 is None:z2=z
 if (x1>x2 if axis==0 else y1>y2):z,z2=z2,z
 ground.append([min(x1,x2),min(y1,y2),max(x1,x2),max(y1,y2),z,z2,axis])
def deck(m,x1,y1,x2,y2,z,h=.24,ceiling=True):
 slab(m,x1,y1,x2,y2,z-h,h)
 if ceiling:slab(lime,x1,y1,x2,y2,z-h-.025,.024)
 floor(x1,y1,x2,y2,z)
def cutdeck(m,x1,y1,x2,y2,z,cuts,h=.24):
 rects=[(x1,y1,x2,y2)]
 for a,b,c,d in cuts:
  result=[]
  for u,v,w,t in rects:
   aa=max(a,u);bb=max(b,v);cc=min(c,w);dd=min(d,t)
   if aa>=cc or bb>=dd:result.append((u,v,w,t));continue
   result.extend([(u,v,aa,t),(cc,v,w,t),(aa,v,cc,bb),(aa,dd,cc,t)])
  rects=result
 for a,b,c,d in rects:
  if c-a>.005 and d-b>.005:deck(m,a,b,c,d,z,h)
def area(x,y,z,w,d,power,col=(1,.911,.792),aim=None):
 data=bpy.data.lights.new('漫射灯','AREA');data.shape='RECTANGLE';data.size=w;data.size_y=d
 data.energy=power;data.color=col;data.cycles.max_bounces=3
 o=bpy.data.objects.new('室内灯光',data);C.objects.link(o);o.location=world((x,y,z))
 if aim:o.rotation_euler=(Vector(world(aim))-o.location).to_track_quat('-Z','Y').to_euler()
 lights.append([x,y,z,w,d,power,*col])
 return o
def station(name,location,look,lens=21,exposure=1.1,sun=1,region='红楼'):
 stations.append((name,location,look,lens,exposure,sun,region))
def uvmap(me):
 # 物理尺寸投影。砖缝、木纹与墙体拆分处保持连续。
 if not any(m.get('tile') for m in me.materials):return
 n=len(me.loops);v=np.empty((len(me.vertices),3),'f');me.vertices.foreach_get('co',v.ravel())
 ids=np.empty(n,'i');me.loops.foreach_get('vertex_index',ids);points=v[ids]
 count=len(me.polygons);norm=np.empty((count,3),'f');me.polygons.foreach_get('normal',norm.ravel())
 repeats=np.empty(count,'i');me.polygons.foreach_get('loop_total',repeats)
 axis=np.repeat(np.argmax(np.abs(norm),1),repeats)
 mi=np.empty(count,'i');me.polygons.foreach_get('material_index',mi)
 scale=np.repeat(np.array([m.get('tile',1.) for m in me.materials],'f')[mi],repeats)
 uv=me.uv_layers.new(name='实尺投影',do_init=False)
 coords=np.column_stack((np.where(axis==0,points[:,1],points[:,0]),np.where(axis==2,points[:,1],points[:,2])))/scale[:,None]
 if any(m.name.startswith('图书角') for m in me.materials):
  which=np.repeat(np.array([m.name.startswith('图书角') for m in me.materials])[mi],repeats)
  coords[which]=coords[which][:,::-1]
 if me in foliage_uv:
  mask=np.repeat(np.array(['mask' in m for m in me.materials])[mi],repeats)
  coords[mask]=foliage_uv[me]
 uv.data.foreach_set('uv',np.ascontiguousarray(coords,'f').ravel())
