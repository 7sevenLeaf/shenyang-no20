"""沈阳市第二十中学，北五马路41号老校区。请在 Blender 后台运行。
x 沿主立面向柳州街，y 向操场，z 向上。Blender 中反转 y 以保持右手系，单位为米。
"""
from pathlib import Path
import sys, time
time_origin=time.time()
root=Path(__file__).resolve().parent/'src'/'blender'
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['2400','48','save']
for part in ('core','materials','legacy','construction','prints','furniture','reading','main','gate',
             'grounds','auditorium','arts','annex','east','south','garden','street','studio','record','delivery'):
 path=root/(part+'.py')
 if path.exists():
  print('构建',part,round(time.time()-time_origin,2),flush=True)
  exec(compile(path.read_text(encoding='utf-8-sig'),str(path),'exec'),globals())
