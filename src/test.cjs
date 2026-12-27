const {test}=require('node:test')
const assert=require('node:assert/strict')
const fs=require('node:fs')
const {gunzipSync}=require('node:zlib')
const {buildSync}=require('esbuild')
const bundle=buildSync({stdin:{contents:"export * from './src/walk';export * from './src/approach';export * from './src/occlusion';export * from './src/timing';export * from './src/arrival';export * from './src/waypoints';export * from './src/settings';",resolveDir:process.cwd(),loader:'ts'},platform:'node',bundle:true,format:'cjs',write:false})
const lib={exports:{}}
new Function('module',bundle.outputFiles[0].text)(lib)
const {Campus,Jump,heading,look,flat,angle}=lib.exports
const nav=require('../docs/walk.json'),campus=new Campus(nav)
const read=name=>fs.readFileSync('docs/'+name)
const unzip=name=>gunzipSync(read(name))
const data=unzip('campus.gz')
const base=12+data.readUInt32LE(8)
const model=JSON.parse(data.toString('utf8',12,base))

function dimensions(name){
 const b=read(name)
 assert.equal(b.toString('ascii',0,4),'RIFF',name)
 assert.equal(b.readUInt32LE(4)+8,b.length,name)
 assert.equal(b.toString('ascii',8,12),'WEBP',name)
 switch(b.toString('ascii',12,16)){
  case 'VP8X':return [b.readUIntLE(24,3)+1,b.readUIntLE(27,3)+1]
  case 'VP8L':return [(b.readUInt32LE(21)&16383)+1,((b.readUInt32LE(21)>>>14)&16383)+1]
  case 'VP8 ':return [b.readUInt16LE(26)&16383,b.readUInt16LE(28)&16383]
  default:assert.fail('无法读取图片尺寸 '+name)
 }
}

test('场景缓冲区、材质号与每组网格的索引均在范围内',()=>{
 assert.equal(data.toString('ascii',0,4),'SY20')
 assert.equal(data.readUInt32LE(4),3)
 let p=base,vertices=0,triangles=0
 const next=len=>{const here=p;p=(p+len+3)&~3;return here}
 assert.ok(model.geometry.length>100&&model.draw.length>=model.geometry.length)
 assert.ok(model.materials.length>60&&model.materials.length<=256)
 for(const row of model.geometry){
  const [offset,n,count]=row
  assert.ok(n>=3&&count%3===0&&count>0&&row.every(Number.isFinite))
  assert.equal(p-base,offset)
  vertices+=n
  next(n*6);next(n*3)
  const start=next(n)
  for(let j=0;j<n;j++)if(data[start+j]>=model.materials.length)assert.fail('材质不存在 '+offset)
  next(n);next(n*4)
  const stride=n<65536?2:4
  const from=next(stride*count)
  for(let j=0;j<count;j++)if(data.readUIntLE(from+j*stride,stride)>=n)assert.fail('顶点不存在 '+offset)
 }
 assert.equal(p,data.length)
 assert.equal(vertices,model.coordinates)
 for(const [i,region,kind,range,glass,t] of model.draw){
  assert.ok(model.geometry[i]&&range>0&&t.length&&region&&kind)
  for(const x of t)assert.ok(x.length===12&&x.every(Number.isFinite))
  triangles+=model.geometry[i][2]*t.length/3
 }
 assert.equal(triangles,model.triangles)
})

test('周围街景位于校址以外，南楼体育馆在图书馆的柳州街一侧',()=>{
 let walls=0
 for(const [i,region,kind] of model.draw){
  if(region!=='10'||kind!=='structure')continue
  const [offset,n,,x,y,z,w,h,d]=model.geometry[i]
  for(let j=0;j<n;j++){
   const k=base+offset+j*6
   const py=y+data.readUInt16LE(k+2)*h/65535
   if(py<1.1)continue
   const px=x+data.readUInt16LE(k)*w/65535,pz=z+data.readUInt16LE(k+4)*d/65535
   if(px>-57&&px<77&&pz>-24&&pz<178)assert.fail('街景侵入校区 '+[px,py,pz])
   walls++
  }
 }
 assert.ok(walls>1000)
 assert.ok(campus.spawn(26)[0]>campus.spawn(23)[0]&&campus.spawn(25)[0]<campus.spawn(23)[0])
})

test('光照、地面阴影和带透明轮廓的枝叶均可读取',()=>{
 const [x,y,z]=model.volume
 assert.equal(unzip('light.bin.gz').length,x*y*z*2)
 assert.equal(unzip('sun.bin.gz').length,model.sun[12]**2*2)
 const {size,offsets}=require('../docs/maps/floor.json')
 assert.deepEqual(dimensions('maps/floor.webp'),size)
 assert.ok(offsets.some(t=>t[3]===4&&t[8]===1/32)&&offsets.some(t=>t[3]===3&&t[8]===1/8))
 for(const [a,b,z,,u,v,w,h,unit] of offsets)assert.ok(w>0&&h>0&&u>=0&&v>=0&&u+w<=size[0]&&v+h<=size[1]&&unit>0)
 assert.ok(dimensions('maps/sky.webp')[0]>=1024)
 assert.equal(model.maps.length,19)
 assert.equal(model.maps[18],'campus_print')
 assert.deepEqual(dimensions('maps/18.webp'),[3072,3072])
 assert.ok(model.materials.some(m=>m[8]===18))
 for(let i=0;i<model.maps.length;i++){
  const name='maps/'+i+'.webp'
  const [w,h]=dimensions(name)
  assert.ok(Math.abs(w-h)<=1&&Math.min(w,h)>=512,name)
  if([0,1,5,7,8,9,10,11,12,14,15].includes(i))assert.equal(dimensions('maps/'+i+'n.webp')[0],512)
  if(i===16||i===17)assert.ok(read(name)[20]&16,'缺少透明轮廓 '+name)
 }
 for(const row of model.materials){
  assert.ok(row.slice(1).every(Number.isFinite))
  assert.ok(row[8]===-1||model.maps[row[8]])
 }
})

test('所有地点均能定位，高清图、缩略图和全景尺寸正确',()=>{
 assert.equal(nav.stations.length,26)
 for(let i=0;i<7+nav.stations.length;i++){
  assert.deepEqual(dimensions(i+'.webp'),[2400,1600])
  assert.equal(dimensions('preview/'+i+'.webp')[0],428)
  if(i<7)continue
  const p=campus.spawn(i)
  assert.equal(campus.place(p)[0],i,'地点和相机不一致 '+i)
  const [w,h]=dimensions('pano/'+i+'.webp')
  assert.equal(w,h*2)
  assert.ok(w>=([7,8,9,10,11,12,13,14,23].includes(i)?6144:5120))
 }
})

test('从北五马路直达中厅，不能穿过石球、墙壁或楼板',()=>{
 const a=campus.spawn(13),b=campus.spawn(7)
 assert.ok(campus.straight(a,b)&&campus.straight(b,a))
 assert.ok(campus.solid(.275,-11.91,.023))
 assert.ok(campus.solid(3.2,.08,1.08))
 assert.ok(!campus.straight([0,9.93,1.08],[0,9.93,5.3]))
 assert.ok(!campus.step(b,0,200))
})

test('空格跳跃平稳起落，不会撞穿门楣或二楼楼板，落地后恢复原高度',()=>{
 for(const id of [13,15,8,9,12]){
  const feet=campus.spawn(id)
  const ceil=campus.headroom(feet[0],feet[1],feet[2])
  for(const dt of [1/60,1/30,1/120]){
   const j=new Jump()
   j.reset(feet[2])
   assert.equal(j.start(feet[2]),true)
   assert.equal(j.start(feet[2]),false,'空中不可重复起跳')
   let peak=feet[2],secs=0
   while(j.air&&secs<2){
    const z=j.step(campus,feet,dt)
    peak=Math.max(peak,z)
    assert.ok(z>=feet[2]-1e-6&&z+1.72<=ceil+1e-4,'跳跃撞穿头顶结构 '+id+' '+z+' '+ceil)
    secs+=dt
   }
   assert.equal(j.air,false,'未正常落地 '+id)
   assert.equal(j.z,feet[2],'落地高度不一致 '+id)
   assert.ok(peak-feet[2]>.55&&peak-feet[2]<.85,'室外/室内跳跃高度异常 '+id+' '+(peak-feet[2]))
   assert.ok(secs>.5&&secs<.8,'滞空时间异常 '+id+' '+secs)
  }
 }
 // 一楼老楼走廊上方有二楼楼板，跳跃净空受二楼底面约束。
 const hall=campus.spawn(8)
 assert.ok(campus.headroom(hall[0],hall[1],hall[2])<6)
})

test('红楼双楼梯、西侧蓝瓦楼、高二楼、南楼可逐层上下',()=>{
 const flights=[[-7.79,8.42,1.08,4.22,2,-1,3.34],[7.79,8.42,1.08,4.22,2,1,3.34],
  [-36.22,63.137,1.5,3.687,1,1,3.427],[65.84,103.196,.337,4.031,3,1,3.581],
  [-32.002,162.213,.337,4.034,4,-1,3.683]]
 for(const [x,y,z,h,stories,sign,run] of flights){
  const path=[[x-sign*1.1,y+.716,z]]
  for(let i=0;i<stories;i++){
   const e=z+h*i
   path.push([x-sign*1.1,y-run-1,e+h*.5],[x+sign*1.1,y-run-1,e+h*.5],[x+sign*1.1,y+.716,e+h])
   if(i+1<stories)path.push([x-sign*1.1,y+.716,e+h])
  }
  for(let pass=0;pass<2;pass++){
   for(let j=1;j<path.length;j++){
    const p=path[j-1],q=path[j]
    assert.ok(campus.straight(p,q),'楼梯受阻 '+p+' → '+q)
    const actual=campus.move(p,q[0]-p[0],q[1]-p[1])
    assert.ok(Math.hypot(...q.map((v,l)=>v-actual[l]))<.07,'楼梯标高变化异常 '+actual)
   }
   path.reverse()
  }
 }
})

test('点到可见地面会沿过道绕开石球、桌椅和书架，也可以上台阶',()=>{
 const {advance,floorPath,eye}=lib.exports
 function aim(p,q){
  const ray=q.map((v,i)=>v-p[i]-(i===2?eye:0))
  return floorPath(campus,p,p[2],ray.map(v=>v/Math.hypot(...ray)))
 }
 for(const [start,end] of [
  [[.275,-14.4,-.114],[.275,-5.78,.023]],
  [campus.spawn(9),[-8.886,20.579,1.08]],
  [campus.spawn(12),[4.319,14.659,5.3]],
  [campus.spawn(20),[49.167,60.535,1.08]],
  [campus.spawn(23),[-19.252,162.641,.337]],
  [campus.spawn(24),[1.744,175.001,.337]],
  [[0,-7.3,.023],[0,1.41,1.08]],
  [[6.69,4.32,3.19],[6.69,9.66,1.08]]
 ]){
  for(const dt of [.016,.121]){
   let p=start,path=aim(p,end)
   assert.ok(path.length>=(campus.straight(p,end)?1:2),'没有通向 '+end+' 的路线')
   for(let j=0;path.length&&j<950;j++){
    const q=advance(campus,p,path,dt*2.18)
    assert.ok(!campus.solid(...q)&&flat(p,q)<dt*2.18+.0001,'行走越界')
    p=q
   }
   assert.ok(Math.hypot(...end.map((v,i)=>v-p[i]))<.046,'没有走到目标 '+end+'，停在 '+p)
  }
 }
 const p=[-19.14,9.91,1.08]
 assert.deepEqual(floorPath(campus,p,p[2],[0,.8,.6]),[])
 assert.ok(aim(p,[-19.14,13.55,1.08]).every(q=>q[1]<11.4),'不能隔墙选择位置')
})

test('完整挡住才跳过绘制，门洞、墙前和临近墙角的物体应保持可见',()=>{
 const {Occlusion}=lib.exports
 const {PerspectiveCamera,Vector3,Box3}=require('three')
 const cam=new PerspectiveCamera(65,16/9,.043,447)
 cam.updateMatrixWorld()
 const v=(x,y,z)=>new Vector3(x,y,z)
 const wall=new Occlusion([[2,-4,-5,-2,5,2]])
 wall.prepare(cam)
 const half=v(.25,.25,.25)
 assert.ok(wall.object(v(1,0,-10),half))
 assert.ok(!wall.object(v(1,0,-3),half))
 assert.ok(!wall.object(v(0,0,-4.15),half))
 assert.ok(!wall.object(v(0,4.9,-10),half))
 const door=new Occlusion([[2,-4,-5,-2,-.5,2],[2,-4,.5,-2,5,2]])
 door.prepare(cam)
 assert.ok(!door.object(v(0,0,-10),half))
 assert.ok(door.object(v(2,0,-10),half))
 assert.ok(!door.box(new Box3(v(-3,-.6,-8),v(3,.6,-7))))
 wall.prepare(cam,1)
 assert.ok(!wall.object(v(1,0,-10),half))
 cam.position.set(0,6,0);cam.lookAt(v(0,0,0));cam.updateMatrixWorld()
 const slab=new Occlusion([[1,3,-6,-8,6,8]])
 slab.prepare(cam)
 assert.ok(slab.object(v(0,0,0),half))
 assert.ok(!slab.object(v(0,5,0),half))
 // 实景全校墙面分桶后，近景地点正前方近处的物体不可被误剔除。
 const campusOcc=new Occlusion(model.walls)
 for(let i=7;i<7+nav.stations.length;i++){
  const p=campus.spawn(i),[,loc,to]=nav.stations[i-7]
  const [yaw,pitch]=look(loc,to)
  cam.position.set(p[0],p[2]+1.6,p[1]);cam.rotation.set(pitch,Math.PI+yaw,0,'YXZ');cam.updateMatrixWorld()
  campusOcc.prepare(cam)
  const ahead=v(p[0]+Math.sin(yaw)*1.1,p[2]+1.6,p[1]+Math.cos(yaw)*1.1)
  assert.ok(!campusOcc.object(ahead,v(.2,.2,.2)),'近处前方被误剔除 '+i)
 }
})
test('连续漫游遇到慢帧时快速降档保流畅，停下来休息也不会打乱步速',()=>{
 const {FrameBudget,motionSeconds,stillPixels}=lib.exports
 const b=new FrameBudget()
 b.resize(2560*1440)
 let t=2,count=0,current=stillPixels,lite=false
 for(let j=0;j<180;j++){
  t+=j%2?36:31
  const sample=b.sample(t)
  if(sample.pixels!==current){count++;current=sample.pixels}
  lite=sample.lite
 }
 assert.ok(count>0&&count<=7,'请检查慢帧附近的清晰度切换次数 '+count)
 assert.ok(current>=460800&&current<stillPixels&&lite)
 const after=b.sample(t+=4000)
 assert.equal(after.pixels,current)
 for(let j=0;j<40;j++)assert.equal(b.sample(t+=11).pixels>=current,true)
 for(let j=0;j<1200;j++)b.sample(t+=11)
 assert.deepEqual(b.sample(t+=11),{pixels:stillPixels,lite:false})
 const mob=new FrameBudget()
 mob.configure(true,true);mob.resize(2400*1080)
 assert.ok(mob.pixels<=691200&&mob.lite)
 const igpu=new FrameBudget()
 igpu.configure(true,false);igpu.resize(1920*1080)
 assert.ok(igpu.pixels<=829440&&igpu.lite)
 assert.ok(motionSeconds(.24)<=.085)
 assert.equal(motionSeconds(1/60),1/60)
})
test('遮挡面与原树种对应的多方向树冠资源完整',()=>{
 assert.ok(model.walls.length>3000)
 for(const wall of model.walls){
  const [axis,k,x,y,r,t]=wall
  assert.ok(wall.length===6&&wall.every(Number.isFinite)&&[0,1,2].includes(axis)&&r>x&&t>y)
 }
 assert.deepEqual(dimensions('maps/crowns.webp'),[2048,2560])
 assert.ok(read('maps/crowns.webp')[20]&16)
 const plants=new Set()
 for(const [row,size,mid,region,items] of model.groves){
  plants.add(row)
  assert.ok(size>0&&mid>0&&region&&items.length)
  for(const tr of items)assert.ok(tr.length===12&&tr.every(Number.isFinite))
 }
 assert.deepEqual([...plants].sort((a,b)=>a-b),[0,1,2,3,4,5,6,7,8,9])
 for(const [,,kind,,,,row] of model.draw)assert.ok(row===-1&&kind!=='tree'||plants.has(row))
})

test('漫游界面保留小地图、右上角设置按钮与触控摇杆/跳跃键，已移除自动参观路线',()=>{
 const html=read('index.html').toString()
 const firstDialog=html.indexOf('<dialog ')
 const lastDialogEnd=html.lastIndexOf('</dialog>')
 assert.ok(firstDialog>0&&lastDialogEnd>firstDialog)
 const before=html.slice(0,firstDialog),dialogs=html.slice(firstDialog,lastDialogEnd+9),after=html.slice(lastDialogEnd+9)
 assert.deepEqual([...before.matchAll(/<button id="(\w+)"/g)].map(m=>m[1]),['jump','minimap','settings'])
 assert.ok(before.includes('id="pad"')&&before.includes('id="jump" aria-label="跳跃" hidden'))
 assert.ok(before.includes('id="fps"')&&before.includes('id="settings" aria-label="打开设置"'))
 assert.ok(!/<(?:header|nav|h[1-6])\b/.test(before))
 assert.ok(dialogs.includes('id="atlas"')&&dialogs.includes('id="saveHere"')&&dialogs.includes('id="savePick"'))
 assert.ok(dialogs.includes('id="options"')&&dialogs.includes('id="optFov"')&&dialogs.includes('id="optSens"')&&dialogs.includes('id="optGyro"')&&dialogs.includes('id="optQuality"')&&dialogs.includes('id="resetOptions"'))
 assert.ok(!after.includes('<button'))
 const css=read('style.css').toString()
 const zOf=sel=>{
  const m=css.match(new RegExp(sel+'\\s*\\{[^}]*?z-index\\s*:\\s*(\\d+)'))
  assert.ok(m,'缺少层级定义 '+sel)
  return Number(m[1])
 }
 assert.ok(zOf('#minimap')>zOf('#cover'),'小地图层级须高于封面底图')
 assert.ok(zOf('#settings')>zOf('#cover')&&zOf('#fps')>zOf('#cover'),'设置按钮与帧率显示层级须高于封面底图')
 assert.ok(zOf('#pad')>zOf('#cover')&&zOf('#jump')>zOf('#cover'),'触控摇杆与跳跃键层级须高于封面底图')
 assert.ok(zOf('#status,#feedback')>zOf('#minimap')&&zOf('#status,#feedback')>zOf('#settings'),'状态提示层级须高于主界面按钮')
 const optionsBlock=css.match(/#options\s*\{[^}]*\}/)?.[0]||''
 assert.ok(optionsBlock&&!/backdrop-filter|animation\s*:/.test(optionsBlock),'设置弹窗不可叠加透明动画或模糊滤镜')
 const viewer=fs.readFileSync('src/viewer.ts','utf8')
 assert.ok(/main\.addEventListener\('touchmove',[^)]*preventDefault\(\)/.test(viewer),'须阻止触控滑动触发惯性滚动')
 assert.ok(/__sy20Back=[\s\S]*settings\?\.openNow/.test(viewer),'安卓返回键须支持关闭设置面板')
 assert.ok(!fs.existsSync('src/tours.ts'),'自动参观路线模块须已删除')
 assert.ok(!viewer.includes('TourWalk')&&!viewer.includes('#tour/'),'查看器中不可残留自动参观逻辑')
 const mapSrc=fs.readFileSync('src/map.ts','utf8')
 const order=(mapSrc.match(/const order=\[([^\]]+)\]/)?.[1]||'').split(',').map(Number)
 assert.deepEqual([...order].sort((a,b)=>a-b),nav.stations.map((_,j)=>j+7),'全图地点列表须完整覆盖所有地点')
})

test('设置项读取安全校验、画质档位生效，陀螺仪在竖屏与两种横屏下方向一致',()=>{
 const {readSettings,defaultSettings,GyroTracker,FrameBudget,stillPixels}=lib.exports
 assert.deepEqual(readSettings(null),defaultSettings)
 assert.deepEqual(readSettings('{bad'),defaultSettings)
 assert.deepEqual(readSettings('[]'),defaultSettings)
 const parsed=readSettings(JSON.stringify({
  fov:120,sensitivity:0.1,invertY:true,gyro:true,gyroSensitivity:4,
  walkSpeed:2.5,floatingPad:false,quality:'high',brightness:.2,showMinimap:false,showFps:true
 }))
 assert.deepEqual(parsed,{
  fov:95,sensitivity:.3,invertY:true,gyro:true,gyroSensitivity:2.5,
  walkSpeed:1.8,floatingPad:false,quality:'high',brightness:.7,showMinimap:false,showFps:true
 })
 const badTypes=readSettings(JSON.stringify({fov:'wide',sensitivity:NaN,quality:'ultra',invertY:1}))
 assert.deepEqual(badTypes,defaultSettings)

 const b=new FrameBudget()
 b.configure(true,true);b.resize(2400*1080)
 b.setQuality('high')
 assert.equal(b.lite,false)
 assert.equal(b.pixels,stillPixels)
 b.setQuality('low')
 assert.equal(b.lite,true)
 assert.ok(b.pixels<=691200)
 b.setQuality('auto')
 assert.equal(b.lite,true)

 const deg=Math.PI/180
 // 竖屏 (0°)：抬头 10° -> dpitch≈+10°，左转 12° -> dyaw≈+12°
 const g0=new GyroTracker()
 assert.deepEqual(g0.sample(0,90,0,0),[0,0])
 const [y0,p0]=g0.sample(0,100,0,0)
 assert.ok(Math.abs(y0)<1e-6&&Math.abs(p0-10*deg)<1e-4,'竖屏抬头方向异常 '+[y0,p0])
 const [y0b,p0b]=g0.sample(12,100,0,0)
 assert.ok(Math.abs(y0b-12*deg*Math.cos(10*deg))<1e-3&&Math.abs(p0b)<1e-4,'竖屏左转方向异常 '+[y0b,p0b])

 // 安卓标准横屏 (90°)：抬头 10° (gamma -90 -> -100) 与左转 12° (alpha 90 -> 102)
 const g90=new GyroTracker()
 g90.sample(90,0,-90,90)
 const [y90,p90]=g90.sample(90,0,-100,90)
 assert.ok(Math.abs(y90)<1e-6&&Math.abs(p90-10*deg)<1e-4,'90°横屏抬头方向异常 '+[y90,p90])
 g90.reset()
 g90.sample(90,0,-90,90)
 const [y90b,p90b]=g90.sample(102,0,-90,90)
 assert.ok(Math.abs(y90b-12*deg)<1e-4&&Math.abs(p90b)<1e-6,'90°横屏左转方向异常 '+[y90b,p90b])

 // 反向横屏 (270°)：抬头 10° (gamma 90 -> 100) 与左转 12° (alpha -90 -> -78)
 const g270=new GyroTracker()
 g270.sample(-90,0,90,270)
 const [y270,p270]=g270.sample(-90,0,100,270)
 assert.ok(Math.abs(y270)<1e-6&&Math.abs(p270-10*deg)<1e-4,'270°横屏抬头方向异常 '+[y270,p270])
 g270.reset()
 g270.sample(-90,0,90,270)
 const [y270b,p270b]=g270.sample(-78,0,90,270)
 assert.ok(Math.abs(y270b-12*deg)<1e-4&&Math.abs(p270b)<1e-6,'270°横屏左转方向异常 '+[y270b,p270b])

 // 抖动死区与异常大跳变过滤
 assert.deepEqual(g270.sample(-78.005,0,90,270),[0,0])
 assert.deepEqual(g270.sample(10,0,90,270),[0,0])
})

test('小地图和全图使用同一坐标，所有地点可以从底图精确换回原位置',()=>{
 const {project,unproject,compass,plan}=lib.exports
 assert.deepEqual(dimensions('maps/plan.webp'),[plan.side*8,plan.side*8])
 for(let i=7;i<7+nav.stations.length;i++){
  const p=campus.spawn(i),[u,v]=project(p)
  assert.ok(u>0&&u<100&&v>0&&v<100)
  assert.ok(flat(p,unproject(u/100,v/100))<1e-8)
 }
 const origin=campus.spawn(13),[x,y]=project(origin)
 for(const target of [campus.spawn(7),campus.spawn(16),campus.spawn(23),campus.spawn(22)]){
  const [u,v]=project(target)
  const rot=compass(heading(target[0]-origin[0],target[1]-origin[1]))
  assert.ok(Math.abs(angle(rot-Math.atan2(u-x,y-v)))<1e-8,'箭头与实际行进方向不一致')
 }
})

test('传送点保留楼层和视角，墙、石球、校外空白与损坏的存档不会成为落点',()=>{
 const {stationView,pickGround,sameSpot,readPins}=lib.exports
 const pins=nav.stations.map(([name],j)=>({name,...stationView(campus,j+7)}))
 const upper=pins[12-7]
 assert.ok(upper.feet[2]>5)
 const lower=pickGround(campus,...upper.feet)
 assert.ok(lower&&lower[2]<2&&!sameSpot(upper,{feet:lower}))
 for(const [x,y] of [[.275,-11.91],[3.2,.08],[0,200]])assert.equal(pickGround(campus,x,y),null)
 const invalid=[null,{},'异常',{...upper,pitch:2},{...upper,feet:[0,200,0]},{...upper,feet:[.275,-11.91,.023]}]
 assert.deepEqual(readPins(campus,JSON.stringify([...pins,...invalid])),pins)
 assert.deepEqual(readPins(campus,'['),[])
 assert.deepEqual(readPins(campus,null),[])
})

test('三种开场从高空平稳减速，到达校门时位置、朝向和视角与漫游相同',()=>{
 const {cuts,cutFor,arrival,gate,stationView,eye,flightSeconds,walkFov}=lib.exports
 const home=stationView(campus,gate)
 assert.equal(gate,13)
 for(const clip of cuts){
  const aspect=clip.width/clip.height
  assert.equal(cutFor(aspect),clip)
  const file='maps/'+clip.name
  assert.deepEqual(dimensions(file+'.webp'),[clip.width,clip.height])
  const movie=read(file+'.mp4'),head=movie.indexOf('mvhd'),track=movie.indexOf('avc1',100),samples=movie.indexOf('stsz')
  assert.equal(movie.toString('ascii',4,8),'ftyp')
  assert.ok(head>0&&track>0&&samples>0&&movie.indexOf('moov')<movie.indexOf('mdat'))
  assert.equal(movie.readUInt16BE(track+28)/movie.readUInt16BE(track+30),aspect)
  assert.equal(movie.readUInt32BE(head+20)/movie.readUInt32BE(head+16),flightSeconds)
  const count=movie.readUInt32BE(samples+12)
  assert.equal(count,60*flightSeconds)
  let prev=arrival(0,aspect,home)
  assert.ok(prev.at[2]>170)
  for(let j=1;j<count;j++){
   const view=arrival(j/(count-1),aspect,home)
   assert.ok(view.at[2]<=prev.at[2]&&flat(view.at,home.feet)<=flat(prev.at,home.feet))
   assert.ok(Math.abs(view.pitch-prev.pitch)<.02&&Math.abs(view.yaw-prev.yaw)<.02)
   if(j===1||j===count-1)assert.ok(Math.hypot(...view.at.map((v,i)=>v-prev.at[i]))<.02)
   prev=view
  }
  assert.deepEqual(prev.at,[home.feet[0],home.feet[1],home.feet[2]+eye])
  assert.ok(Math.abs(prev.yaw-home.yaw)<1e-8&&Math.abs(prev.pitch-home.pitch)<1e-8)
  assert.equal(prev.fov,walkFov(aspect))
 }
 assert.equal(cutFor(390/844).name,'arrival-portrait')
 assert.equal(cutFor(768/1024).name,'arrival-tablet')
 assert.equal(cutFor(16/9).name,'arrival')
 assert.ok(walkFov(2.4)<walkFov(16/9))
})
