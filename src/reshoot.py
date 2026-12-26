"""从已打包工程渲染，同一组只需载入一次 Blender。"""
import bpy,sys,json,math,time
from pathlib import Path
from mathutils import Vector
from math import pi
base=Path(__file__).resolve().parents[1];S=bpy.context.scene
(base/'tmp').mkdir(exist_ok=True)
schedule=base/'tmp/walk.json'
if not schedule.is_file():schedule=base/'docs/walk.json'
args=sys.argv[sys.argv.index('--')+1:]
stations=json.loads(schedule.read_text(encoding='utf8'))['stations']
cams=sorted([o for o in S.objects if o.type=='CAMERA'],key=lambda o:o.name)
street_collection=[c for c in bpy.data.collections if c.name.startswith('10 ')][0]
street_collection.hide_viewport=False
print('读取模型',len(cams),'打包',len([i for i in bpy.data.images if i.packed_file]),flush=True)
assert len(cams)==len(stations)+7
assert not [i.name for i in bpy.data.images if i.source=='FILE' and not i.packed_file and i.users]
light=next(o for o in S.objects if o.type=='LIGHT' and o.data.type=='SUN')
studio=(base/'src/blender/studio.py').read_text(encoding='utf-8-sig')
exec(studio[studio.index('S.render.engine='):])
exec((base/'src/blender/render.py').read_text(encoding='utf-8-sig'))
