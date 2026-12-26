const {test}=require('node:test')
const assert=require('node:assert/strict')
const fs=require('node:fs')
const {gunzipSync}=require('node:zlib')
const {buildSync}=require('esbuild')
const bundle=buildSync({stdin:{contents:"export * from './src/walk';export * from './src/tours';",resolveDir:process.cwd(),loader:'ts'},platform:'node',bundle:true,format:'cjs',write:false})
const lib={exports:{}}
new Function('module',bundle.outputFiles[0].text)(lib)
const {Campus,tours,pathFor}=lib.exports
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
 const {size,unit,offsets}=require('../docs/maps/floor.json')
 assert.deepEqual(dimensions('maps/floor.webp'),size)
 for(const [a,b,z,,u,v,w,h] of offsets)assert.ok(w>0&&h>0&&u>=0&&v>=0&&u+w<=size[0]&&v+h<=size[1]&&unit>0)
 assert.ok(dimensions('maps/sky.webp')[0]>=1024)
 assert.equal(model.maps.length,18)
 for(let i=0;i<model.maps.length;i++){
  const name='maps/'+i+'.webp'
  const [w,h]=dimensions(name)
  assert.ok(Math.abs(w-h)<=1&&Math.min(w,h)>=512,name)
  if([0,1,5,7,8,9,10,11,12,14,15].includes(i))assert.equal(dimensions('maps/'+i+'n.webp')[0],512)
  if(i>=16)assert.ok(read(name)[20]&16,'缺少透明轮廓 '+name)
 }
 for(const row of model.materials){
  assert.ok(row.slice(1).every(Number.isFinite))
  assert.ok(row[8]===-1||model.maps[row[8]])
 }
})

test('所有地点均能定位，高清图、缩略图和全景尺寸正确',()=>{
 assert.equal(nav.stations.length,21)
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

test('每条自动参观路线都可以步行到达和原路返回',()=>{
 assert.equal(tours.length,12)
 for(const t of tours){
  const path=pathFor(campus,t)
  assert.equal(campus.place(path.at(-1).p)[0],t.to,t.title)
  for(let j=1;j<path.length;j++){
   const a=path[j-1].p,b=path[j].p
   assert.ok(campus.straight(a,b)&&campus.straight(b,a),t.title+' 第 '+j+' 段受阻')
   const actual=campus.move(a,b[0]-a[0],b[1]-a[1])
   assert.ok(Math.hypot(...b.map((v,k)=>v-actual[k]))<.056,t.title+' 脚下高度异常')
  }
 }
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
