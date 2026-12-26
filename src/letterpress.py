"""为三维模型排印原创校园展板。仅场景陈设，不复写或发布校内通知。"""
from pathlib import Path
from functools import lru_cache
from PIL import Image, ImageDraw, ImageFont
import math
root=Path(__file__).resolve().parents[1]
sheet=Image.new('RGB',(3072,3072),'#f7f5e9')
ink='#303c37'
dark='#194738'
jade='#217571'
cinnabar='#a43326'
ochre='#9b5b32'
snow='#fffdf6'
muted='#486876'
def font(name):
 return 'C:/Windows/Fonts/'+{'hei':'msyhbd.ttc','ui':'msyh.ttc','song':'simsun.ttc','kai':'simkai.ttf','xing':'STXINGKA.TTF','zhong':'STZHONGS.TTF'}[name]
@lru_cache(None)
def face(name,sz):
 return ImageFont.truetype(font(name),size=sz*2)
def rect(x,y,w,h,fill):
 draw.rectangle((x*2,y*2,2*(x+w)-1,2*(y+h)-1),fill)
def line(points,col,width=1):
 draw.line([(x*2,y*2) for x,y in points],col,int(width*2),joint='curve')
def ellipse(x,y,w,h,fill,outline=None,stroke=1):
 draw.ellipse((x*2,y*2,(x+w)*2,(y+h)*2),fill,outline,int(stroke*2))
def text(x,y,s,sz,c=ink,f='ui',center=False):
 fo=face(f,sz)
 a,b,r,d=draw.textbbox((0,0),s,font=fo)
 left=2*x-(r-a)/2 if center else 2*x
 assert left>=8 and left+r-a<=952 and y*2+(d-b)/2<1434,(s,x,y,r-a,d-b)
 draw.text((left-a,y*2-(b+d)/2),s,font=fo,fill=c)
def book(x,y,w,col):
 for i in [-1,1]:
  a=x+i*w*.47
  p=[(x,y-w*.05),(x+i*w*.15,y-w*.12),(a,y-w*.163),(a,y+w*.119),(x+i*w*.194,y+w*.161),(x,y+w*.223)]
  line(p+[p[0]],col,3)
  line([(x,y+w*.224),(x+i*w*.211,y+w*.229),(x+i*w*.554,y+w*.182),(a+i*w*.085,y-w*.092)],col,3)
def school(x,y,w,col):
 # 正门线描，两翼长窗、女儿墙、双柱门廊
 u=w/100
 def path(*pts,width=1.5):line([(x+a*u,y+b*u) for a,b in pts],col,width)
 for s in (-1,1):
  path((s*10,0),(s*45,0),(s*45,-19),(s*18,-19),(s*18,-20),(s*17,-20),(s*17,-18),(0,-18))
  path((s*17,-17),(s*46,-17))
  for a in (4.7,11.4,21.6,27.4,34.1,40):
   path((s*a,-15.5),(s*(a+2.75),-15.5),(s*(a+2.75),-10),(s*a,-10),(s*a,-15.5))
  for a in [7,8.5,14,15.5]:path((s*a,-5),(s*a,0))
  for a in [21.6,27.4,34.1,40]:path((s*a,-7),(s*(a+2.75),-7),(s*(a+2.75),-1.5),(s*a,-1.5),(s*a,-7))
  path((s*18,-8),(0,-8),(0,-5),(s*18,-5),(s*18,-8))
  path((s*4.4,0),(s*4.4,-4.5),(0,-4.5))
  for a in [10,12,14]:path((-a,(a-9)*.56),(a,(a-9)*.56))
 path((-50,3.5),(50,3.5),width=2)
def start(bg=snow):
 global page,draw
 page=Image.new('RGB',(960,1440),bg)
 draw=ImageDraw.Draw(page)
def mount(n):
 x=12+n%6*504
 y=12+n//6*756
 tile=page.resize((480,720),Image.Resampling.LANCZOS)
 sheet.paste(tile,(x,y))
 for j in range(1,11):
  sheet.paste(tile.crop((0,0,1,720)),(x-j,y))
  sheet.paste(tile.crop((479,0,480,720)),(x+479+j,y))
  sheet.paste(tile.crop((0,0,480,1)),(x,y-j))
  sheet.paste(tile.crop((0,719,480,720)),(x,y+719+j))
def front(n,title,lines):
 bg,col,accent=('#a71b21','#fffcdc','#f9d98a') if n==0 else (snow,ink,cinnabar)
 start(bg)
 for j in (14,21):
  draw.rectangle((j*2,j*2,959-j*2,1439-j*2),outline=accent,width=3 if j==14 else 1)
 text(240,65,'沈 阳 市 第 二 十 中 学',23,accent,'zhong',True)
 text(240,140,title,65,col,'zhong',True)
 rect(51,198,378,3,accent)
 for j,(hdr,body) in enumerate(lines):
  y=247+95*j
  text(239,y,hdr,30,col,'hei',True)
  text(240,y+44,body,22,col,'ui',True)
 school(240,662,306,accent)
 mount(n)
front(0,'校园阅读',[
 ('在书架前停一停','挑一本你一直想读的书。'),
 ('留一句读书笔记','记下最有意思的一段话。'),
 ('交换一个问题','和同桌谈谈不同的看法。'),
 ('分享你的发现','把下一本好书推荐给朋友。')])
front(1,'入校提示',[
 ('轻声慢行','经过教室时，请放轻脚步。'),
 ('爱惜草木','沿路欣赏花木，请勿攀折。'),
 ('保持整洁','请将废纸、空瓶分类投放。'),
 ('相互礼让','上下台阶请留意脚下。')])
def broadside(n,title,sub,lines,tone):
 start()
 rect(0,0,480,9,tone)
 text(239,48,'沈 阳 市 第 二 十 中 学',22,tone,'hei',True)
 text(240,129,title,49,tone,'zhong',True)
 text(240,188,sub,23,cinnabar,'kai',True)
 rect(46,221,388,2,tone)
 for i,(a,b) in enumerate(lines):
  y=273+i*100
  text(51,y,a,24,tone,'hei')
  text(51,y+37,b,21,ink,'song')
 rect(43,650,394,2,tone)
 text(240,682,'惜 时　尚 志　质 疑　陀 螺',17,tone,'kai',True)
 mount(n)
broadside(2,'红 楼','走过北五马路',[
 ('红墙与蓝瓦','屋顶的蓝，映着墙面的红。'),
 ('抬头看看','砖檐下，一块块挑砖排成一线。'),
 ('走过门廊','双柱之间，迎来每日的晨光。'),
 ('回到课桌前','翻开新的一页，写下今天的日期。')],cinnabar)
broadside(3,'读 书','在字里行间相遇',[
 ('选一本书','读一读目录，挑一章从头读起。'),
 ('留一页空白','记下触动你的句子和自己的想法。'),
 ('做一枚书签','用书签留下记号，爱惜每一页。'),
 ('找到下一位读者','归还前，不妨写一张荐书卡。')],jade)
broadside(4,'四 季','北方校园里的颜色',[
 ('春风','第一片嫩叶展开在红砖墙边。'),
 ('盛夏','场边的树荫里，蝉声高过铃声。'),
 ('秋日','操场的跑道上铺了几片黄叶。'),
 ('初雪','踏过薄雪，窗边暖气已热起来。')],ochre)
broadside(5,'在 路 上','从校门走向操场',[
 ('停一停','别错过门前花坛里新开的花。'),
 ('听一听','长廊里，脚步声在拱门下回响。'),
 ('看一看','楼梯的木扶手，已磨出温润光泽。'),
 ('跑一跑','顺着白色跑道线，向前出发。')],muted)
# 相框按公开照片中从绿到红的题头顺序排版。
broadside(6,'晨读时光','从朗读中找到语气',[
 ('通读','先通读一遍，遇到难处做个记号。'),
 ('停顿','读出标点之间的层次与节奏。'),
 ('体会','试着换一种语气读同一段文字。'),
 ('分享','合上书，用自己的话再讲一遍。')],dark)
broadside(7,'课堂约定','每个人都能开口',[
 ('课前准备','书本和笔放好，给同桌留点地方。'),
 ('认真倾听','听清问题，再说说自己的思路。'),
 ('讨论交流','有不同见解，先讲理由再下结论。'),
 ('课后整理','擦净黑板，把桌椅放回原处。')],cinnabar)
broadside(8,'学习札记','为好问题留一点空白',[
 ('提出问题','写清已知条件和不明白的地方。'),
 ('作个猜想','从一个简单的例子开始。'),
 ('找到依据','用事实检验猜想，留意例外。'),
 ('回头再看','还有什么问题值得继续追问？')],cinnabar)
broadside(9,'窗边绿意','写给今天的值日生',[
 ('晨间','拉开窗帘，给教室换换空气。'),
 ('课间','整理讲台，收起散落的粉笔。'),
 ('午后','看看花盆里的土是不是干了。'),
 ('放学','擦净桌面，整理好身边的物品。')],dark)
def landscape(n,title,sub,lines,tone):
 start()
 for j in range(0,440,2):
  f=j/440
  rect(0,280+j,480,2,tuple(int(c*(1-f)+d*f) for c,d in zip((255,253,246),(158,207,178))))
 rect(27,41,425,1,tone)
 text(239,98,title,46,tone,'xing',True)
 text(239,155,sub,25,cinnabar,'kai',True)
 rect(87,194,306,2,tone)
 for i,t in enumerate(lines):text(240,257+i*53,t,25,ink,'kai',True)
 school(240,658,422,tone)
 mount(n)
landscape(10,'惜时','课间的十分钟',['走到窗边，看看远处的树。','把没想通的问题记在纸上。','跟同伴说说下一堂课。','铃声响起，翻到新的一页。'],jade)
landscape(11,'尚志','纸上的远方',['在地图上找出自己的城市。','想一想最想抵达的地方。','找一本讲述那里的书，','从第一行开始你的旅行。'],dark)
landscape(12,'质疑','把问题写在页边',['这句话的依据在哪里？','有没有恰好相反的例子？','换一种方法会怎样？','不妨明天带着问题再读。'],jade)
landscape(13,'陀螺','一件小小的事',['看一枚陀螺沿轴旋转，','记下它停下来的时刻。','换一个起点重新来过，','看看这一次有什么不同。'],dark)
def pageNote(n,hdr,h2,body,tone,icon=False):
 start('#fdfcf4')
 rect(27,34,426,8,tone)
 text(239,104,hdr,48,tone,'zhong',True)
 text(239,174,h2,24,ink,'kai',True)
 draw.rectangle((72,414,888,1110),fill='#f1f1e9')
 for i,s in enumerate(body):text(239,257+i*61,s,24,ink,'ui',True)
 if icon:book(240,614,150,tone)
 else:school(240,661,362,tone)
 rect(32,687,416,2,tone)
 mount(n)
pageNote(14,'共读一页','校园读书角',['取下一本喜欢的书。','把新发现记在笔记里。','和同伴交换读书心得。','离开时，轻轻合上书，','让它等到下一位读者。'],cinnabar,True)
pageNote(15,'校园随笔','看见身边的风景',['从教室到操场，','你会经过几道拱门？','哪一扇窗景色最好？','选一个熟悉的角落，','写下你看到的细节。'],jade)
pageNote(16,'光影习作','一支铅笔与一张纸',['选一处安静的窗边。','画出桌椅的轮廓。','先铺开大片阴影，','再慢慢添上细节。','记下今天的天气。'],ochre)
pageNote(17,'运动时光','课外活动',['给自己留一点时间，','去跑道上走一圈。','在树荫下伸个懒腰，','慢慢呼吸，放松肩膀。','抬头看看今天的云。'],muted)
pageNote(18,'今日一问','好奇心从观察开始',['阳光穿过窗格，','在地面画出四边形。','一堂课后再看，','影子会移向哪一边？','记下你的猜想。'],jade)
pageNote(19,'读书笔记','书页里的问题',['这本书写了谁？','故事发生在哪里？','哪件事让你惊讶？','如果换一个人来讲，','故事会怎样展开？'],ochre,True)
pageNote(20,'晨光','校园里的第一堂课',['朝阳越过屋顶，','斜斜地照在长廊上。','窗内，一支支钢笔','在摊开的练习本上','写下清晨的第一行。'],cinnabar)
pageNote(21,'发球','乒乓球社团',['把球放在掌心。','平稳地向上抛球。','专注观察球的落点。','试一试改变方向，','比较两次球的轨迹。'],dark)
pageNote(22,'脚步','乒乓球社团',['看清来球的方向。','小步移动，调整距离。','把重心放在两脚之间。','挥拍，再回到原位。','体会动作的节奏。'],jade)
pageNote(23,'配合','乒乓球社团',['双打需要默契。','先观察同伴的位置。','击球后让出空间，','为下一拍做好准备。','为彼此加油。'],muted)
def publish():
 assets=root/'tmp/assets'
 assets.mkdir(exist_ok=True,parents=True)
 sheet.save(assets/'campus_print.png',optimize=True)
if __name__=='__main__':publish()
