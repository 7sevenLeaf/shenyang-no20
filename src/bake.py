"""将 Blender 的米制几何打包为分块索引网格，并离线计算静态遮蔽和日照。
输入通过校园建模.py 的 web 选项生成。Python 3.12 + numpy + embreex。
"""
import json,struct,gzip,time,sys,math
import numpy as np
from pathlib import Path
from collections import defaultdict
base=Path(__file__).resolve().parents[1];raw=base/'tmp/data';out=base/'docs'
if (base/'tmp/py').exists():sys.path.insert(0,str(base/'tmp/py'))
from embreex import rtcore_scene,mesh_construction
t0=time.monotonic()
def log(*msg):print(round(time.monotonic()-t0,2),*msg,flush=True)
def js(d):return json.dumps(d,ensure_ascii=False,separators=(',',':'),allow_nan=False)
def rounded(data):
 if type(data)==list or type(data)==tuple:return [rounded(i) for i in data]
 if type(data)==dict:return {k:rounded(v) for k,v in data.items()}
 if type(data) in (float,np.float32,np.float64):return round(float(data),5)
 if type(data) in (np.int32,np.int64):return int(data)
 return data
meta=json.loads((raw/'meta.json').read_text(encoding='utf8'))
scene=json.loads((raw/'scene.json').read_text(encoding='utf8'))
nav=json.loads((base/'tmp/walk.json').read_text(encoding='utf8'))
mats=meta['materials']
transparent=np.array([v[7]>0 for v in mats])
glow=np.array([v[6]>0 for v in mats])
spray=np.array([16<=v[8]<=17 for v in mats])
# 常用批次
def read(i):
 with np.load(raw/(str(i)+'.npz')) as f:return {name:f[name] for name in f.files}
def transform(v,t):
 m=np.array(t,'f')
 return v@m[3:].reshape((3,3)).T+m[:3]
def outlines(a):
 p=a['p'];tri=a['tri'];v=p[tri]
 edge=np.max(v,axis=1)-np.min(v,axis=1)
 return np.max(edge,axis=1),np.sum(edge,axis=1)-np.max(edge,axis=1)
def make_scene():
 rt=rtcore_scene.EmbreeScene()
 count=0
 for i,o in enumerate(scene):
  if o['g']=='10' or o['kind']=='字':continue
  if o['name'].startswith(('一摞','铸铁','吊盆','苏铁','公示','书排','水杯','方格','窗扇','双管','束起','领操台','车木','花叶')):continue
  a=read(i);size,area=outlines(a);ma=a['m']
  cut=(size>.16)&(area>.055)&(~transparent[ma])&(~glow[ma])
  if o['kind']=='tree':cut&=(~spray[ma])|(a['face']%6==1)
  idx=a['tri'][cut]
  if len(idx)==0:continue
  v=a['p'][idx]
  for first in range(0,len(o['t']),110):
   vs=np.concatenate([transform(v,t) for t in o['t'][first:first+110]],0)
   mesh_construction.TriangleMesh(rt,np.ascontiguousarray(vs,'f'));count+=len(vs)
 log('光照遮挡面',count)
 return rt
def direction(v):
 a=np.array(v,'f')
 return a/np.linalg.norm(a)
def dist(rt,p,d):
 return rt.run(np.ascontiguousarray(p,'f'),np.ascontiguousarray(np.broadcast_to(d,p.shape),'f'),query='DISTANCE')
def bake_sun(rt):
 # 光源坐标系中存储最近可见表面。实际着色时用多个采样点柔化边缘。
 sun=direction([-.462,1.04,-.734]);u=direction(np.cross([0,1,0],sun));v=np.cross(sun,u)
 center=np.array([0,6,78],'f');size=3584;span=240
 proj=np.array([u,v,sun])
 meta['sun']=[*sun.tolist(),*u.tolist(),*v.tolist(),*center.tolist(),size,span]
 shadow=np.empty((size,size),'<u2')
 tx=np.arange(size,dtype='f')+.5
 for k in range(0,size,64):
  coords=(tx/size-.5)*span
  points=center+sun*189+coords[:,None]*u+coords[k:k+64,None,None]*v
  distances=dist(rt,points.reshape(-1,3),-sun).reshape(-1,size)
  shadow[k:k+64,:]=np.clip(distances,0,65535/173.)*173
 # 每行先做差分以减少传输体积。
 delta=shadow.copy();delta[:,1:]-=shadow[:,:-1]
 dst=out/'sun.bin.gz';dst.write_bytes(gzip.compress(delta.tobytes(),6,mtime=0))
 log('日照',dst.stat().st_size)
def bake_volume(rt):
 # 用真实墙体求散射可见度，加上各房间 Blender 灯具的距离衰减。
 unit=.65;shape=(269,36,309);org=(-90,-1,-16)
 meta['volume']=[*shape,*org,unit]
 volume=np.empty(shape[::-1]+(2,),'u1')
 rng=np.random.default_rng(41)
 for z in range(0,shape[2],6):
  end=min(z+6,shape[2])
  xx,yy,zz=np.meshgrid(np.arange(shape[0]),np.arange(shape[1]),np.arange(z,end),indexing='ij')
  p=np.column_stack([q.ravel() for q in (xx,yy,zz)]).astype('f')*unit+np.array(org,'f')
  p+=rng.uniform(-.051,.051,p.shape)
  daylight=np.zeros(len(p),'f');local=np.zeros(len(p),'f')
  for k in range(18):
   az=k*2.39996;a=(k+.5)/18
   n=(np.cos(az)*math.sqrt(1-a*a),a,np.sin(az)*math.sqrt(1-a*a))
   dt=dist(rt,p,n)
   daylight+=np.clip((dt-1.47)*.092,0,1)*(.57+a*.89)
   local+=np.minimum(np.abs(dt)*.46,1)
  daylight/=18;local/=18
  e=np.zeros(len(p),'f')
  for x,y,h,w,d,power,*col in nav['lights']:
   if y<org[2]+z*unit-9 or y>org[2]+end*unit+9:continue
   xx,yy,zz=p.T
   cut=(yy>h-4.68)&(yy<h+.377)&(np.abs(xx-x)<max(w*.59,5.68))&(np.abs(zz-y)<max(d*.59,5.68))
   if not np.any(cut):continue
   delta=np.array([x,h,y],'f')-p[cut]
   ll=np.linalg.norm(delta,axis=1)+.004
   dt=dist(rt,p[cut],delta/ll[:,None])
   unobscured=np.where(dt+.227>=ll,1,.113)
   q=np.maximum(np.abs(delta[:,0])-.41*w,0)**2+np.maximum(np.abs(delta[:,2])-.41*d,0)**2+delta[:,1]**2
   e[cut]+=unobscured*power/(q+4.8+.535*w*d)*.0435
  light=np.clip(.245+e*.825+.341*local+.95*daylight,.18,1.42)
  ao=np.clip(local*.41+.611,.32,1)
  data=np.array([light*169,ao*247],'f').T.reshape(shape[:2]+(end-z,2)).transpose(2,1,0,3)
  volume[z:end]=np.round(data)
 dst=out/'light.bin.gz';dst.write_bytes(gzip.compress(volume.tobytes(),6,mtime=0))
 log('室内漫反射',dst.stat().st_size)
def ambient(rt,p,n):
 val=np.zeros(len(p),'f')
 for j in range(12):
  t=j*2.399963;a=(j+.5)/12
  vec=np.array([math.cos(t)*math.sqrt(1-a*a),a,math.sin(t)*math.sqrt(1-a*a)],'f')
  dot=np.sum(n*vec,1);sample=np.where((dot<0)[:,None],-vec,vec)+.38*n
  sample/=np.linalg.norm(sample,axis=1,keepdims=True)+1e-6
  hit=dist(rt,p+n*.022+sample*.009,sample)
  val+=np.clip(hit*1.43,0,1)
 return np.clip(.473+val*.047,.44,1)

def simplify(o,idx,major,minor,ma):
 if o['kind']=='tree':return (major>.187)|spray[ma]
 if o['kind']=='window':return (major>.501)|(minor>.152)
 if o['kind']=='字':return np.ones(len(major),bool)
 if o['g']=='10':return (major>.79)&(minor>.047)
 if o['kind']=='ceiling':return (major>.35)
 if o['name'].startswith(('书排','蓝色储物','后墙蓝色','阅读','花叶')):return (major>.034)
 if o['kind']=='detail':return (major>.019)
 return (major>.016)|(minor>.008)
def occluding_faces(o,a):
 # 从封闭墙面、楼板中取矩形。玻璃、镂空树叶和不规则的拱券都留空。
 if o['g'] in ('10','06','07','08'):return []
 ids=a['face'];ma=a['m'];v=a['p'][a['tri']]
 i=np.flatnonzero((ids[1:]==ids[:-1])&(~transparent[ma[:-1]])&(~spray[ma[:-1]]))
 if not len(i):return []
 i=i[(np.bincount(ids)[ids[i]]==2)]
 q=np.concatenate((v[i],v[i+1]),axis=1);lo=q.min(1);hi=q.max(1)
 dims=hi-lo;short,med,longest=np.sort(dims,axis=1).T
 good=(short<.0001)&(med>.29)&(longest>1.02)&(med*longest>1.2)
 # 四角必须在包围盒角点上，两张三角面组成的面积必须刚好铺满矩形。
 good&=np.minimum(hi[:,None]-q,q-lo[:,None]).max((1,2))<.0001
 v=v[np.column_stack((i,i+1))]
 cross=np.cross(v[:,:,1]-v[:,:,0],v[:,:,2]-v[:,:,0])
 good&=np.abs(np.linalg.norm(cross.sum(1),axis=1)-2*med*longest)<.00014*med*longest
 good&=(np.max(q,axis=1)-np.min(q,axis=1)).sum(1)>1.9
 result=[]
 for j in np.flatnonzero(good):
  axis=int(np.argmin(dims[j]));r=(axis+1)%3;s=(axis+2)%3
  corners=set((round(float(t[r]),4),round(float(t[s]),4)) for t in q[j])
  if len(corners)!=4:continue
  result.append([axis,lo[j,axis],lo[j,r],lo[j,s],hi[j,r],hi[j,s]])
 return result

def merge_faces(faces):
 # 在同一平面内合并首尾相接的矩形。只允许亚毫米级的顶点量化误差。
 records=[tuple(round(float(x),4) if j else x for j,x in enumerate(row)) for row in faces]
 for k in range(3):
  groups=defaultdict(list)
  for axis,depth,left,bottom,right,top in records:
   groups[axis,depth,bottom,top].append((left,right))
  records=[]
  for (axis,depth,bottom,top),ranges in groups.items():
   spans=[]
   for x,y in sorted(ranges):
    if spans and x<=spans[-1][1]+.00015:spans[-1][1]=max(y,spans[-1][1])
    else:spans.append([x,y])
   for x,y in spans:records.append((axis,depth,bottom,x,top,y))
 return [[a,d,x,y,w,h] for a,d,y,x,h,w in records]

def compile_web(rt):
 packed=bytearray();geos=[];draw=[];planes=[]
 plants=json.loads((base/'tmp/crowns/plants.json').read_text(encoding='utf8'))
 groves=[]
 def mesh(p,uv,ma,n,ao,tri):
  low=np.min(p,axis=0);high=np.max(p,axis=0);span=np.maximum(high-low,.0001)
  assert len(mats)<256
  # 单个网格内部以 16 位表示相对位置，长轴的最大量化误差约一毫米。
  chunks=[np.round((p-low)/span*65535).astype('<u2'),
   np.round(np.clip(n,-1,1)*127).astype('i1'),
   ma.astype('u1'),np.round(ao*255).astype('u1'),
   np.round(np.clip(uv,-127,127)*256).astype('<i2'),
   tri.astype('<u2' if len(p)<65536 else '<u4')]
  info=[len(packed),len(p),len(tri)*3,*low.tolist(),*span.tolist()]
  for c in chunks:packed.extend(c.tobytes());packed.extend(bytes(-len(packed)%4))
  geos.append(info);return len(geos)-1
 total=0;totalpts=0;seen={}
 for i,o in enumerate(scene):
  a=read(i)
  assert a['n'].shape==a['p'].shape, '请用 Blender 重新导出含顶点法线的网页场景'
  size,area=outlines(a);ma=a['m']
  keep=simplify(o,a['tri'],size,area,ma)
  kind=o['kind'];detail=kind in ['detail','ceiling','字'];vegetation=kind=='tree'
  static=kind=='structure'
  plant=plants.get(o['name'])
  if plant:groves.append([*plant,o['g'],o['t']])
  # 无重复结构按空间分组，家具与窗扇保持实例。
  if static:
   tt=o['t'][0]
   assert len(o['t'])==1
   a['p']=transform(a['p'],tt)
   a['n']=a['n']@np.linalg.inv(np.array(tt[3:],'f').reshape((3,3)))
   a['n']/=np.maximum(1e-8,np.linalg.norm(a['n'],axis=1,keepdims=True))
   o['t']=[[0,0,0,1,0,0,0,1,0,0,0,1]]
  classes=np.zeros(len(ma),'i')
  if static:
   planes.extend(occluding_faces(o,a))
   center=a['p'][a['tri']].mean(axis=1)
   span=65 if o['g']=='10' else 30 if o['g'] in ('06','07','08') else 11.75
   classes=np.floor(center[:,0]/span).astype('i')+np.floor(center[:,2]/span).astype('i')*53+np.floor((center[:,1]-.63)/(250 if o['g']=='10' else 4.22)).astype('i')*3000
  # 根据边长简化远景。窗玻璃与实体面分开绘制。
  grade=np.where(transparent[ma],3,0)
  if static and o['g'] not in ('06','07','10'):
   grade=np.where((size<.551)&(grade==0),1,grade)
   if o['g'] not in ('02','08'):
    grade=np.where(((size<.128)|((area<.027)&(size<.5)))&(grade==1),4,grade)
    grade=np.where((area<.065)&(size<2.6)&(grade==0),5,grade)
  if vegetation:
   # 枝叶按整片划分，避免远景的单片枝叶出现破洞。
   grade=np.where(spray[ma],np.where(a['face']%7<1,0,np.where(a['face']%7<3,1,2)),0)
  if kind=='detail' and o['count']>=310:
   # 同一件家具的主轮廓和近距离才可见的细节，分别批量绘制。
   minor=.013 if o['name'].startswith(('书排','双管','课桌','学生椅','阅览','铸铁','报告厅','书架')) else .016
   grain=(area<minor)|(size<.071)
   if o['name'].startswith('双管'):grain=(area<.009)|(size<.093)
   if o['name'].startswith(('车木','苏铁','吊盆','花叶')):grain=(size<.057)
   if o['name'].startswith('花叶绿篱'):grain=(a['face']%4!=0)
   grade=np.where(grain&(grade==0),2,grade)
  if kind=='字':
   # 远处保留完整正面笔画，走近时再画金属字的背面与侧沿。
   back=a['n'][a['tri']][:,:,1].mean(axis=1)<.95
   grade=np.where(back,4,grade)
  keys=classes*8+grade
  for k in np.unique(keys[keep]):
   ix=np.flatnonzero((keys==k)&keep)
   if not len(ix):continue
   level=int(k%8)
   geo_key=(o['name'],kind,int(k))
   if geo_key in seen:
    gid=seen[geo_key]
    assert geos[gid][2]==len(ix)*3,'同一网格的精度分级不一致 '+o['name']
   else:
    rawtri=a['tri'][ix]
    ids,r=np.unique(rawtri.ravel(),return_inverse=True)
    r=r.reshape(-1,3);p=a['p'][ids];uv=a['uv'][ids]
    n=a['n'][ids];m=np.zeros(len(p),'i');diameter=np.zeros(len(p),'f')
    for j in range(3):
     m[r[:,j]]=ma[ix];diameter[r[:,j]]=size[ix]
    ao=np.ones(len(ids),'f')
    if static and o['g'] not in ('06','10') and level!=3:
     center=np.zeros_like(p)
     cent=p[r].mean(axis=1)
     for j in range(3):center[r[:,j]]=cent
     diff=center-p
     points=p+diff*np.minimum(.2,.095/(np.linalg.norm(diff,axis=1,keepdims=True)+.0001))
     ao=ambient(rt,points,n) if rt else ao
     ao+=np.clip((diameter-1.5)*.128,0,.89)*(1-ao)
    gid=mesh(p,uv,m,n,ao,r);seen[geo_key]=gid
    totalpts+=len(p)
   total+=len(ix)*len(o['t'])
   distance=500
   if level==1:distance=53
   if vegetation:distance=([247,44,18] if o['g']=='10' else [260,70,30])[level]
   if kind=='ceiling':distance=26
   if kind=='detail':distance=35 if len(o['t'])<220 else 23
   if kind=='window':distance=240
   if kind=='字' and o['g'] not in ['02','04']:distance=72 if o['g']=='03' else 33
   if o['name'].startswith(('铸铁','水杯','一摞','束起','书排','吊盆','花叶','奖杯','挂钟','车木','中国结','课堂','课桌','学生椅')):distance=20
   if o['name'].startswith(('苏铁','课桌 ·','书架','教师讲台','讲台 ·','报告厅 ·','公示栏')):distance=39
   if o['name'].startswith('花叶绿篱'):distance=72
   if o['name'].startswith(('白柱','伸缩门')):distance=270
   if kind=='detail' and level==2:
    distance=7.1 if o['name'].startswith(('书排','课桌','学生椅','阅览','铸铁','报告厅')) else 10.8
   if level==4:distance=(26 if o['g'] in ('02','04') else 6.8) if kind=='字' else 19
   if level==5:distance=79
   draw.append([gid,o['g'],kind,distance,level==3,o['t'],plant[0] if plant else -1])
 meta['groves']=groves
 meta['walls']=merge_faces(planes)
 log('遮挡面',len(planes),len(meta['walls']))
 meta.update(geometry=geos,draw=draw,coordinates=totalpts,triangles=total)
 log('场景',len(geos),totalpts,total,len(packed))
 info=js(rounded(meta)).encode();info+=b' '*(-len(info)%4)
 buffer=b'SY20'+struct.pack('<II',3,len(info))+info+packed
 dst=out/'campus.gz'
 dst.write_bytes(gzip.compress(buffer,6,mtime=0))
 log('三维模型',dst.stat().st_size)
 (out/'walk.json').write_text(js(rounded({k:v for k,v in nav.items() if k!='lights'})),encoding='utf8')
rt=make_scene()
bake_sun(rt);bake_volume(rt);compile_web(rt)
