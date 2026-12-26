group('06  操场 · 跑道、足球场及球场')
rubber=M('赭红塑胶','B7634E',texture=9);turf=M('绿茵','579049',texture=4);turf2=M('草坪浅带','77A747',texture=6);green=M('场边缓冲区','608F74',texture=8)
purple=M('球场蓝紫','697FA5',texture=9);peach=M('三秒区','BE7962',texture=7);paint=M('标线','F7F4DF');hoop=M('篮圈','E86530')
def marking(pts,z=.078,width=.105,m=paint):
 for (x,y),(u,v) in zip(pts,pts[1:]):
  t=math.atan2(v-y,u-x);a=sin(t)*width/2;b=cos(t)*width/2
  geo(m,[(x+a,y-b,z),(u+a,v-b,z),(u-a,v+b,z),(x-a,y+b,z)],[(0,1,2,3)])
def arc(x,y,r,t=0,f=360,z=.078,w=.102,m=paint):
 n=max(48,int(abs(f-t)*r*.055));marking([(x+r*cos(radians(t+(f-t)*i/n)),y+r*sin(radians(t+(f-t)*i/n))) for i in range(n+1)],z,w,m)
def outline(x,y,w,d,z=.078,t=.099):
 a=w/2;b=d/2;marking([(x-a,y-b),(x+a,y-b),(x+a,y+b),(x-a,y+b),(x-a,y-b)],z,t)
X=-6.4;Y=102.84;L=23.6
def oval(r):return [(X+s*(L+r*sin(pi*i/90)),Y-s*r*cos(pi*i/90)) for s in (1,-1) for i in range(91)]
prism(rubber,oval(22.45),.023,.018);prism(green,oval(13.65),.042,.01)
box(rubber,-41.003,85.059,.033,22.015,8.186,.019)
for j in range(7):
 y=Y-13.72-j*1.355
 marking([(-51.994,y),(X+L,y)],.062,.064)
 if j<6:
  label(str(j+1),X-L-1.067,y-.666,.075,.614,.949,paint,'UP','simhei',.001)
  label(str(j+1),X+L-1.067,y-.666,.075,.614,.949,paint,'UP','simhei',.001)
  for x in (-49.485,-48.839,-48.173,-47.465):marking([(x,y-.167),(x+.036,y-.167)],.064,.033)
marking([(-50.24,80.792),(-50.24,89.128)],.069,.113)
for i in range(7):
 a=oval(13.72+1.355*i);marking(a+a[:1],.066,.078)
for s in [-1,1]:
 for x in [X-L,X+L]:marking([(x,Y+s*13.7),(x,Y+s*21.84)],.067)
 for i in range(6):
  r=14.39+1.355*i;t=pi*i*1.35/r
  marking([(X+s*(L+u*sin(t)),Y-s*u*cos(t)) for u in [r-.66,r+.66]],.069)
for i in range(12):slab(turf if i%2==0 else turf2,X-L+i*L/6,Y-13.58,X-L+(i+1)*L/6,Y+13.58,.053,.009)
outline(X,Y,45.4,25.81);marking([(X,Y-12.9),(X,Y+12.9)]);arc(X,Y,3.26)
for s in [-1,1]:
 x=X+s*22.71;arc(x,Y,5.7,90*s,90*s+180)
 for j in [-1,1]:
  rod(white,(x,Y+j*1.6,.08),(x,Y+j*1.6,2.2),.067)
  line(white,[(x,Y+j*1.6,2.2),(x+s*.8,Y+j*1.6,.07),(x,Y+j*1.6,.07)],.046)
 rod(white,(x,Y-1.6,2.2),(x,Y+1.6,2.2),.062)
 for i in range(25):rod(white,(x+s*.79,Y-1.6+i*3.2/24,.07),(x,Y-1.6+i*3.2/24,2.19),.009,4)
 for i in range(16):rod(white,(x+s*.79*(i/15),Y-1.6,2.19-i*.141),(x+s*.79*(i/15),Y+1.6,2.19-i*.141),.008,4)
finish('椭圆跑道与条纹草坪')
def court(x,y):
 box(purple,x,y,.038,27.9,14.82,.043);outline(x,y,27.46,14.48)
 marking([(x,y-7.2),(x,y+7.2)]);arc(x,y,1.8)
 cyl(peach,x,y,.061,1.78,.01,72)
 for s in [-1,1]:
  u=x+s*13.72
  box(peach,u-s*2.85,y,.064,5.7,4.87,.008);outline(u-s*2.85,y,5.7,4.87,.075)
  arc(u-s*5.7,y,1.84);arc(u-s*1.53,y,6.55,90*s,90*s+180)
  box(blue2,u+s*1.16,y,.31,1.52,1.05,.51)
  line(blue2,[(u+s*1.42,y,.32),(u+s*.82,y,3.15),(u-s*1.18,y,3.49)],.132)
  box(white,u-s*1.18,y,3.44,.089,1.82,1.11)
  box(curtainwall,u-s*1.23,y,3.46,.045,1.69,.97)
  box(white,u-s*1.27,y,3.31,.034,.62,.47);box(aqua,u-s*1.29,y,3.31,.034,.5,.35)
  line(hoop,[(u-s*1.505+.23*sin(t*pi/12),y+.23*cos(t*pi/12),3.07) for t in range(25)],.024)
  for t in range(10):rod(white,(u-s*1.505+.23*sin(t*pi/5),y+.23*cos(t*pi/5),3.07),(u-s*1.505+.15*sin((t+1)*pi/5),y+.15*cos((t+1)*pi/5),2.71),.012,5)
box(green,-68.24,103,.025,32.59,37.9,.027)
for y in [94.77,111.48]:court(-68.24,y)
box(green,-2,132.8,.024,88,15.53,.026)
for x in [13.54,28.66]:
 box(purple,x,132.91,.055,11.65,14.27,.023);outline(x,132.91,10.34,13.66);marking([(x-5.17,132.91),(x+5.17,132.91)])
 for s in [-1,1]:
  a=x+s*5.24;rod(green,(a,132.91,0),(a,132.91,2.45),.073)
 for z in [1.63,2.4]:rod(white,(x-5.19,132.91,z),(x+5.19,132.91,z),.033)
 for u in span(-5.19,5.19,65):rod(black,(u+x,132.91,1.63),(u+x,132.91,2.4),.008,4)
 for z in span(1.63,2.4,5):rod(black,(x-5.19,132.91,z),(x+5.19,132.91,z),.009,4)
for x,y in [(-15,132.62),(-5.9,132.62),(16,72),(25.1,72)]:
 outline(x,y,6.1,13.4,.097)
 for d in [-1,1]:
  outline(x,y+3.9*d,5.23,3.87,.096,.076);marking([(x,y+d*2),(x,y+d*6.7)],.098,.072)
 marking([(x-3.04,y),(x+3.04,y)],.098)
finish('篮球架、排球网和场地划线')
group('07  街道、铺装和边界')
site=[(-57,-13.65),(74.7,-13.65),(77,-11.35),(77,179),(-89.5,179),(-89.5,75),(-71,75),(-71,52),(-57,52)]
prism(pav,site,-.75,.764)
prism(grey,[(-57,-23.4),(88,-23.4),(88,-20),(88,179),(-89.5,179),(-89.5,75),(-71,75),(-71,52),(-57,52)],-1.35,.62)
slab(road,-57,-23.4,88,-13.6,-.81,.69);slab(road,77,-14,88,179,-.82,.696)
for x in range(-55,71,6):box(white,x,-18.6,-.113,3,.144,.012)
for y in range(-9,179,6):box(white,82.6,y,-.113,.14,3.56,.018)
for x in span(70,76,9):box(paint,x,-18.56,-.109,.42,9.5,.01)
for y in span(-10,-4,9):box(paint,82.55,y,-.109,10.84,.4,.01)
for x in span(-57,77,134):
 if x<-6.6 or x>2.5:box(grey,x,-13.56,.034,.984,.29,.155)
for y in span(-13,179,192):box(grey,76.86,y,.034,.29,.984,.155)
def fence(x,y,a,b):
 block(x-.175,y-.175,a+.175,b+.175,0,2.3)
 d=math.hypot(a-x,b-y);n=round(d/3.26);f='N' if b==y else 'W';k=y if b==y else x;o=x if b==y else y
 for z,h,w,m in [(.34,.66,.35,brick),(.72,.1,.42,stone),(1,.078,.079,frame),(2,.084,.082,frame)]:wall(f,k,o+d/2,z,d,w,h,m)
 for i in range(n+1):
  u=o+d*i/n;wall(f,k,u,1.13,.456,.451,2.26,brick);wall(f,k,u,2.28,.53,.53,.155,stone)
 for u in span(o,o+d,n*17):wall(f,k,u,1.51,.036,.045,1.48,black)
for pts in [(-56,-9.07,-16,-9.07),(10.99,-9.07,71,-9.07),(71,-9.07,71,62),(71,62,74,62),(74,62,74,178),(-88,178,74,178),(-56,-9,-56,52),(-70,52,-56,52),(-70,52,-70,75),(-88,75,-70,75),(-88,75,-88,178)]:fence(*pts)
finish('北五马路、柳州街与围墙')
def bed(x,y,w,d):
 stop(x,y,0,w,d,.337)
 box(grey,x,y,.112,w,d,.206);box(grass,x,y,.213,w-.34,d-.34,.064)
for s in [-1,1]:
 bed(s*29.47,34.15,17.54,16);bed(s*29.47,1.8,17.38,6.82);bed(s*28.7,-5.56,33,3.52)
bed(28,52.5,18.9,12);bed(62,23,7.9,52);bed(-52.017,148,36.19,2.68);bed(-80.3,148,12.6,51)
for s in [-1,1]:
 for i in range(5):
  x=s*(20.13+i*4.46);stop(x,23.28,0,2.244,.585,.486);box(grey,x,23.28,.42,2.24,.58,.11)
  for dx in (-.84,.84):box(grey,x+dx,23.28,.21,.26,.48,.42)
for z,r,h,m in [(0,2.93,.23,grey),(.23,2.41,.27,stone),(.5,1.22,.39,plinth),(.89,1.03,.27,grey)]:cyl(m,-30,35,z,r,h,44)
rod(silver,(-30,35,1.15),(-30.45,35,3.42),.087,48,1.67)
rod(silver,(-30.45,35,3.42),(-30.51,35,3.85),1.68,48,1.22)
rod(silver,(-30.51,35,3.84),(-30.69,35,4.73),.31,32,.19)
for y in [31,36.4,41.8,47.2,52.6]:
 for x in [-12.82,12.82]:
  stop(x,y,0,.193,.193,3.5);cyl(frame,x,y,0,.075,3.34);ball(white,x,y,3.48,.223,.223,.25)
finish('庭院 · 花坛、陀螺雕塑及庭灯')

floor(-56.67,-23.41,76.5,-13.606,-.114)
floor(-56.67,-13.606,76.5,178.52,.023)
floor(-70.44,52.2,-56.67,178.52,.023)
floor(-88.268,75.31,-70.44,178.52,.023)
for y in [94.77,111.48]:
 for s in [-1,1]:stop(-68.24+s*14.816,y,0,1.583,1.079,.637)
for x in [13.54,28.66]:stop(x,132.91,0,10.573,.12,2.429)
for s in [-1,1]:stop(X+s*23.13,Y,0,.812,3.242,2.171)
station('操场',(-6.39,92.868,1.669),(0,54.914,5.253),22,.24,1,'校园')
station('球场',(-66.522,88.312,1.623),(-71.459,109.029,4.182),21,.14,-1,'校园')
