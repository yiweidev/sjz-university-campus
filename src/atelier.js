import * as T from 'three';
import {OrbitControls} from 'three/addons/controls/OrbitControls.js';
import {createAvatar} from './avatar.js';
import {prepareSelected,hasSelected} from './selected.js';
async function init(){
await prepareSelected();
const canvas=document.querySelector('canvas'), scene=new T.Scene(),cam=new T.PerspectiveCamera(31,1,.01,50);
const r=new T.WebGLRenderer({canvas,alpha:true,antialias:true,preserveDrawingBuffer:true});
r.setPixelRatio(Math.min(devicePixelRatio,1.7));
const orbit=new OrbitControls(cam,canvas);orbit.enablePan=false;orbit.minDistance=.34;orbit.maxDistance=6;orbit.maxPolarAngle=1.67;
const actors=[createAvatar(),createAvatar()];
actors.forEach((o,i)=>{o.select(i);scene.add(o.root)});
const fill=new T.HemisphereLight(0xfffbff,0xf4e8dd,1.5);scene.add(fill);
for(const [x,y,z,i,c] of [[3,5,-4,1.65,0xfff4ed],[-3,3,2,2.5,0xe0ecff],[-3,0,-3,.52,0xffe6da]]){
 const l=new T.DirectionalLight(c,i);l.position.set(x,y,z);scene.add(l)
}
let mode=0,focus=-1,spin=false;
function frame(view=0){
 const close=focus>=0,side=mode===2;
 const w=innerWidth/innerHeight, d=close?Math.max(.93,.57/w):Math.max(4.12,(side?5.6:3.12)/w);
 actors.forEach((o,i)=>{o.root.visible=!close||i===focus;o.root.position.x=close?0:(.5-i)*(side?1.48:.81)});
 const y=close?(hasSelected()?actors[focus].face:1.51):(hasSelected()?.86:.81);
 orbit.target.set(0,y,0);cam.position.set(d*Math.sin(view),y+.045,-d*Math.cos(view));orbit.update();
}
function resize(){r.setSize(innerWidth,innerHeight,false);cam.aspect=innerWidth/innerHeight;cam.updateProjectionMatrix();frame()}
function setView(f,a=0,t=0){focus=f;mode=t;frame(a);document.querySelectorAll('[data-view]').forEach(o=>o.classList.toggle('current',o.dataset.view==f))}
addEventListener('resize',resize);resize();window.setView=setView;
document.querySelectorAll('[data-view]').forEach(o=>o.onclick=()=>setView(+o.dataset.view,0,0));
for(const item of document.querySelectorAll('[data-motion]'))item.onclick=()=>setView(-1,+item.dataset.motion===2?.53:0,+item.dataset.motion);
document.querySelector('#turn').onclick=e=>{spin=!spin;e.currentTarget.classList.toggle('current',spin)};
let last=performance.now();
function paint(now){
 let dt=Math.min(.05,(now-last)*.001); last=now;
 for(let o of actors)o.update({dt,speed:mode===2?3.5:mode===1?1.6:0,riding:mode===2,grounded:true});
 orbit.autoRotate=spin;orbit.autoRotateSpeed=2.25;orbit.update(dt);
 r.render(scene,cam);window.ready=true;requestAnimationFrame(paint)
}
requestAnimationFrame(paint);
}
init().catch(e=>{console.error(e);document.querySelector('h1').textContent='无法载入角色，请检查模型文件'});
