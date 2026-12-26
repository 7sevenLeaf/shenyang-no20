"""从校园建模脚本输出网页数据。共享普通房间和家具的顶点，仅传输各个实例的变换。"""
import numpy as np, bpy, json, math
from pathlib import Path
from collections import defaultdict
S=bpy.context.scene
base=Path(__file__).resolve().parents[1] if Path(__file__).name=='export.py' else base
# 鸟瞰默认隐藏的街景也要参与依赖图更新，否则重载工程后会得到单位矩阵。
if S.timeline_markers:S.frame_set(2)
for c in S.collection.children:
 if c.name.startswith('10 '):
  c.hide_viewport=False
  for o in c.objects:o.hide_viewport=False
bpy.context.view_layer.update()
maps=['brick_wall_11','wood_floor_worn','white_plaster_02','natural_walnut_veneer','oak_veneer_01','terrazzo_tiles','floor_tiles_04','brick_wall_09','grey_plaster_03','concrete_pavement','asphalt_04','leafy_grass','old_wooden_floor_01','rough_linen','pine_bark','stone_block_wall','jacaranda_tree','fir_tree_01','campus_print']
def record_material(m):
 tex=m.get('albedo')
 return [m.name,*list(m.diffuse_color)[:3],m.roughness,m.metallic,m.get('emit',0.),m.get('clear',0.),maps.index(tex) if tex else -1,float(m.get('normal',0.)),*list(m.get('gain',(1,1,1)))]
mlist=list(bpy.data.materials)
m_n={m:i for i,m in enumerate(mlist)}
raw=base/'tmp/data';raw.mkdir(parents=True,exist_ok=True)
with (raw/'meta.json').open('w',encoding='utf8') as fp:json.dump(dict(maps=maps,materials=[record_material(m) for m in mlist]),fp,ensure_ascii=False)
def read(rows,tag,dtype,n=1):
 out=np.empty((len(rows),n),dtype);rows.foreach_get(tag,out.ravel());return out if n>1 else out.ravel()
def gl(xyz):
 return np.column_stack([xyz[:,0],xyz[:,2],-xyz[:,1]])
P=np.array([[1,0,0],[0,0,1],[0,-1,0]],dtype='f')
data=defaultdict(list)
for o in S.objects:
 if o.type!='MESH':continue
 w=o.matrix_world
 groupname=o.users_collection[0].name.split(' ')[0]
 typ=o.get('用途','structure')
 if o.name.startswith(('庭荫树','油松')):typ='tree'
 if groupname=='10' and typ=='structure':
  assert (w.translation-o.location).length<.001 and w.translation.length>1, '请开启街景后再导出 '+o.name
 data[o.data,groupname,typ].append([*gl(np.array([w.translation]))[0].tolist(),*(P@np.array(w.to_3x3())@P.T).ravel().tolist()])
objs=[]
for j,((me,g,typ),t) in enumerate(data.items()):
 # 读取未应用倒角的原始网格，保留平滑轮廓和印刷字形
 me.calc_loop_triangles()
 v=gl(read(me.vertices,'co','f',3))
 loops=read(me.loops,'vertex_index','i')
 ids=read(me.loop_triangles,'polygon_index','i')
 idx=read(me.loop_triangles,'loops','i',3)
 # 曲面沿相邻的细分面平滑，门框、盒体和窗台棱线保留硬边。
 if typ=='structure':
  me.shade_smooth()
  me.set_sharp_from_angle(angle=math.radians(31))
 n=gl(read(me.corner_normals,'vector','f',3))
 mi=np.array([m_n[m] for m in me.materials],dtype=np.int32)[read(me.polygons,'material_index','i')]
 uv=read(me.uv_layers.active.data,'uv','f',2) if me.uv_layers else np.zeros((len(loops),2),'f')
 objs.append(dict(name=me.name,g=g,kind=typ,count=len(idx),t=t))
 np.savez(raw/(str(j)+'.npz'),p=v[loops],tri=idx,uv=uv,m=mi[ids],n=n,face=ids)
(raw/'scene.json').write_text(json.dumps(objs,ensure_ascii=False),encoding='utf8')
print('网页场景',len(objs),'批次',sum(s['count'] for s in objs),'个三角形',flush=True)
