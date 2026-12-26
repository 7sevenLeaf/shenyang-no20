from mathutils import Matrix
typeset()
done=set()
for o in list(S.objects):
 if o.type!='MESH' or o.data in done:continue
 done.add(o.data);uvmap(o.data)
 if o.data.users==1 and o.location.length<.001:
  c=sum((Vector(pt) for pt in o.bound_box),Vector())/8
  if c.length>0:o.data.transform(Matrix.Translation(-c));o.location=c
for scr in bpy.data.screens:
 for a in scr.areas:
  if a.type=='VIEW_3D':
   v=a.spaces.active;v.clip_end=2500;v.clip_start=.035;v.overlay.show_overlays=False;v.shading.color_type='MATERIAL';v.shading.light='STUDIO';v.shading.show_cavity=True;v.shading.cavity_type='WORLD';v.shading.show_shadows=True;v.shading.show_specular_highlight=False
   v.region_3d.view_location=(0,-77,5);v.region_3d.view_distance=278;v.region_3d.view_rotation=cams[0].rotation_euler.to_quaternion();v.region_3d.view_perspective='CAMERA';v.region_3d.view_camera_zoom=8
S['校址']='辽宁省沈阳市和平区北五马路41号'
S['建模说明']='旧址公开照片与文保图复原。建筑标高、房间位置及动线是估测值。'
print('材质',len(bpy.data.materials),'网格',len(done),'物体',len(S.objects),'面',sum(len(x.polygons) for x in done),'秒',time.time()-time_origin,flush=True)
nav=dict(ground=ground,obstacles=obstacles,stations=stations,lights=lights)
(base/'tmp/walk.json').write_text(json.dumps(nav,ensure_ascii=False,separators=(',',':')),encoding='utf8')
bpy.context.preferences.filepaths.save_version=0
if 'save' in args:
 exec(compile((root/'presets.py').read_text(encoding='utf-8-sig'),'相机预设','exec'),globals())
 bpy.ops.file.pack_all()
 exec(compile((root/'pack.py').read_text(encoding='utf-8-sig'),'打包贴图','exec'),globals())
 street_collection.hide_viewport=False
if 'web' in args:
 path=base/'src'/'export.py'
 exec(compile(path.read_text(encoding='utf-8-sig'),str(path),'exec'),globals())
if 'cached' in args:
 bpy.ops.wm.save_as_mainfile(filepath=str(base/'tmp'/'preview.blend'),compress=True)
if 'blank' not in args:
 path=root/'render.py'
 exec(compile(path.read_text(encoding='utf-8-sig'),str(path),'exec'),globals())
