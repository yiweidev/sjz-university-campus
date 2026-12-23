const fs=require('node:fs'),path=require('node:path'),z=require('node:zlib'),crypto=require('node:crypto');
const models=require('../data/selected.json');
const test=process.argv.includes('--fixture');
const dir=test?'qa/selected_test/out':'dist/Selected';
const found=models.filter(m=>fs.existsSync(path.join(dir,m.key+'.glb'))).length;
if((found&&found<2)||(!found&&(test||process.argv.includes('--selected')))) throw new Error('Both rigged GLBs are required in '+dir);
const active=found===2;
const links=models.map(m=>'<a target="_blank" rel="noopener" href="'+m.url+'">'+m.title+'</a>').join(' · ');
const credit='<details class="credit" style="position:fixed;right:12px;top:5px;font:12px/1.6 system-ui;z-index:100;max-width:min(400px,80vw);background:#fffefaeb;color:#254647;border-radius:8px;padding:3px 8px"><summary style="cursor:pointer">'+(test?'骨架测试 · 非正式模型':'角色署名')+'</summary>'+(test?'仅供验证骨骼和动作。<br>步行与跑步动捕改编自 <a target="_blank" rel="noopener" href="https://accad.osu.edu/research/motion-lab/mocap-system-and-data">ACCAD / The Ohio State University · Open Motion Project</a> · <a target="_blank" rel="noopener" href="https://creativecommons.org/licenses/by/3.0/">CC BY 3.0</a>，已剪辑、重定向并混合。':links+'<br>Reddit Rabbit (suzuart) · <a target="_blank" rel="noopener" href="'+models[0].license+'">CC BY 4.0</a><br>校园版调整了尺寸、朝向、骨骼、蒙皮和动作。<br>步行与跑步动捕改编自 <a target="_blank" rel="noopener" href="https://accad.osu.edu/research/motion-lab/mocap-system-and-data">ACCAD / The Ohio State University · Open Motion Project</a> · <a target="_blank" rel="noopener" href="https://creativecommons.org/licenses/by/3.0/">CC BY 3.0</a>，已剪辑、重定向并混合。')+'</details>';
function pack(validateOnly=false){
 if(!active)return '';
 return credit+models.map(m=>{
  const file=path.join(dir,m.key),b=fs.readFileSync(file+'.glb'),meta=JSON.parse(fs.readFileSync(file+'.json','utf8'));
  const data=JSON.parse(b.subarray(20,20+b.readUInt32LE(12)).toString());
  if(b.readUInt32LE(8)!==b.length || b.toString('ascii',0,4)!=='glTF'||!data.skins?.length||!data.images?.length||!meta.joint?.pelvis) throw Error('Bad rig '+m.key);
  if(!test && fs.existsSync('selected/'+m.key+'.glb')) {
   const orig=fs.readFileSync('selected/'+m.key+'.glb');
   if(crypto.createHash('sha256').update(orig).digest('hex')!==meta.source_sha256) throw Error('Source changed since rigging '+m.key);
  } else if (!test && !data.nodes.some(n=>n.extras?.source_sha256===meta.source_sha256)) {
   throw Error('The bundled source signature does not match '+m.key);
  }
  if(validateOnly)return '';
  return '<script id="rig-'+m.key+'" type="application/octet-stream">'+z.gzipSync(b,{level:6}).toString('base64')+'</script>';
 }).join('\n');
}
module.exports={test,active,pack,credit};
