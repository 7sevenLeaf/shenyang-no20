# 透视相机与等距柱状全景共享同一视点。图中前方为全景的经度零点。
import math
S.render.resolution_x=int(args[0]);S.cycles.samples=int(args[1])
S.render.use_persistent_data=True
S.cycles.use_auto_tile=True
S.cycles.tile_size=1024
# 渲染时保留可见建筑，远处窗内不足一个像素的家具不再参与光线计算。
def hide_small():
 locs=[cams[int(v)].location for v in args[2:] if v.isdigit()]
 for o in S.objects:
  if o.type=='MESH' and o.get('用途') in ('detail','ceiling') and o.data.users>3:
   if not any((v-o.location).length<35 and abs(v.z-o.location.z)<8 for v in locs):
    o.hide_render=True
hide_small()
if S.cycles.samples<17:S.cycles.adaptive_threshold=.1
names=['校园鸟瞰','北五马路校门','操场与礼堂','红楼','南楼','校园平面','东南鸟瞰']+[s[0] for s in stations]
for v in args[2:]:
 if not v.isdigit():continue
 i=int(v);view(i)
 pano='pano' in args
 S.render.resolution_y=int(args[0])//2 if pano else int(args[0])*2//3
 if pano:
  S.render.film_transparent=False
  S.camera.data.type='PANO';S.camera.data.panorama_type='EQUIRECTANGULAR'
  _,loc,to,*_=stations[i-7]
  S.camera.rotation_euler=(pi/2,0,math.atan2(loc[0]-to[0],loc[1]-to[1]))
 out='tmp/test'+v if 'draft' in args else 'tmp/pano'+v if pano else '南楼近景' if i==27 else names[i]
 S.render.filepath=str(base/(out+'.png'))
 print('渲染',i,names[i],flush=True)
 bpy.ops.render.render(write_still=True)
