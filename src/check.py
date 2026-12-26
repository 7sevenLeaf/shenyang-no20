"""在 Blender 后台验证发布版工程已经包含材质、视点和建模依据。"""
from pathlib import Path
import bpy,math,json
import numpy as np
base=Path(__file__).resolve().parents[1]
scene=bpy.context.scene
pics=[i for i in bpy.data.images if i.source=='FILE' and i.users]
assert len(pics)>=54 and all(m.packed_file and m.packed_file.size>0 for m in pics), '请重新将所有贴图打包'
assert all(im.filepath.startswith('//') and all(s.filepath.startswith('//') for s in im.packed_files) for im in pics),'应使用相对路径'
assert any(im.name.startswith('campus_print.') for im in pics)
for obj in scene.objects:
 if obj.type=='MESH' and any(m.get('albedo')=='campus_print' for m in obj.data.materials):
  assert obj.matrix_world.determinant()>0 and obj.data.uv_layers.active.name=='印刷版面', '展板不可反写 '+obj.name
assert not bpy.utils.blend_paths(packed=False),'工程有未打包的外部引用'
assert '建模依据与视角' in bpy.data.texts
assert '北五马路41号' in scene['校址']
assert scene.render.engine=='CYCLES'
assert not any(o.type=='FONT' for o in scene.objects)
assert any(o.name.startswith('沈 阳 市') for o in scene.objects)
assert all(any(c.name.startswith(prefix+' ') and len(c.objects)>0 for c in scene.collection.children)
           for prefix in ['01','02','03','03B','04','04B','05','06','07','08','09','10'])
for mesh in bpy.data.meshes:
 assert len(mesh.polygons)>0 and len(mesh.vertices)>0,mesh.name
 coords=np.empty(len(mesh.vertices)*3,dtype='f')
 mesh.vertices.foreach_get('co',coords)
 assert np.isfinite(coords).all(),mesh.name
for obj in scene.objects:
 assert all(math.isfinite(x) for v in obj.matrix_world for x in v),obj.name
 if obj.type=='MESH' and obj.name.startswith(('油松','庭荫树')):
  assert all(x>.25 for x in obj.scale),'树池中的行道树缩放异常 '+obj.name
cams=sorted([o for o in scene.objects if o.type=='CAMERA'],key=lambda o:o.name)
stations=json.loads((base/'docs/walk.json').read_text(encoding='utf8'))['stations']
assert len(cams)==len(stations)+7
for i,(name,(x,y,z),to,*_) in enumerate(stations,7):
 cam=cams[i]
 assert cam.name.endswith(name),cam.name
 assert math.dist(cam.location,(x,-y,z))<.001,cam.name
assert scene.camera==cams[0]
assert len(scene.timeline_markers)==len(cams)
street=next(c for c in scene.collection.children if c.name.startswith('10 '))
assert not street.hide_render and not street.hide_viewport
for i,cam in enumerate(cams):
 scene.frame_set(i+1)
 assert scene.camera==cam,cam.name
 cut=i in [0,3,5,6]
 assert scene.render.film_transparent==cut,cam.name
 assert all(o.hide_render==cut and o.hide_viewport==cut for o in street.objects),cam.name
 if i>=7:assert abs(scene.view_settings.exposure-stations[i-7][4])<.00001,cam.name
scene.frame_set(1)
print('工程检查通过，共有',len(scene.objects),'个物体、',len(bpy.data.meshes),'个共享网格、',len(cams),'个相机、',len(pics),'份内嵌素材。')
