def win(face,k,u,z,w=1.58,h=2.38,style=0):
 def p(m,x,y,a,b,d,t):wall(face,k,u+x,z+y,a,d,b,m,t)
 trim=stone if style==1 else porc if style==2 else darkbrick
 width=[.07,.22,.085,.05][style]
 p(trim,0,0,w+2*width,h+2*width,.115,.045)
 p(frame,0,0,w+.07,h+.07,.10,.085);p(pick(glass),0,0,w-.08,h-.08,.055,.121)
 if random.random()<.37:p(pick(glass),w*.24,-h*.09,w*.45,h*.70,.018,.148)
 for xx in [-w*.49,0,w*.49]:p(frame,xx,0,.057,h,.074,.153)
 for yy in [-h*.49,h*.145,h*.49]:p(frame,0,yy,w,.06,.065,.154)
 p(trim,0,-h*.5-width*.5,w+width*2+.09,.095,.29,.113)
def entry(face,k,u,z,w,h):
 wall(face,k,u,z+h/2,w,.17,h,frame,.07)
 for xx in span(u-w/2,u+w/2,4):
  wall(face,k,xx,z+h*.42,w/4-.075,.08,h*.77,glass[2],.145);wall(face,k,xx,z+h*.912,w/4-.075,.07,h*.138,glass[3],.15);wall(face,k,xx+.32*w/4,z+1,.035,.085,.53,silver,.21)

def hip(x,y,w,d,z,h,ma=blue,edge=blue2,axis=False):
 if axis:w,d=d,w
 a=w/2;b=d/2;c=max(a-b*.83,.22)
 def P(u,v,t):return (x+v,y-u,z+t) if axis else (x+u,y+v,z+t)
 vs=[P(-a,-b,0),P(a,-b,0),P(a,b,0),P(-a,b,0),P(-c,0,h),P(c,0,h)]
 geo(ma,vs,[(0,1,5,4),(1,2,5),(2,3,4,5),(3,0,4),(3,2,1,0)])
 for i,j in [(0,4),(1,5),(2,5),(3,4),(4,5)]:rod(edge,vs[i],vs[j],.115)
 for k in [-1,1]:
  for u in span(-a,a,round(w/.32)):
   f=min(1,(a-abs(u))/(a-c));rod(ma,P(u,k*b,.012),P(u,k*b*(1-f),h*f+.012),.028,5)
  for v in span(-b,b,round(d/.32)):
   f=1-abs(v)/b;rod(ma,P(a*k,v,.012),P((a-(a-c)*f)*k,v,h*f+.012),.028,5)
 box(edge,x,y,z-.09,d if axis else w,w if axis else d,.20)
def flat(x,y,w,d,h,m=red):
 box(m,x,y,h/2,w,d,h);box(darkbrick,x,y,.42,w+.15,d+.15,.8)
 box(grey,x,y,h+.03,w+.05,d+.05,.08)
 for i in [-1,1]:
  box(m,x+i*(w-.18)/2,y,h+.32,.36,d,.65);box(m,x,y+i*(d-.18)/2,h+.32,w,.36,.65)
  box(stone,x+i*(w-.18)/2,y,h+.69,.48,d+.1,.105);box(stone,x,y+i*(d-.18)/2,h+.69,w+.1,.48,.105)
 box(stone,x,y,h-.32,w+.12,d+.12,.125)
def steps(x,y,w,n,d=.34,h=.15):
 for i in range(n):box(grey,x,y+(i+.5)*d,(n-i)*h/2,w,d,(n-i)*h)
def pipe(x,y,h):
 cyl(grey,x,y,0,.082,h,12)
 for j in range(1,int(h),2):cyl(frame,x,y,j,.096,.07,10)
