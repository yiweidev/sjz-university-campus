import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';
import {gunzipSync} from 'fflate';

const $=id=>document.getElementById(id);
const meta=$('asset-index'),files=meta?JSON.parse(meta.textContent):null;
const total=files?Object.values(files).reduce((n,v)=>n+v.size,0):0;
const loadBox=$('load'),progress=$('assetProgress'),percent=$('loadState'),pctNum=$('loadPct');
const tip=loadBox?.querySelector('.load-tip');
const notices=new Map();
let bytes=0,ready=0,blocked=null,failed=false,button;
function paintLoad(v,text){
 if(progress&&progress.value!==v)progress.value=v;
 if(pctNum&&pctNum.textContent!==v+'%'){
   pctNum.textContent=v+'%';
   loadBox.style.setProperty('--pct',String(Math.max(8,v)));
 }
 if(percent&&percent.textContent!==text)percent.textContent=text;
}
function show(){
 if(!percent||!total||failed)return;
 const n=ready===total?100:Math.min(99,Math.floor(100*bytes/total));
 const stage=n===100?'正在生成光影与碰撞模型…':n<45?'正在载入双校区地形与绿植…':n<88?'正在勾勒八层图书馆与教学楼…':'正在装配人物骨骼与材质…';
 const hint=blocked?(navigator.onLine===false?'网络已断开，联网后会自动继续':'资源下载中断，请检查网络后重试'):notices.values().next().value;
 paintLoad(n,hint||(n===100?stage:stage+'  '+(bytes/1e6).toFixed(1)+' / '+(total/1e6).toFixed(1)+' MB'));
}
function retryButton(label,act){
 if(!loadBox)return;
 if(!button){
   button=document.createElement('button');
   button.type='button';button.id='loadRetry';button.className='cta';
   button.style.cssText='margin-top:12px;font-size:14px;min-height:40px;padding:0 22px';
   (tip?.parentElement||loadBox).appendChild(button);
   button.setAttribute('aria-describedby','loadState');
 }
 button.textContent=label;button.onclick=act;button.hidden=false;
 if(tip)tip.hidden=true;
 loadBox.classList.add('load-error');
}
export function loadFailed(text){
 failed=true;
 if(percent)percent.textContent=text;
 retryButton('重新加载',()=>location.reload());
}
// A single recovery action resumes only unfinished assets, even if all three fail at once.
function waitForRetry(){
 if(!blocked){
   blocked=new Promise(resolve=>{
     function resume(){
       window.removeEventListener('online',resume);
       if(failed)return;
       blocked=null;
       button.hidden=true;
       if(tip)tip.hidden=false;
       loadBox.classList.remove('load-error');
       show();resolve();
     }
     retryButton('继续下载',resume);
     window.addEventListener('online',resume);
   });
   show();
 }
 return blocked;
}
async function download({url,size,hash}){
 const data=new Uint8Array(size);
 let got=0,attempt=0,reload=false,stalls=0;
 function reset(){bytes-=got;got=0}
 function notice(text){if(text)notices.set(url,text);else notices.delete(url);show()}
 for(;;){
   const controller=new AbortController();
   let slow,timeout;
   function clear(){clearTimeout(slow);clearTimeout(timeout)}
   function heartbeat(){
     clear();
     slow=setTimeout(()=>notice('下载较慢，正在等待网络响应…'),6000);
     timeout=setTimeout(()=>controller.abort(),20000);
   }
   try{
     heartbeat();
     // Resume immutable, hashed files where byte ranges are supported.
     const partial=got>0&&got<size;
     // Keep normal and successful Range requests cacheable. After a
     // timeout avoid reusing a stalled intermediary response for this offset.
     const src=stalls?url+(url.includes('?')?'&':'?')+'resume='+got+'-'+stalls:url;
     const res=await fetch(src,{cache:reload?'reload':'default',credentials:'omit',
       headers:partial?{Range:'bytes='+got+'-'}:{},signal:controller.signal});
     if(!res.ok||!res.body){
       if(res.status===416)reset();
       throw Error('Asset HTTP '+res.status);
     }
     if(res.status===206){
       const expected='bytes '+got+'-'+(size-1)+'/'+size;
       if(!partial||res.headers.get('Content-Range')!==expected){
         reset();throw Error('Unexpected asset range');
       }
     }else reset(); // Server ignored Range and returned the whole asset.
     notice();
     const reader=res.body.getReader();
     while(true){
       const {value,done}=await reader.read();
       if(done)break;
       if(got+value.length>size){reset();throw Error('Oversized asset')}
       data.set(value,got);got+=value.length;bytes+=value.length;
       heartbeat();notice();
     }
     clear();
     if(got!==size)throw Error('Short response');
     if(crypto.subtle){
       const digest=Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',data)),v=>v.toString(16).padStart(2,'0')).join('');
       if(digest!==hash){reset();throw Error('Incorrect asset version')}
     }
     ready+=size;notice();
     return data;
   }catch(e){
     if(controller.signal.aborted)stalls++;
     clear();controller.abort();
     if(failed||!loadBox||!percent)throw e;
     reload=true;
     if(got===size)reset();
     if(++attempt>=3||navigator.onLine===false){
       notices.delete(url);
       await waitForRetry();
       attempt=0;
     }else{
       notice('正在重新连接…  '+attempt+' / 2');
       await new Promise(r=>setTimeout(r,600*attempt));
     }
   }
 }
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
