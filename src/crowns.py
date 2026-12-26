"""把工程中原有的树和花丛从八个方向正交渲染，供网页远景使用。"""
import bpy,math,sys,json
from pathlib import Path
from mathutils import Vector
base=Path(__file__).resolve().parents[1]
src=bpy.context.scene
plants={o.data.name:o.data for o in src.objects if o.type=='MESH' and o.name.startswith(('庭荫树','油松','花叶灌木','花叶绿篱'))}
assert len(plants)==10,plants.keys()
out=base/'tmp/crowns';out.mkdir(exist_ok=True)
s=bpy.data.scenes.new('远处树冠')
bpy.context.window.scene=s
s.world=src.world
s.render.engine='CYCLES'
s.render.film_transparent=True
s.render.image_settings.file_format='PNG'
s.render.image_settings.color_mode='RGBA'
s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast'
s.view_settings.exposure=.51
s.cycles.max_bounces=3;s.cycles.diffuse_bounces=2;s.cycles.transparent_max_bounces=34
s.cycles.samples=16;s.cycles.use_denoising=True;s.cycles.adaptive_threshold=.072
s.cycles.use_auto_tile=True;s.cycles.tile_size=768
p=bpy.context.preferences.addons['cycles'].preferences
try:
 p.compute_device_type='OPTIX'
 devices=p.get_devices_for_type('OPTIX')
 for d in devices:d.use=d.type=='OPTIX'
 if any(d.use for d in devices):s.cycles.device='GPU'
except Exception as err:print(err)
sun=bpy.data.lights.new('晴日','SUN')
sun.energy=3.16;sun.color=(1,.934,.832);sun.angle=.11
light=bpy.data.objects.new('晴日',sun);s.collection.objects.link(light)
light.rotation_euler=Vector((.382,.473,-.947)).to_track_quat('-Z','Y').to_euler()
cam=bpy.data.cameras.new('正交');cam.type='ORTHO';cam.ortho_scale=8
s.camera=bpy.data.objects.new('正交',cam);s.collection.objects.link(s.camera)
s.camera.rotation_euler=(math.pi/2,0,0)
s.camera.location=(4,-7,2.5)
s.render.resolution_x=8*512;s.render.resolution_y=5*512;s.render.resolution_percentage=100
records={}
for page in range(2):
 pageitems=[]
 for row,(name,mesh) in enumerate(sorted(plants.items())[page*5:page*5+5]):
  radius=max(math.hypot(v.co.x,v.co.y) for v in mesh.vertices)
  z=[v.co.z for v in mesh.vertices]
  size=max(radius*2,max(z)-min(z))*1.052
  mid=(max(z)+min(z))*.5
  records[name]=[page*5+row,size,mid]
  for j in range(8):
   obj=bpy.data.objects.new(name,mesh)
   obj.rotation_euler.z=math.pi*.25*j
   obj.scale=(1/size,)*3
   obj.location=(j+.5,0,4.5-row-mid/size)
   s.collection.objects.link(obj);pageitems.append(obj)
 print('正在渲染',page,len(pageitems),flush=True)
 s.render.filepath=str(out/(str(page)+'.png'))
 bpy.ops.render.render(write_still=True,scene=s.name)
 for obj in pageitems:s.collection.objects.unlink(obj)
(out/'plants.json').write_text(json.dumps(records,ensure_ascii=False),encoding='utf8')
