# 图书馆中庭。书墙、挑廊和横匾的位置参照 2019、2021 年的照片。
ivoryglass=M('图书馆 · 抛光米白砖','bfc5c1',.069,0,'floor_tiles_04',3.82,.029)
polish=ivoryglass.node_tree.nodes['Principled BSDF'].inputs
polish['Coat Weight'].default_value=.462
polish['Coat Roughness'].default_value=.053
jasper=M('图书馆 · 绿底匾额','084d38',.171,.24)
goldprint=M('图书馆 · 金色行书','f1d263',.263,.49)
bookred=M('图书馆 · 校训红字','990914',.368,.247)
band=M('图书馆 · 朱红绸带','b60519',.54,0,'rough_linen',.49,.263)
darkrail=M('图书馆 · 黑铁扶栏','28252a',.262,.376)
benchstone=M('图书馆 · 浅灰阅读桌','c2d1d7',.277)
def readingwall(z):
 # 高低错落的三种格子，留出空架和半架。下半部为封闭木柜。
 rng=random.Random(348)
 x=-15.637
 box(oak,x-.089,161.674,z+3.79,.081,8.825,7.55)
 box(oak,x+.119,161.674,z+.418,.382,8.798,.875)
 box(border,x+.108,161.674,z+.057,.397,8.805,.089)
 stop(x+.09,161.657,z,.42,8.829,7.58)
 for i in range(8):
  v=157.282+(i+.5)*1.096
  box(walnut,x+.31,v-.546,z+.416,.008,.009,.779)
  k=.863
  box(oak,x+.104,v-.547,z+4.107,.369,.036,6.54)
  for j in range(14):
   nxt=7.385 if j==13 else .864+(j+1)*.465+rng.uniform(-.065,.07)
   box(oak,x+.111,v,z+k,.381,1.095,.039)
   mid=rng.choice((-.204,-.041,.135,.202))
   slots=[v-.532,v+.532]
   if (i+j)%4!=0:
    if (j+3*i)%5==1:slots=[v-.532,v-.237,v+.186,v+.532]
    else:slots.insert(1,v+mid)
    for u in slots[1:-1]:
     box(porc if (i+j)%3==1 else oak,x+.124,u,z+(k+nxt)/2,.37,.029,nxt-k)
   for a,b in zip(slots,slots[1:]):
    if rng.random()<.36:continue
    w=(b-a)*rng.uniform(.44,.947)
    u=rng.uniform(a+.5*w,b-.5*w)
    h=rng.uniform(.19,min(.352,nxt-k-.038))
    onwall('书排'+str(rng.randint(0,3)),'E',x+.188,u,z+k+.019,0,w/.864,1,h/.265)
   k=nxt
 box(oak,x+.114,166.03,z+4.09,.369,.038,6.54)
 for v,txt,high in [(160.682,'为中华',5.615),(162.605,'之崛起而读书',4.801)]:
  for i,ch in enumerate(txt):
   label(ch,x+.362,v,z+high-i*.754,.697,.685,bookred,'E','STXINGKA',.032)

def potted():
 line_up(plinth,0,0,0,1,[(.117,0),(.154,.049),(.174,.32),(.183,.37),(.185,.383)],20)
 for i in range(8):cyl(black,0,0,.055+.042*i,.155+.0041*i,.009,20)
 cyl(earth,0,0,.37,.161,.011,16)
 rng=random.Random(676)
 for i in range(29):
  a=2.4*i
  h=rng.uniform(.136,.486);r=rng.uniform(.098,.387);w=rng.uniform(.047,.102)
  def pt(t,off=0):
   u=r*t+.017
   return (u*cos(a)-off*sin(a),u*sin(a)+off*cos(a),.371+h*(1-(1-t)**3)+.081*sin(t*pi)-.065*t-abs(off)*.47)
  rod(leaves[0],pt(0),pt(.344),.006,5)
  for j in range(5):
   t=.304+j*.139
   for s in [-1,1]:
    def p(q,d):return pt(q,s*w*d*max(0,sin((q-.303)*pi/.696))**.72)
    for left,right,col in [(0,.674,7),(.674,1,(i%2)+1)]:
     geo(leaves[col],[p(t,left),p(t,right),p(t+.139,right),p(t+.139,left)],[(0,1,2,3)])
template('花叶万年青',potted)
def screenstand():
 box(frame,0,0,.022,.591,.518,.043)
 for s in [-1,1]:
  x=.211*s
  geo(metal,[(x+a,-.17+b,.042) for a,b in [(-.021,0),(.021,0),(.021,.299),(-.021,.299)]]+[(x+a,-.039+b,.881) for a,b in [(-.021,0),(.021,0),(.021,.259),(-.021,.259)]],cube)
 box(metal,0,.079,.451,.401,.192,.799)
 first=len(V)
 box(porc,0,0,0,.851,.591,.086);box(black,0,0,.046,.767,.527,.014)
 box(glass[2],0,0,.056,.721,.48,.009);box(aqua,-.245,-.176,.062,.175,.038,.004)
 for i in range(first,len(V)):
  x,y,z=V[i]
  V[i]=(x,y*cos(.505)-z*sin(.505),.95+y*sin(.505)+z*cos(.505))
template('图书检索台',screenstand,.005)
def plaque(z):
 x=-7.907
 for u in [-11.891,-3.955]:
  box(white,u,166.124,z+3.852,.676,.687,7.716)
  box(plinth,u,166.124,z+.07,.727,.735,.141)
  stop(u,166.124,z,.72,.718,7.794)
  put('花叶万年青',u-.124,165.467,z,.113,1.09,1.18,1.16)
  stop(u-.124,165.467,z,.363,.361,.947)
 box(blue2,-3.955,165.772,z+2.427,.684,.055,.292)
 box(scar,-3.955,165.734,z+2.583,.688,.023,.038)
 label('润德坊',-3.955,165.734,z+2.444,.43,.139,paper,'N','STZHONGS',.004)
 for y in [157.017,165.89]:
  for j in range(16):
   u=-15.532+j*.993
   box(darkoak,u,y,z+3.851,.983,.137,.94)
   if j%2==0:
    box(darkrail,u,y-.093,z+4.189,.167,.059,.25)
    box(darkrail,u,y-.108,z+4.625,.04,.054,.955)
    for a in [-1,1]:cyl(silver,u+a*.043,y-.127,z+4.158,.016,.057)
  for v in (4.345,4.594,4.826,5.028):
   rod(darkrail,(-15.74,y-.111,z+v),(-.29,y-.111,z+v),.024,8)
  for u in span(-15.62,-.35,9):cyl(lamp,u,y+.202,z+3.382,.063,.026,14)
 box(jasper,x,165.713,z+3.998,4.073,.113,1.303)
 label('館 書 圖',x+.02,165.641,z+4.003,3.338,.832,goldprint,'N','STKAITI',.018)
 for s in [-1,1]:
  # 蝴蝶结向两侧散开的绸带
  def silk(t,a):
   return (x+s*(.106+t*2.485),165.621+.186*t+.036*cos(t*16+a*3),z+4.574+.135*sin(4.832*t)-1.421*t**5+.077*a*(1+t))
  for j in range(30):
   for k in range(4):
    geo(band,[silk((j+q)/30,(k+l)*.5-1) for q,l in [(0,0),(1,0),(1,1),(0,1)]],[(0,1,2,3)])
 for i in range(22):
  a=i*2.4;r=.055+.013*i
  ball(band,x+r*cos(a),165.471+.056*cos(a),z+4.587+r*.817*sin(a),.117,.146,.098,9,6)

def lounge(y,z):
 # 横匾后的休息区与检索台。贯通两端的横向过道留在矮柜前。
 fabric=M('沙发 · 黑色皮革','222224',.415,0,'rough_linen',.72,.26)
 paisley=M('方枕 · 黑白印花','dbdace',.64,0,'rough_linen',.54,.35)
 def soft():
  # 缝边和棉芯的鼓度从外圈向中心逐段变化。
  def pt(t,a,b):
   s=sin(a);c=cos(a)
   x=math.copysign(abs(c)**.37,c);v=math.copysign(abs(s)**.38,s)
   return (.225*x*t,b*.074*(1-.64*t**3)-.113*v*t,.222*v*t+.222)
  for b in [-1,1]:
   V1=[pt(t/6,2*pi*j/24,b) for t in range(1,7) for j in range(24)]+[pt(0,0,b)]
   fs=[(6*24,j,(j+1)%24) for j in range(24)]
   for k in range(5):
    for j in range(24):
     i=k*24+j;r=k*24+(j+1)%24
     fs.append((i,i+24,r+24,r))
   for j,f in enumerate(fs):
    geo(fabric if (j//24+j%24//3)%2 and j>23 else paisley,[V1[q] for q in f],[tuple(range(len(f))) if b==-1 else tuple(reversed(range(len(f))))])
  for j in range(24):
   rod(fabric,pt(1,2*pi*j/24,0),pt(1,2*pi*(j+1)/24,0),.027,7)
 template('阅读方枕',soft)
 for k in range(4):
  x=-12.482+.961*k
  rounded(fabric,x,y,z+.241,.951,.763,.37,.059,5)
  rounded(arm,x,y+.216,z+.636,.958,.257,.497,.052,5)
  for a in (-.4,.4):cyl(frame,x+a,y-.283,z,.036,.068,10)
  if k>0:put('阅读方枕',x-.092,y-.095,z+.424,pi+.129*(-1)**k)
 stop(-11.044,y,z,3.922,.787,.911)
 for x in [-12.882,-9.205]:
  rounded(arm,x,y,z+.469,.173,.752,.775,.044)
 # 入口右侧书岛的三层搁架和下垂花叶。
 for x,y1 in [(-6.25,170.683),(-2.046,170.802)]:
  for dx in [-.542,.542]:
   for j in [-1,1]:
    bookcase('N' if j<0 else 'S',y1+j*.155,x+dx,z,1.115,.627,.716)
    put('吊盆1',x+dx,y1+j*.141,z+1.295,.775+dx,.73,.697,.441)
  for dx in [-.821,-.091,.585]:
   put('花叶万年青',x+dx,y1,z+1.261,dx,.69,.717,.678)
 for x in [-7.752]:
  box(white,x,171.97,z+1.704,.463,.489,3.408)
  box(plinth,x,171.97,z+.068,.523,.542,.137)
  box(black,x,171.693,z+2.454,1.171,.094,.732)
  box(glass[2],x,171.636,z+2.454,1.102,.023,.686)
  put('图书检索台',x,171.287,z,pi)
  stop(x,171.641,z,.84,1.113,3.409)
 for x in [-13.973,-10.373,-6.638,-3.127]:
  box(walnut,x,171.261,z+3.371,.116,9.818,.186)
 for v in [168.593,172.431,175.329]:box(walnut,-8.086,v,z+3.378,15.561,.148,.171)
 for x,y1,a in [(2.389,158.519,-2.644),(.94,162.24,4.005)]:
  put('阅读方枕',x,y1,z+.426,a)
