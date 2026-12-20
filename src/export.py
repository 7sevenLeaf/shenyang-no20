import bpy,bmesh
from pathlib import Path
s=bpy.context.scene
# Limit foliage for phones, preserving the shared branch and crown meshes.
seen=set()
for o in s.objects:
 if o.type!='MESH' or o.data in seen:continue
 me=o.data;seen.add(me)
 if o.name.startswith(('庭荫树','油松')):
  b=bmesh.new();b.from_mesh(me)
  bmesh.ops.delete(b,geom=[v for v in b.verts if len(v.link_faces)==2 and len(v.link_edges)==3],context='VERTS')
  bmesh.ops.delete(b,geom=[v for v in b.verts if not v.link_faces],context='VERTS')
  b.to_mesh(me);b.free()
for m in bpy.data.materials:
 c=m.diffuse_color[:];p=m.node_tree.nodes.get('Principled BSDF')
 for l in list(m.node_tree.links):
  if l.to_node==p:m.node_tree.links.remove(l)
 p.inputs['Base Color'].default_value=c
 p.inputs['Metallic'].default_value*=.28
 m.use_backface_culling=False
bpy.ops.export_scene.gltf(filepath=str(Path(__file__).resolve().parents[1]/'docs/campus.glb'),export_format='GLB',export_cameras=False,export_lights=False,export_apply=False,export_extras=False,export_yup=True)

