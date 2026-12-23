// Keep the authored GLBs untouched. Build camera-ready runtime copies with lossless
// index sequences (including winding and order), meshopt and GPU-friendly textures.
const fs = require('node:fs'), crypto = require('node:crypto'), z = require('node:zlib');
const sharp = require('sharp');
const {MeshoptEncoder: encoder}=require('meshoptimizer');
const ext='EXT_meshopt_compression';
const pad=(b,n=0)=>Buffer.concat([b,Buffer.alloc((4-b.length%4)%4,n)]);
async function compact(file){
 await encoder.ready;
 const input=fs.readFileSync(file), end=20+input.readUInt32LE(12);
 const json=JSON.parse(input.subarray(20,end)), bin=input.subarray(end+8);
 const accessor=new Map(json.accessors.map(a=>[a.bufferView,a]));
 const images=new Map(json.images?.map((i,n)=>[i.bufferView,n]));
 const byView=new Map();
 for(const m of json.meshes) for(const p of m.primitives) for(const [k,i] of Object.entries(p.attributes))byView.set(json.accessors[i].bufferView,k);
 const buffers=[]; let size=0;
 const decodedSize=json.buffers[0].byteLength;
 for(let [i,v] of json.bufferViews.entries()){
  const offset=v.byteOffset||0;
  let b=bin.subarray(offset,offset+v.byteLength);
  if(images.has(i)){
   const im=images.get(i);
   // Base color and normal maps have very different spatial frequency. The
   // unused metal/roughness texture is omitted by using a neutral 1 px map.
   if(im===3){
    delete json.materials[0].pbrMetallicRoughness.metallicRoughnessTexture;
    b=await sharp({create:{width:1,height:1,channels:3,background:'#ffffff'}}).webp().toBuffer();
   }else{
    const cap=[512,1024,2048][im];
    b=await sharp(b).resize(cap,cap,{fit:'inside',withoutEnlargement:true}).webp({quality:[84,84,90][im],effort:5,smartSubsample:true}).toBuffer();
   }
   json.images[im].mimeType='image/webp';
   v.byteOffset=size;v.byteLength=b.length;
  }else{
   const a=accessor.get(i);
   if(!a)throw Error('Missing accessor '+i);
   const stride=v.byteLength/a.count,mode=v.target===34963?'INDICES':'ATTRIBUTES';
   if(a.componentType===5126&&byView.has(i)){
    const name=byView.get(i);
    const grid=images.size?({NORMAL:1024,POSITION:65536,TEXCOORD_0:65536})[name]:({NORMAL:2048,POSITION:2048,COLOR_0:1024})[name];
    if(grid){
     const f=new Float32Array(b.buffer,b.byteOffset,b.length/4);
     for(let j=0;j<f.length;j++)f[j]=Math.round(f[j]*grid)/grid;
     for(const prop of ['min','max'])if(a[prop])a[prop]=a[prop].map(x=>Math.round(x*grid)/grid);
    }
   }
   b=Buffer.from(encoder.encodeGltfBuffer(b,a.count,stride,mode));
   v.buffer=1;
   v.extensions={[ext]:{buffer:0,byteOffset:size,byteLength:b.length,byteStride:stride,count:a.count,mode}};
  }
  const piece=pad(b);buffers.push(piece);size+=piece.length;
 }
 json.buffers=[{byteLength:size},{byteLength:decodedSize,extensions:{[ext]:{fallback:true}}}];
 for(const field of ['extensionsRequired','extensionsUsed'])json[field]=[...new Set([...(json[field]||[]),ext])];
 if(images.size){
  for(const t of json.textures){t.extensions={EXT_texture_webp:{source:t.source}};delete t.source}
  for(const field of ['extensionsRequired','extensionsUsed'])json[field].push('EXT_texture_webp');
 }
 const body=pad(Buffer.from(JSON.stringify(json)),32);
 const out=Buffer.concat([Buffer.alloc(20),body,Buffer.alloc(8),...buffers]);
 [0x46546c67,2,out.length,body.length,0x4e4f534a].forEach((x,i)=>out.writeUInt32LE(x,i*4));
 out.writeUInt32LE(size,20+body.length);out.writeUInt32LE(0x004e4942,24+body.length);
 return z.gzipSync(out,{level:9});
}
async function resources(){
 const ret={};fs.mkdirSync('assets-v5',{recursive:true});
 for(const [key,file] of Object.entries({mapdata:'model/campus.glb','rig-girl':'dist/Selected/girl.glb','rig-boy':'dist/Selected/boy.glb'})){
  const raw=await compact(file),hash=crypto.createHash('sha256').update(raw).digest('hex');
  const url='assets-v5/'+key+'-'+hash.slice(0,12)+'.bin';
  fs.writeFileSync(url,raw);ret[key]={url,size:raw.length,hash};
  console.log(url,raw.length);
 }
 return ret;
}
module.exports=resources;
if(require.main===module)resources().then(x=>fs.writeFileSync('WalkV2/qa/compact5.json',JSON.stringify(x))).catch(e=>{console.error(e);process.exitCode=1});
