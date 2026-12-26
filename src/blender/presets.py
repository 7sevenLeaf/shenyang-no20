# 每一帧都是独立的取景预设，工程无需加载任何启动脚本。
def presets():
 S.frame_start=1
 S.frame_end=len(cams)
 street_collection.hide_viewport=False
 behind=list(street_collection.objects)
 last=None
 for i,cam in enumerate(cams):
  frame=i+1
  view(i)
  marker=S.timeline_markers.new(cam.name,frame=frame)
  marker.camera=cam
  S.view_settings.keyframe_insert(data_path='exposure',frame=frame)
  light.keyframe_insert(data_path='rotation_euler',frame=frame)
  if S.render.film_transparent!=last:
   last=S.render.film_transparent
   S.render.keyframe_insert(data_path='film_transparent',frame=frame)
   for o in behind:
    o.hide_render=o.hide_viewport=last
    for attr in ('hide_render','hide_viewport'):o.keyframe_insert(data_path=attr,frame=frame)
 street_collection.hide_render=False
 S.frame_set(1)
 S.camera=cams[0]
presets()
