group('09  视角与照明')
def camera(name,loc,target,lens,ortho=0):
 cam=bpy.data.cameras.new(name);cam.lens=lens;cam.clip_end=1600
 o=bpy.data.objects.new(name,cam);C.objects.link(o);o.location=world(loc);o.rotation_euler=(Vector(world(target))-o.location).to_track_quat('-Z','Y').to_euler()
 if ortho:cam.type='ORTHO';cam.ortho_scale=ortho
 return o
cams=[
camera('01  校园鸟瞰',(-144,-202,221),(-14,69,2),43.8),
camera('02  北五马路校门',(4.976,-23.364,1.889),(1.986,-2,5.673),19.96),
camera('03  操场看向礼堂',(-8,145,6.1),(-1,55,5.63),30),
camera('04  蓝瓦红楼',(53,-110,50),(2,13,6),37.4),
camera('05  南侧教学楼',(32,70,8.7),(-16,154,8.23),33),
camera('06  总平面',(-5,77,370),(-5,77,0),50,324),
camera('07  东南侧全景',(143,303,216),(-5,105,3),38.4)]
cams[0].data.shift_x=-.067
cams[0].data.shift_y=-.028
cams[5].data.shift_x=.01
cams[6].data.shift_x=.035
cams[6].data.shift_y=-.055
for i,(name,loc,to,lens,exp,side,region) in enumerate(stations):cams.append(camera('%02d  %s'%(i+8,name),loc,to,lens))
S.world=bpy.data.worlds.new('沈阳晴日')
wn=S.world.node_tree.nodes;wl=S.world.node_tree.links.new
bg=wn['Background']
env=wn.new('ShaderNodeTexEnvironment');env.image=bpy.data.images.load(str(assets/'kloofendal_38d_partly_cloudy_puresky.hdr'))
env.location=(-730,310);bg.location=(-240,210)
wl(env.outputs[0],bg.inputs[0]);bg.inputs[1].default_value=.632
sun=bpy.data.lights.new('日照','SUN');sun.energy=3.274;sun.color=(1,.909,.804);sun.angle=.051
light=bpy.data.objects.new('日照',sun);C.objects.link(light)
S.render.engine='CYCLES'
pref=bpy.context.preferences.addons['cycles'].preferences
try:
 pref.compute_device_type='OPTIX';dev=pref.get_devices_for_type('OPTIX')
 for d in dev:d.use=d.type=='OPTIX'
 if any(d.use for d in dev):S.cycles.device='GPU'
except Exception as err:print(err)
S.cycles.samples=72;S.cycles.use_denoising=True;S.cycles.max_bounces=7;S.cycles.diffuse_bounces=4
S.cycles.transparent_max_bounces=28;S.cycles.sample_clamp_indirect=5;S.cycles.glossy_bounces=3
S.cycles.use_adaptive_sampling=True;S.cycles.adaptive_threshold=.025
S.render.resolution_x=2400;S.render.resolution_y=1600;S.render.resolution_percentage=100
S.render.image_settings.file_format='PNG';S.render.filepath='//渲染/'
S.view_settings.view_transform='AgX';S.view_settings.look='AgX - Medium High Contrast'
def view(i):
 if len(S.timeline_markers)==len(cams):
  S.frame_set(i+1)
 S.camera=cams[i];S.render.film_transparent=i in (0,3,5,6)
 side=stations[i-7][5] if i>=7 else (1 if i==2 else -1)
 S.view_settings.exposure=stations[i-7][4] if i>=7 else (.413 if i==1 else .162)
 light.rotation_euler=Vector(((.236 if i in [1,13] else .616) if i in [1,13,21] else -.532,side*.73,-.94)).to_track_quat('-Z','Y').to_euler()
 if 'street_collection' in globals():street_collection.hide_render=i in (0,3,5,6)
view(0)
