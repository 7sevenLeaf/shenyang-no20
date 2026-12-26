"""同一张 CC0 天空贴图转换成网页背景。"""
from pathlib import Path
import bpy
src=Path(__file__).resolve().parents[1]
im=bpy.data.images.load(str(src/'tmp/assets/kloofendal_38d_partly_cloudy_puresky.hdr'))
scene=bpy.context.scene
scene.view_settings.view_transform='AgX'
scene.view_settings.look='AgX - Medium High Contrast'
scene.view_settings.exposure=-.26
scene.render.image_settings.file_format='WEBP';scene.render.image_settings.quality=91
(src/'docs/maps').mkdir(exist_ok=True)
im.save_render(str(src/'docs/maps/sky.webp'),scene=scene)
