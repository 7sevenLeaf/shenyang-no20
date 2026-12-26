"""从打包好的工程取出用于重新建模或导出网页的素材。"""
from pathlib import Path
import bpy
folder=Path(__file__).resolve().parents[1]/'tmp'/'assets'
folder.mkdir(parents=True,exist_ok=True)
saved=0
for image in bpy.data.images:
 if image.source!='FILE' or not image.packed_file:continue
 path=folder/Path(image.filepath.replace(chr(92),'/')).name
 if path.suffix.lower() not in ('.jpg','.hdr','.png'):continue
 data=image.packed_file.data
 if not path.is_file():path.write_bytes(data)
 elif path.read_bytes()!=data:raise ValueError('本地有改动，请先保留这一份 '+str(path))
 saved+=1
print('已核对内嵌素材',saved,'份')
