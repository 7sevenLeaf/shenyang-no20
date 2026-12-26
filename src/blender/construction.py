group('00  细部构件')
H=4.22
Z=1.08
def sash_parts(style):
 # 普通窗扇宽 1.6、高 2.5 米，在墙体的洞口中居中安装
 metalframe=nut if style in (0,1) else white if style==2 else frame
 for a in (-.757,-.251,.757) if style!=2 else (-.757,0,.757):
  box(metalframe,a,0,1.25,.085,.143,2.5)
  box(metalframe,a,-.085,1.25,.05,.034,2.44)
 for h in (.05,1.224,2.45):box(metalframe,0,0,h,1.6,.158,.095)
 box(curtainwall if style==3 else pane,0,.003,1.25,1.57,.013,2.45)
 for a in (-.303,-.645) if style in (0,1) else (-.048,):
  box(silver,a,-.085,.7,.023,.044,.147);box(silver,a,-.11,.73,.083,.019,.019)
for i in range(4):template('窗扇'+str(i),lambda:sash_parts(i),.005,'window')
def radiator_parts():
 for x in span(-.78,.78,26):
  rounded(white,x,.018,.319,.054,.15,.619,.021,2)
  for z in (.08,.555):rod(porc,(x-.03,0,z),(x+.03,0,z),.039)
 for x in (-.88,.88):
  for z in (.08,.555):rod(white,(x,0,z),(0,0,z),.027)
  cyl(white,x,0,.076,.021,.49,12)
  cyl(walnut,x,0,.48,.038,.04)
  cyl(silver,x,0,.52,.021,.04)
  line(white,[(x,0,.08),(x,0,-.04),(x,-.156,-.04)],.019)
template('铸铁暖气',radiator_parts,.002)
celadon=M('教室 · 青绿布帘','9abcac',.87,0,'rough_linen',1.12,.43)
def drape_parts(cloth=curtain):
 vs=[];n=53
 for z,s,w in [(0,.05,.3),(.1,.06,.29),(.37,.13,.21),(1.02,.19,.095),(1.4,.12,.21),(2.25,.03,.29),(2.9,0,.32),(3.25,0,.32)]:
  for i in range(n):
   t=i/(n-1)
   vs.append((w*(t-.5)+s,.057*sin(t*pi*13+z*.43)+.021*sin(41*t+z),z+.02*cos(t*6+z)))
 geo(cloth,vs,[(k*n+j,k*n+j+1,k*n+j+n+1,k*n+j+n) for k in range(7) for j in range(n-1)])
 cyl(cream,.19,0,.96,.089,.086,12)
template('束起的窗帘',drape_parts)
template('束起的青绿窗帘',lambda:drape_parts(celadon))
def trim(f,k,u,z,w,h,t,style=0,curt=False,heat=False,grid=False):
 def p(m,x,a,b,c,d,e):wall(f,k,u+x,z+a,b,d,c,m,e)
 onwall('窗扇'+str(style),f,k,u,z,.006,w/1.6,1,h/2.5)
 inner=-t/2
 p(patina if style in (0,1) else porc,0,-.037,w+.135,.074,t+.22,-.09)
 p(stone if style==1 else darkbrick if style==0 else grey,0,-.084,w+.26,.08,.215,t/2+.056)
 if style==1:
  for w1,a,b in [(.175,.075,.09),(.061,.16,.15),(.045,.023,.114)]:
   for s in [-1,1]:
    p(stone,s*(w*.5+a),h*.5,w1,h+.32,b,t*.5+.038)
    p(stone,0,h*.5+s*(h*.5+a),w+.376,w1,b,t*.5+.038)
 if heat:
  onwall('铸铁暖气',{'S':'N','W':'E','N':'S','E':'W'}[f],k,u,z-.715,.15+t*.5,sx=min(w/1.72,1.13))
 if curt=='blind':
  hh=R(1.63,2.549) if 8<k<8.31 else R(.55,1.95)
  p(cream,0,h-hh/2,w-.044,hh,.019,inner+.068)
  p(walnut,0,h-hh,w,.024,.023,inner+.067)
  p(oak,w*.48,h*.53,.014,h*.87,.015,inner+.07)
 elif curt:
  p(silver,0,h+.249,w+.945,.028,.065,inner-.239)
  for s in [-1,1]:
   p(silver,(w*.5+.335)*s,h+.245,.037,.044,.28,inner-.128)
   onwall('束起的青绿窗帘' if f=='S' and k<22 and s==-1 else '束起的窗帘',f,k,u+s*(w*.5+.065),z-.62,inner-.245,sx=s*(-1 if f in ('S','W') else 1),sz=(h+.88)/3.25)
   for j in [-.12,-.06,0,.06,.12]:
    p(silver,s*(w*.5+.065)+j,h+.198,.016,.11,.023,inner-.24)
 if grid:
  for x in span(-w*.5,w*.5,round(w*4)):p(frame,x,h*.5,.018,h,.016,t*.5+.078)
  for zz in span(0,h,5):p(frame,0,zz,w,.02,.023,t*.5+.083)
def doorway(f,k,u,z,w,h,t,style):
 inside=style in ('class','oak')
 ma=nut if inside or style=='gate' else frame if style=='glass' else metal
 def p(m,x,a,b,c,d,e):wall(f,k,u+x,z+a,b,d,c,m,e)
 # 实开洞。两扇门靠墙打开，在门边保留 5 至 6 厘米厚度与门把手。
 cap=min(h-.15,2.33 if inside else 2.67)
 for s in [-1,1]:
  p(ma,w*.5*s,h*.5,.123,h,t+.127,0)
  for k1 in [-1,1]:p(ma,(w/2+.06)*s,h*.5,.086,h,.037,k1*(t/2+.048))
 for a in (h,cap):p(ma,0,a,w+.16,.115,t+.11,0)
 p(pane,0,(cap+h)/2,w-.107,h-cap-.08,.027,0)
 if w>2:
  for s in [-1,1]:p(ma,w*.236*s,(cap+h)/2,.056,h-cap,.097,0)
 count=2 if w>=1.8 else 1
 for s in ([-1,1] if count>1 else [-1]):
  dir=1
  if inside and count==1:
   # 教室门朝室内贴墙开启，留出走廊宽度。
   wid=w-.094;pos=-w*.5-wid*.5+.108;o=t*.5+.111
   for a in [.072,cap*.412,cap-.071]:p(ma,pos,a,wid,.143,.058,o)
   for j in [-1,1]:p(ma,pos+j*(wid/2-.065),cap*.5,.13,cap-.04,.063,o)
   p(pane,pos,cap*.705,wid-.207,cap*.543,.018,o)
   p(ma,pos,cap*.222,wid-.211,cap*.352,.036,o)
   p(silver,pos-wid*.5+.169,1.013,.057,.217,.036,o+.041)
   p(silver,pos-wid*.5+.233,1.036,.164,.031,.035,o+.068)
   continue
  wid=w/count-.08;pos=(w/2-.098)*s;off=wid*.5*dir
  for a in [.069,cap*.417,cap-.064]:p(ma,pos,a,.061,.123,wid,off)
  for j in [-1,1]:p(ma,pos,cap/2,.063,cap-.024,.122,off+j*(wid/2-.06))
  p(pane if ma!=metal else glass[2],pos,cap*.711,.018,cap*.563,wid-.18,off)
  p(ma if style!='glass' else pane,pos,cap*.217,.04,cap*.37,wid-.19,off)
  for side in [-1,1]:
   p(silver,pos+side*.048,1.013,.044,.21,.051,off+dir*(wid*.5-.119))
   p(silver,pos+side*.076,1.04,.038,.026,.151,off+dir*(wid*.5-.159))
  barrier(f,k,u+pos,z,.11,wid,cap,off)
 for s in [-1,1]:barrier(f,k,u+w*.5*s,z,.123,t+.083)
def W(u,w=1.62,b=.83,h=2.51,style=0,curt=False,heat=True,grid=False):
 return (u,w,b,h,'win',style,curt,heat,grid)
def D(u,w=1.32,h=3.09,style='class'):
 return (u,w,0,h,style)
def A(u,w,h=3.77):
 return (u,w,0,h,'open')
def arch(f,k,u,z,w,h,t,ma=lime):
 r=w*.5;foot=h-r*.73
 def pt(a,b,c):return (*orient(f,k,u+a,c),z+b)
 for i in range(28):
  def P(j):
   a=pi*j/28;return r*cos(a),foot+.73*r*sin(a)
  x,y=P(i);x1,y1=P(i+1)
  vs=[pt(a,b,c) for c in (-t/2,t/2) for a,b in [(x1,y1),(x,y),(x,h+.01),(x1,h+.01)]]
  geo(ma,vs,[(0,1,2,3),(4,7,6,5),(0,4,5,1)])
  for k1 in (-1,1):rod(white,pt(x,y,k1*(t/2+.012)),pt(x1,y1,k1*(t/2+.012)),.04,6)
def wallrun(f,k,a,b,z,h,openings=(),ma=None,t=.36,inside=None,skirt=False,arched=False,baseboard=True):
 if ma is None:ma=brick
 if inside is None:inside=ma in (brick,darkbrick,red,grey)
 a,b=sorted((a,b))
 def spanwall(l,r,v,q,solid=True):
  if r-l<.001 or q-v<.001:return
  u=(l+r)/2;w=r-l
  wall(f,k,u,z+(v+q)/2,w,t,q-v,ma)
  if inside:wall(f,k,u,z+(v+q)/2,w,.027,q-v,lime,-t/2-.009)
  if solid:barrier(f,k,u,z+v,w,t+.012,q-v)
  for side in [-1] if inside else [-1,1]:
   parts=[(0,.168,border,.045)] if baseboard else []
   if skirt:parts.extend([(.168,1.261,ivory,.039),(1.261,1.309,nut,.064)])
   for low,high,m,d in parts:
    zz=max(v,low);zz1=min(q,high)
    if zz<zz1:
     wall(f,k,u,z+(zz1+zz)/2,w,d,zz1-zz,m,side*(t/2+d*.5+.024))
     if m==ivory:
      for x in span(l,r,max(1,round(w/1.14))):wall(f,k,x,z+(zz1+zz)/2,.004,.009,zz1-zz,oak,side*(t/2+d+.024))
 cursor=a
 for o in sorted(openings):
  u,w,low,lenz,kind=o[:5];l=u-w/2;r=u+w/2
  if l<cursor-.002 or r>b+.002 or low+lenz>h+.01:
   raise ValueError((f,k,a,b,z,h,o,cursor))
  spanwall(cursor,l,0,h);spanwall(l,r,0,low,False);spanwall(l,r,low+lenz,h,False)
  if kind=='win':
   trim(f,k,u,z+low,w,lenz,t,*o[5:])
   barrier(f,k,u,z,w,t,h)
  elif kind!='open':doorway(f,k,u,z,w,lenz,t,kind)
  elif arched:arch(f,k,u,z,w,lenz,t,ma)
  cursor=r
 spanwall(cursor,b,0,h)
def reveal(f,k,a,b,z,h):
 wall(f,k,(a+b)/2,z+h/2,abs(b-a),.05,h,lime,.215)
def roof(x,y,w,d,z,m=red):
 box(lime,x,y,z-.17,w,d,.24);box(grey,x,y,z,w,d,.12)
 for i in [-1,1]:
  for t,a,h,ma in [(.29,.34,.61,m),(.42,.67,.105,stone)]:
   box(ma,x+i*(w-.21)/2,y,z+a,t,d,h);box(ma,x,y+i*(d-.21)/2,z+a,w,t,h)
def extsteps(f,k,u,w,z,n=None,depth=.31,ma=grey,bottom=.02):
 n=n or round((z-bottom)/.153)
 for i in range(n):
  h=(1-i/n)*(z-bottom);wall(f,k,u,bottom+h/2,w,depth+.001,h,ma,(i+.5)*depth)
  wall(f,k,u,bottom+h-.014,w+.009,.047,.038,stone,(i+1)*depth-.016)
 a,b=orient(f,k,u-w/2,0);c,d=orient(f,k,u+w/2,n*depth)
 floor(a,b,c,d,z,bottom,1 if f in 'NS' else 0)
def baluster():
 line_up(walnut,0,0,0,.053,[(.8,0),(.86,.05),(.59,.078),(.58,.1),(.94,.15),(.91,.19),(.57,.3),(.65,.348),(.78,.36),(.77,.38),(.49,.4),(.59,.49),(.8,.55),(.85,.59),(.64,.63),(.76,.66),(.75,.685),(.5,.7),(.65,.734),(.65,.75)],12)
template('车木栏杆',baluster)
def rail(x1,y1,x2,y2,z,z2=None,h=.98,wood=False,posts=True):
 if z2 is None:z2=z
 m=walnut if wood else silver
 length=math.hypot(x2-x1,y2-y1)
 for j in (h,.136) if wood else (h,.155,.44,.71):
  rod(m,(x1,y1,z+j),(x2,y2,z2+j),.058 if j==h else .036 if wood else .014,12)
 n=max(1,round(length/(.158 if wood else 1.22)))
 for j in range(n+1):
  q=j/n;x=x1*(1-q)+x2*q;y=y1*(1-q)+y2*q;v=z*(1-q)+z2*q
  if j in (0,n) and posts and wood:
   rounded(walnut,x,y,v+h*.5,.136,.136,h,.01)
   for zz in (.16,h-.08,h+.025):box(walnut,x,y,v+zz,.166,.166,.043)
   ball(walnut,x,y,v+h+.14,.09,.09,.095)
  elif wood:put('车木栏杆',x,y,v+.112,sz=(h-.147)/.75)
  else:cyl(silver,x,y,v,.032,h,10)
def stairs(x,y,z,h,width=4.36,run=3.55,landing=1.92,sgn=1,wood=False,material=None,last=True):
 # 从 y 向北上半跑，跨转角平台向南接上层。外侧墙另建。
 ma=material or terrazzo;half=width/2;mid=y-run
 slab(ma,x-half,mid-landing,x+half,mid,z+h*.5-.24,.24)
 floor(x-half,mid-landing,x+half,mid,z+h*.5)
 for d in [-1,1]:
  start=mid if d==1 else y;end=y if d==1 else mid;basez=z+h*(d+1)/4
  xx=x+sgn*d*half*.5
  n=12;dy=(end-start)/n
  for i in range(n):
   y0=start+(i+.5)*dy;top=basez+(i+1)*h/2/n
   box(ma,xx,y0,top-.15,half-.02,abs(dy)+.004,.3)
   box(stone,xx,y0+dy*.434,top-.011,half-.018,.075,.025)
   for j in [-.02,.003]:box(border,xx,y0+dy*.39+j,top+.002,half-.03,.008,.004)
  for dx in [-.435,.435]:
   line(grey,[(xx+dx*half,start,basez-.17),(xx+dx*half,end,basez+h/2-.22)],.095,6)
  floor(xx-half*.5,start,xx+half*.5,end,basez,basez+h*.5)
  rail(x+sgn*d*.06,start,x+sgn*d*.06,end,basez+.075,basez+h*.5+.075,1.0,wood)
  # 走到下层楼梯底部时不能钻进回程梯板
  if d==1 and z<2:stop(xx,y-.03,z+.01,half-.07,.1,h-.19)
 stop(x,y-run*.5,z,.132,run,h+1.25)
 for side in [-1,1]:stop(x+side*half,y-run*.5,z,.075,run,h+1.14)
 if not last:return
 stop(x-sgn*half*.5,y+.02,z+h-.07,half,.092,1.09)
 rail(x-sgn*half,y,x,y,z+h,h=1.035,wood=wood)
