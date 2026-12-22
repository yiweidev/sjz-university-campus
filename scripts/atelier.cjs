const esbuild=require('esbuild'), fs=require('node:fs');
process.chdir(require('node:path').join(__dirname,'..'));
const pair=require('./selected-pack.cjs');
const js=esbuild.buildSync({bundle:true,entryPoints:['src/atelier.js'],minify:true,charset:'utf8',write:false}).outputFiles[0].text;
let view=`<!doctype html><html lang="zh"><meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>石院漫游 · 角色试衣间</title>
<style>body{margin:0;font:14px system-ui;color:#273637;background:radial-gradient(ellipse at 50% 38%,#fffdf3,#e1e9e7 62%,#c0d1d1);overflow:hidden}canvas{display:block;width:100vw;height:100dvh;touch-action:none}header{position:absolute;top:4%;left:4%;pointer-events:none}small{letter-spacing:.2em;font:600 11px monospace;color:#51716a}h1{font-size:23px;margin:7px 0}nav{position:fixed;bottom:2%;width:100%;display:flex;justify-content:center;flex-wrap:wrap;gap:5px}button{padding:10px 17px;border:0;border-radius:24px;cursor:pointer;background:#fff;color:#174b42}button:hover,button.current{background:#1d564a;color:white}@media(max-width:780px){button{padding:9px;font-size:12px}header{top:2%}h1{font-size:17px}}body.qa :is(header,nav){display:none}</style>
<canvas></canvas><header><small>SHIJIAZHUANG UNIVERSITY　/　02</small><h1>石院漫游 · 角色试衣间</h1>拖动旋转　滚轮缩放</header>
<nav><button data-view="-1" class="current">双人</button><button data-view="0">黑发 · 近看</button><button data-view="1">银发 · 近看</button><button data-motion="1">行走</button><button data-motion="2">骑行</button><button id="turn">自动旋转</button></nav>${pair.pack()}<script>`+js+`</script><!--`+fs.readFileSync('node_modules/three/LICENSE','utf8')+`--></html>`;
if(pair.active)view=view.replace('黑发 · 近看','Girl 5 · 近看').replace('银发 · 近看','Boy 7 · 近看');
fs.mkdirSync("dist",{recursive:true});fs.writeFileSync(pair.test?"qa/selected_test/atelier.html":"dist/石院漫游-角色试衣间.html",view)
