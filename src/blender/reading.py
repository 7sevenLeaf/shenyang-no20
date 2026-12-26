def leafy():
 # 离镜头较近的绿萝逐叶建模，主脉向下折。
 line_up(white,0,0,0,1,[(.09,0),(.142,.148),(.152,.16),(.148,.18)])
 cyl(earth,0,0,.171,.131,.014,16)
 for i in range(3):
  u=2*pi*i/3;rod(metal,(.14*cos(u),.14*sin(u),.167),(0,0,.839),.004,4)
 for i in range(33):
  a=i*2.4;length=R(.141,.89);wide=R(.151,.314)
  def tr(r,t,z):return (r*cos(a)-t*sin(a),r*sin(a)+t*cos(a),z)
  n=round(length*13)+3;old=tr(R(.031,.13),0,.18)
  for j in range(n):
   f=j/(n-1);rr=wide*(1.03-.62*math.exp(-f*7));z=.18+.146*sin(f*pi*1.52)-length*f**2
   v=tr(rr,.024*sin(7*f),z)
   rod(leaves[4],old,v,.0026,4);old=v
   s=1 if j%2 else -1;q=R(.66,1.21)*(1.12-.38*f)
   def pt(u,v,w):return tr(rr+u*q,s*v*q,z+w*q)
   ma=pick([0,1,2,4,5,8,10])
   vs=[pt(0,0,0),pt(.046,.043,-.017),pt(.067,.072,-.081),pt(.005,.055,-.02),pt(.06,-.007,-.019),pt(.021,.09,-.05),pt(.082,.039,-.049)]
   geo(leaves[ma],vs,[(0,3,1),(1,4,0),(3,5,2,1),(1,2,6,4)])
for i in range(2):template('吊盆'+str(i),leafy)
def palm():
 line_up(plinth,0,0,0,1,[(.231,0),(.295,.037),(.36,.662),(.371,.691),(.362,.716)],20)
 for j in range(27):
  t=2*pi*j/27;rod(black,(.296*cos(t),.296*sin(t),.078),(.355*cos(t),.355*sin(t),.655),.019,6)
 cyl(earth,0,0,.707,.339,.018)
 rod(bark,(0,0,.72),(0,0,.966),.124,12,.082)
 for i in range(32):
  a=i*2.4;r=R(.56,1.147);h=R(.081,.67)
  def p(u,v,z):return (u*cos(a)-v*sin(a),u*sin(a)+v*cos(a),z)
  old=p(0,0,.83)
  for j in range(1,20):
   t=j*.05;z=.83+h*t+.289*sin(t*pi*.847)
   v=p(r*t,0,z)
   rod(leaves[0],old,v,.007,4);old=v
   for s in [-1,1]:
    k=.21*sin(t*pi)
    geo(leaves[pick((0,1,5,9,10))],[v,p(r*t+.148,s*k,z+.031),p(r*t+.027,0,z-.009)],[(0,1,2)])
template('苏铁',palm)
def chair_white():
 rounded(white,0,0,.452,.469,.467,.045,.095)
 for dx in (-1,1):
  for dy in (-1,1):
   rod(oak,(dx*.221,dy*.227,.025),(dx*.147,dy*.126,.444),.016,10,.025)
   cyl(black,dx*.221,dy*.227,.009,.016,.022,8)
 # 弯曲的椅背与包边
 n=33;vs=[]
 for layer in range(4):
  for j in range(n):
   a=pi*j/(n-1);r=.235 if layer in (1,2) else .221
   h=.455 if layer<2 else .597+.196*sin(a)
   vs.append((r*cos(a),r*sin(a)+(.068 if layer>=2 else 0),h))
 geo(white,vs,[(i*n+j,i*n+j+1,((i+1)%4)*n+j+1,((i+1)%4)*n+j) for i in range(4) for j in range(n-1) if not(i==3 and 6<j<26)])
template('白色阅读椅',chair_white,.004)
def cafe():
 cyl(maple,0,0,.713,.328,.032,44)
 cyl(oak,0,0,.658,.128,.056)
 for i in range(3):
  a=i*2*pi/3;rod(oak,(.253*cos(a),.253*sin(a),.019),(.114*cos(a),.114*sin(a),.681),.015,12,.025)
  cyl(black,.253*cos(a),.253*sin(a),.008,.018,.016,8)
template('圆几',cafe,.004)
def reading_corner(s):
 z=Z+H/2
 ua=18.5;ub=27.86;ya=4.32;yb=7.82
 x0=ua*s;x1=ub*s;x=(ua+ub)*s*.5
 def pl(m,u,v,h,w,d,a):box(m,u*s,v,z+h,w,d,a)
 def cr(m,a,b,c,d,v,h):slab(m,min(s*a,s*c),b,max(s*a,s*c),d,z+v,h)
 wallrun('E' if s==1 else 'W',x1,1.67,8,.02,z+3.94,[],brick,.257)
 # 日光井，砖墙朝向栏杆
 wallrun('N',1.77,x0,x1,0,z+2.89,[],brick,.206,False,False,False,False)
 box(stone,x,1.77,z+2.96,ub-ua+.22,.32,.16)
 wallrun('N',ya-.01,x0,x1,.03,z+.668,[],brick,.18,False,False,False,False)
 wallrun('N',yb+.038,x0,x1,z,3.61,[],lime,.096,False,False,False,False)
 floor(x0,ya,x1,yb,z)
 cr(boards,ua,ya,ub,yb,-.213,.213)
 for j in range(2):
  u=25.34+j*.311
  cr(boards,u,ya,ub,yb,.163*j,.163)
  pl(nut,u,6.07,.163*(j+1)-.018,.056,3.48,.041)
 floor(25.22*s,ya,25.87*s,yb,z,z+.326,0);floor(25.87*s,ya,x1,yb,z+.326)
 for v in [4.393,7.732]:
  for u in span(18.55,27.79,68):
   pl(boards,u,v,.386,.13,.105,.762)
  pl(walnut,23.17,v,.774,9.35,.129,.04)
  pl(walnut,23.17,v,.05,9.35,.139,.092)
 rail(18.631*s,4.4,27.65*s,4.4,z+.71,h=.749,wood=True)
 for u in [21.68,24.651]:
  pl(walnut,u,4.4,1.092,.126,.137,.75);ball(walnut,s*u,4.4,z+1.55,.087,.085,.091)
 box(nut,x,4.39,z+1.477,9.23,.142,.066)
 onwall('铸铁暖气','N',7.647,s*21.31,z+.117,.139,1.31,1,.82)
 for hh in (.193,.571):
  line(white,[(18.558*s,7.512,z+hh),(20.02*s,7.512,z+hh),(20.139*s,7.499,z+hh)],.019,10)
  for u in [18.695,19.758,20.091]:rod(porc,(u*s,7.512,z+hh),((u+.049)*s,7.512,z+hh),.028,12)
 line(white,[(19.957*s,7.514,z+.576),(19.957*s,7.514,z+.174),(19.93*s,7.512,z+.069),(19.93*s,7.51,z-.009)],.021,12)
 stop(21.179*s,7.481,z,2.894,.213,.717)
 for j in range(6):
  u=19.284+j*1.125
  hh=1.69 if j in (1,2,4) else 1.041
  for v in (-1,1):pl(oak,u+v*.541,7.638,1.094+hh/2,.046,.186,hh)
  for h1 in [1.096,1.411,1.735] + ([2.078] if hh>1.5 else []):
   pl(oak,u,7.639,h1,1.086,.215,.029)
   pl(oak,u,7.534,h1+.021,1.081,.02,.066)
   for a in [-.346,-.118,.118,.359]:
    ma=pick(book_colors)
    w=R(.14,.222);h=R(.211,.287);th=R(.018,.055);y=R(7.546,7.587)
    pl(ma,u+a,y,h1+h*.5+.014,w,th,h)
    pl(paper,u+a,y-th/2,h1+.014+h*.64,w*.81,.003,h*.186)
    for jj in range(6):pl(pick((gold,grey,white)),u+a,y-th/2-.003,h1+.051+jj*.009,R(.036,w*.691),.004,.003)
    pl(pick((scar,oak,nut,grey)),u+a,y-th/2-.004,h1+.014+h*.811,w*.84,.002,.026)
    pl(paper,u+a,y,h1+h+.012,w*.947,th*.894,.003)
    pl(white,u+a,7.518,h1+.022,.071,.004,.032)
    pl(jade,u+a,7.515,h1+.021,.05,.002,.006)
 for v in (4.93,6.047,7.164):bookcase('W' if s==1 else 'E',s*27.461,v,z+.326,1.165,1.103)
 for v in [4.953,7.198]:
  for dv in [-.543,0,.543]:pl(oak,25.66,v+dv,.846,.277,.034,1.367)
  for hh in [.196,.648,1.084,1.521]:pl(oak,25.66,v,hh,.276,1.121,.034)
  for j in range(3):
   for offs in (-.26,.26):
    onwall('书排'+str((j+int(offs<0))%4),'W' if s==1 else 'E',s*25.623,v+offs,z+.217+j*.437,0,R(.301,.526),1,1.181)
  stop(25.66*s,v,z,.311,1.102,1.56)
 for j,u in enumerate([21.58,23.76,26.41]):
  zz=z+(.326 if j==2 else 0);v=5.072 if j!=2 else 5.228
  put('圆几',s*u,v,zz)
  put('白色阅读椅',s*(u-.551),v-.113,zz,s*1.89);put('白色阅读椅',s*(u+.481),v+.091,zz,-s*1.21)
  stop(u*s,v,zz,1.618,.784,1)
  if j==0:put('一摞课本',s*u,v,zz+.74,.21,.921,.79,.511)
 # 玻璃天棚及交叠格栅
 pl(pane,23.128,4.785,3.663,9.446,6.252,.008)
 for u in span(18.451,27.947,8):
  pl(frame,u,4.785,3.659,.082,6.324,.106)
  pl(walnut,u,6.033,3.363,.111,3.711,.186)
 for yy in span(1.65,7.943,5):pl(frame,23.221,yy,3.63,9.54,.063,.076)
 for v in span(4.285,7.838,8):
  pl(walnut,23.181,v,3.189,9.348,.073,.083)
  for u in span(18.577,27.789,64):pl(oak,u,v,3.192,.012,.082,.091)
 for j,u in enumerate((19.57,21.876,23.78,25.842,26.941)):
  for v in [4.719,7.238]:
   put('吊盆'+str(j%2),s*u,v,z+2.329+R(-.138,.109),R(.02,6.251),.84,.881,1.061)
 for u in [20.77,24.491,26.58]:
  cyl(black,s*u,6.069,z+2.933,.016,.622)
  line_up(black,s*u,6.069,z+2.804,1,[(.231,0),(.24,.021),(.121,.122),(.046,.158),(.046,.226)],24)
  ball(lamp,s*u,6.069,z+2.781,.055,.056,.062)
  area(s*u,6.069,z+2.739,.51,.55,26)
 area(23.055*s,5.835,z+3.027,7,2.4,102,(.791,.91,1))
 area(23.136*s,2.862,z+2.724,6.274,1.477,151,(.784,.89,1),(23.136*s,1.772,z+1.616))
 finish(('东' if s>0 else '西')+'图书角 · 玻璃顶、吊盆和车木栏杆',.004)
