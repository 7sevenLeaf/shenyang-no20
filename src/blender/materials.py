# 色彩按照片中相邻的白漆、石材和深色木作关系调整。以米定义材质周期。
averages={'asphalt_04':'85817e','brick_wall_11':'6a5945','brick_wall_09':'a08370','concrete_pavement':'7f7466',
'floor_tiles_04':'c6a578','grey_plaster_03':'998770','leafy_grass':'978359','natural_walnut_veneer':'887d71',
'oak_veneer_01':'a17e57','old_wooden_floor_01':'9b6736','pine_bark':'665240','rough_linen':'91abcd',
'stone_block_wall':'3e2d1d','terrazzo_tiles':'896c56','white_plaster_02':'8d877a','wood_floor_worn':'89582e'}
images={}
def imfile(key,role):
 res='2k' if (assets/(key+'-'+role+'-2k.jpg')).exists() and key in ('brick_wall_11','wood_floor_worn') else '1k'
 return assets/(key+'-'+role+'-'+res+'.jpg')
def M(name,h,rough=.62,metal=0,texture=None,tile=2,normal=.47,emit=0,clear=0):
 m=bpy.data.materials.new(name);m.diffuse_color=rgb(h)
 n=m.node_tree.nodes;link=m.node_tree.links.new;b=n.get('Principled BSDF');p=b.inputs
 b.location=(230,120);n.get('Material Output').location=(580,120)
 p['Base Color'].default_value=rgb(h);p['Roughness'].default_value=rough;p['Metallic'].default_value=metal
 m.roughness=rough;m.metallic=metal
 def node(t,x,y):
  a=n.new('ShaderNode'+t);a.location=(x,y);return a
 if isinstance(texture,str):
  m['albedo']=texture;m['tile']=float(tile);m['normal']=normal
  def tex(role,y):
   path=imfile(texture,role)
   if path not in images:
    im=bpy.data.images.load(str(path));images[path]=im
    if role!='Diffuse':im.colorspace_settings.name='Non-Color'
   t=node('TexImage',-1010,y);t.image=images[path];t.interpolation='Linear';return t.outputs[0]
  def mul(a,v,y):
   t=node('MixRGB',-435,y);t.blend_type='MULTIPLY';t.inputs[0].default_value=1;link(a,t.inputs[1]);t.inputs[2].default_value=v;return t.outputs[0]
  vals=[x/y for x,y in zip(rgb(h),rgb(averages[texture]))]
  m['gain']=vals[:3];color=mul(tex('Diffuse',430),vals,430)
  link(color,p['Base Color'])
  roughmap=tex('Rough',90)
  r=node('MapRange',-435,95);r.inputs[3].default_value=max(.025,rough-.23);r.inputs[4].default_value=min(.99,rough+.21)
  link(roughmap,r.inputs[0]);link(r.outputs[0],p['Roughness'])
  t=node('NormalMap',-435,-170);t.inputs[0].default_value=normal;link(tex('nor_gl',-230),t.inputs[1]);link(t.outputs[0],p['Normal'])
 elif texture:
  c=node('TexCoord',-1050,-120);a=node('TexNoise',-820,80)
  link(c.outputs['Object'],a.inputs[0]);a.inputs['Scale'].default_value=texture;a.inputs['Detail'].default_value=4
  b1=node('Bump',-235,-180);b1.inputs['Strength'].default_value=.24;b1.inputs['Distance'].default_value=.012
  link(a.outputs[0],b1.inputs['Height']);link(b1.outputs[0],p['Normal'])
  r=node('ValToRGB',-430,195);link(a.outputs[0],r.inputs[0]);link(r.outputs[0],p['Base Color'])
  for e,t in zip(r.color_ramp.elements,[.62,1.35]):e.color=tuple(x*t for x in rgb(h)[:3])+(1,)
 if emit:
  m['emit']=emit;p['Emission Color'].default_value=rgb(h);p['Emission Strength'].default_value=emit
  m.cycles.emission_sampling='NONE'
 if clear:
  # 薄窗玻璃让日光直射穿透，反射量随视角增加，窗框和投影使用实体。
  m['clear']=clear
  tr=node('BsdfTransparent',-165,465);tr.inputs[0].default_value=tuple(1-(1-v)*clear for v in rgb(h))
  f=node('LayerWeight',-760,746);f.inputs[0].default_value=.5
  q=node('Math',-536,779);q.operation='POWER';q.inputs[1].default_value=4.74;link(f.outputs['Facing'],q.inputs[0])
  fr=node('Math',-325,849);fr.operation='MULTIPLY_ADD';fr.inputs[1].default_value=.746;fr.inputs[2].default_value=.046 if clear<.4 else .111
  link(q.outputs[0],fr.inputs[0])
  gl=node('BsdfAnisotropic',-165,665);gl.inputs['Color'].default_value=rgb('eef7ff');gl.inputs['Roughness'].default_value=rough
  mx=node('MixShader',232,610);link(fr.outputs[0],mx.inputs[0]);link(tr.outputs[0],mx.inputs[1]);link(gl.outputs[0],mx.inputs[2]);link(mx.outputs[0],n.get('Material Output').inputs[0])
 return m
brick=M('老红楼 · 红砖','925249',.78,0,'brick_wall_11',2.84,.86)
darkbrick=M('勒脚 · 烧结砖','774037',.75,0,'brick_wall_11',2.84,.82)
red=M('后建校舍 · 红瓷面砖','93463d',.62,0,'brick_wall_09',2.15,.48)
stone=M('石灰石雕花','d8cdbb',.68,0,'white_plaster_02',2.5,.4)
white=M('象牙白烤漆','ecebe6',.38)
porc=M('铝塑板','d3d7d7',.4)
grey=M('花岗岩','989896',.54,0,'grey_plaster_03',2.3,.5)
pav=M('庭院铺地','a5a19b',.73,0,'concrete_pavement',4.2,.85)
black=M('墨色金属','1e232a',.38,.43)
frame=M('铝合金 · 炭灰','363c41',.34,.44)
glass=[M('深色反光玻璃 %d'%i,c,.16,.39) for i,c in enumerate(['405167','586978','354050','576a7b','3c5460','344256'])]
aqua=M('湖蓝镜面','447b8c',.15,.54)
pane=M('窗玻璃 · 透光','95b3c4',.036,clear=.254)
curtainwall=M('青蓝色中空幕墙','73b6c7',.042,clear=.52)
blue=M('卷边蓝瓦','4a769d',.41,.14,6);blue2=M('正脊及收边','345776',.42,.29)
silver=M('拉丝不锈钢','bcc4c5',.26,.74)
gold=M('校名 · 鎏金','e5b265',.29,.54)
scar=M('朱红油漆','b02926',.4)
flag=M('五星红旗','dc1d1f')
yellowcloth=M('旗帜 · 黄绸','ffde33',.723)
plinth=M('黑色磨光石','2b292b',.23,.17,5)
road=M('沥青','606360',.78,0,'asphalt_04',4.7,.64)
grass=M('庭院草坪','738253',.81,0,'leafy_grass',2.1,.86)
earth=M('树池','57422e',texture=6);bark=M('榆树皮','625044',.92,0,'pine_bark',1.1,.92)
leaves=[M('庭院叶 %02d'%i,c,.72) for i,c in enumerate(['324329','506436','637432','879645','537036','3d542c','717f43','95a751','1e3527','2c432e','344f37','435639'])]
for m in leaves:
 b=m.node_tree.nodes.get('Principled BSDF');b.inputs['Subsurface Weight'].default_value=0
 m['leaf']=True
# 室内
lime=M('暖白石灰墙','dfdfdb',.82,0,'white_plaster_02',3.7,.14)
ivory=M('浅米色护墙板','dad5bb',.39)
tile=M('教室抛光地砖','dad0bb',.22,0,'floor_tiles_04',3.5,.23)
terrazzo=M('老楼水磨石','7d7e7b',.297,0,'terrazzo_tiles',2.45,.315)
border=M('黑色踢脚线','2e2d30',.28,0,'grey_plaster_03',1.9,.33)
oak=M('橡木书架','be9160',.46,0,'oak_veneer_01',1.66,.46)
maple=M('榉木桌面','b37d44',.29,0,'oak_veneer_01',1.68,.195)
nut=M('深色木门及窗框','4c302b',.32,0,'natural_walnut_veneer',1.82,.35)
walnut=M('胡桃木扶手','703d26',.25,0,'natural_walnut_veneer',1.4,.35)
boards=M('图书角 · 木地板','855836',.377,0,'wood_floor_worn',2.55,.71)
parquet=M('体育馆 · 运动地板','c7a472',.26,0,'old_wooden_floor_01',3.5,.39)
curtain=M('米白窗帘','d4d4c5',.89,0,'rough_linen',1.12,.49)
cream=M('米黄卷帘','f2cb8a',.82,0,'rough_linen',.79,.39,emit=.29)
patina=M('窗台 · 水绿','6e8274',.27,0,'grey_plaster_03',1.46,.42)
chalk=M('搪瓷教学板','213936',.6,0,'white_plaster_02',1.26,.32)
metal=M('灰色喷塑钢架','a2a9ab',.334,.217)
plastic=M('深蓝座椅','263460',.273)
locker=M('蓝灰色储物柜','516797',.38,.12)
paper=M('纸张','efebda',.7)
lamp=M('荧光灯管','fff9ed',.21,emit=8.7)
opal=M('乳白玻璃灯','fff1d6',.21,emit=3.4)
jade=M('绿色标牌','127052',.45)
book_colors=[M('书脊 %02d'%j,c) for j,c in enumerate('ab3936 ece4d1 e9e4dd 334762 354572 263041 808262 d8b676 628588 5b3932 5d7761 7d343c'.split())]
linen=M('枣红色绒布','7f1722',.85,0,'rough_linen',1.5,.55)
