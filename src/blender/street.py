# 只在地面视角显示的外围街景，立面、楼层和树种均为示意。
group('10  街区远景 · 参照天际线推定')
street_collection=C
facades=[M('街区外墙'+str(j),h,.76,0,'grey_plaster_03',5.6,.266) for j,h in enumerate(('988d7f','b5ac9d','8b908d','b5b7b4','c5b698','bfb9ad','a6948a'))]
citywin=[M('远景玻璃'+str(j),h,.23,.496) for j,h in enumerate(['374853','46545f','556773','69818a','738387','5d6c74'])]
def city(x,y,w,d,n,style=0):
 # 临街的楼体用窗间墙、檐带和楼顶设备丰富玻璃反光；远处只保留窗洞节奏。
 rng=random.Random(int(x*166+y*941))
 ma=pick(facades);h=n*3.341+.534
 box(ma,x,y,h*.5-.05,w,d,h)
 box(ma,x,y,h+.231,w+.288,d+.288,.376)
 box(grey,x,y,h+.451,w+.381,d+.386,.098)
 if n>9:
  box(ma,x+1.15,y-.598,h+1.397,w*.592,d*.682,2.048)
  box(grey,x+1.15,y-.598,h+2.468,w*.627,d*.7,.131)
  for j in range(rng.randint(1,4)):
   u=x+w*rng.uniform(-.28,.28);v=y+d*rng.uniform(-.216,.193)
   cyl(metal,u,v,h+2.451,.431,1.037,12);cyl(grey,u,v,h+3.488,.539,.159,12)
  if x in (-31,1,-80):
   for dh,g,thickness in [(-2.953,.422,.288),(-2.581,.296,.119),(-.186,.376,.209),(.217,.621,.327),(.499,.876,.173)]:
    box(grey,x,y,h+dh,w+g,d+g,thickness)
  if x in (-31,47,108) or n>15:
   for j in range(4):
    u=x+(j-1.42)*.917
    rod(frame,(u,y,h+2),(u,y,h+rng.uniform(4.2,8.1)),.052,6)
 faces=[]
 if x< -25:faces.append(('E',x+w/2,y,d))
 if x>24:faces.append(('W',x-w/2,y,d))
 if y<90:faces.append(('S',y+d/2,x,w))
 if y>23:faces.append(('N',y-d/2,x,w))
 for f,k,u,l in faces:
  m=max(2,round(l/3.198))
  for v in span(u-l/2+.416,u+l/2-.416,m):
   if style==1:wall(f,k,v,h*.5,(l-.852)/m-.179,.111,h-.594,citywin[1],.065)
   for i in range(n):
    z=2.398+3.338*i
    ww=(l-.808)/m*(.791 if style else .518)
    window=pick(citywin)
    wall(f,k,v,z,ww,.107,1.911,window,.135)
    if n>9 and (abs(x)<125 and y<258):
     if not style:
      wall(f,k,v,z-.14,.062,.071,1.574,frame,.218)
      wall(f,k,v,z+.522,ww,.076,.062,frame,.218)
      wall(f,k,v,z-.989,ww+.164,.169,.082,grey,.166)
     elif rng.random()<.76:
      wall(f,k,v,z+.32,ww,.058,.062,metal,.21)
      if rng.random()<.331:wall(f,k,v,z-.318,.045,.068,1.218,metal,.21)
     if rng.random()<.264:
      wall(f,k,v,z+.492,ww-.072,.029,rng.uniform(.49,.93),citywin[rng.choice([3,4,5])],.205)
    if n<=9:
     wall(f,k,v,z,.06,.069,1.94,metal,.196)
     wall(f,k,v,z-.988,ww+.16,.19,.088,grey,.119)
     if R(0,1)<.157:wall(f,k,v+.612,z-.966,.714,.436,.479,porc,.316)
  for i in range(1,n+1,4 if style==0 else 1):wall(f,k,u,i*3.344+.172,l+.02,.327,.139,ma,.17)
  if n>10 and x in (-31,1,-80):
   for j in range(m+1):
    v=u-l/2+.416+(l-.832)*j/m
    width=.413 if j in (0,1,m-1,m) else .169
    wall(f,k,v,h*.5,width,.287,h-.34,ma,.19)
    for t in (h-3.1,h-12.901):
     wall(f,k,v,t,width*1.32,.336,.277,grey,.211)
   for h1 in [h-12.921,h-22.909]:wall(f,k,u,h1,l,.617,.227,ma,.13)
  if n>=13 and x==-31:
   for j in range(5):
    v=u+(j-2)*l*.197
    wall(f,k,v,h/2,1.071,.328,h-.029,facades[2],.16)
 if len(V)>16000:finish('街道远景')
for x,y,w,d,n in [(-38,-39,31,18,6),(-2,-38,26,16,5),(27,-44,26,27,6),(57,-46,24,27,7),
 (-80,25,35,37,14),(-109,86,21,36,8),(-126,132,29,39,13),(-102,165,16,28,8),
 (108,16,29,51,8),(107,78,31,38,6),(120,138,26,49,13),(103,172,22,18,5),
 (-63,213,33,24,7),(-31,224,25,26,13),(1,224,34,27,15),(47,221,21,19,8),(84,226,26,19,7)]:
 city(x,y,w,d,n,int(n>12 and x<0 and x!=-80))
for x,y in [(-132,-56),(-98,-106),(-63,-115),(48,-125),(105,-114),(134,-71),(167,37),(182,92),
 (168,163),(125,244),(73,287),(-21,315),(-123,277),(-177,144),(-157,21)]:
 city(x,y,R(18,41),R(18,49),random.randint(8,22),pick((0,1)))
# 从运动场看向柳州街的远景烟囱与楼顶的设备
rod(grey,(43.75,211.4,-.1),(43.75,211.4,30.65),1.05,24,.64)
for t in (29.961,30.177,30.516):cyl(frame,43.75,211.4,t,.723,.122)
for u in span(-13.95,15.89,14):
 box(grey,u,210.62,51.282,.33,.421,1.578)
 box(grey,u,210.633,51.882,.711,.546,.216)
for k in range(3):box(grey,1,210.018,50.826-k*.42,34.63,.852,.141)
slab(road,-415,-395,412,422,-1.373,.968)
slab(pav,-82,-29.476,81,-23.461,-.423,.434)
for x in range(-61,89,9):
 tree(x,-25.723,R(6,9))
for x in range(-92,91,10):
 tree(x,184.936,R(7,11))
for y in range(-18,182,10):
 tree(91.388,y,R(6,11));tree(-94.311,y,R(6,11))
finish('街区轮廓与街道')
