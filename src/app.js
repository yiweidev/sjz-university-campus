import { createGame } from './game.js';
import { decorate,skyDome } from './detail.js';
import { architecture } from './architecture.js';
import { prepareSelected } from './selected.js';
import { duo } from '../scripts/duo.js';
let game;
import {libraryFinish,libraryScene,campusClock11} from './library.js';
import * as T from 'three';
import {OrbitControls} from 'three/addons/controls/OrbitControls.js';
import {residenceFinish,residenceDetails} from './residence09.js';
import {gateFinish,shutters} from './gate08.js';
import {daylight} from './daylight.js';
import {refineSurface} from './surface08.js';
import {loadModel,loadFailed} from './resources.js';
import {cityDetail,roomShadows} from './urban10.js';
import {grove} from './grove.js';
import {fountain11} from './fountain11.js';
import {finish11,landscape11,distantBuildings11} from './patina11.js';
import {pois,shangde} from './places11.js';
let treesNearby,indoorSoft,fountain,towerClock,landscape,facades;

const $=s=>document.getElementById(s), canvas=$('scene'), V=T.Vector3, xyz=([x,y,z])=>new V(x,z,-y);
const paths={find:'M20 20l-5-5 M17 10a7 7 0 1 1-14 0 7 7 0 0 1 14 0', moon:'M21 14a9 9 0 1 1-11-11A9 9 0 0 0 21 14Z',sun:'M17 12a5 5 0 1 1-10 0 5 5 0 1 1 10 0 M12 1v2m0 18v2M1 12h2m18 0h2M4 4l1.5 1.5M18.5 18.5L20 20M4 20l1.5-1.5M18.5 5.5L20 4',full:'M3 9V3h6M15 3h6v6M21 15v6h-6M9 21H3v-6',home:'M3 11l9-8 9 8v9h-6v-6H9v6H3Z',plan:'M2 5l7-2 6 2 7-2v16l-7 2-6-2-7 2ZM9 3v16M15 5v16',play:'M7 4v16l13-8Z',stop:'M6 5h12v14H6z',layers:'M2 8l10-5 10 5-10 5ZM2 12l10 5 10-5M2 16l10 5 10-5',eye:'M1 12Q12 -3 23 12Q12 27 1 12ZM15 12a3 3 0 1 1-6 0 3 3 0 1 1 6 0',plus:'M12 5v14M5 12h14',minus:'M5 12h14',close:'M6 6l12 12M6 18L18 6',next:'M4 12h16m-6-6 6 6-6 6'};
const icon=id=>'<svg viewBox="0 0 24 24" aria-hidden="true"><path d="'+paths[id]+'"/></svg>';
document.querySelectorAll('[data-i]').forEach(el=>el.insertAdjacentHTML('afterbegin',icon(el.dataset.i)));
const byId=Object.fromEntries(pois.map(p=>[p.id,p]));
const scene=new T.Scene(),cam=new T.PerspectiveCamera(41,1,1,5000),clock={value:0},dark={value:0};
let renderer,ctrl,site='s',night=false,anim=true,tags=true,plants=true,flight=null,tour=null,selected=null,manual=false,dirty=true,last=0,elapsed=0;
import {finish13,details13} from './real13.js';
import {finish14} from './grounds14.js';
import {finishLevel,levels12} from './levels12.js';
import {market12} from './market12.js';
let market,upper,diningLight,dorms,drawLibrary,lastLibraryTime=0;
function campusFinish(m,id){
 const name=m.name,shop=id==='s_shop',prev=m.onBeforeCompile,key=m.customProgramCacheKey();
 const ceiling=/ceiling/i.test(name),tile=/shoptile|SJ_walk/.test(name),wood=/rgb(d8aa73|985f39)/i.test(name);
 m.customProgramCacheKey=()=>key+'/room/'+[id,tile,ceiling,wood,shop&&name==='SJ_shopbox'].join('/');
 m.onBeforeCompile=function(sh,r){
  prev.call(this,sh,r);
  sh.uniforms.shopNight=dark;
  sh.vertexShader='varying vec3 wall07;\n'+sh.vertexShader.replace('#include <project_vertex>','wall07=(modelMatrix*vec4(transformed,1.)).xyz;\n#include <project_vertex>');
  sh.fragmentShader='uniform float shopNight;varying vec3 wall07;\n'+sh.fragmentShader.replace('#include <emissivemap_fragment>',`#include <emissivemap_fragment>
  {
    vec3 v=wall07;
    ${shop&&name==='SJ_shopbox'?'totalEmissiveRadiance+=vec3(.71,.008,.018)*shopNight*smoothstep(2.91,3.05,v.y);':''}
    float indoor=${shop?'step(488.7,v.z)*(1.-step(500.9,v.z))':id==='s_learn'?'step(-320.,v.z)*(1.-step(-292.,v.z))':id==='s_study'?'step(-153.,v.z)*(1.-step(-123.,v.z))':id==='s_east'?`step(${(shangde.x-17).toFixed(3)},v.x)*(1.-step(${(shangde.x+16).toFixed(3)},v.x))`:'step(-420.,v.z)*(1.-step(-406.,v.z))'};
    indoor*=1.-smoothstep(3.89,4.33,v.y);
    vec2 q=mod(v.xz,4.)-2.;
    float pool=.19*exp(-dot(q,q)*.65);
    ${tile||ceiling?`
       vec2 g=v.xz/${tile?'.84':'.6'};
       vec2 edge=abs(fract(g+.5)-.5);
       vec2 grout=smoothstep(vec2(.002),vec2(.008)+fwidth(g),edge);
       diffuseColor.rgb*=mix(.68,1.,grout.x*grout.y);
       diffuseColor.rgb*=.95+.045*fract(sin(dot(floor(g),vec2(63.71,28.14)))*21843.1);
    `:''}
    ${wood?'diffuseColor.rgb*=.96+.07*sin(v.x*183.+v.z*9.+v.y*147.+4.*sin(v.x*17.));':''}
    float edgeShade=smoothstep(.17,.66,v.y);
    totalEmissiveRadiance+=indoor*diffuseColor.rgb*vec3(1.,.946,.884)*(.28+.16*edgeShade+pool);
  }`);
 };
}
const sites={s:new T.Group(),n:new T.Group()},trees=[],pick=[],lamps=[],birds=new T.Group(),centres={s:new V(28,0,-21),n:new V(504,0,-1817)};
const sun=new T.DirectionalLight(0xffedd0,2.15),hemi=new T.HemisphereLight(0xf6fbff,0xcbd4ca,1.54);
scene.add(sites.s,sites.n,sun,sun.target,hemi,birds);
const capture=new URLSearchParams(location.search).has('capture');
const direction={value:new V()},warm={value:0};
const sky=skyDome(scene,dark,direction,warm,clock);
const light=daylight({sun,hemi,sites,dark,direction,warm,onChange(n,recast){
 night=n;dirty=true;
 if(recast){renderer.shadowMap.needsUpdate=true;if(game)game.needsShadow=true}
}});
let quality='清晰';
function resolution(){
 const ratio=quality==='流畅'?Math.min(devicePixelRatio,1):quality==='超清'?Math.max(2,devicePixelRatio):Math.max(1.28,devicePixelRatio);
 const cap=quality==='超清'?8500000:quality==='流畅'?2073600:4900000;
 renderer.setPixelRatio(capture?1:Math.min(ratio,Math.sqrt(cap/(innerWidth*innerHeight)),2.5));
}
const city=cityDetail(dark,warm);
function surface(m){
 if(m.userData.done)return;
 m.userData.done=true;
 let glass=/SJ_(glass|dark|pane|blueglass|jadeglass)/.test(m.name), lamp=m.name==='SJ_lamp',rim=/SJ_(rim|pearl|gold|tile)/.test(m.name);
 if(!glass&&!lamp&&!rim)return;
 m.customProgramCacheKey=()=>[glass,lamp,rim].join('_');
 m.onBeforeCompile=sh=>{
  sh.uniforms.uTime=clock;sh.uniforms.uNight=dark;sh.uniforms.uWarm=warm;sh.uniforms.uDir=direction;
  sh.vertexShader='varying vec3 wp;\n'+sh.vertexShader.replace('#include <worldpos_vertex>','#include <worldpos_vertex>\nwp=(modelMatrix * vec4(transformed,1.)).xyz;');
  sh.fragmentShader='varying vec3 wp;uniform float uTime;uniform float uNight,uWarm;uniform vec3 uDir;\n'+sh.fragmentShader.replace('#include <emissivemap_fragment>',`#include <emissivemap_fragment>
  vec3 Vv=normalize(cameraPosition-wp);
  float t=mod(uTime,48.)/12.;
  float h=fract(t); float p=t<1.?wp.x/900.+.5:t<2.?length(wp.xz-vec2(-155.,-219.))/1150.:t<3.?wp.z/1400.+.5:length(wp.xz-vec2(51.,-90.))/850.;
  float wave=pow(.5+.5*cos(6.28318*(p-h)),5.)*smoothstep(0.,.14,h)*(1.-smoothstep(.86,1.,h));
  vec3 glow=mix(vec3(.045,.65,.91),vec3(1.,.43,.08),smoothstep(.18,.8,.5+.5*sin(t*1.5708-2.1)));
  float room=fract(sin(dot(floor(vec2((wp.x+wp.z)*.26,wp.y*.28)),vec2(13.15,48.78)))*5821.451);
  ${glass?`float fr=pow(1.-abs(dot(normal,normalize(vViewPosition))),2.);
  vec3 echoed=reflect(-Vv,inverseTransformDirection(normal,viewMatrix));
  float sunEdge=max(0.,dot(echoed,uDir));
  vec3 tint=mix(vec3(.08,.19,.27),mix(vec3(.58,.212,.082),vec3(.11,.124,.29),smoothstep(-.07,.55,echoed.y)),uWarm);
  diffuseColor.rgb*=mix(vec3(1.),vec3(1.,.77,.66),uWarm);
  totalEmissiveRadiance+=(tint*(.18+fr*.64+max(wp.y*.012,0.))+uWarm*vec3(1.,.52,.205)*(.43*pow(sunEdge,12.)+1.8*pow(sunEdge,290.)))*(1.-uNight);
  totalEmissiveRadiance+=uNight*(mix(vec3(.012,.056,.103),vec3(1.,.56,.21)*(.5+.5*room),smoothstep(.36,.52,room))+.088*glow*wave);`:lamp?'totalEmissiveRadiance+=uNight*vec3(3.8,1.9,.47);':'totalEmissiveRadiance+=uNight*(.026+wave*.095)*glow;'}`);
 };
}
function loadMap(gltf){
 const batches=new Map();
 gltf.scene.updateMatrixWorld(true);
 gltf.scene.traverse(o=>{
  if(!o.isMesh)return;
  let p=o;while(p&&!p.userData.pid)p=p.parent;
  let id=p?.userData.pid;
  if(o.material.name.startsWith('Flora')){
   const s=o.matrixWorld.elements[14]<-1000?'n':'s',key=s+o.geometry.uuid;
   if(!batches.has(key))batches.set(key,{s,g:o.geometry,m:o.material,list:[]});
   batches.get(key).list.push(o.matrixWorld.clone());return;
  }
  let ob=new T.Mesh(o.geometry,o.material);ob.applyMatrix4(o.matrixWorld);
  ob.castShadow=ob.receiveShadow=true;ob.userData.pid=id;
  const tune=city.prepare(ob,id,o);
  if(id?.startsWith('s_res'))residenceFinish(ob.material,dark);
  if(id==='s_southgate'||id==='s_frontage'||id==='s_parking')gateFinish(ob.material,dark);
  if(id?.includes('_up12_')){finishLevel(ob.material);ob.castShadow=false}
  else if(id?.startsWith('s_lib')){
   ob.material=ob.material.clone();
   libraryFinish(ob.material,dark,warm);
   if(ob.material.name==='SJ_libstrip'||ob.material.transparent)ob.castShadow=false;
  }else if(id==='s_shop'&&ob.material.name==='SJ_shopglass'){
   ob.material=ob.material.clone();ob.material.transparent=true;ob.material.opacity=.25;
   ob.material.depthWrite=false;ob.material.roughness=.15;ob.castShadow=false;
  }else if(id==='s_shop'||id==='s_east'||id==='s_learn'||id==='s_lab'||id==='s_study'){
   ob.material=ob.material.clone();
   if(/SJ_(libstrip|shoplight)$/.test(ob.material.name)){
    ob.material.emissive.setHex(0xfff8e4);ob.material.emissiveIntensity=1.84;ob.castShadow=false;
   }else{
    // Material.clone copies userData but not the custom shader hooks.
    delete ob.material.userData.done;delete ob.material.userData.fine;
    surface(ob.material);decorate(ob.material,dark);
    campusFinish(ob.material,id);
   }
  }else if(id==='s_southgate'&&
     (/^SJ_lib/.test(ob.material.name)||/^SJ_rgb(d8aa73|985f39)$/i.test(ob.material.name))){
   ob.material=ob.material.clone();
   libraryFinish(ob.material,dark,warm);
   if(ob.material.name==='SJ_libstrip'||ob.material.transparent)ob.castShadow=false;
  }else{surface(ob.material);decorate(ob.material,dark)}
  refineSurface(ob.material,id);city.finish(ob.material,tune);
  finish11(ob.material,dark,warm,clock);
  finish13(ob.material,dark,warm);finish14(ob);
  const campus=id?.charAt(0)||'s';sites[campus].add(ob);
  if(byId[id])pick.push(ob);
  if(o.material.name==='SJ_lamp'&&!id?.startsWith('s_lib'))lamps.push(ob);
 });
 for(let {s,g,m,list} of batches.values()){
  decorate(m,dark);
  let ob=new T.InstancedMesh(g,m,list.length);list.forEach((v,i)=>ob.setMatrixAt(i,v));ob.castShadow=ob.receiveShadow=true;ob.computeBoundingSphere();trees.push(ob);sites[s].add(ob);
 }
}
function nightLights(){
 const surface=document.createElement('canvas');surface.width=surface.height=96;
 const g=surface.getContext('2d'),r=g.createRadialGradient(48,48,0,48,48,46);
 r.addColorStop(0,'#fff7cb');r.addColorStop(.11,'#ffcc7f99');r.addColorStop(.46,'#fbbf641f');r.addColorStop(1,'#f4ca7b00');g.fillStyle=r;g.fillRect(0,0,96,96);
 const tex=new T.CanvasTexture(surface);
 for(const key of ['s','n']){
  let loc=[];const point=new V();
  for(const mesh of lamps){
   if(mesh.parent!==sites[key])continue;
   const a=mesh.geometry.attributes.position,seen=new Set();
   for(let i=0;i<a.count;i++){
    const {x,y,z}=point.fromBufferAttribute(a,i).applyMatrix4(mesh.matrix);
    const k=Math.round(x/4)+','+Math.round(z/4);
    if(y>3&&!seen.has(k)){seen.add(k);loc.push(x,y,z)}
   }
  }
  const geo=new T.BufferGeometry();geo.setAttribute('position',new T.Float32BufferAttribute(loc,3));
  const obj=new T.Points(geo,new T.PointsMaterial({map:tex,size:3.25,color:0xe2ad76,transparent:true,depthWrite:false,blending:T.AdditiveBlending}));
  obj.name='nightlights';sites[key].add(obj)
 }
}
function shadow(){
 sun.shadow.normalBias=.36;sun.shadow.bias=-.00012;
 const c=centres[site],w=site==='s'?695:404;sun.target.position.copy(c);sun.position.copy(c).add(light.lightOffset);
 Object.assign(sun.shadow.camera,{left:-w,right:w,top:w,bottom:-w,near:200,far:2160});sun.shadow.camera.updateProjectionMatrix();
 renderer.shadowMap.needsUpdate=true;
}
let preset='overview';
function fit(top=false){
 let c=centres[site].clone(),port=cam.aspect<.93,n=site==='n';
 if(!top&&!port)c.x+=43; const dx=n?510:680,dz=n?525:1110;
 const v=top?new V(0,1,.001):port?new V(.27,1.24,1):new V(1.13,.99,.34);
 v.normalize();let right=new V().crossVectors(new V(0,1,0),v).normalize(),up=new V().crossVectors(v,right);
 let needed=0;
 for(let x of [-dx/2,dx/2])for(let z of [-dz/2,dz/2]){
  let corner=new V(x,20,z);
  needed=Math.max(needed,corner.dot(v)+Math.max(Math.abs(corner.dot(right))/cam.aspect,Math.abs(corner.dot(up)))/Math.tan(cam.fov*Math.PI/360));
 }
 let d=needed*(n?1.37:top?1.25:port?1.13:1.155);
 return [c.clone().addScaledVector(v,d),c];
}
function move(e,t,duration=960,arc=0){
 if(!duration){flight=null;cam.position.copy(e);ctrl.target.copy(t);cam.lookAt(t);ctrl.update();dirty=true;return}
 flight={e,t,from:cam.position.clone(),orig:ctrl.target.clone(),duration,start:performance.now(),arc};
 dirty=true;
}
function tickFlight(now){
 if(!flight)return;
 let f=flight,u=T.MathUtils.clamp((now-f.start)/f.duration,0,1),v=u*u*(3-2*u);
 cam.position.lerpVectors(f.from,f.e,v);cam.position.y+=Math.sin(v*Math.PI)*f.arc;ctrl.target.lerpVectors(f.orig,f.t,v);
 if(u>=1)flight=null;dirty=true;
}
function hide(){for(const id of ['search','layer'])$(id).hidden=true}
function dismiss(){selected=null;$('card').hidden=true;dirty=true}
function campus(s,instant=false,top=false){
 preset=top?'plan':'overview';const switched=site!==s;site=s;stop();hide();dismiss();
 for(let key of ['n','s']){$(key).classList.toggle('active',key===s);sites[key].visible=key===s}
 shadow();move(...fit(top),instant||switched?0:990,0);
}
function go(id,quick=false,touring=false){
 const p=byId[id];if(!p)return;
 if(!touring){stop();hide();}
 if(p.site!==site)campus(p.site,true);
 selected=p;preset='place';dirty=true;
 $('category').textContent=(site==='s'?'南校区':'北校区')+'　/　'+p.category;$('title').textContent=p.name;$('desc').textContent=p.desc;
 $('card').hidden=touring;
 const list=pois.filter(p=>p.site===site),next=list[(list.indexOf(p)+1)%list.length];
 $('next').innerHTML='下一站　'+next.name+icon('next');$('next').onclick=()=>go(next.id);
 const target=xyz(p.target),e=xyz(p.eye);if(cam.aspect<1.22)e.sub(target).multiplyScalar(Math.min(2,1.25/cam.aspect)).add(target);
 move(e,target,quick?0:touring?2450:1190,cam.position.y<95?Math.min(97,cam.position.distanceTo(e)*.25):0);
}
function stop(){
 if(tour){tour=null;flight=null;$('play').innerHTML=icon('play')+'自动漫游';$('tourbar').hidden=true;dismiss()}
}
function begin(){
 if(tour){stop();return}
 hide();dismiss();tour={list:site==='s'?['s_gate','s_admin','s_plaza','s_learn','s_study','s_lib','s_east','s_sport','s_life','s_southgate']:['n_gate','n_qiyuan','n_lib','n_court','n_hall','n_sport','n_life'],i:-1,at:0};
 $('play').innerHTML=icon('stop')+'结束漫游';$('tourbar').hidden=false;
}
function advance(now){
 if(!tour||now<tour.at)return;
 if(++tour.i>=tour.list.length){campus(site);return}
 let id=tour.list[tour.i];go(id,false,true);tour.at=now+5100;
 $('tourbar').textContent=(tour.i+1)+' / '+tour.list.length+'　'+byId[id].name;
}
function list(){
 const q=$('query').value.trim(),hits=$('hits');hits.replaceChildren();
 const results=pois.filter(p=>(p.name+p.category+(p.site==='n'?'北校区':'南校区')+(p.id==='s_gate'?'校门正门':'')+(p.id.includes('sport')?'操场体育场运动场':'')+(p.id.includes('life')?'食堂宿舍公寓':'')).includes(q)).sort((a,b)=>(b.site===site)-(a.site===site));
 for(let p of results){
  const el=document.createElement('button');el.innerHTML=icon('plan')+p.name+'<small>'+(p.site==='s'?'南校区':'北校区')+'</small>';el.onclick=()=>go(p.id);hits.appendChild(el)
 }
 if(!results.length)hits.textContent='没有匹配的地标，试试“图书馆”或“教学”。';
}
function labels(){
 const points=pois.filter(p=>p.site===site),near=cam.position.distanceTo(ctrl.target)<405,used=[];
 const favored=['s_southgate','s_parking','s_lib','s_gate','s_study','s_learn','s_admin','s_east','s_sport','s_life','s_lab','s_pitch','n_qiyuan','n_lib','n_hall','n_sport','n_life','n_gate'];
 const order=p=>p===selected?-2:favored.includes(p.id)?favored.indexOf(p.id):100;
 points.sort((a,b)=>order(a)-order(b));
 for(const p of pois)p.label.hidden=true;
 if(!tags||document.body.classList.contains('clean'))return;
 for(let p of points){
  if((!near&&!favored.includes(p.id)&&p!==selected)||(near&&p===selected&&$('card').hidden===false))continue;
  if(selected&&p!==selected&&cam.position.distanceTo(ctrl.target)<190)continue;
  const pr=xyz(p.p).project(cam),x=(pr.x+1)*innerWidth/2,y=(1-pr.y)*innerHeight/2-20;
  const w=p.name.length*(innerWidth<740?11:13)+33;
  if(pr.z>1||pr.z<0||x<w*.5+6||x>innerWidth-w*.5-10||y<(innerWidth<740?135:110)||y>innerHeight-97)continue;
  if(near&&xyz(p.p).distanceTo(ctrl.target)>260)continue;
  if(!$('card').hidden&&x<370&&y>innerHeight-380)continue;
  if(used.some(([xx,yy,ww])=>Math.abs(x-xx)<(w+ww)/2+7&&Math.abs(y-yy)<50))continue;
  used.push([x,y,w]);let el=p.label;el.style.left=x+'px';el.style.top=y+'px';el.classList.toggle('mark',p===selected);el.hidden=false;
 }
}
function flock(){
 const mat=new T.MeshStandardMaterial({color:0xf9f7e7,roughness:1,side:T.DoubleSide});
 const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute([0,.1,-.36,.54,.11,-.31,0,0,.34,.54,.11,-.31,1.1,-.04,.16,0,0,.34],3));g.computeVertexNormals();
 for(let i=0;i<12;i++){
  const bird=new T.Group();
  for(let s of [-1,1]){let wing=new T.Mesh(g,mat);wing.scale.x=s;bird.add(wing)}
  birds.add(bird)
 }
}
function fly(t){
 let c=centres[site];
 birds.children.forEach((o,i)=>{
  const a=t*.099+i*.028+(i>=6?3.14:0),r=(site==='s'?130:85)+(i%4)*5;
  o.position.set(c.x+r*Math.cos(a),52+(i%6)*3+2*Math.sin(a*3),c.z+(site==='s'?-127:-24)+r*Math.sin(a));
  o.rotation.y=-a+Math.PI;o.rotation.z=.15*Math.sin(a*2);o.scale.setScalar(T.MathUtils.clamp(cam.position.distanceTo(o.position)*.0022,.84,2.8));
  o.children.forEach((w,j)=>w.rotation.z=(j===0?-1:1)*(.17+.42*Math.sin(6.4*t+i*2)));
 });
}
function resize(){
 resolution();
 const rotated=!!game?.active&&matchMedia('(pointer:coarse) and (orientation:portrait)').matches&& !capture;
 document.body.classList.toggle('turn',rotated);
 const w=rotated?innerHeight:innerWidth,h=rotated?innerWidth:innerHeight;
 cam.aspect=w/h;cam.updateProjectionMatrix();renderer.setSize(w,h,false);dirty=true;if(preset==='place'&&selected){
  const t=xyz(selected.target),e=xyz(selected.eye);if(cam.aspect<1.22)e.sub(t).multiplyScalar(Math.min(2,1.25/cam.aspect)).add(t);
  move(e,t,0)
 }else if(preset==='plan'||preset==='overview')move(...fit(preset==='plan'),0);
}
function draw(){
 const now=performance.now();
 city.update(cam,!!game?.active,site,quality);indoorSoft?.(cam,site);
 facades?.update(cam,site,!!game?.active,quality);
 landscape?.update(cam,site,quality,!!game?.active);
 fountain?.update(cam,site,quality,elapsed,canvas.height);
 if(site==='s')towerClock?.update();
 upper?.(game?.active?game.pos:null,site);
 diningLight?.(game?.active&&site==='s'?game.pos:null);
 market?.(game?.active&&site==='s'?game.pos:null);
 dorms?.(game?.active&&site==='s'?game.pos:null);
 drawLibrary?.(game?.active&&site==='s'?game.pos:null,(now-lastLibraryTime)*.001,quality,game?.active&&site==='s'&&game.doorVisitor());
 game?.shutters?.(game.active&&site==='s'?game.pos:null,(now-lastLibraryTime)*.001,game.gateVisitor());
 lastLibraryTime=now;
 treesNearby?.(cam,site,!!game?.active,quality,elapsed,night);
 sky.visible=!!game?.active;
 if(game?.active){
  sky.position.copy(cam.position);
  if(game.needsShadow || sun.target.position.distanceTo(game.pos)>28){
   sun.target.position.copy(game.pos);sun.position.copy(game.pos).add(light.lightOffset);
   Object.assign(sun.shadow.camera,{left:-96,right:96,top:96,bottom:-96,near:850,far:1320});
   sun.shadow.normalBias=.038;sun.shadow.bias=-.000026;
   sun.shadow.camera.updateProjectionMatrix();renderer.shadowMap.needsUpdate=true;game.needsShadow=false;
  }
  fly(elapsed);clock.value=elapsed;renderer.render(scene,cam);dirty=false;return;
 }
 const d=cam.position.distanceTo(ctrl.target);
 cam.near=Math.max(.27,Math.min(145,d*.078));cam.far=Math.max(1800,d+1560);cam.updateProjectionMatrix();cam.updateMatrixWorld(true);
 $('compass').firstElementChild.style.transform='rotate('+ctrl.getAzimuthalAngle()+'rad)';
 labels();fly(elapsed);clock.value=elapsed;
 renderer.render(scene,cam);dirty=false;
}
function loop(now){
 requestAnimationFrame(loop);
 if(manual)return;
 const dt=Math.min(.12,(now-last)/1000);last=now;if(anim)elapsed+=dt;
 light.update();
 if(game?.active){game.tick(dt,elapsed);draw();return}
 advance(now);tickFlight(now);
 if(ctrl.update())dirty=true;
 if(cam.position.y<1.8){cam.position.y=1.8;dirty=true}
 if(dirty||anim&&(birds.visible||night))draw();
}

function setupUI(){
 for(const p of pois){
  p.label=document.createElement('button');p.label.className='tag';p.label.innerHTML='<i></i>'+p.name;p.label.onclick=()=>go(p.id);$('tags').appendChild(p.label);
 }
 const on=(id,fn)=>$(id).onclick=fn;
 on('s',()=>campus('s'));on('n',()=>campus('n'));on('home',()=>campus(site));on('top',()=>campus(site,false,true));
 on('compass',()=>{stop();const v=cam.position.clone().sub(ctrl.target);v.z=Math.hypot(v.x,v.z);v.x=0;move(ctrl.target.clone().add(v),ctrl.target.clone(),800,v.length()*.08)});
 on('mode',light.cycle);on('play',begin);on('close',dismiss);
 on('clean',()=>{hide();document.body.classList.add('clean')});on('restore',()=>{document.body.classList.remove('clean');dirty=true});
 on('full',async()=>{try{if(document.fullscreenElement)await document.exitFullscreen();else await document.documentElement.requestFullscreen()}catch{document.body.classList.toggle('clean')}});
 on('layers',()=>{let h=$('layer').hidden;hide();$('layer').hidden=!h});
 on('find',()=>{let h=$('search').hidden;hide();if(h){stop();dismiss();$('search').hidden=false;$('query').value='';list();$('query').focus()}});
 $('query').oninput=list;$('query').onkeydown=e=>{if(e.key==='Enter')$('hits').firstElementChild?.click()};
 for(let [id,fn] of Object.entries({tagsbtn:v=>tags=v,plants:v=>{plants=v;trees.forEach(t=>t.visible=v);shadow()},birds:v=>birds.visible=v,anim:v=>anim=v})){
  on(id,()=>{fn($(id).classList.toggle('on'));dirty=true})
 }
 for(let [id,scale] of [['plus',.71],['minus',1.41]])on(id,()=>{stop();let v=cam.position.clone().sub(ctrl.target),d=T.MathUtils.clamp(v.length()*scale,9,2650);move(v.setLength(d).add(ctrl.target),ctrl.target.clone(),350)});
 document.addEventListener('keydown',e=>{if(game?.active)return;if(e.code==='KeyH'&&!e.repeat&&!e.ctrlKey&&!e.metaKey&&!e.altKey&&e.target.tagName!=='INPUT')light.cycle();if(e.key==='Escape'){hide();stop();dismiss();document.body.classList.remove('clean');dirty=true}});
 const pointers=new Set();let down=null;const ray=new T.Raycaster();
 canvas.addEventListener('pointerdown',e=>{if(game?.active)return;stop();flight=null;hide();pointers.add(e.pointerId);down=pointers.size===1?[e.clientX,e.clientY,e.button,e.pointerId]:null});
 canvas.addEventListener('pointercancel',e=>{pointers.delete(e.pointerId);down=null});
 canvas.addEventListener('pointerup',e=>{
  if(game?.active)return; pointers.delete(e.pointerId);if(pointers.size||down?.[3]!==e.pointerId){down=null;return}
  if(!down||down[2]!==0||Math.hypot(e.clientX-down[0],e.clientY-down[1])>5)return;
  ray.setFromCamera(new T.Vector2(e.clientX/innerWidth*2-1,1-e.clientY/innerHeight*2),cam);
  let hit=ray.intersectObjects(pick.filter(o=>o.userData.pid[0]===site),false)[0];if(hit)go(hit.object.userData.pid);else dismiss();down=null;
 });
 ctrl.addEventListener('start',()=>{preset='free';stop();flight=null});ctrl.addEventListener('change',()=>dirty=true);
 window.addEventListener('resize',resize);
}
async function start(){
 renderer=new T.WebGLRenderer({canvas,alpha:true,antialias:true,preserveDrawingBuffer:capture,powerPreference:'high-performance'});
 renderer.toneMapping=T.ACESFilmicToneMapping;renderer.toneMappingExposure=1.04;
 renderer.setPixelRatio(Math.min(1.6,devicePixelRatio));renderer.shadowMap.enabled=true;renderer.shadowMap.type=T.PCFSoftShadowMap;renderer.shadowMap.autoUpdate=false;
 sun.castShadow=true;sun.shadow.mapSize.set(4096,4096);sun.shadow.normalBias=.36;sun.shadow.bias=-.00012;
 ctrl=new OrbitControls(cam,canvas);ctrl.maxPolarAngle=Math.PI*.498;ctrl.minDistance=7;ctrl.maxDistance=2900;ctrl.screenSpacePanning=false;ctrl.enableDamping=false;ctrl.zoomSpeed=1.08;ctrl.rotateSpeed=.54;
 ctrl.zoomToCursor=false;cam.position.set(20,150,200);resize();
 const [map]=await Promise.all([loadModel('mapdata'),prepareSelected()]);loadMap(map);landscape=landscape11(renderer,sites);facades=distantBuildings11(sites,dark);towerClock=campusClock11(sites.s);drawLibrary=libraryScene(sites.s,scene,renderer,cam);
 fountain=fountain11(sites.s,dark,warm,byId.s_plaza.p);
 architecture(sites);indoorSoft=roomShadows(sites);treesNearby=grove(sites,trees,scene);nightLights();flock();setupUI();light.select(new URLSearchParams(location.search).get('light')||'day');campus('s',true);
 game=createGame({canvas,cam,scene,sites,byId,trees,capture,
  changeQuality(){quality=quality==='清晰'?'超清':quality==='超清'?'流畅':'清晰';resize();return quality},
  overhead(key,x,z,w,h){
   const top=new T.OrthographicCamera(-w/2,w/2,h/2,-h/2,.1,960);
   top.position.set(x,710,z);top.up.set(0,0,-1);top.lookAt(x,0,z);
   const previous=scene.fog,remember=scene.children.map(o=>o.visible);
   treesNearby(cam,key,false,quality,elapsed,night);
   const curr=renderer.getRenderTarget(),target=new T.WebGLRenderTarget(880,Math.round(880*h/w),{colorSpace:T.SRGBColorSpace});
   const bytes=new Uint8Array(target.width*target.height*4);
   try{
    scene.fog=null;scene.children.forEach(o=>o.visible=o===sites[key]||o.isLight||o===sun.target);
    renderer.setRenderTarget(target);renderer.render(scene,top);
    renderer.readRenderTargetPixels(target,0,0,target.width,target.height,bytes);
   }finally{
    renderer.setRenderTarget(curr);target.dispose();scene.fog=previous;
    scene.children.forEach((o,i)=>o.visible=remember[i]);
    treesNearby(cam,site,game.active,quality,elapsed,night);game.needsShadow=true;
   }
   const c=document.createElement('canvas');c.width=target.width;c.height=target.height;
   const g=c.getContext('2d'),img=g.createImageData(c.width,c.height),n=c.width*4;
   for(let i=0;i<c.height;i++)img.data.set(bytes.subarray(i*n,i*n+n),(c.height-1-i)*n);
   g.putImageData(img,0,0);return c
  },
  light,direction:()=>direction.value,quality:()=>quality,
  site:()=>site,
  render(){renderer.render(scene,cam)},
  walk(s){
   stop();hide();dismiss();flight=null;manual=false;ctrl.enabled=false;preset='walk';site=s;resize();
   sites.s.visible=s==='s';sites.n.visible=s==='n';trees.forEach(x=>x.visible=true)
  },
  map(){resize();ctrl.enabled=true;trees.forEach(x=>x.visible=plants);campus(site,true)},
  nearby:()=>selected?.id
 });
 if(capture)window.walk=game.probe;
 game.shutters=shutters(sites.s);dorms=residenceDetails(sites.s);upper=levels12(sites,dark);diningLight=details13(sites.s);market=market12(sites.s);
 if(!new URLSearchParams(location.search).has('map'))game.enter();
 draw();
 const loader=$('load');
 if(capture){loader.hidden=true}
 else{
  loader.style.setProperty('--pct','100');
  if($('loadPct'))$('loadPct').textContent='100%';
  loader.classList.add('closing');
  loader.setAttribute('aria-hidden','true');
  setTimeout(()=>{loader.hidden=true},400);
 }
 window.sjReady=true;
 if(capture)window.atlas={
  profile(){
   const out={},frustum=new T.Frustum().setFromProjectionMatrix(new T.Matrix4().multiplyMatrices(cam.projectionMatrix,cam.matrixWorldInverse));
   scene.traverseVisible(o=>{
    if(!o.isMesh||o.frustumCulled&&!frustum.intersectsObject(o))return;
    const g=o.geometry,id=o.userData.pid||o.name||o.parent?.name||o.material?.name||'actor';
    const n=(g.index?.count??g.attributes.position?.count??0)/3*(o.isInstancedMesh?o.count:1);
    out[id]??=[0,0];out[id][0]+=Math.round(n);out[id][1]++;
   });
   return Object.entries(out).sort((a,b)=>b[1][0]-a[1][0]);
  },
  room13:diningLight.state,market12:market.state,floor12:upper.state,levelBudget:upper.budget,gate:game.shutters.state,fountain:fountain.state,towerClock:towerClock.state,landscape:landscape.state,facades:facades.state,freeze(v=true){manual=v;dirty=true;draw()},
  setNight(n){light.select(n?'night':'day');draw()},setLight(id){light.select(id);draw()},light:light.state,setLabels(v){tags=v;draw()},time(t){elapsed=t;draw()},
  home(n='s',top=false){campus(n,true,top);draw()},focus(id){go(id,true);draw()},
  state(){return {site,night,city:city.visible(),treeCount:trees.filter(t=>t.parent===sites[site]).reduce((n,t)=>n+t.count,0),selected:selected?.id,eye:cam.position.toArray(),target:ctrl.target.toArray(),tri:renderer.info.render.triangles,draws:renderer.info.render.calls,assets:renderer.info.memory.geometries,trees:trees.length}},
  setPose(e,t){move(new V(...e),new V(...t),0);draw()},render(){draw()}
 };
 if(capture&&new URLSearchParams(location.search).has('duo')){
   manual=true;window.duoFrame=duo({scene,renderer,cam,sun,canvas,clock,fly});
 }else requestAnimationFrame(loop);
}
start().catch(e=>{
 console.error(e);
 loadFailed('无法启动校园，请检查 WebGL 2 支持后重试。');
});
