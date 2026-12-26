riser=M('领操台 · 麻面石','b2aba1',.664,0,'grey_plaster_03',1.94,.61)
sill=M('领操台 · 红褐花岗石','855f51',.323,0,'grey_plaster_03',2.135,.297)
box(riser,0,64.82,.89,15.06,4.35,1.78)
box(sill,0,64.86,1.8,15.46,4.64,.18)
for x in span(-7.53,7.53,16):
 box(riser,x,67.016,.874,.931,.061,1.662)
 box(sill,x,67.184,1.783,.935,.033,.214)
for i in [-1,1]:
 for j in range(10):box(grey,i*(7.86+j*.27),64.97,(10-j)*.094, .29,2.85,(10-j)*.188)
for i in [-1,0,1]:
 x=i*2.02;h=15.55 if i==0 else 14.91
 rod(silver,(x,65,1.9),(x,65,h),.093,16,.049);ball(gold,x,65,h,.115,.115,.115)
 # 旗面和五星共用一张曲面，星尖指向大星中心。
 def flagpoint(u,v,d=0):
  ripple=sin(8*u+.685*v+.084*i)+.192*sin(13*u-4*v+.11*i)
  return (x+.045+u*1.92,65+u*(.21+.258*ripple)+d,h-.19-.216*u+.052*u*sin(7*u+1.84*v)-v*1.28)
 w=56;rows=18
 geo(flag if i<=0 else white,[flagpoint(a/w,b/rows) for b in range(rows+1) for a in range(w+1)],[(k,k+1,k+w+2,k+w+1) for b in range(rows) for k in range(b*(w+1),b*(w+1)+w)])
 if i==0:
  for u,v,r in [(5,5,3),(10,2,1),(12,4,1),(12,7,1),(10,9,1)]:
   rot=0 if r==3 else math.atan2(5-u,v-5)
   ring=[(r*(1 if a%2==0 else .381966)*sin(rot+pi*a/5),-r*(1 if a%2==0 else .381966)*cos(rot+pi*a/5)) for a in range(10)]
   for side in [-1,1]:
    def draw(a,b):return flagpoint((u+a)/30,(v+b)/20,side*.0036)
    steps=6 if r==3 else 3
    sv=[draw(0,0)]+[draw(a*j/steps,b*j/steps) for j in range(1,steps+1) for a,b in ring]
    sf=[(0,k+1,(k+1)%10+1) for k in range(10)]
    for j in range(steps-1):
     for k in range(10):
      a=j*10+k+1;b=j*10+(k+1)%10+1
      sf.append((a,a+10,b+10,b))
    geo(yellowcloth,sv,[face if side==1 else face[::-1] for face in sf])
finish('礼堂 · 分级山墙、石饰和三旗台',.012)
