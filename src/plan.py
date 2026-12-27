"""从打包的校区模型渲染正射底图。与漫游共用米制坐标，保留校门外的街道。"""
from pathlib import Path
import bpy

base=Path(__file__).resolve().parents[1]
scene=bpy.context.scene
# 使用带街景的帧，独立设置相机，保留原工程的 33 个视角。
scene.frame_set(2)
camera=next(o for o in scene.objects if o.type=='CAMERA' and o.name.startswith('06 '))
next(m for m in scene.timeline_markers if m.frame==2).camera=camera
scene.camera=camera
scene.animation_data_clear()
camera.location=(-4,-78,370)
camera.rotation_euler=(0,0,0)
camera.data.shift_x=camera.data.shift_y=0
camera.data.ortho_scale=336
prefs=bpy.context.preferences.addons['cycles'].preferences
prefs.compute_device_type='OPTIX'
devices=prefs.get_devices_for_type('OPTIX')
for device in devices:device.use=device.type=='OPTIX'
if any(device.use for device in devices):scene.cycles.device='GPU'
scene.render.engine='CYCLES'
scene.cycles.samples=32
scene.cycles.use_denoising=True
scene.cycles.max_bounces=4
scene.render.resolution_x=scene.render.resolution_y=2688
scene.render.resolution_percentage=100
scene.view_settings.exposure=.16
scene.render.film_transparent=False
scene.render.image_settings.file_format='WEBP'
scene.render.image_settings.quality=91
scene.render.image_settings.color_mode='RGB'
scene.render.filepath=str(base/'docs/maps/plan.webp')
bpy.ops.render.render(write_still=True)
