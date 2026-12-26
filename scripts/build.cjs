// A cacheable website and a portable offline copy from one set of sources.
const fs = require('node:fs');
const path = require('node:path');
const zlib = require('node:zlib');
const esbuild = require('esbuild');
const cfg = require('../build.json');
process.chdir(path.join(__dirname, '..'));
const pair=require('./selected-pack.cjs');

function scriptText(input) {
  return String(input).replace(/<\/script/gi, '<\\/script');
}

function asset({ id, file, mode }) {
  const bytes = fs.readFileSync(file);
  let type, content;
  switch (mode) {
    case 'gzip-base64':
      if (bytes.toString('ascii', 0, 4) !== 'glTF' || bytes.readUInt32LE(4) !== 2 ||
          bytes.readUInt32LE(8) !== bytes.length) throw new Error('Invalid GLB header in ' + file);
      type = 'application/octet-stream';
      content = zlib.gzipSync(bytes, {level: 7}).toString('base64');
      break;
    case 'json':
      type = 'application/json';
      content = JSON.stringify(JSON.parse(bytes.toString())).replaceAll('<', '\\u003c');
      break;
    case 'text':
      type = 'text/plain';
      content = scriptText(bytes);
      break;
    default:
      throw new Error('Unknown asset mode ' + mode);
  }
  return '<script type="' + type + '" id="' + id + '">' + content + '</script>';
}

const emblemUrl = 'data:image/webp;base64,' + fs.readFileSync('src/portraits/emblem.webp').toString('base64');
const emblemHead = '<link rel="icon" type="image/webp" href="'+emblemUrl+'"><style>:root{--emblem:url("'+emblemUrl+'")}</style>';
const source = fs.readFileSync(cfg.shell, 'utf8').replace('</head>', emblemHead+'<style>'+fs.readFileSync('src/room.css','utf8')+fs.readFileSync('src/landscape.css','utf8')+['campus07','play09','study09','plane09','photo09'].map(k=>fs.readFileSync('src/'+k+'.css','utf8')).join('\n')+'</style></head>').replace(/\r\n/g,'\n');
const parts = source.split('<!-- APP_SCRIPT -->');
if (parts.length !== 2) throw new Error('Expected one application slot');
const bundle = esbuild.buildSync({
  entryPoints: [cfg.entry], bundle: true, format: 'iife', write: false,
  target: ['chrome109', 'edge109', 'firefox116', 'safari16.4'],
  charset: 'utf8', minify: true, legalComments: 'inline', loader:{'.jpg':'dataurl'}
});
const common=cfg.assets.filter(x=>x.id!=='mapdata').map(asset);
common.push(asset({id:'meshopt-license',file:'node_modules/meshoptimizer/LICENSE.md',mode:'text'}));
const app='<script>'+scriptText(bundle.outputFiles[0].text)+'</script>';
async function build(){

 if(pair.test||!pair.active){
   const blocks=cfg.assets.map(asset);blocks.push(pair.pack(),app);
   const dest=pair.test?'qa/selected_test/index.html':'index.html';
   fs.mkdirSync(path.dirname(dest),{recursive:true});fs.writeFileSync(dest,parts.join(blocks.join('\n')));return;
 }
 // Validate the licensed source signatures before packing runtime variants.
 pair.pack(true);
 const files=await require('./compact.cjs')();
 const online='<script id="asset-index" type="application/json">'+JSON.stringify(files)+'</script>';
 const inline=Object.entries(files).map(([id,v])=>'<script id="'+id+'" type="application/octet-stream">'+fs.readFileSync(v.url).toString('base64')+'</script>').join('\n');
 for(const [dest,resources] of [['index.html',online],[cfg.out,inline]]){
  if(dest===cfg.out&&process.argv.includes('--page-only'))continue;
  const payload=parts.join([...common,pair.credit,resources,app].join('\n'));
  fs.mkdirSync(path.dirname(dest),{recursive:true});fs.writeFileSync(dest,payload);
  console.log(dest,Buffer.byteLength(payload),'bytes');
 }
}
build().catch(e=>{console.error(e);process.exitCode=1});
