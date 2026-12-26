# 以下局部坐标中，讲台在 y 负侧，学生看向 y 负方向。
def fixture():
 for x in [-.58,.58]:
  cyl(metal,x,0,.05,.009,.53,6);cyl(porc,x,0,.56,.036,.046,9)
 box(porc,0,0,.016,1.44,.16,.076)
 for j in (-1,1):
  box(white,j*.697,0,-.049,.04,.15,.071)
  rod(lamp,(-.68,j*.04,-.045),(.68,j*.04,-.045),.022,10)
template('双管日光灯',fixture,.004)
def desk():
 rounded(maple,0,0,.744,.674,.456,.038,.044,5)
 for x in [-.289,.289]:
  cyl(black,x,.172,.762,.014,.003,9)
  cyl(silver,x,.172,.765,.006,.001,7)
 box(paper,-.217,-.201,.765,.067,.022,.002)
 box(frame,-.217,-.201,.766,.047,.006,.002)
 for s in [-1,1]:
  x=s*.271
  box(metal,x,0,.392,.042,.06,.683)
  box(metal,x,0,.19,.054,.068,.29)
  for z in (.302,.351):box(black,x+s*.029,0,z,.008,.018,.018)
  line(metal,[(x,-.209,.037),(x,.193,.037)],.024)
  for j in [-1,1]:box(black,x,j*.193,.033,.049,.062,.059)
  box(oak,x,0,.61,.025,.386,.228)
  cyl(silver,x,-.18,.762,.009,.002,8)
 box(maple,0,-.185,.534,.564,.021,.388)
 box(maple,0,.008,.497,.546,.399,.033)
 box(metal,0,0,.275,.518,.039,.036)
def pupilchair():
 # 深蓝色压模椅面下方是环形钢框，中间仍能看见座板。
 rounded(plastic,0,0,.438,.419,.371,.051,.073,6)
 rounded(plastic,0,.004,.411,.377,.319,.019,.058,6)
 points=[]
 for k,(u,v) in enumerate([(1,1),(-1,1),(-1,-1),(1,-1)]):
  for j in range(6):
   t=(k+j/5)*pi/2
   points.append((u*.143+.062*cos(t),v*.119+.062*sin(t),.404))
 line(metal,points+[points[0]],.014,7)
 # 弧形靠背、背面螺帽和椅脚黑胶套
 p=[]
 for k in range(15):
  x=(k-7)*.02986
  y=.212-.031*(x/.21)**2
  p.extend([(x,y+dy,z+.032*(1-(x/.21)**4)) for z,dy in [(.611,-.016),(.61,.01),(.787,.034),(.795,.006)]])
 geo(plastic,p,[(k*4+j,k*4+(j+1)%4,k*4+(j+1)%4+4,k*4+j+4) for k in range(14) for j in range(4)]+[(0,1,2,3),(59,58,57,56)])
 for s in [-1,1]:
  x=s*.177
  box(metal,x,.001,.028,.029,.381,.028)
  box(metal,x,-.071,.22,.029,.029,.379)
  box(metal,x,.081,.211,.025,.027,.371)
  box(metal,x,.081,.121,.031,.031,.179)
  box(metal,x,.069,.382,.035,.134,.024)
  for y in [-.178,.178]:
   box(black,x,y,.024,.034,.048,.037)
   box(black,x,y,.014,.036,.045,.019)
  for z in [.241,.273]:box(frame,x+s*.016,.079,z,.003,.008,.008)
  line(metal,[(x,.091,.389),(x,.167,.413),(x,.21,.582),(x,.223,.735)],.015,8)
  box(black,x,.223,.738,.035,.03,.013)
  for z in [.657,.729]:rod(silver,(x,.214,z),(x,.237,z),.01,8)
 box(metal,0,.084,.201,.35,.023,.026)
def upside():
 desk()
 k=len(V);pupilchair()
 for i in range(k,len(V)):
  x,y,z=V[i];V[i]=(-x,y-.091,1.228-z)
template('课桌',desk,.004);template('学生椅',pupilchair,.003);template('课桌 · 倒置座椅',upside,.003)
def bookrow(idx):
 # 一排 88 cm 的图书，交替装帧、插放倾斜、烫金和纸质书签
 pos=-.43
 while pos<.399:
  w=R(.016,.043);h=R(.175,.267);d=R(.121,.183);y=R(-.016,.008)
  m=pick(book_colors) if idx!=1 else book_colors[pick((3,4,3,4,5))]
  k=len(V)
  box(m,pos+w/2,y,h/2,w-.001,d,h)
  box(paper,pos+w/2,y-.002,h-.004,w-.004,d-.007,.006)
  for z in (.035,h*.73):box(pick((gold,paper,paper)),pos+w/2,y+d/2,z,w*.68,.002,.008)
  if idx==2 and pos<-.24:
   for i in range(k,len(V)):
    a,b,c=V[i];V[i]=(a-c*.18,b,c)
  if idx in (0,3):
   q=0 if idx==3 else 1
   box(paper,pos+w/2,y+d/2+.002,.052,w*.78,.002,.026)
   for j in range(5):
    box(nut if q else white,pos+w/2,y+d/2+.0025,h*(.682-.048*j),w*(.28+.146*sin(j+pos)),.002,.004)
  pos+=w
for i in range(4):template('书排'+str(i),lambda:bookrow(i))
def stack():
 for j in range(3):
  a=R(-.16,.16)
  anglebox(pick(book_colors),0,0,.011+.029*j,.207,.264,.024,a)
  anglebox(paper,0,-.005,.011+.029*j,.205,.269,.017,a)
template('一摞课本',stack,.0018)
def rack():
 for s in (-1,1):box(oak,.462*s,0,1.033,.04,.325,2.066)
 box(oak,0,-.152,1.033,.91,.021,2.066)
 for z in [.077+.323*i for i in range(7)]:box(oak,0,0,z,.913,.326,.031)
template('书架',rack,.004)
def bookcase(f,k,u,z,w=1,h=1,fill=1):
 onwall('书架',f,k,u,z,0,w,1,h)
 barrier(f,k,u,z,w*.94,.32,h*2.06)
 for i in range(6):
  if i>0 and R(0,1)>fill:continue
  onwall('书排'+str(pick((0,1,2,3,0,3))),f,k,u,z+h*(.094+i*.323),.033,w*R(.83,1),1,h)
def poster():
 box(nut,0,0,0,.612,.065,.876)
 box(paper,0,.036,0,.568,.012,.828)
 box(jade,0,.044,.379,.558,.006,.041)
 box(scar,0,.044,.302,.281,.005,.029)
 for j in range(16):
  for a in [-1,1]:
   w=R(.14,.22)
   box(frame,a*.126,.044,.23-j*.036,w,.006,.006)
template('课堂公约',poster)
def bulletin():
 box(oak,0,0,0,2.34,.06,.916)
 box(jade,0,.034,0,2.28,.018,.852)
 for u in [-.78,-.39,0,.39,.78]:
  box(paper,u,.044,0,.32,.01,.468)
  box(scar,u,.051,.16,.195,.004,.028)
  for i in range(7):box(frame,u,.052,.092-i*.036,R(.136,.27),.004,.005)
template('公示栏',bulletin)
def bottle():
 cyl(porc,0,0,0,.037,.198,12);cyl(silver,0,0,.197,.039,.014,12);cyl(jade,0,0,.21,.037,.033,12)
template('水杯',bottle)
def instructor():
 rounded(walnut,0,0,.981,1.608,.628,.049,.026)
 box(nut,0,.271,.489,1.56,.032,.942)
 for v in [-.745,.126,.745]:box(nut,v,0,.484,.034,.569,.943)
 for j in range(4):
  box(walnut,.446,-.273,.811-j*.211,.585,.025,.2);box(silver,.446,-.298,.819-j*.211,.09,.023,.02)
 box(black,-.151,.07,1.022,.577,.276,.041)
 box(metal,-.54,.07,1.034,.236,.094,.061)
 for j in range(5):rod(paper,(.514,-.12+j*.043,1.012),(.591,-.12+j*.043,1.012),.009)
template('教师讲台',instructor,.008)
def teachingboard():
 box(frame,0,0,1.921,4.865,.077,1.304)
 box(chalk,-1.214,.059,1.922,2.34,.054,1.226)
 box(paper,1.215,.054,1.922,2.32,.037,1.183)
 for x in [0,-2.398,2.398]:box(gold,x,.091,1.921,.049,.06,1.284)
 for zz in (1.283,2.554):box(gold,0,.08,zz,4.84,.114,.052)
 for x in [-2.423,2.423]:
  box(black,x,.093,2.761,.202,.164,.322)
  for zz in [2.704,2.838]:rod(frame,(x,.169,zz),(x,.189,zz),.058,12)
 for x in [.115,2.318]:
  box(metal,x,.08,1.921,.082,.026,1.123)
  for i in range(17):box(frame,x,.097,1.42+i*.061,.04,.012,.021)
 box(porc,1.337,.36,2.81,.346,.274,.113);box(black,1.337,.177,2.91,.123,.321,.082)
 rod(black,(1.224,.325,2.81),(1.224,.505,2.81),.046,12)
 box(flag,0,.024,3.08,.6,.019,.4)
 for xx,zz,r in [(-.208,3.183,.063),(-.104,3.243,.021),(-.071,3.206,.021),(-.071,3.148,.021),(-.115,3.108,.021)]:star(gold,xx,.068,zz,r)
 # 石英钟
 x=-.836
 for m,y,r in [(black,.05,.21),(white,.081,.189)]:rod(m,(x,.008,2.986),(x,y,2.986),r,36)
 for j in range(60):
  t=j*pi/30
  rod(black,(x+.176*sin(t),.09,2.986+.176*cos(t)),(x+(.146 if j%5==0 else .163)*sin(t),.09,2.986+(.146 if j%5==0 else .163)*cos(t)),.006 if j%5==0 else .002,4)
 for a,b in [(.105,.066),(-.139,.064)]:rod(black,(x,.091,2.986),(x+a,.091,2.986+b),.007)
 box(oak,2.929,.005,1.927,.691,.059,.911);box(scar,2.929,.041,1.927,.65,.016,.867)
template('讲台 · 黑板、白板、投影和挂钟',teachingboard,.002)
def lockers():
 box(metal,0,0,.742,6.06,.438,1.469)
 for x in span(-3,3,18):
  for j in range(3):
   h=.295+j*.467
   box(locker,x,.223,h,.316,.031,.451)
   box(silver,x-.128,.244,h,.015,.024,.077)
   for k in range(3):box(frame,x,.24,h+.124+k*.014,.113,.008,.006)
 box(black,0,-.171,2.006,1.452,.108,.811)
 box(glass[2],0,-.111,2.006,1.399,.016,.739)
template('后墙蓝色储物柜',lockers,.003)
def ceiling():
 # 局部格栅吊顶留出灯杆安装高度
 box(frame,0,0,.131,8.06,8.91,.035)
 for x in span(-4,4,68):box(porc,x,0,.045,.013,8.93,.098)
 for y in span(-4.45,4.45,76):box(porc,0,y,.046,8.04,.013,.094)
template('方格吊顶',ceiling,0,'ceiling')
def cassette():
 box(white,0,0,0,.909,.91,.037)
 box(grey,0,0,-.022,.529,.529,.006)
 for i in range(20):box(metal,0,-.244+i*.0257,-.026,.518,.009,.007)
 for t in [-1,1]:
  box(grey,t*.35,0,-.019,.059,.634,.006)
  box(grey,0,t*.35,-.019,.632,.059,.006)
  for h in [-.018,0,.018]:
   box(porc,t*(.35+h),0,-.026,.009,.636,.012)
   box(porc,0,t*(.35+h),-.026,.636,.009,.012)
 box(jade,.263,.259,-.027,.019,.012,.01)
template('嵌入式出风口',cassette,.002)
def cupboard():
 box(metal,0,0,.917,.651,.521,1.822)
 for j in range(2):
  for s in [-1,1]:
   x=.16*s;b=.101+j*.855
   box(porc,x,.268,b+.419,.309,.036,.842)
   box(frame,x-s*.111,.29,b+.428,.026,.012,.149)
   box(silver,x-s*.11,.301,b+.428,.019,.021,.13)
   for i in range(4):box(grey,x,.291,b+.094+i*.012,.163,.005,.006)
   box(paper,x,.297,b+.635,.136,.004,.054)
template('教室后角 · 资料柜',cupboard,.004)
def classfit(x,y,z,w,d,h,front='W',variant=0,hero=False):
 # x,y 是教室中心；w 沿前后方向，d 沿黑板。
 f={'W':'E','E':'W','N':'S','S':'N'}[front];a=yaw(f);u,v=cos(a),sin(a)
 def pos(p,q):return (x+u*p-v*q,y+v*p+u*q)
 def instance(src,p,q,t=0,angle=0,sx=1,sy=1,sz=1):return put(src,*pos(p,q),z+t,a+angle,sx,sy,sz)
 def collide(p,q,ww,dd,hh=1):stop(*pos(p,q),z,ww if front in 'NS' else dd,dd if front in 'NS' else ww,hh)
 def sign(txt,p,q,t,ww,hh,ma,back=False,ft='simhei'):
  label(txt,*pos(p,q),z+t,ww,hh,ma,front if back else f,ft,.004)
 back=w*.5-.18;board=-back
 instance('讲台 · 黑板、白板、投影和挂钟',0,board)
 instance('教师讲台',0,board+1.083);collide(0,board+1.083,1.6,.625,1)
 instance('水杯',.67,board+1.09,1.003)
 sign('开 学 第 一 课',-1.192,board+.092,2.038,1.456,.214,paper,False,'simkai')
 sign('入\n室\n即\n静',2.929,board+.061,1.927,.268,.732,gold)
 instance('后墙蓝色储物柜',0,back-.222,0,pi,sx=min(1,d/7.5));collide(0,back-.222,min(6.04,.818*d),.45,1.47)
 for p in [-2.19,-1.412,1.412,2.19]:instance('课堂公约',p,back-.015,2.015,pi)
 sign('惜时  尚志  质疑  陀螺',0,back-.05,2.893,3.419,.262,scar,True,'STZHONGS')
 n=6 if d<8.64 else 7
 cols=span(-min(3.71,d/2-.93),min(3.71,d/2-.93),n)
 rows=span(board+1.979,back-1.219,6 if w>8.15 else 5)
 for i,p in enumerate(cols):
  for j,q in enumerate(rows):
   dx=R(-.03,.03);dy=R(-.02,.029);tilt=R(-.037,.037)
   inv=(variant==1)
   instance('课桌 · 倒置座椅' if inv else '课桌',p+dx,q+dy,angle=tilt)
   if not inv:
    instance('学生椅',p+R(-.048,.048),q+.403+R(-.031,.034),angle=R(-.101,.101))
    if variant!=2 and R(0,1)<.33:instance('一摞课本',p+R(-.177,.17),q-.041,.765,R(-.201,.203))
    if R(0,1)<.089:instance('水杯',p+.24,q-.136,.765)
   collide(p+dx,q+dy+(.171 if not inv else 0),.66,.79 if not inv else .448,1.18 if inv else .816)
 instance('方格吊顶',0,0,h-.481,0,(d-.27)/8.04,(w-.26)/8.93)
 if hero and front=='W':
  instance('嵌入式出风口',d*.139,-.504,h-.526)
  if variant==1:
   instance('教室后角 · 资料柜',-3.487,back-.26,0,pi)
   collide(-3.487,back-.26,.657,.537,1.823)
   instance('一摞课本',-3.49,back-.26,1.833,.195,1.16,1.36,1.68)
 for p in [-d*.288,0,d*.288]:
  for q in span(-w*.369,w*.369,4):instance('双管日光灯',p,q,h-1.02,pi/2,sx=w*.739/5.78)
 instance('双管日光灯',0,board+.682,h-.98,0,2.677)
 if hero:
  for p in [-2.475,0,2.475]:area(*pos(p,0),z+h-1.12,.53 if front in 'NS' else w*.71,w*.71 if front in 'NS' else .53,108,(.94,.971,1))
 else:area(x,y,z+h-1.16,w*.71,d*.71,276)
def worktable():
 rounded(maple,0,0,.762,1.421,.69,.047,.035)
 for s in [-1,1]:
  box(metal,s*.615,0,.371,.045,.598,.741)
  box(frame,s*.615,0,.034,.106,.645,.052)
 box(oak,0,-.264,.467,1.236,.034,.411)
template('阅览桌',worktable,.004)
def screen():
 box(frame,0,0,.31,.53,.05,.331);box(glass[2],0,.029,.312,.501,.021,.299)
 box(black,0,0,.142,.061,.051,.285);rounded(black,0,0,.018,.241,.17,.021)
 box(black,0,.217,.022,.451,.133,.03);ball(black,.31,.214,.02,.035,.053,.027)
template('电脑',screen,.004)
def office(x,y,z,w,d,h,pc=True):
 for u in span(x-w*.338,x+w*.338,max(2,int(w/2.57))):
  for v in span(y-d*.321,y+d*.321,max(2,int(d/2.388))):
   put('阅览桌',u,v,z);put('学生椅',u,v+.503,z)
   stop(u,v+.17,z,1.46,1.061,1)
   if pc:put('电脑',u,v-.085,z+.79)
   put('一摞课本',u-.479,v,z+.79,R(-.26,.26))
   put('双管日光灯',u,v,z+h-.85)
 area(x,y,z+h-.95,w*.7,d*.7,202)
