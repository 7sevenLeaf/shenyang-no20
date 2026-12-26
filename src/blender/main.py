group('01  红楼 · 北五马路主楼')
stairx=7.79
stairw=4.5
stairy=8.42
stairend=5.08
stairhead=2.79
zroof=Z+H*3
def globe(x,y,z):
 cyl(white,x,y,z+3.85,.095,.097)
 cyl(frame,x,y,z+3.485,.012,.456)
 cyl(silver,x,y,z+3.441,.107,.089)
 line_up(opal,x,y,z+3.19,1,[(.044,0),(.122,.027),(.175,.102),(.179,.154),(.144,.225),(.075,.265)])
def corridor(z,i):
 # 黑边水磨石、腰线、拱门和两侧的公告栏
 for k in (8.453,11.39):
  box(border,0,k,z+.005,108.54,.255,.011)
  for h,w in [(3.657,.066),(3.724,.106),(3.782,.142),(3.858,.223)]:box(lime,0,k,z+h,108.51,w,.076)
 for s in (-1,1):
  f='E' if s>0 else 'W'
  for u in [4.69,18.44,26.98,40.89]:
   wallrun(f,s*u,8.19,11.62,z,H,[A(9.91,2.458,3.684)],lime,.279,False,True,True)
  for u in [7.63,12.38,16.58,21.25,25.42,30.28,34.914,39.4,44.59,49.246,52.892]:
   globe(u*s,9.925,z)
  for u in [9.7,20.42,31.5,42.9,51.44]:
   area(u*s,9.925,z+3.164,2.1,1.39,28,(.946,.967,1))
  for u in [7.1,23.24,33.694,46.315]:
   x=s*u
   box(paper,x,9.915,z+2.958,.049,.73,.462)
   box(metal,x,9.915,z+3.183,.06,.764,.016)
   for y in (9.622,10.201):cyl(frame,x,y,z+3.153,.007,.811)
   for g in (-1,1):label('肃 静',x+.032*g,9.915,z+2.958,.553,.329,scar,'E' if g>0 else 'W','STZHONGS',.003)
  for x in [8.54,17.78,26.98,36.128]:
   if x not in (26.98,36.128):onwall('读书栏' if x<10 else '公示栏','N',11.456,x*s,z+1.886,.044,1.29)
   else:
    # 走廊木色展示板与窗间张贴画。
    box(walnut,x*s,11.448,z+1.84,4.603,.051,1.039)
    box(oak,x*s,11.419,z+1.84,4.547,.017,.982)
    label('班\n级\n风\n采',x*s+1.941,11.403,z+1.836,.13,.757,scar,'N','STZHONGS',.003)
    for k in (1.625,1.937,2.199):box(maple,x*s,11.41,z+k,4.476,.005,.012)
  for x in [26.919,34.019]:
   onwall('校园小品%d'%(10+(i+int(s>0)+2*int(x>30))%4),'S',8.405,x*s,z+2.132,.08,1.486,1,1.318)
  for x in [24.37,33.534]:
   box(maple,x*s,8.741,z+.815,.92,.519,.032)
   for dx in (-.41,.41):
    for dy in [-.21,.21]:box(metal,x*s+dx,8.741+dy,z+.406,.035,.035,.808)
   stop(x*s,8.741,z,.92,.52,1)
 finish(str(i+1)+' 层 · 回廊和吊牌',.005)
def foundation(a,b,c,d):
 x,x1=sorted([a,c]);y,y1=sorted([b,d])
 slab(darkbrick,x,y,x1,y1,0,Z-.203)
 block(x,y,x1,y1,0,Z-.26)
def level(i):
 z=Z+i*H
 if i==0:
  foundation(-54.55,8.07,54.55,21.6)
  foundation(-18.51,0,18.51,8.07)
  for s in [-1,1]:foundation(s*41.51,0,s*54.55,8.07);foundation(s*7.51,-1.39,s*18.51,0)
 # 教室楼板和楼梯洞口
 deck(terrazzo,-54.5,8.426,54.5,11.59,z)
 deck(tile,-54.5,11.59,54.5,21.61,z)
 cuts=[]
 if i:
  cuts=[(min(s*(stairx-stairw/2),s*(stairx+stairw/2)),stairhead,max(s*(stairx-stairw/2),s*(stairx+stairw/2)),stairy) for s in (-1,1)]
  if i==1:cuts.extend([(-18.51,2.706,-10.04,8.03),(10.04,2.706,18.51,8.03)])
 cutdeck(terrazzo,-18.5,0,18.5,8.426,z,cuts)
 for s in (-1,1):
  deck(terrazzo,min(s*18.5,s*41.5),8.07,max(s*18.5,s*41.5),8.426,z)
  deck(tile,min(s*41.5,s*54.5),0,max(s*41.5,s*54.5),8.426,z)
  deck(terrazzo,min(s*7.5,s*18.5),-1.4,max(s*7.5,s*18.5),0,z)

 finish('第 %d 层 · 承重楼板与楼梯洞口'%(i+1),.002)
 # 主楼开窗。中门两侧为窗，门厅正对连接礼堂的中轴线。
 o=[W(j*5.064,1.647,.659,2.784,1,False,False) for j in [-1,1]]+[D(0,2.864,3.472,'gate')] if not i else [W(s*u,1.72,.716,2.711,1) for u in (1.335,5.239) for s in (-1,1)]
 wallrun('N',.078,-7.5,7.5,z,H,o,brick if i else grey,.449,True,True)
 for s in [-1,1]:
  f='E' if s==1 else 'W';other='W' if s==1 else 'E'
  wallrun('N',-1.232,7.5*s,18.5*s,z,H,[W((13+u)*s,1.598,.741,2.617,0,False,False) for u in [-2.34,0,2.34]],brick,.368)
  wallrun(other,7.49*s,-1.39,.152,z,H)
  wallrun(f,s*18.5,-1.39,8.186,z,H,([W(1.173,1.362,.79,2.426,0,False,False),(5.983,2.843,2.11,2.11,'open')] if i==0 else
    [W(1.173,1.362,.79,2.426,0,False,False),A(5.983,2.843,1.33)] if i==1 else
    [W(u,1.52,.825,2.51) for u in [1.1,3.72,6.48]]),brick,.379)
  wallrun('N',8.185,18.5*s,41.5*s,z,H,[W(s*u,1.54,.827,2.617,0,'blind',True) for u in ([30.152,32.516,36.11,38.47] if i==0 else [21.4,23.76,28.76,31.12,36.11,38.47])],brick,.367,True,True)
  wallrun(other,s*41.5,0,8.185,z,H,[W(u,1.53,.79,2.55,0,True) for u in [1.49,4.131,6.698]])
  wallrun('N',.091,41.5*s,54.5*s,z,H,[W(s*u,1.56,.858,2.579) for u in [43.94,46.612,49.41,52.119]])
  wallrun(f,s*54.421,.06,21.613,z,H,[W(v,1.562,.892,2.489) for v in span(.132,21.154,7) if abs(v-10)>1.5]+([D(9.946,2.38,3.36,'gate')] if i==0 else [W(9.986,1.73,.795,2.587,1)]))
  wallrun('N',8.192,41.51*s,54.51*s,z,H,[D(42.772*s),D(49.163*s)],lime,.194,False,True)
  wallrun('E',47.95*s,.06,8.191,z,H,[],lime,.193)
  for u in [44.747,51.172]:office(u*s,4.115,z,6.3,7.99,H)
  for u in [41.21,47.86]:wallrun(f,s*u,11.572,21.573,z,H,[],lime,.175)
  wallrun('S',11.59,41.21*s,54.51*s,z,H,[A(43.123*s,2.64,3.59),D(s*49.128)],lime,.181,False,True,True)
  wallrun('S',21.555,40.96*s,54.543*s,z,H,[A(s*43.123,2.68,3.611),W(50.297*s),W(52.684*s)] if i<2 else [W(v*s,1.534,.789,2.488) for v in span(41.188,54.22,4)])
  if i==2:wallrun('E',s*44.88,11.59,21.59,z,H,[D(13.213)],lime,.181)
  office(s*51.15,16.58,z,6.469,9.827,H)
  for u in [13.6,18.364]:globe(43.123*s,u,z)
  # 教室分间，前后门贯通回廊，三扇窗朝院内
  for j in range(4):
   a=4.01+9.3*j;b=a+9.3;u=s*(a+b)/2
   wallrun('S',11.59,s*a,s*b,z,H,[D(s*(a+1.37)),D(s*(b-1.31))],lime,.193,False,True)
   wallrun(f,s*a,11.59,21.613,z,H,[],lime,.219)
   wallrun('S',21.555,s*a,s*b,z,H,[W(u+dx,1.627,.791,2.671,0,True,True,i<2) for dx in (-2.834,0,2.834)],brick,.382)
   classfit(u,16.578,z,9.3,9.965,H,'W',1 if (i+j+(s>0))%3==2 else 0,(i<=1 and j<3))
   onwall('教室侧栏','S',11.69,u,z+1.762,.048,1.52)
   finish('第 %d 层 · %s侧教室 %d'%(i+1,'东' if s==1 else '西',j+1),.006)
 # 中间连接厅
 wallrun('S',21.555,-4.01,4.01,z,H,[A(0,3.75,3.718),W(-2.929,1.377),W(2.929,1.377)] if i<2 else [W(u) for u in (-2.589,0,2.589)],brick,.344,True,True,True)
 wallrun('N',11.59,-4.01,4.01,z,H,[A(0,3.75,3.718)],lime,.263,False,True,True)
 for u in [13.91,17.816]:
  globe(0,u,z);area(0,u,z+3.15,2.6,1.62,95)
  for s in [-1,1]:onwall('公示栏' if (u>15)==(s>0) else '读书栏','W' if s>0 else 'E',3.879*s,u,z+1.75,.072)
 for s in [-1,1]:
  f='E' if s==1 else 'W'
  # 中厅两侧双跑楼梯
  if i<2:stairs(stairx*s,stairy,z,H,stairw,stairy-stairend,stairend-stairhead,s,True,terrazzo,i==1)
  wallrun(f,s*5.531,2.713,8.295,z,H,[],lime,.143,False,False,False,False)
  if i!=0:wallrun(f,s*10.071,2.713,8.283,z,H,[A(3.856,1.937,1.098)] if i==1 else [],lime,.146,False,True)
  else:
   wallrun(f,s*10.071,4.949,8.283,z,H,[],lime,.146,False,True)
   wallrun(f,s*10.071,2.715,4.949,z,2.088,[],lime,.146)
  wallrun('S',2.72,s*5.53,s*10.059,z,H,[],lime,.164,False,False,False,False)
  wallrun('N',8.157,10.04*s,18.46*s,z,H,[] if i!=2 else [D(12.052*s)],lime,.195,False,True)
  wallrun('S',2.72,s*10.059,s*18.451,z,H,[],lime,.167,False,True)
  wallrun(f,s*10.071,-1.326,2.753,z,H,[D(.911,1.384,3.073,'oak')],lime,.155)
  if i==0:
   deck(boards,min(10.041*s,18.53*s),2.774,max(10.041*s,18.53*s),8.047,z+H/2,.138)
   for u in [11.641,13.593,15.546,17.491]:
    bookcase('N',7.691,u*s,z+H/2,1.65,1.12,.86)
   for u in [12.464,14.822,17.322]:globe(s*u,4.134,z+H*.93)
   area(14*s,5.324,z+6.925,4.871,1.873,208)
   for u in [11.547,14.498,17.448]:put('双管日光灯',u*s,5.257,z+1.439,pi/2)
   area(14*s,5.324,z+1.41,6.14,1.98,104)
  if i==0:
   box(walnut,stairx*s,2.829,z+3.831,1.641,.071,.835)
   box(paper,stairx*s,2.869,z+3.831,1.584,.037,.776)
   label('惜时  尚志  质疑  陀螺',stairx*s,2.898,z+3.842,1.333,.161,nut,'S','STXINGKA',.004)
  if i==2:office(14.211*s,5.393,z,8.231,5.287,H)
  onwall('公示栏','W' if s>0 else 'E',s*5.427,5.261,z+1.946,.043)
  for y in [4.037,7.228]:area(s*7.789,y,z+3.621,1.644,1.797,73)
  for u in [2.844,12.582,16.282]:
   put('双管日光灯',s*u,.996,z+3.204)
   area(s*u,1.212,z+3.091,2.51,1.65,17)
  for y in [3.24,6.494,9.718]:
   globe(2.692*s,y,z);area(2.692*s,y,z+3.169,2.062,1.896,74)
  for y in [3.072,7.94]:
   box(stone,s*5.187,y,z+1.967,.441,.457,3.943)
   stop(s*5.187,y,z,.481,.487,3.943)
   for dz,m,w,h in [(.102,border,.595,.191),(.37,stone,.528,.416),(3.564,stone,.554,.174),(3.693,white,.658,.095),(3.826,white,.821,.183)]:
    box(m,s*5.187,y,z+dz,w,w,h)
  for y in [2.193,7.391]:
   put('苏铁',s*4.428,y,z,s*.42,.71,.71,.79);stop(s*4.428,y,z,.562,.562,1.32)
 for u in [-4.527,4.527]:
  box(border,u,4.712,z+.006,.105,8.934,.011)
 box(border,0,8.999,z+.006,9.09,.104,.011)
 finish('第 %d 层 · 门厅、楼梯与教研室'%(i+1),.005)
 corridor(z,i)
for i in range(3):level(i)
for s in [-1,1]:
 reading_corner(s)
 # 连接两层之间的读书角。对外墙和楼梯扶手的高度统一定位。
 extsteps('E' if s>0 else 'W',s*54.493,9.946,4.62,Z)
 for k,y in [(18.42,-1.53),(41.32,7.77),(53.97,-.18),(30,21.82),(7.42,-.254)]:pipe(k*s,y,zroof+.21)
 x=s*13
 for z in [Z+H-.12,Z+H*2-.12]:
  box(stone,x,-1.468,z,11.08,.235,.144)
  for u in span(x-5.5,x+5.5,19):box(stone,u,-1.494,z-.145,.128,.19,.215)
 for u in [20,27.5,35,40.2]:box(brick,s*u,7.934,7.357,.48,.22,12.53)
 for i in range(3):
  for j in range(4):ac('S',21.789,s*(4.439+j*9.3),Z+H*i+1.428)
for x,z in [(-1.37,9.983),(2.735,11.151)]:
 ac('N',-.168,x,z)
 cx=x-.12
 rod(frame,(cx,-.668,z),(cx,-.641,z),.193,24)
 for j in range(6):rod(porc,(cx-.181*cos(j*pi/6),-.681,z-.181*sin(j*pi/6)),(cx+.181*cos(j*pi/6),-.681,z+.181*sin(j*pi/6)),.005,5)
 for j in range(1,6):
  line(silver,[(cx+.033*j*cos(k*pi/12),-.687,z+.033*j*sin(k*pi/12)) for k in range(25)],.005,4)
for x in [10.517,15.611,-10.612]:ac('N',-1.437,x,9.797)
for x,w,y,d in [(0,109,14.86,13.91),(0,37.092,4.071,8.31),(-13,11.11,-.657,1.677),(13,11.11,-.657,1.677),(-48,13.17,4.059,8.32),(48,13.17,4.059,8.32)]:
 box(lime,x,y,zroof-.14,w,d,.269)
 for t,e,h in [(-.092,.123,.522),(-.411,.345,.128),(.231,.379,.1),(.365,.421,.171)]:box(stone,x,y,zroof+t,w+e,d+e,h)
box(stone,0,-.165,13.977,15.126,.253,1.208)
for z in [13.418,14.39,14.593]:box(stone,0,-.219,z,15.25,.322,.119)
for u in [-5.587,-2.182,2.182,5.587]:
 for dx in [-1,1]:
  box(stone,u+1.144*dx,-.354,14.002,.081,.138,.825);box(stone,u,-.341,14.002+.4*dx,2.342,.13,.074)
 box(stone,u,-.374,14.002,1.948,.141,.521)
 for j in range(19):
  for l in range(3):ball(stone,u-.88+j*.098,-.446,13.88+l*.106,.055,.038,.056,6,4)
star(scar,0,-.478,14.022,.538)
finish('主楼 · 石刻匾额与悬挑檐线',.008)
hip(0,14.8,110.35,14.8,14.416,2.88)
for s in [-1,1]:
 hip(s*48,10.8,14.14,22.7,14.431,3.09,axis=True)
 hip(s*13,5.12,11.9,13.96,14.612,2.511,axis=True)
box(grey,0,5.43,14.46,15.09,11.15,.19)
box(stone,0,10.82,14.768,15.2,.33,.6)
finish('蓝色坡屋顶 · 屋脊、瓦楞与平顶')
station('中厅',(0,1.41,2.715),(0,9.68,2.842),17,1.04,-1)
station('老楼走廊',(-28.288,9.917,2.704),(-45,9.938,2.359),22,.826,-1)
station('教室',(-4.95,19.8,2.624),(-11,15.868,2.425),18,.75,1)
station('图书角',(-18.894,6.231,4.562),(-25.832,5.978,4.602),21,.81,-1)
station('楼梯',(6.933,8.995,2.684),(7.522,4.316,3.784),17,1.18,-1)
station('二楼教室',(5.889,16.376,6.918),(12.17,16.368,6.208),18,.526,1)
