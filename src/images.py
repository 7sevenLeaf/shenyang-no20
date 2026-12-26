"""输出校园室内外各相机对应的网页预览和全景。文件名与相机索引保持一致。"""
from pathlib import Path
import sys, json
from PIL import Image
base=Path(__file__).resolve().parents[1]
(base/'tmp').mkdir(exist_ok=True)
schedule=base/'tmp/walk.json'
if not schedule.is_file():schedule=base/'docs/walk.json'
out=base/'docs'
for p in ['pano','preview','maps']:(out/p).mkdir(exist_ok=True)
def encode(src,dst,w,q=88):
 if not src.exists():return
 with Image.open(src) as im:
  im.thumbnail((w,w), Image.Resampling.LANCZOS)
  if im.mode=='RGBA' and im.getextrema()[3]==(255,255):im=im.convert('RGB')
  im.save(dst,quality=q,method=5)
  print(dst.name,dst.stat().st_size,flush=True)
def app():
 names=['校园鸟瞰','北五马路校门','操场与礼堂','红楼','南楼','校园平面','东南鸟瞰']
 records=json.loads(schedule.read_text(encoding='utf8'))
 for i,n in enumerate(names+[j[0] for j in records['stations']]):
  if 'pano' in sys.argv and i>=7:
   dst=out/'pano'/f'{i}.webp';src=base/'tmp'/f'pano{i}.png'
   if src.is_file() and (not dst.exists() or dst.stat().st_mtime<src.stat().st_mtime):encode(src,dst,6144,92)
  if 'still' in sys.argv:
   source=base/(n+'.png') if i!=27 else base/'南楼近景.png'
   encode(source,out/f'{i}.webp',2432,90)
   encode(source,out/'preview'/f'{i}.webp',428,78)
 if 'crowns' in sys.argv:
  # 保留树木枝梢的半透明边缘，8 个方向 × 10 个原型。每格 256 像素。
  sheet=Image.new('RGBA',(2048,2560))
  for page in range(2):
   with Image.open(base/'tmp/crowns'/f'{page}.png') as im:
    assert im.size==(4096,2560)
    sheet.paste(im.resize((2048,1280),Image.Resampling.LANCZOS),(0,page*1280))
  sheet.save(out/'maps/crowns.webp',quality=92,method=5)
 if 'maps' in sys.argv or 'print' in sys.argv:
  encode(base/'tmp/assets/campus_print.png',out/'maps/18.webp',3072,96)
 if 'maps' in sys.argv:
  names=json.loads((base/'tmp/data/meta.json').read_text(encoding='utf8'))['maps']
  for i,name in enumerate(names):
   if name=='campus_print':continue
   if name in ('jacaranda_tree','fir_tree_01'):
    with Image.open(base/'tmp/assets'/(name+'-diff.jpg')) as color, Image.open(base/'tmp/assets'/(name+'-alpha.jpg')) as mask:
     layer=color.convert('RGBA')
     layer.putalpha(mask.convert('L'))
     layer.save(out/'maps'/f'{i}.webp',quality=91,method=5)
    continue
   for suf,role in [('','Diffuse'),('n','nor_gl')]:
    if suf and i not in [0,1,5,7,8,9,10,11,12,14,15]:continue
    res='2k' if i<2 else '1k'
    encode(base/'tmp/assets'/f'{name}-{role}-{res}.jpg',out/'maps'/f'{i}{suf}.webp',512 if suf else 1024 if i<2 else 768,84 if suf else 88)
if __name__=='__main__':app()
