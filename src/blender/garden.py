group('08  行道树、松柏与庭院绿化')
# 近看有独立的分杈和枝叶。透明枝梢来自 Poly Haven，对应两种树冠。
def branch_material(name,atlas,gain):
 m=bpy.data.materials.new(name);m.diffuse_color=rgb('506437' if atlas=='jacaranda_tree' else '2b432d')
 m['mask']=atlas;m['albedo']=atlas;m['gain']=gain;m.roughness=.74
 n=m.node_tree.nodes;link=m.node_tree.links.new
 def node(typ,x,y):
  item=n.new('ShaderNode'+typ);item.location=x,y;return item
 def texture(role,y):
  path=assets/(atlas+'-'+role+'.jpg')
  if path not in images:images[path]=bpy.data.images.load(str(path))
  item=node('TexImage',-1160,y);item.image=images[path];item.extension='CLIP'
  if role=='alpha':item.image.colorspace_settings.name='Non-Color'
  return item.outputs[0]
 p=n.get('Principled BSDF');p.location=(-300,250);p.inputs['Roughness'].default_value=.79;p.inputs['Specular IOR Level'].default_value=.23
 color=node('MixRGB',-761,502);color.blend_type='MULTIPLY';color.inputs[0].default_value=1
 link(texture('diff',500),color.inputs[1]);color.inputs[2].default_value=(*gain,1.)
 link(color.outputs[0],p.inputs['Base Color'])
 tr=node('BsdfTransparent',-391,820)
 trans=node('BsdfTranslucent',-317,530);link(color.outputs[0],trans.inputs[0])
 mix=node('MixShader',32,491);mix.inputs[0].default_value=.296;link(p.outputs[0],mix.inputs[1]);link(trans.outputs[0],mix.inputs[2])
 cut=node('Math',-724,919);cut.operation='GREATER_THAN';cut.inputs[1].default_value=.446;link(texture('alpha',932),cut.inputs[0])
 out=node('MixShader',325,724);link(cut.outputs[0],out.inputs[0]);link(tr.outputs[0],out.inputs[1]);link(mix.outputs[0],out.inputs[2])
 target=n.get('Material Output');target.location=654,717;link(out.outputs[0],target.inputs[0])
 return m
sprays=[branch_material('复叶枝梢 '+str(i),'jacaranda_tree',gain) for i,gain in enumerate([(.704,.847,.805),(.49,.608,.54),(.858,.926,.792),(.954,1.102,.875),(.435,.545,.477)])]
needles=[branch_material('针叶枝梢 '+str(i),'fir_tree_01',gain) for i,gain in enumerate([(.492,.702,.539),(.623,.843,.725),(.417,.596,.474)])]
def prototype(i):
 rng=random.Random(418+i);rr=rng.uniform;ch=rng.choice
 evergreen=i>=5;coords=[]
 # 叶片贴图内的有效枝梢轮廓。顺序会因 Blender 的 y 轴反转而翻转。
 def sprig(root,axis,up,ma):
  du=axis;dv=up
  if evergreen:
   poly=[(1-(v-.21)/.38,u/.442-.902,u,1-v) for u,v in [(.179,.59),(.177,.206),(.62,.206),(.62,.59)]]
  else:
   poly=[(.0,-.116,.149,.79),(.165,-.121,.299,.791),(.273,-.495,.397,.989),
    (.91,-.495,.934,.989),(1,-.161,.998,.824),(1,.481,.998,.515),(.402,.481,.499,.515),
    (.263,.26,.382,.639),(.0,.064,.149,.751)]
  pts=[root+du*q+dv*r for q,r,_,_ in poly]
  geo(ma,pts,[tuple(range(len(poly)))])
  coords.extend([(u,v) for a,b,u,v in poly[::-1]])
 n=23 if evergreen else 14
 a=Vector((0,0,0));ts=[a]
 for k in range(1,12):
  b=Vector((.092*sin(k*.59+i),.152*sin(k*.41+1.94*i),k*.749))
  rod(bark,a,b,.196*(1-(k-1)/12)**.667,10,.196*(1-k/12)**.667)
  a=b;ts.append(b)
 for j in range(n):
  az=j*2.39996+rr(-.241,.241)
  height=1.983+j*.273 if evergreen else 2.005+(j/n)**1.361*5.622
  r=rr(.87,1.22)*(.33*(8.6-height)+.347) if evergreen else rr(2.159,3.09)*min(1,(9.33-height)**.615*.659)
  start=ts[min(10,int(height/.749))];up=rr(.154,.615) if evergreen else rr(1.817,3.131)*(8.941-height)**.36*.59
  tip=start+Vector((r*cos(az),r*sin(az),up))
  middle=start.lerp(tip,.49)+Vector((rr(-.22,.22),rr(-.22,.22),.17 if not evergreen else -.35))
  rod(bark,start,middle,.062,7,.043);rod(bark,middle,tip,.043,6,.012)
  for l in range(10 if evergreen else 14):
   frac=rr(.39,1.046) if not evergreen else rr(.11,.996)
   d=middle.lerp(tip,(frac-.49)/.51) if frac>.49 else start.lerp(middle,frac/.49)
   theta=az+rr(.34,1.862)*(1 if l%2==0 else -1)
   leng=rr(.326,1.221)*((1-frac*.76)*r*.682 if evergreen else 1.152)
   vec=Vector((leng*cos(theta),leng*sin(theta),rr(-.321,.425) if evergreen else rr(-.24,1.326)))
   twig=d+vec
   rod(bark,d,twig,.019,5,.007)
   for k in range(6 if evergreen else 9):
    p=twig.lerp(d,rr(-.074,.731))
    ang=theta+rr(-1.886,1.89)
    pitch=rr(-.631,.59) if evergreen else rr(-1.02,.865)
    length=rr(.491,.889) if evergreen else rr(.625,1.392)
    axis=Vector((cos(ang)*cos(pitch),sin(ang)*cos(pitch),sin(pitch)))
    roll=rr(-1.267,1.45)
    right=Vector((-sin(ang),cos(ang),0));v=right*cos(roll)+axis.cross(right)*sin(roll)
    sprig(p,axis*length,v*length*(.863 if evergreen else .613),ch(needles if evergreen else sprays))
 o=finish('油松' if evergreen else '庭荫树')
 # uvmap 在给树皮生成米制贴图后写回独立的枝叶坐标。
 foliage_uv[o.data]=np.asarray(coords,'f')
 return o
foliage_uv={}

trees=[prototype(i) for i in range(8)]
def tree(x,y,h,pine=False):
 stop(x,y,0,.409,.411,h*.54)
 # 树池边框与树篦，避免行道树直接穿过铺砖。
 if (abs(x)==17.5 and 30<=y<=53) or (abs(y-68.41)<.01) or (x==62 and y>52):
  box(earth,x,y,.021,1.17,1.17,.018)
  for s in (-1,1):
   box(grey,x+.613*s,y,.055,.092,1.309,.083)
   box(grey,x,y+.613*s,.055,1.137,.092,.083)
  for a in span(-.57,.57,19):
   clearance=.299 if abs(a)<.24 else 0
   for s in (-1,1):box(frame,x+a,y+s*(.281+clearance*.5),.046,.028,.563-clearance,.021)
 src=trees[random.randint(5,7) if pine else random.randint(0,4)];o=bpy.data.objects.new(src.name.split('.')[0],src.data);C.objects.link(o);o.location=world((x,y,.006));o.rotation_euler.z=R(0,2*pi);o.scale=(h/10.6,h/10.6,h/9)
for o in trees:C.objects.unlink(o)
for s in [-1,1]:
 for x in (18.5,24,31,39,46,52):tree(x*s,-5.6,R(6,10),x in [18.5,24])
 for x in (22.4,28.6,35.1):
  if x>30:tree(x*s,2.37,R(7,10))
  tree(x*s,28.35,R(6.6,10))
 for x in (22.5,36.78):tree(s*x,39,R(6.5,9.5))
 for y in (31,37,44,51):tree(s*17.5,y,R(5,7),True)
for x in [21,29,35.27]:tree(x,50,R(7.6,10.4))
for x in [-65,-60,-54,-50,-46,-42,-28,-22,-18]:tree(x,68.41,R(4.77,7.9),True)
for y in range(-1,57,7):tree(62,y,R(7,11))
for y in range(-6,178,9):tree(75.15,y,R(5.55,8.36))
for y in range(80,176,8):tree(-85.89,y,R(7,10.43))
for x in (-84,-77,52,59):tree(x,175.89,R(5.5,8.4))
for x in [-79,-74,-69,-62,-55,-48,50,57]:tree(x,148,R(5,8.15))
for x in [-48,-41,-31,-23,-15,12.977,24,31.4,39,47,60,69]:
 box(earth,x,-11.87,.033,1.63,1.63,.043);tree(x,-11.87,10.78 if x==12.977 else R(6,9.6));cyl(porc,x,-11.87,.055,.201,1.36,9)
for x in [9.014,-10.963]:
 tree(x,-3.481 if x>0 else -2.843,9.821 if x>0 else 10.272)
 o=C.objects[-1]
 o.scale.x*=1.215;o.scale.y*=1.066
# 照片中，门房屋顶后方还露出沿街树冠。调整树干位置，避开门卫室实体。
tree(-7.931,-2.541,9.638)
o=C.objects[-1];o.scale.x*=1.126
# 旗台两侧的阔叶树遮住两翼，给台阶和通道让出净宽。
for xx,yy,height in [(13.835,60.527,11.87),(18.721,60.331,10.86),(23.881,60.242,10.73),(29.63,60.128,11.51)]:
 tree(xx,yy,height)
 for s in [-1,1]:
  box(grey,xx+s*.784,yy,.148,.118,1.672,.249)
  box(grey,xx,yy+s*.784,.148,1.453,.118,.249)
 box(earth,xx,yy,.107,1.451,1.45,.177)
 stop(xx,yy,0,1.59,1.61,.292)
hedgerows=[]
for x,y,w in [(28,55,18),(-30,42,16),(30,42,16),(29,-7.5,31),(-32,-7.5,27),(-30,25.9,16),(30,25.9,16),(-52.21,147,35.7),(-24,67,17),(-54,67,28)]:
 for xx in span(x-w/2,x+w/2,int(w*1.863)):
  hedgerows.append((xx,y))
 stop(x,y,0,w,.778,.793)
finish('常绿树篱及行道树池')
# 校牌前的矮灌木、碎叶与花簇
petal=M('校牌花坛 · 月季','a23b34',.52)
def lowerhedge():
 for i in range(87):
  a=R(0,pi*2);r=R(.015,.32);h=R(.145,.348)-r*.213
  u=r*sin(a);v=r*cos(a)
  rod(leaves[0],(u*.69,v*.69,0),(u,v,h),.006,4)
  for j in range(5):
   a+=2.625
   height=h-j*.025
   geo(petal if i%4==1 else pick(leaves[0:7]),[(u,v,height),(u+.065*cos(a),v+.069*sin(a),height+.043),(u+.096*cos(a+.421),v+.092*sin(a+.421),height+.073),(u+.036*cos(a+1.53),v+.04*sin(a+1.53),height+.046)],[(0,1,2,3)])
template('花叶灌木',lowerhedge)
for y in [-10.823,-10.377,-9.969]:
 for x in span(2.496,11.208,21):put('花叶灌木',x,y,.23,R(0,6.2),1,1,R(.79,1.167))
# 小叶绿篱。深色内叶承接阴影，表面每簇细枝按朝向展开。
def hedge():
 rng=random.Random(37)
 def at(a,r,h):return (r*cos(a),r*sin(a),h)
 for i in range(89):
  a=i*2.3999;r=rng.uniform(.18,.436);h=rng.uniform(.42,.924)-.87*(r-.22)
  u,v,_=at(a,r,h)
  line(bark,[(.017,.008,0),(u*.65,v*.65,h*.48),(u,v,h)],.009,4)
  for j in range(7):
   a+=2.4
   b=a+rng.uniform(.283,.78);h1=h-.049*j
   ma=rng.choice([0,1,5,4,1,4,0,5] if j>2 else [1,2,6,4,5,1,6])
   geo(leaves[ma],[(u,v,h1),(u+.101*cos(a-.371),v+.101*sin(a-.371),h1+.043),
    (u+.173*cos(a),v+.173*sin(a),h1+.099),(u+.103*cos(b),v+.103*sin(b),h1+.067),
    (u+.115*cos(a),v+.115*sin(a),h1+.068)],[(0,1,4),(4,1,2),(0,4,3),(4,2,3)])
template('花叶绿篱',hedge)
rng=random.Random(182)
for x,y in hedgerows:
 put('花叶绿篱',x,y+rng.uniform(-.064,.068),.033,rng.uniform(0,6.28),rng.uniform(.97,1.18),rng.uniform(1.06,1.21),rng.uniform(.87,1.23))
