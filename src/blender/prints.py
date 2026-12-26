"""照片能辨认边框与主题，读不清的内容改为独立排印的校园阅读、运动和学习小品。"""
printed=M('展板 · 纸面印刷','e3dfd4',.762)
printed['albedo']='campus_print'
node=printed.node_tree.nodes.new('ShaderNodeTexImage')
node.location=(-168,351)
node.image=bpy.data.images.load(str(assets/'campus_print.png'))
printed.node_tree.links.new(node.outputs[0],printed.node_tree.nodes['Principled BSDF'].inputs['Base Color'])
def print_template(name,items,framefn=None):
 # 版芯对齐网页模型压缩后的纹理坐标，边缘留出缩小过滤用的出血。
 def fixture():
  if framefn:framefn()
  for n,x,y,z,w,h in items:
   geo(printed,[(x-w/2,y,z-h/2),(x+w/2,y,z-h/2),(x+w/2,y,z+h/2),(x-w/2,y,z+h/2)],[(3,2,1,0)])
 me=template(name,fixture).data
 uv=me.uv_layers.new(name='印刷版面',do_init=False)
 for face,(n,*_) in zip(list(me.polygons)[-len(items):],items):
  u=(1+42*(n%6))/256
  v=1-(1+63*(n//6))/256
  assert face.normal.y<-.99
  for j,(a,b) in zip(face.loop_indices,[(0,60),(40,60),(40,0),(0,0)]):
   uv.data[j].uv=(u+a/256,v-b/256)
def wall_sheet():
 box(black,0,0,0,.612,.065,.876)
 box(paper,0,.036,0,.568,.012,.828)
def notice_frame():
 box(frame,0,0,0,2.34,.06,.916)
 box(jade,0,.034,0,2.28,.018,.852)
 for u in [-.864,-.432,0,.432,.864]:
  box(paper,u,.044,0,.362,.01,.543)
  for s in (-1,1):
   rod(gold,(u+.149*s,.053,.244),(u+.149*s,.061,.244),.008,7)
for i in range(24):
 w,h,y=(.56,.821,.043) if 6<=i<=13 else (1,1,0)
 print_template('校园小品%02d'%i,[(i,0,y,0,w,h)],wall_sheet if 6<=i<=13 else None)
for name,cards in [('公示栏',[14,15,16,17,18]),('读书栏',[2,3,4,5,19]),('教室侧栏',[18,6,7,8,9]),('运动栏',[17,21,22,23,20])]:
 print_template(name,[(n,-.864+.432*j,.051,0,.361,.542) for j,n in enumerate(cards)],notice_frame)
