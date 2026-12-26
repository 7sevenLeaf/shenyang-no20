"""沿各层的实际地坪向家具和墙脚发射半球光线，在近处存储细腻的接触阴影。"""
import numpy as np, json, gzip, math, time, sys
from pathlib import Path
from PIL import Image
base=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(base/'tmp/py'))
from embreex import rtcore_scene,mesh_construction
raw=base/'tmp/data'
read=lambda path:json.loads(path.read_text(encoding='utf8'))
sc=read(raw/'scene.json')
mt=read(raw/'meta.json')['materials']
nav=read(base/'tmp/walk.json')
t0=time.monotonic()
def log(*a):print(round(time.monotonic()-t0,2),*a,flush=True)
def setup():
 rt=rtcore_scene.EmbreeScene()
 opaque=np.array([m[6]==0 and m[7]==0 for m in mt])
 count=0
 for i,o in enumerate(sc):
  if o['g']=='10' or o['kind'] in ['字','ceiling','window']:continue
  if o['name'].startswith(('一摞','吊盆','公示','书排','水杯','方格','窗扇','双管','束起','奖杯','花叶','课堂','挂钟','车木','讲台 ·','电脑','嵌入式')):continue
  with np.load(raw/(str(i)+'.npz')) as a:
   v=a['p'][a['tri'][opaque[a['m']]]]
  if o['kind']=='tree':v=v[v[:,:,1].min(1)<1.66]
  if not len(v):continue
  size=np.max(v,axis=1)-np.min(v,axis=1)
  long=size.max(axis=1)
  keep=(long>(.028 if o['g']=='02' else .102))&(size.sum(axis=1)-long>.014)
  v=v[keep]
  if not len(v):continue
  for start in range(0,len(o['t']),60):
   def transform(ts):
    tr=np.array(ts,'f')
    return v@tr[3:].reshape(3,3).T+tr[:3]
   vs=np.concatenate([transform(t) for t in o['t'][start:start+60]],axis=0)
   vs=vs[vs[:,:,1].max(1)>.102]
   if not len(vs):continue
   mesh_construction.TriangleMesh(rt,np.ascontiguousarray(vs,'f'))
   count+=len(vs)
 log('地面附近的遮光面',count)
 return rt
def render():
 rt=setup()
 # 按实际标高打包。地图只覆盖有楼板的区域，留出四边，避免插值时串层。
 layers={}
 for x,y,x1,y1,z,t,_ in nav['ground']:
  if abs(t-z)>.001 or z<.22:continue
  key=round(z,2)
  layers.setdefault(key,[]).append([x,y,x1,y1,z])
 unit=1./16;gap=4
 rect=[]
 for k,rows in layers.items():
  # 把同一标高的独立建筑分开
  for zone in [0,1,2]:
   group=[r for r in rows if (2 if r[1]>145 else 1 if r[0]>56 else 0)==zone]
   if not group:continue
   if k in [2.35,6.38,6.39,10.41,10.42,14.46,7.41]:continue
   x0,y0,x1,y1,_=zip(*group)
   x0=math.floor(min(x0)/unit)*unit;y0=math.floor(min(y0)/unit)*unit
   x1=math.ceil(max(x1)/unit)*unit;y1=math.ceil(max(y1)/unit)*unit
   w=int((x1-x0)/unit);h=int((y1-y0)/unit)
   rect.append((x0,y0,w,h,group,zone,unit))
 # 室外远处按 12.5 厘米采样，校名墙、石球及门廊脚下加密到 3.125 厘米。
 for zone,x0,y0,w,h,rate in [(3,-90,-24,168,204,8),(4,-24,-15,48,12,32)]:
  rect.append((x0,y0,w*rate,h*rate,[[x0,y0,x0+w,y0+h,.023]],zone,1./rate))
 width=4096;cursor=[0]*width
 atlas=[];offsets=[]
 for x0,y0,w,h,rows,zone,spacing in sorted(rect,key=lambda t:-t[2]):
  best,x=min((max(cursor[x:x+w+2*gap]),x) for x in range(0,width-w-2*gap,8))
  y=best
  cursor[x:x+w+2*gap]=[y+h+gap*2]*(w+gap*2)
  offsets.append([x0,y0,rows[0][-1],zone,x+gap,y+gap,w,h,spacing])
  atlas.append((x0,y0,w,h,rows,x+gap,y+gap,spacing,zone))
 height=max(cursor)
 assert height<=4096,(height,offsets)
 log('地坪阴影图',width,height,len(atlas))
 img=np.full((height,width),255,'u1')
 rng=np.random.default_rng(41)
 for j,(x0,y0,w,h,rows,x,y,spacing,zone) in enumerate(atlas):
  zbuf=np.full((h,w),-1,'f')
  for x1,y1,x2,y2,z in rows:
   sl=lambda a,b,c:slice(max(0,round((a-c)/spacing)-1),round((b-c)/spacing)+1)
   zbuf[sl(y1,y2,y0),sl(x1,x2,x0)]=z
  yy,xx=np.where(zbuf>0)
  for start in range(0,len(yy),65536):
   u,v=xx[start:start+65536],yy[start:start+65536]
   p=np.column_stack([x0+(u+.5)*spacing,zbuf[v,u]+.024,y0+(v+.5)*spacing]).astype('f')
   if zone>=3:p[(p[:,2]<-13.61)|(p[:,0]>77),1]=-.089
   total=np.zeros(len(u),'f')
   samples=48 if zone==4 else 32
   for k in range(samples):
    a=(k+.5)/samples
    azi=k*2.3999632297
    d=np.array([math.cos(azi)*math.sqrt(1-a),math.sqrt(a),math.sin(azi)*math.sqrt(1-a)],'f')
    jitter=rng.uniform(-.32*spacing,.32*spacing,(len(u),3)).astype('f');jitter[:,1]=0
    ray=rt.run(p+jitter,np.broadcast_to(d,p.shape).copy(),query='DISTANCE')
    total+=.58*np.clip(1.-ray*.715,0.,1.)+.42*np.clip(1.-ray*3.79,0.,1.)
   img[y+v,x+u]=np.rint(255-232*total/samples).astype('u1')
  log('楼层',j,rows[0][-1],len(xx))
 out=base/'docs/maps'
 # 石球底座和校门外铺装的明暗必须分明，不能在变换到世界坐标前就剔除低矮几何。
 a,b,_,_,u,v,_,_,s=next(t for t in offsets if t[3]==4)
 def pixel(x,y):return img[v+int((y-b)/s),u+int((x-a)/s)]
 assert pixel(.275,-11.91)<125 and pixel(.275,-12.98)>185, '校门石球下方缺少接触阴影'
 Image.fromarray(img).save(out/'floor.webp',quality=92,method=5)
 (out/'floor.json').write_text(json.dumps(dict(size=[width,height],offsets=offsets),separators=(',',':')),encoding='utf8')
 log('完成', (out/'floor.webp').stat().st_size)
if __name__=='__main__':render()
