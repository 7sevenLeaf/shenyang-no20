const {test}=require('node:test'),assert=require('node:assert/strict'),fs=require('node:fs')
test('校园模型和七张预览完整',()=>{
 const data=require('node:zlib').gunzipSync(fs.readFileSync('docs/campus.gz'))
 assert.equal(data.toString('ascii',0,4),'glTF')
 assert.equal(data.readUInt32LE(8),data.length)
 const model=JSON.parse(data.toString('utf8',20,20+data.readUInt32LE(12)))
 assert.ok(model.meshes.length>20 && model.nodes.length>100)
 for(let i=0;i<7;i++)assert.equal(fs.readFileSync('docs/'+i+'.webp').toString('ascii',8,12),'WEBP')
})
