group('04  南楼 · 图书馆、实验室和体育馆')
# 本栋图纸坐标沿主立面向西，图书实验楼在西，玻璃体育馆在东。
south_start=[len(ground),len(obstacles),len(lights),len(stations)]
south_x=-22
libz=.337;lh=4.034
epoxy=M('实验台 · 黑色理化板','303936',.287)
sea=M('实验室柜门','718d93',.37)
arm=M('软垫 · 草绿色','428427',.62,0,'rough_linen',1.09,.339)
darkoak=M('图书馆 · 红木饰面','632928',.31,0,'natural_walnut_veneer',1.65,.41)
honey=M('蜂窝吸声板','cc8541',.718,0,'oak_veneer_01',1.46,.411)
exec(compile((root/'library.py').read_text(encoding='utf-8-sig'),'书墙与匾额','exec'),globals())
def bench():
 rounded(epoxy,0,0,.824,2.126,.948,.055,.039)
 box(porc,0,0,.407,2.01,.787,.781)
 for s in [-1,1]:
  for x in [-.684,-.231,.231,.684]:
   box(sea,x,s*.399,.428,.434,.028,.649)
   box(silver,x,s*.421,.651,.167,.034,.016)
  box(metal,0,0,.897,.465,.299,.092)
  box(black,0,0,.941,.384,.231,.017)
  line(silver,[(.001,.162,.857),(.001,.162,1.172),(.001,.132,1.22),(.001,.006,1.22),(.001,.006,1.163)],.014)
  cyl(jade,s*.049,.147,1.02,.015,.034)
 for v in (-.33,.33):
  rounded(porc,-.706,v,.878,.297,.181,.038)
  for j in range(4):cyl(curtainwall,-.819+.063*j,v,.893,.019,.139,9)
template('实验台 · 水槽与器具',bench,.004)
def microscope():
 rounded(white,0,0,.022,.138,.219,.04)
 line(white,[(0,-.062,.037),(0,-.076,.26),(0,-.069,.296),(0,.038,.296)],.022)
 box(black,0,.02,.156,.128,.119,.016)
 cyl(black,0,.045,.069,.028,.062)
 rod(black,(0,.048,.205),(0,.048,.319),.033)
 rod(black,(0,.048,.309),(0,-.041,.379),.018)
 for s in (-1,1):rod(frame,(s*.031,-.07,.191),(s*.056,-.07,.191),.029,12)
template('显微镜',microscope,.003)
def labfit(x,y,z,h,t):
 for u in [-2.817,.716,3.756]:
  for v in [-2.193,.239,2.765]:
   put('实验台 · 水槽与器具',x+u,y+v,z);stop(x+u,y+v,z,2.146,1.823,1.23)
   for j in (-1,1):
    put('学生椅',x+u-.507*j,y+v+.619*j,z,0 if j>0 else pi)
    if t==2:put('显微镜',x+u+.664*j,y+v-.196*j,z+.852,pi if j==1 else 0)
   put('双管日光灯',x+u,y+v,z+h-.914)
 put('讲台 · 黑板、白板、投影和挂钟',x-5.426,y,z,-pi/2)
 put('教师讲台',x-4.781,y,z,-pi/2);stop(x-4.781,y,z,.643,1.63,1.1)
 area(x,y,z+2.918,7.836,5.84,253)
def sofa(x,y,z,angle):
 for j in range(5):
  for a,b,m,r,h in [(.848,1.51,black,.002,.072),(.854,1.531,arm,.054,.379),(.788,.966,black,.428,.446)]:
   def pt(u,v):return (x+u*cos(angle+pi*v/45),y+u*sin(angle+pi*v/45))
   pts=[pt(v,u) for v,rg in [(b,range(10)),(a,range(9,-1,-1))] for u in [i*.987+.058+j*9 for i in rg]]
   prism(m,pts,z+r,h)
   if m==arm:stop(*pt(1.171,4.5+9*j),z,.827,.786,1)
def readingtable():
 rounded(benchstone,0,0,.756,2.543,1.33,.041,.021)
 for a in [-1,1]:
  box(maple,a*1.142,0,.368,.078,1.168,.724)
  box(frame,a*1.142,0,.037,.087,1.171,.055)
 box(porc,0,0,.598,2.261,.027,.255)
 box(jade,0,0,.846,.184,.092,.141)
 box(paper,0,.047,.854,.161,.005,.103)
 box(paper,0,-.047,.854,.161,.005,.103)
template('阅览室六人桌',readingtable,.003)
def reading_seat():
 rounded(plastic,0,0,.434,.439,.394,.035,.046)
 box(plastic,0,.189,.663,.451,.046,.377)
 for k in [-1,1]:
  for s in [-1,1]:
   rod(silver,(k*.212,s*.197,.016),(k*.164,s*.145,.42),.012,7)
   cyl(black,k*.212,s*.197,.007,.016,.029,7)
  rod(silver,(k*.164,-.149,.422),(k*.164,.167,.421),.012)
  rod(silver,(k*.164,.167,.421),(k*.164,.201,.719),.012)
template('阅览室靠背椅',reading_seat,.003)
def library():
 z=libz
 for vx in [-15.861,-.224]:
  for v in [157.274,166.142]:
   box(white,vx,v,z+3.856,.715,.713,7.696)
   box(plinth,vx,v,z+.094,.766,.778,.198)
   stop(vx,v,z,.734,.739,7.817)
   put('苏铁',vx,v-.621,z,0,.421,.421,.593)
   stop(vx,v-.621,z,.344,.344,.922)
 for u in [-15.896,-.281]:
  box(darkoak,u,161.737,z+3.808,.364,9.221,.935)
  rail(u,157.227,u,166.103,z+lh,h=.981)
  stop(u,161.657,z+lh,.33,8.893,1.083)
 for v in [157.232,166.118]:
  box(darkoak,-8.103,v,z+3.872,15.795,.326,.927)
  stop(-8.1,v,z+lh,15.609,.311,1.211)
 plaque(z)
 for u in [-15.417,-.856]:
  box(border,u,161.635,z+.005,.098,9.111,.011)
 for y in [157.704,165.693]:
  box(border,-8.126,y,z+.006,14.597,.116,.013)
 # 书墙、书架与阅览桌
 readingwall(z)
 box(black,-8.068,161.596,z+7.659,15.676,9.147,.229)
 for j in range(10):
  for k in range(5):
   u=-14.061+1.361*j;v=158.064+1.567*k+(j%2)*.789
   cyl(black,u,v,z+7.363,.857,.218,6)
   cyl(lamp if (j*5+k)%7 in (0,4) else honey,u,v,z+7.325,.781,.052,6)
   if j%2==0 and k%2==1:area(u,v,z+7.204,1.582,1.71,83)
 for i in range(2):
  zz=z+lh*i
  for x,y,n,m,w,d in [(-8.003,154.861,2,1,15.773,4.579),(-8.147,171.229,2,1,15.763,9.88),(-24.901,164.409,2,3,17.856,23.552),(7.253,164.369,2,3,14.556,23.563)]:
   for u in span(x-w/2,x+w/2,n):
    for v in span(y-d/2,y+d/2,m):
     if 6.71<u<12.57 and 156<v<164:continue
     put('方格吊顶',u,v,zz+3.494,0,w/n/8.047,d/m/8.928,.94)
     box(walnut,u-w/n/2,v,zz+3.524,.173,d/m,.256)
     box(walnut,u,v-d/m/2,zz+3.521,w/n,.182,.235)
     for dx in (-1,1):
      for dy in (-1,1):box(lamp,u+dx*w/n*.26,v+dy*d/m*.233,zz+3.485,.609,.604,.04)
     area(u,v,zz+(3.233 if v>167 else 3.364),w/n*.743,d/m*.693,161,(.945,.974,1))
  for u in [-32.117,-28.427,-24.684,-20.953,-17.16,-13.27,-9.417,-5.55,-1.674,2.187,5.963,9.814,13.613]:
   for v in [169.179,171.177,173.283,175.269]:
    if i==0 and -15.7<u<-.37:continue
    cyl(white,u,v,zz+3.271,.131,.055,14);cyl(lamp,u,v,zz+3.264,.098,.009,14)
    if v==171.177 and u not in [-32.117,13.613]:area(u,v,zz+3.24,.497,.487,21,(.87,.94,1))
  if i:box(white,-9.236,172.133,zz+3.387,48.83,8.18,.185)
  else:
   for a,b in [(-33.651,-15.857),(-.373,15.179)]:
    box(white,(a+b)/2,172.133,zz+3.387,b-a,8.18,.185)
   for x in [-14.924,-11.355,-7.268,-3.912,-1.483]:
    for y1 in [167.803,170.102,173.682]:
     box(lamp,x,y1,zz+3.406,.548,.548,.056)
     if y1==170.102:area(x,y1,zz+3.322,.548,.548,42,(.913,.955,1))
  for v in [167.961,172.61]:
   box(border,-9.217,v,zz+.006,48.845,.098,.011)
  for u in (-28.477,-20.533,-12.624,-4.097,3.533,11.41):
   box(white,u,167.59,zz+1.803,.499,.504,3.589)
   box(plinth,u,167.59,zz+.103,.538,.538,.206)
   stop(u,167.59,zz,.538,.538,3.589)
  # 阅览室过道边的矮书柜
  for j in [-31.09,-30.035,-28.979,-27.924,-26.868,-25.813,-24.757,-23.702,-22.646,1.316,2.37,3.426,4.481,5.537,6.592,7.648]:
   bookcase('S',167.29,j,zz,1.047,.802,.792)
  for x in [-30.559,-26.725,-22.895,-19.117]:
   for v in span(157.136,165.346,4):
    for s in [-1,1]:
     bookcase('W' if s<0 else 'E',x+s*.15,v,zz,1.124,.958,.875)
    if i==0:put('吊盆0',x,v,zz+1.942,R(0,pi),.73,.796,.632)
  for u in [-30.388,-26.231,-21.615,-17.556,-13.243,-8.829,-4.739,.048,4.699,9.399]:
   for v in [170.71,174.314]:
    if i==0 and v<172 and -15.7<u<1.1:continue
    put('阅览室六人桌',u,v,zz)
    for dx in [-.838,0,.838]:
     for s in [-1,1]:put('阅览室靠背椅',u+dx,v+s*.898,zz,pi if s<0 else 0)
    if (int(u)+int(v))%3==0:put('一摞课本',u-.501,v-.409,zz+.78,R(-.217,.373))
    stop(u,v,zz,2.42,2.299,1.031)
  for u in [-15.019,-13.932,-12.85,-3.029,-1.947,-.868]:bookcase('N',166.214,u,zz,1.081,.906 if i==0 else .99,.58)
  for v in ([163.893,165.52] if i==0 else [157.32,163.893,165.52]):
   for u in [2.161,3.287,4.422]:
    height=.634 if v==163.893 and i==0 else .814
    bookcase('N',v,u,zz,1.113,height,.793)
    if v==163.893 and i==0:
     bookcase('S',v+.319,u,zz,1.113,height,.677)
     put('花叶万年青',u-.337,v+.106,zz+1.283,u,.841,.736,.581)
     put('吊盆1',u+.095,v+.024,zz+1.28,.642*u,1.193,1.083,.912)
     put('花叶万年青',u+.321,v+.126,zz+1.29,u*1.22,.778,.631,.541)
  if i==1:continue
  for u in [-13.08,-4.84]:
   put('花叶万年青',u,167.593,zz,.48,.811,.787,.821)
   stop(u,167.593,zz,.349,.35,.839)
  for j,u in enumerate([-30.559,-26.725,-22.895,-19.117]):
   for v in (158.159,160.227,162.245,164.353):
    put('吊盆'+str(j%2),u+.18,v,zz+1.996,R(-pi,pi),.73,.69,.584)
  lounge(170.489,z)
  sofa(1.898,159.554,z,-pi/2)
  sofa(1.898,161.356,z,pi/2)
  for v in [159.564,161.356]:
   put('圆几',1.898,v,z);stop(1.898,v,z,.66,.66,1)
  for yy in [157.927,165.486]:
   for xx in [-15.39,-.88]:put('苏铁',xx,yy,z,0,.53,.53,.629)
  for x,y in [(-1.54,159.731),(-1.74,162.113)]:
   put('圆几',x,y,z)
   for s in [-1,1]:put('白色阅读椅',x+.594*s,y,z,-s*pi/2)
   stop(x,y,z,1.879,.693,1.031)
  for u in [-15.175,-.788]:
   put('图书检索台',u,167.084,z,pi)
   stop(u,166.962,z,.671,.586,1.145)
   box(black,u,166.716,z+2.52,1.352,.076,.781)
   box(glass[2],u,166.772,z+2.52,1.276,.034,.711)
   cyl(frame,u,166.716,z+2.789,.034,.816,8)
 finish('图书馆 · 两层挑空门厅、六角灯板与阅览座',.004)
# 南楼五层，图书馆占第一、二层。双跑楼梯贯穿每层。
for i in range(5):
 z=libz+i*lh
 cuts=[(7.67,156.132,12.334,162.213)] if i else []
 if i==1:cuts.append((-15.817,157.214,-.325,166.183))
 cutdeck(ivoryglass if i<2 else tile,-34,152.533,15.437,176.519,z,cuts)
 deck(tile,15.437,155.125,49.173,176.519,z)
 deck(tile,-33.92,151.243,-23.732,152.533,z)
 deck(tile,5.556,150.731,15.437,152.534,z)
 if i<4:stairs(10.002,162.213,z,lh,4.664,3.683,2.398,last=i==3)
 for x in [7.677,12.314]:wallrun('W',x,156.15,162.19,z,lh,[],lime,.148)
 wallrun('N',156.138,7.655,12.33,z,lh,[],lime,.162)
 wallrun('N',150.869,5.557,15.422,z,lh,[W(8.21,1.69,.797,2.283,2),W(12.743,1.69,.797,2.283,2)],red)
 wallrun('W',5.587,150.802,152.56,z,lh,[],red)
 wallrun('N',151.295,-33.978,-23.72,z,lh,[W(-29.031,6.397,.871,2.489,3,False,False)] if i in [0,4] else [],red)
 wallrun('E',-23.716,151.305,152.54,z,lh,[],red)
 wallrun('E',15.312,150.848,155.131,z,lh,[],red)
 if i<=1:
  frontopen=[D(u,3.097,3.384,'glass') if i==0 and j%2==0 else W(u,3.221,.329,3.126,3,False,False) for j,u in enumerate(span(-16.641,5.524,5))]
 else:frontopen=[W(x,1.754,.809,2.165,2) for x in span(-16.721,5.48,8)]
 wallrun('N',152.566,-23.771,5.578,z,lh,frontopen,red)
 wallrun('W',-33.926,151.24,176.442,z,lh,[W(v,1.945,.764,2.283,3,False,True,i==0) for v in span(151.719,176.313,7)] if i>1 else [W(v,1.845,.774,2.112,2) for v in [153.316,156.063,159.128,166.831,170.418,174.009]]+([D(163.191,2.61,3.278,'glass')] if i==0 else [W(163.201,2.526,.666,2.468,3)]),red)
 wallrun('S',176.395,-33.977,49.161,z,lh,[W(u,2.08,.765,2.231,2,False,True,i<2) for u in span(-33.482,48.673,25)],red)
 wallrun('N',155.248,15.406,49.123,z,lh,[W(x,1.862,.876,2.095,2) for x in span(15.66,48.818,11)],red)
 wallrun('E',49.045,155.163,176.517,z,lh,[W(v,1.896,.777,2.141,2) for v in span(155.536,176.328,7)],red)
 for j in [0,1]:
  y=159.769 if not j else 171.819
  wallrun('E',15.328,y-4.511,y+4.517,z,lh,[],lime,.185)
  for k in range(3):
   x=20.961+k*11.221
   wallrun('S' if j else 'N',y+(-4.546 if j else 4.546),x-5.61,x+5.61,z,lh,[D(x-3.786),D(x+3.715)],lime,.162,False,True)
   if k:wallrun('E',x-5.609,y-4.554,y+4.572,z,lh,[],lime,.175)
   if (i==0 or (i==1 and not k and not j)):labfit(x,y,z,lh,2 if i==0 and not k and not j else (k+j)%3)
   elif i==1 or i==2:office(x,y,z,11.157,9.032,lh)
   else:office(x,y,z,11.157,9.032,lh,False)
   if not j:
    put('双管日光灯',x,165.876,z+3.053,0,2.72)
    area(x,165.873,z+2.961,6.61,1.512,122)
 if i>1:
  for j in [0,1]:
   y=157.762 if not j else 171.488
   for k in range(4):
    x=-28.927+k*9.899
    wallrun('N' if j==0 else 'S',y+(5.021 if j==0 else -5.019),x-4.959,x+4.952,z,lh,[D(x+3.429)],lime,.171)
    if k:wallrun('E',x-4.947,y-5.022,y+5.009,z,lh,[],lime,.166)
    office(x,y,z,9.657,9.637,lh,i==2)
    if j==1:
     area(x,164.638,z+2.964,5.423,1.718,106);put('双管日光灯',x,164.638,z+3.031)
  area(9.623,165.161,z+3.066,6.45,2.53,88)
  area(10.033,153.327,z+2.987,6.221,3.183,98)
  wallrun('E',5.777,166.509,176.468,z,lh,[D(168.215)],lime,.174)
  wallrun('E',5.777,152.465,162.778,z,lh,[D(153.819)],lime,.174)
  office(10.535,171.503,z,9.32,9.91,lh)
 for u in span(15.73,47.671,8):
  if i>0 and R(0,1)<.56:ac('N',155.035,u,z+.716)
 finish('图书实验楼 · 第 %d 层'%(i+1),.004)
lib_state=random.getstate()
library()
random.setstate(lib_state)
roof(-9.237,164.48,49.579,24.15,20.486)
roof(32.36,165.97,33.805,21.731,20.493)
roof(10.492,155.537,10.109,9.689,21.344)
roof(-28.843,154.425,10.374,6.686,20.587)
deck(grey,-22.713,149.109,6.632,152.541,libz,.302,False)
extsteps('N',149.119,-8.037,29.351,libz,2,.341)
for x in [-16.64,-12.21,-7.775,-3.342,1.095,5.524]:stop(x,150.63,libz,.913,1.847,6.798)
stop(-20.21,152.46,libz,6.671,6.783,22.33)
exec(compile((root/'south_decor.py').read_text(encoding='utf-8-sig'),'南楼石刻','exec'),globals())
station('图书馆',(-5.205,158.285,1.665),(-10.015,165.728,3.612),15.842,.221,-1,'南楼')
station('阅览室',(-25.318,168.305,1.917),(-12.341,173.278,1.85),19,.302,1,'南楼')
station('实验室',(25.786,163.821,1.946),(19.136,158.565,1.768),19,.552,-1,'南楼')

# 体育馆与图书馆相通，从操场和图书馆均可进入
group('04B  体育馆 · 球场、钢屋架与看台')
gymline=M('深蓝边线','102774',.215)
gymscar=M('篮下三秒区','ae5249',.243)
gymgreen=M('篮架烤漆','208664',.381,.24)
deck(parquet,-69.816,152.569,-34.033,175.53,libz,.295,False)
for i in range(2):
 z=libz+lh*i
 wallrun('S',175.469,-69.785,-34.075,z,lh,[W(v,1.98,1.211 if not i else .438,1.948 if not i else 2.436,0,False,i==0) for v in span(-69.721,-34.218,12)],brick,.311,True,True)
 wallrun('W',-69.718,152.564,175.423,z,lh,[W(v,1.871,1.114 if i==0 else .438,1.973 if not i else 2.432,0,False,i==0) for v in span(152.868,175.02,7)],brick,.281,True,True)
 openings=[W(v,2.548,.077,3.728,3,False,False) if i or j!=2 else D(v,2.627,3.738,'glass') for j,v in enumerate(span(-69.789,-34.19,13))]
 wallrun('N',152.587,-69.831,-34.043,z,lh,openings,frame,.192,False)
 for j,v in enumerate(span(-69.789,-34.19,13)):
  if i or j!=2:box(frame,v,152.453,z+2,.065,.139,3.989)
 if i:box(black,-51.919,152.39,z+2.182,35.684,.091,.072)
 else:
  box(black,-66.962,152.39,z+2.182,5.525,.091,.072)
  box(black,-47.82,152.39,z+2.182,27.546,.091,.072)
# 共享外墙面朝体育馆的一侧是浅色涂料，留出原窗洞与玻璃门。
for i in range(2):
 z=libz+lh*i
 items=[(v-1.845/2,v+1.845/2,.774,2.112) for v in [153.316,156.063,159.128,166.831,170.418,174.009]]
 items.append((163.191-1.305,163.191+1.305,0,3.278) if not i else (163.201-1.263,163.201+1.263,.666,2.468))
 a=152.677
 def plaster(a,b,bottom,top):
  if b>a and bottom+.01<top:box(lime,-34.133,(a+b)/2,z+(bottom+top)/2,.034,b-a,top-bottom)
 for l,r,low,h in sorted(items):
  plaster(a,l,0,lh);plaster(l,r,0,low);plaster(l,r,low+h,lh);a=r
 plaster(a,175.431,0,lh)
 if not i:
  for y in [156.063,159.128,166.831,170.418,174.009]:onwall('铸铁暖气','W',-34.223,y,z+.061,.071)
for x in [-69.818,-34.128]:
 v=x+(.656 if x<-60 else -.656)
 box(lime,v,164.03,4.093,1.349,22.868,.161)
 rail(x+(1.27 if x<-60 else -1.27),152.636,x+(1.27 if x<-60 else -1.27),175.39,4.18)
for y in [152.694,175.348]:
 v=y+(.687 if y<160 else -.687)
 box(lime,-51.915,v,4.103,35.672,1.344,.161)
 rail(-69.583,y+(1.27 if y<160 else -1.27),-34.171,y+(1.27 if y<160 else -1.27),4.18)
extsteps('N',152.603,-62.945,4.58,libz,2,.346)
box(white,-51.924,163.991,8.642,35.683,22.881,.569)
box(frame,-51.937,164.021,8.969,36.253,23.471,.214)
trusses(-69.423,152.906,-34.346,175.215,7.277,14,9)
for y in span(152.901,175.236,5):
 for x in span(-69.012,-35.004,8):
  cyl(silver,x,y,7.101,.016,1.238)
  line_up(black,x,y,6.828,1,[(.218,0),(.224,.044),(.056,.239),(.056,.294)])
  cyl(lamp,x,y,6.796,.193,.052,16)
  if x<-36:area(x,y,6.663,2.472,3.041,104,(.704,.84,1))
# 体育馆墙裙、窗下散热器和悬挑环廊
for x in (-69.53,-34.294):
 for a,b in [(152.721,161.693),(164.731,175.331)]:
  box(oak,x,(a+b)/2,libz+.534,.082,b-a,1.057)
  box(border,x,(a+b)/2,libz+.074,.089,b-a,.137)
  box(walnut,x,(a+b)/2,libz+1.081,.127,b-a,.065)
box(oak,-51.931,175.264,libz+.586,35.299,.081,1.163)
box(walnut,-51.931,175.264,libz+1.176,35.299,.095,.065)
box(border,-51.931,175.264,libz+.072,35.299,.09,.139)
for s in [-1,1]:
 box(gymline,-51.931,163.97+s*10.977,libz+.014,35.279,.738,.019)
 for v in [154.739,158.512,168.797,172.922]:
  box(frame,-51.931+17.124*s,v,3.671,.133,.501,.367)
for x in [-61.741,-55.142,-48.043,-41.926]:
 box(frame,x,174.782,3.473,.473,.174,.431)
 rod(metal,(x,174.782,3.697),(x,174.782,4.043),.018,7)
gx=-51.901;gy=164.073;gz=libz+.015
for s in (-1,1):
 x=gx+s*14
 box(gymline,x+s*.31,gy,gz-.009,.654,16.31,.017)
 box(gymline,gx,gy+s*7.81,gz-.009,28.004,.629,.016)
 box(gymscar,x-s*2.899,gy,gz-.006,5.789,4.885,.01)
 outline(x-s*2.899,gy,5.783,4.888,gz+.004,.061)
 arc(x-s*5.79,gy,1.804,0,360,gz,.051)
 arc(x-s*1.572,gy,6.749,90*s,90*s+180,gz,.061)
 rounded(gymgreen,x+s*1.131,gy,libz+.43,1.558,1.176,.868,.05)
 stop(x+s*1.131,gy,libz,1.621,1.211,1.023)
 box(gymgreen,x+s*1.258,gy,libz+1.644,.311,.41,2.478)
 for k in (-1,1):
  v=gy+.181*k
  line(gymgreen,[(x+s*1.26,v,libz+2.412),(x+s*.8,v,libz+3.512),(x-s*1.187,v,libz+3.415)],.073,9)
  rod(gymgreen,(x+s*1.26,v,libz+2.412),(x-s*1.187,v,libz+3.31),.049)
 box(pane,x-s*1.231,gy,libz+3.427,.046,1.812,1.09)
 for w,h,t in [(1.81,1.091,3.421),(.601,.432,3.253)]:
  for k in (-1,1):
   box(white,x-s*1.259,gy+k*w/2,libz+t,.041,.048,h)
   box(white,x-s*1.259,gy,libz+t+k*h/2,.044,w,.046)
 line(hoop,[(x-s*1.53+.232*sin(j*pi/18),gy+.232*cos(j*pi/18),libz+3.05) for j in range(37)],.019)
 for k in range(13):
  for d in [-1,1]:
   line(white,[(x-s*1.53+(.223-.012*j)*sin(2*pi*(k+d*j*.419)/13),gy+(.223-.012*j)*cos(2*pi*(k+d*j*.419)/13),libz+3.04-.056*j) for j in range(7)],.004,4)
 for u in [-8.56,8.56]:
  x1=gx+u
  box(oak,x1,gy+s*10.305,libz+.42,3.815,.489,.081)
  for v in [-1.612,0,1.612]:box(frame,x1+v,gy+s*10.305,libz+.208,.082,.38,.394)
  stop(x1,gy+s*10.305,libz,3.832,.51,.52)
outline(gx,gy,28,15,gz+.004,.056);arc(gx,gy,1.801,0,360,gz,.051)
marking([(gx,gy-7.5),(gx,gy+7.5)],gz,.059)
finish('室内篮球馆 · 实木地板、球场和看台',.004)
station('篮球馆',(-64.631,156.23,1.958),(-47.327,165.982,3.213),17,.585,1,'场馆')
station('南楼',(-26.038,117.65,1.662),(-12.585,154.231,7.432),23,.14,-1,'校园')
# 张贴字、书墙与牌匾只调位置及朝向，以免学校名称或校训被反写。
def campus_south():
 cols={c for c in S.collection.children if c.name.startswith(('04 ','04B '))}
 for coll in cols:
  for obj in coll.objects:
   obj.location.x=south_x-obj.location.x
   if obj.type=='MESH':
    # 对不对称的标识和钟表保留朝向。
    if obj.name.startswith('讲台 · 黑板') or any(m.get('albedo')=='campus_print' for m in obj.data.materials):obj.rotation_euler.z=-obj.rotation_euler.z
    else:obj.scale.x*=-1;obj.rotation_euler.z*=-1
 for key,labels in texts.items():
  for i,(coll,x,y,z,w,h,face) in enumerate(labels):
   if coll in cols:labels[i]=(coll,south_x-x,y,z,w,h,{'W':'E','E':'W'}.get(face,face))
 for rows,first in zip([ground,obstacles],south_start):
  for r in rows[first:]:
   r[0],r[2]=south_x-r[2],south_x-r[0]
   if len(r)==7 and r[-1]==0:r[4],r[5]=r[5],r[4]
 for v in lights[south_start[2]:]:v[0]=south_x-v[0]
 for j in range(south_start[3],len(stations)):
  n,(x,y,z),(u,v,t),*rest=stations[j]
  stations[j]=(n,(south_x-x,y,z),(south_x-u,v,t),*rest)
campus_south()
# 特写视点追加在原有机位之后，已分享的校园链接继续指向原地点。
station('美术教室',(-48.222,63.712,3.186),(-45.68,58.791,2.687),18.341,.306,-1,'西侧蓝瓦楼')
station('录播教室',(-52.639,64.517,3.066),(-57.452,58.062,3.138),17.513,.196,-1,'西侧蓝瓦楼')
station('演播厅',(-30.055,64.736,3.138),(-27.444,59.081,2.935),17.933,.587,-1,'西侧蓝瓦楼')
station('陀螺园',(-22.58,45.154,1.666),(-30.77,33.223,2.787),22.147,.234,1,'校园')
station('图书馆休息区',(-24.768,155.879,1.944),(-22.583,161.134,1.514),17.328,.146,-1,'南楼')
