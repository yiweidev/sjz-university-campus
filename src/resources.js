import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';
import {gunzipSync} from 'fflate';
const meta=document.getElementById('asset-index');
const files=meta?JSON.parse(meta.textContent):null;
let bytes=0;
const total=files?Object.values(files).reduce((n,v)=>n+v.size,0):0;
const loadBox=document.getElementById('load');
const progress=document.getElementById('assetProgress');
const percent=document.getElementById('loadState');
const pctNum=document.getElementById('loadPct');
function paintLoad(n,text){
 const v=Math.max(0,Math.min(100,n));
 if(progress)progress.value=v;
 if(pctNum)pctNum.textContent=v+'%';
 if(loadBox)loadBox.style.setProperty('--pct',String(Math.max(8,v)));
 if(percent&&text)percent.textContent=text;
}
function show(){
 if(!percent||!total)return;
 const n=Math.min(100,Math.floor(100*bytes/total));
 const stage=n>=100?'正在生成光影与碰撞模型…':n<45?'正在载入双校区地形与绿植…':n<88?'正在勾勒八层图书馆与教学楼…':'正在装配人物骨骼与材质…';
 paintLoad(n,n>=100?stage:(stage+'  '+(bytes/1e6).toFixed(1)+' / '+(total/1e6).toFixed(1)+' MB'));
}
async function download({url,size,hash}){
 let error;
 for(let k=0;k<3;k++){
  let got=0;
  try{
   const res=await fetch(url,{cache:k?'reload':'default',credentials:'omit',signal:AbortSignal.timeout(120000)});
   if(!res.ok)throw Error('Asset HTTP '+res.status);
   const data=new Uint8Array(size),reader=res.body.getReader();
   while(true){
    const {value,done}=await reader.read();
    if(done)break;
    data.set(value,got);got+=value.length;bytes+=value.length;show();
   }
   if(got!==size)throw Error('Short response');
   if(crypto.subtle){
    const digest=Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',data)),v=>v.toString(16).padStart(2,'0')).join('');
    if(digest!==hash)throw Error('Incorrect asset version');
   }
   return data;
  }catch(e){error=e;bytes-=got;show();if(k!==2)await new Promise(r=>setTimeout(r,600*(k+1)))}
 }
 throw error;
}
export async function loadModel(id){
 let zip;
 if(files){show();zip=await download(files[id])}
 else {
  paintLoad(100,'正在生成光影与碰撞模型…');
  const raw=atob(document.getElementById(id).textContent.trim());
  zip=new Uint8Array(raw.length);
  for(let i=0;i<zip.length;i++)zip[i]=raw.charCodeAt(i);
 }
 return new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).parseAsync(gunzipSync(zip).buffer,'');
}
