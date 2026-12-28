import {play09} from './play09.js';
import {planes09} from './plane09.js';
import {photo09} from './photo09.js';
import {pedestrians} from './pedestrians.js';
import {postcard} from './postcard.js';
import {atLibrarySteps,floorGuide,insideLibrary,nearDoor} from './library.js';
import {elevator} from './elevator.js';
import {atWing} from './levels12.js';
import {recess,studySpace} from './recess.js';
import * as T from 'three';
import {createAvatar} from './avatar.js';
import {hasSelected} from './selected.js';
import {buildPhysics} from './physics.js';
import {welcome} from './arrival.js';
import {createRoom} from './room.js';

const $=id=>document.getElementById(id);
const V=T.Vector3, {min,max,abs,sin,cos,PI,hypot,atan2,round,exp}=Math;
const clamp=T.MathUtils.clamp;
const atDorm=p=>[147,239].some(x=>Math.abs(p.x-x)<39)&&[356,402,448].some(z=>Math.abs(p.z-z)<8.61);
const icons={
  nav:'M4 5l5-2 6 2 5-2v16l-5 2-6-2-5 2z M9 3v16M15 5v16',
  sun:'M16 12a4 4 0 1 1-8 0 4 4 0 1 1 8 0M12 2v2m0 16v2M2 12h2m16 0h2M5 5l1.5 1.5m11 11L19 19M5 19l1.5-1.5m11-11L19 5',
  moon:'M20.5 14a9 9 0 1 1-11-11A8 8 0 0 0 20.5 14Z',
  bike:'M9 16a4 4 0 1 0-8 0 4 4 0 0 0 8 0M23 16a4 4 0 1 0-8 0 4 4 0 0 0 8 0M5 16l4-7h7l-4 7H5M12 16 8 6h-2M19 16l-4-12h3',
  camera:'M3 7h4l2-3h6l2 3h4v13H3zM16 13a4 4 0 1 1-8 0 4 4 0 1 1 8 0',
  person:'M16 8a4 4 0 1 1-8 0 4 4 0 0 1 8 0M4 21a8 7 0 1 1 16 0',
  pass:'M6 3h12a1 1 0 0 1 1 1v16a1 1 0 0 1-1 1H6zM11 3v18m3-13h2m-2 4h2M4 8h3m-3 4h3m-3 4h3',
  check:'M21 12a9 9 0 1 1-18 0 9 9 0 1 1 18 0M8 12l3 3 5-6',
  jump:'M5 11l7-7 7 7M12 4v12M5 20h14'
};
const svg=key=>'<svg viewBox="0 0 24 24" aria-hidden="true"><path d="'+icons[key]+'"/></svg>';
const k=key=>'<kbd>'+key+'</kbd>';
const plane='<svg class="plane" viewBox="0 0 32 28"><path fill="#ff9c55" d="M0 12 32 0 24 25 14 19 10 25 10 16Z"/><path fill="#fff3dd" d="M10 16 32 0 14 19 10 25Z"/><path fill="#e26226" d="M14 19 32 0 24 25Z"/></svg>';

function mount(){
 const div=document.createElement('div');div.id='walkUI';
 div.innerHTML=`
 <section id="route" class="dark">
  <div class="rhead">${plane}<span id="areaW"></span> · 纸飞机寻迹<button id="book" title="查看打卡册"></button></div>
  <h3><span id="destination"></span><span id="range"><svg id="bearing" viewBox="0 0 16 16"><path d="M8 1 15 15 8 11 1 15Z"/></svg><span id="distance"></span></span></h3>
  <div id="clue"></div><div id="stamps"></div>
 </section>
 <div id="toolsW" class="dark">
  <button id="photoW" title="合影模式（F）">${svg('camera')}<span>合影</span></button>
  <button id="lightW" title="切换日夜"></button>
  <button id="routesW" title="打卡册和快速前往（M）">${svg('pass')}<span>打卡册</span></button>
  <button id="mapW" title="返回沙盘">${svg('nav')}沙盘</button>
 </div>
 <div id="cameraStrip" class="dark">
  <span>拖动环绕 · 滚轮变焦</span>
  <button id="flipW">换角色</button><button id="zoomW">近景</button>
  <button id="cardW" title="保存校园纪念明信片">明信片</button><button id="shoot">${svg('camera')}保存照片</button><button id="endPhoto">返回${k('F')}</button>
 </div>
 <div id="guide" class="dark">
  <div><b id="speed">0</b><small>KM/H</small></div>
  <div id="keys"><span>WASD</span> 移动　<span>Shift</span> 加速　<span>空格</span> 跳跃<br>拖动转向　<span>F</span> 搭乘 / 合影　<span>N</span> 切校区</div>
 </div>
 <a id="credit" href="https://www.openstreetmap.org/copyright" target="_blank" rel="noopener">© OpenStreetMap contributors</a>
 <div id="joy"><i></i></div>
 <div id="actions" class="dark">
  <button id="characterW" title="切换角色">${svg('person')}角色${k('C')}</button>
  <button id="viewW" title="切换第一或第三人称">${svg('camera')}<span>第一人称</span>${k('V')}</button>
  <button id="rideW">${svg('bike')}<span>召唤单车</span>${k('B')}</button>
  <button id="jumpW">${svg('jump')}跳跃</button>
  <button id="check" disabled>${svg('check')}<span>打卡</span>${k('E')}</button>
 </div>
 <div id="toast" role="status"></div>
 <section id="journeys" hidden>
  <h2>纸飞机打卡册 <button id="backToGame" aria-label="关闭">×</button></h2>
  <p id="summary"></p>
  <div id="routeList"></div>
  <p>点击地标可传送到附近。进入目标 8 米内，点「打卡」或按 E 收集印记。</p>
  <p>H 切换时光，拖动转向，滚轮调整跟随距离。R 回到出发点，M 开关打卡册。骑车时用 A、D 转弯，W 加速，S 刹车或倒车。</p>
  <div class="foot"><button id="crowdW">隐藏行人</button><button id="newSite">切换校区</button><button id="resetPos">回到出发点</button><button id="newTrip">重置打卡</button></div>
 </section>`;
 document.body.appendChild(div);
}

export function createGame(api){
 const {scene,cam,canvas,sites,trees,byId}=api;
 const stops=JSON.parse($('journey').textContent);
 for(const p of stops){p.name=byId[p.id].name;p.site=p.id[0]}
 const student=createAvatar();scene.add(student.root);
 const pos=student.root.position,velocity=new V(),delta=new V(),forward=new V(),focus=new V(),desired=new V(),gaze=new V(),aim=new V(),keys=new Set();
 let electric=false,nickname='',wide=false,aboard=false,driverAngle=0;
 const store='sjzc-paper-v2';
 let player=0,checks=new Set(),canSave=true,active=false,physics,first=false,riding=false,grounded=true,speed=0,vy=0;
 let yaw=0,pitch=.098,dist=4.32,spawn,target,near,drag=null,stick=null,joyX=0,joyF=0,frameTurn=0,bob=0;
 const fill=new T.PointLight(0xffeddc,0,5);scene.add(fill);
 let crowd,showPeople=true;
 let photo=false,photoDistance=2.72,photoYaw=0,photoPitch=0;
 let cameraY=0,entranceView=false;
 let timer=0,lastHUD='',askReset=false,open=false,bikeVel=0;
 try {
  const raw=JSON.parse(localStorage.getItem(store)||'{}');
  checks=new Set(stops.filter(p=>raw.stamps?.includes(p.id)).map(p=>p.id));
  player=raw.player===1?1:0;nickname=String(raw.nickname||'').slice(0,12);
 } catch {canSave=false}
 const launch=new URLSearchParams(location.search);
 if(['girl','boy'].includes(launch.get('student')))player=+(launch.get('student')==='boy');
 first=launch.get('view')==='first';
 function save(){
  try{localStorage.setItem(store,JSON.stringify({stamps:[...checks],player,nickname}))}
  catch{canSave=false}
 }
 const options=()=>stops.filter(p=>p.site===api.site()), available=()=>options().filter(p=>!checks.has(p.id));
 const distance=p=>hypot(pos.x-p.x,pos.z-p.z,p.id==='s_lib'?pos.y-(p.y??0):0);
 const game={get active(){return active},pos,enter,tick,needsShadow:true};
 function message(text){
  clearTimeout(timer);$('toast').textContent=text;$('toast').classList.add('show');
  timer=setTimeout(()=>$('toast').classList.remove('show'),2400);
 }
 function inputReset(){
  keys.clear();drag=stick=null;joyX=joyF=0; $('joy').firstElementChild.style.transform='';
 }
 function initPhysics(){
  const trunks=[],mat=new T.Matrix4();
  for(const batch of trees)for(let i=0;i<batch.count;i++){
   batch.getMatrixAt(i,mat);
   const v=mat.elements;
   trunks.push({x:v[12],y:v[13],z:v[14],r:clamp(v[5]*.022,.095,.36)});
  }
  physics=buildPhysics(Object.values(sites).flatMap(group=>group.children.filter(o=>o.isMesh&&!o.isInstancedMesh&&!o.userData.visualOnly)),trunks);
  crowd=pedestrians({scene,sites,cam,physics,nearPeer:test=>room.anyNearby(test)});
  for(const p of stops)p.y=physics.ground(p.x,p.z,p.id==='s_lib'?5.65:2)??0;
 }
 const rings=new T.Group();scene.add(rings);
 for(let i=0;i<2;i++){
  const r=new T.Mesh(new T.RingGeometry(1.35+i*.24,1.50+i*.19,64),new T.MeshBasicMaterial({color:i?0xffecca:0xff792d,side:T.DoubleSide,transparent:true,opacity:.96,depthWrite:false}));
  r.rotation.x=-PI/2;rings.add(r);
 }
 // A folded orange glider marks each stop. Keep it above the path, clear of eye level.
 const glider=new T.Group();rings.add(glider);
 for(const s of [-1,1]){
  for(const [points,color] of [
   [[0,0,-.8,.72*s,.12,.53,.07*s,0,.26],s===1?0xf86625:0xff8e3a],
   [[0,0,-.8,.07*s,0,.26,0,-.21,.49],s===1?0xffe0b2:0xca4b1c]
  ]){
   const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(points,3));
   const m=new T.Mesh(g,new T.MeshBasicMaterial({color,side:T.DoubleSide}));glider.add(m)
  }
 }
 rings.visible=student.root.visible=false;
 function stampUI(){
  const list=options(),remaining=available();
  $('areaW').textContent=api.site()==='s'?'南校区':'北校区';
  $('book').textContent=checks.size+'/'+stops.length;
  $('stamps').innerHTML=list.map(p=>'<i class="'+(checks.has(p.id)?'done':target===p?'current':'')+'"></i>').join('');
  $('destination').textContent=target?.name??(checks.size===12?'双校区已集齐':'本校区已集齐');
  $('clue').textContent=target?.hint??(checks.size===12?'十二枚印记，旅程圆满':'切换校区继续寻找');
  $('range').hidden=!target;
  $('summary').textContent=$('areaW').textContent+' · 已收集 '+(list.length-remaining.length)+' / 6 枚印记。'+(canSave?'进度保存在本机浏览器。':'本次进度仅在当前页面有效。');
  $('routeList').replaceChildren();
  list.forEach((p,i)=>{
    const el=document.createElement('button');
    el.innerHTML=k(i+1)+p.name+'<span>'+(checks.has(p.id)?'✓ 已打卡':(p===target?'当前目标':'前往'))+'</span>';
    el.classList.toggle('picked',target===p);el.onclick=()=>jumpTo(p);$('routeList').appendChild(el);
  });
  rings.visible=!!target&&active;
  if(target)rings.position.set(target.x,target.y+.055,target.z);
  lastHUD='';
 }
 function menu(value){
  open=value;$('journeys').hidden=!open;askReset=false;$('newTrip').textContent='重置打卡';$('newTrip').classList.remove('confirm');
  inputReset();if(open)stampUI();
 }
 function jumpTo(p){
  travelled();
  cabin.cancel();
  room.detach();aboard=false;menu(false);
  if(p.site!==api.site())api.walk(p.site);
  spawn=target=p;pos.set(p.sx,physics.ground(p.sx,p.sz,1.95)??0,p.sz);
  yaw=p.yaw;entranceView=p.id==='s_lib';
  const facade=/^(s_lib|s_study|s_learn|n_lib|n_hall)$/.test(p.id);
  pitch=riding?(first?.18:.098):facade?-.195:p.id==='s_gate'?(first?-.068:.018):(first?0:.098);
  vy=bikeVel=speed=0;grounded=true;
  velocity.set(0,0,0);student.root.rotation.y=-yaw;game.needsShadow=true;
  room.arrive();stampUI();tick(0,0)
 }
 function enter(){
  const stopId=api.nearby();
  arrival.show();
  if((!api.capture&&!arrival.open&&nickname)||(api.capture&&launch.has('online')))room.enter();
  const same=spawn?.site===api.site()&&!stopId;
  active=true;document.body.classList.add('explore');api.walk(api.site());
  if(!physics)initPhysics();
  api.light.controls();
  student.root.visible=true;student.select?.(player);
  cam.near=.055;cam.far=1550;cam.fov=wide?83:66;cam.updateProjectionMatrix();
  if(!same){
   const wanted=options().find(p=>p.id===stopId)??options()[0];
   jumpTo(wanted);
  }else{menu(false);stampUI();game.needsShadow=true;tick(0,0)}
 }
 function leave(){
  travelled();cabin.cancel();activities.update(false,0,0);guide.update(false);
  play.hide();
  crowd?.update(pos,api.site(),0,api.quality(),false);room.leave();
  menu(false);active=false;inputReset();document.body.classList.remove('explore');
  rings.visible=student.root.visible=false;cam.fov=41;cam.updateProjectionMatrix();scene.fog=null;api.map();
 }
 function nearest(){
  near=options().filter(p=>distance(p)<=8).sort((a,b)=>distance(a)-distance(b))[0];
  const text=near?(checks.has(near.id)?'已打卡':'打卡 · '+near.name):'打卡';
  if(lastHUD!==text){
   $('check').disabled=!near||checks.has(near.id); $('check').querySelector('span').textContent=text;lastHUD=text;
  }
 }
 function collect(){
  nearest();
  if(!near){message('走到纸飞机 8 米内再打卡');return}
  if(checks.has(near.id)){message('这里已经收集过了');return}
  checks.add(near.id);save();const left=available();
  target=left[0];stampUI();nearest();
  message(checks.size===12?'集齐十二枚印记 · 两座校园的旅行完成':near.name+'　✓　'+checks.size+' / 12');
 }
 function changeSite(){
  const list=stops.filter(p=>p.site!==api.site());
  jumpTo(list.find(p=>!checks.has(p.id))??list[0]);
 }
 function character(){
  player=1-player;student.select?.(player);save();message(hasSelected()?(player?'Boy 7 · 红领带':'Girl 5 · 红蝴蝶结'):(player?'银发 · 黑衬衫':'黑发 · 针织开衫'))
 }
 function toggleBike(power=false){
  if(room.seated){room.detach();return}
  if(!grounded&&!riding)return;
  if(!riding&&(atDorm(pos)||insideLibrary(pos)||atLibrarySteps(pos)||studySpace(pos)||atWing(pos))){message('馆内请步行，出门后可召唤单车');return}
  if(riding)room.detach();
  riding=!riding;electric=riding&&power===true;bikeVel=0;velocity.setScalar(0);speed=0;
  $('rideW').querySelector('span').textContent=riding?'收车':'召唤单车';
  $('jumpW').disabled=riding;
  if(first)pitch=riding?.18:0;
  message(electric?'小电驴已解锁 · Z 鸣笛 · B 归还':riding?'骑行中　W 前进，A / D 转向':'已下车')
 }
 function view(){
  releaseFrame();first=!first;pitch=first?(riding?.18:0):.098;
  $('viewW').querySelector('span').textContent=first?'第三人称':'第一人称';
 }
 function jump(){
  if(!cabin.locked&&!riding&&grounded&&!room.seated){vy=5.15;grounded=false}
 }
 function photoMode(){
  if(cabin.locked)return;
  releaseFrame();
  inputReset();menu(false);velocity.setScalar(0);bikeVel=speed=0;
  photo=!photo;fill.intensity=photo?1.98:0;$('walkUI').classList.toggle('photo',photo);
  photoDistance=riding?2.91:2.72;photoPitch=.12;photoYaw=0;
  $('zoomW').textContent='近景';rings.visible=!photo&&!!target;
  cam.fov=photo?52:wide?83:66;cam.updateProjectionMatrix();
 }
 function picture(asCard=false){
  requestAnimationFrame(()=>{
   api.render();
   // Include the sky behind the WebGL canvas when saving a souvenir.
   const out=document.createElement('canvas');
   out.width=canvas.width;out.height=canvas.height;
   const g=out.getContext('2d'),sky=g.createLinearGradient(0,0,0,out.height);
   for(const [stop,color] of document.body.classList.contains('night')?
      [[0,'#03111e'],[.5,'#174560'],[1,'#071726']]:
      [[0,'#75b8d7'],[.38,'#d7eae4'],[.55,'#fdf0d4'],[1,'#b5ccb4']])sky.addColorStop(stop,color);
   g.fillStyle=sky;g.fillRect(0,0,out.width,out.height);g.drawImage(canvas,0,0);
   const stamp=lens.capture(out);if(stamp)asCard=true;
   const credit=['© OpenStreetMap contributors'];
   if(hasSelected()) credit.push((player?'Boy 7':'Girl 5')+' · Reddit Rabbit · CC BY 4.0 · 校园改编');
   const output=asCard?postcard(out,{byId,pos,site:api.site(),period:api.light.state().period,credit,stamp,cat:ctx.catStamp()}):out;
    g.font='12px sans-serif';
   if(credit.length>1&&g.measureText(credit.join('    |    ')).width+16<=out.width)
    credit.splice(0,credit.length,credit.join('    |    '));
   const width=Math.min(out.width,Math.ceil(Math.max(...credit.map(s=>g.measureText(s).width)))+16);
   const top=out.height-7-credit.length*16;
   g.fillStyle='#102321aa';g.fillRect(0,top,width,out.height-top);
   g.fillStyle='white';credit.forEach((s,i)=>g.fillText(s,8,top+16*(i+1),width-16));
   output.toBlob(blob=>{
    if(!blob){message('照片保存失败');return}
    const link=document.createElement('a'),url=URL.createObjectURL(blob);
    link.href=url;link.download=(asCard?'石院明信片-':'石院漫游-')+(hasSelected()?(player?'Boy7':'Girl5'):(player?'银发':'黑发'))+'-'+Date.now()+'.png';
    link.click();setTimeout(()=>URL.revokeObjectURL(url),5000);
   },'image/png');
  });
 }
 function turn(dx,dy){
  if(photo){photoYaw+=dx*.005;photoPitch=clamp(photoPitch+dy*.004,-.22,.8);return}
  entranceView=false;
  yaw+=dx*.0046;pitch=clamp(pitch+dy*.004,first?-1.27:-.35,first?1.32:1.05);frameTurn=dx*.12;
 }
 mount();
 $('viewW').querySelector('span').textContent=first?'第三人称':'第一人称';
 const lit=()=>['黄昏','星夜'].includes(api.light.state().period)||api.light.state().dark>.28;
 const room=createRoom({scene,cam,notify:message,light:lit,
  event(type,data){
    activities.event(type,data);planes.event(type,data);play.event(type,data)
  },
  reset(){menu(false);velocity.setScalar(0);speed=bikeVel=0},
  choose(id){
   if(player!==id)character();
   if(!first)view();
   message((player?'Boy 7':'Girl 5')+' · 第一人称');
  },
  spread(id){
   if(id===1||!spawn||hypot(pos.x-spawn.sx,pos.z-spawn.sz)>.5)return;
   const slot=(id-1)%49, col=(slot+3)%7-3;
   const row=Math.floor(slot/7),dx=col*1.24,dz=(row%2?-1:1)*Math.ceil(row/2)*1.22;
   for(let j=0;j<24;j++)physics.step(pos,delta.set((cos(yaw)*dx-sin(yaw)*dz)/24,0,(sin(yaw)*dx+cos(yaw)*dz)/24),false,true);
   pos.y=physics.ground(pos.x,pos.z,pos.y+.3)??pos.y;
  },
  state:()=>({name:nickname,first,pos,a:student.root.rotation.y,speed:(riding?bikeVel:velocity.dot(forward))<0?-speed:speed,
    player,riding,electric,grounded,steer:clamp((riding?(keys.has('KeyD')?1:keys.has('KeyA')?-1:joyX):0)+frameTurn,-1,1),site:+(api.site()==='n'),photo})
 });
 function home(){
   if(riding)toggleBike();
   electric=riding=false;$('jumpW').disabled=false;$('rideW').querySelector('span').textContent='召唤单车';
   jumpTo(stops[0]);message('已回到南校区东门');
 }
 function wideView(){
   releaseFrame();wide=!wide;cam.fov=wide?83:66;cam.updateProjectionMatrix();
   message(wide?'广角视野 · 83°':'标准视野 · 66°');return wide
 }
 function warp(site,x,z){
   // Probe from above to exclude roofs and tall structures. Search outwards
   // so an imprecise tap by the wall finds the nearby path, never an interior.
   for(let k=0;k<=36;k++){
    const count=k===0?1:Math.ceil(k*5.6);
    for(let j=0;j<count;j++){
     const a=2*PI*j/count,bx=x+k*1.05*cos(a),bz=z+k*1.05*sin(a);
     const y=physics.ground(bx,bz,135);
     if(y===null||y>2.8)continue;
     const candidate=new V(bx,y,bz);
     physics.step(candidate,new V(.0001,0,0),riding,true);
     if(hypot(candidate.x-bx,candidate.z-bz)>.045)continue;
     const opts=stops.filter(p=>p.site===site);
     const dest=opts.sort((a,b)=>hypot(a.x-bx,a.z-bz)-hypot(b.x-bx,b.z-bz))[0];
     travelled();cabin.cancel();room.detach();aboard=false;menu(false);entranceView=false;
     if(site!==api.site())api.walk(site);
     spawn=target=dest;pos.copy(candidate);grounded=true;vy=speed=bikeVel=0;
     velocity.setScalar(0);game.needsShadow=true;stampUI();tick(0,0);
     message(k?'已传送至附近空地':'已到达选定位置');return true;
    }
   }
   return false;
 }
 const interact=()=>{if(!room.interact())photoMode()};
 const arrival=welcome(api,{index:player,name:nickname,first,stops,pos,jump:jumpTo,home,warp,
  parking(){
    if(warp('s',-32.9,384)){
     yaw=0;pitch=.068;student.root.rotation.y=0;message('生活区停车场');tick(0,0)
    }
  },
  southGate(){
    if(warp('s',10.4,515)){
     yaw=0;pitch=first?-.055:.038;student.root.rotation.y=0;message('南门 · 学苑路');tick(0,0)
    }
  },
  tasks(){activities.book()},toggleWide:wideView,interact,reset(){inputReset();menu(false);bikeVel=speed=0;velocity.setScalar(0)},
  start(name,i,eyes){
   nickname=name;player=i;first=eyes;student.select(player);save();
   $('viewW').querySelector('span').textContent=first?'第三人称':'第一人称';
   jumpTo(stops[0]);room.enter();message('你好，'+name+' · 南校区东门');
  }
 });
 function changeLight(){
  const name=api.light.cycle();
  message(name==='流转'?'时光流转 · 每 12 分钟一个昼夜，按 H 回到晴昼':name+' · 按 H 或轻点时光图标切换');
 }
 const buttons={cardW:()=>picture(true),crowdW:()=>{
  showPeople=!showPeople;$('crowdW').textContent=showPeople?'隐藏行人':'显示行人';
 },photoW:photoMode,endPhoto:photoMode,shoot:picture,flipW:character,
  zoomW:()=>{photoDistance=photoDistance<1.4?(riding?2.91:2.72):.86;$('zoomW').textContent=photoDistance<1.4?'全身':'近景'},backToGame:()=>menu(false),book:()=>menu(!open),routesW:()=>menu(!open),mapW:leave,
  lightW:changeLight,
  newSite:changeSite,resetPos:home,newTrip:()=>{
   if(!askReset){askReset=true;$('newTrip').textContent='确认重置';$('newTrip').classList.add('confirm');return}
   checks.clear();save();jumpTo(options()[0]);message('开始新的旅程');
  },characterW:character,rideW:toggleBike,viewW:view,jumpW:jump,check:collect,enterWalk:enter};
 for(const [id,fn] of Object.entries(buttons))$(id).onclick=()=>{fn();$(id).blur()};
 game.doorVisitor=()=>room.anyNearby(nearDoor);
 game.gateVisitor=()=>room.anyNearby(p=>Math.abs(p.x-10.4)<5.8&&Math.abs(p.z-491.3)<10);
 function pause07(){inputReset();speed=bikeVel=vy=0;grounded=true;velocity.setScalar(0)}
 function orient07(a,b){entranceView=false;yaw=a;pitch=b;student.root.rotation.y=-a}
 let framing=false;
 function releaseFrame(){
   if(!framing)return;
   framing=false;cam.fov=photo?52:wide?83:66;cam.updateProjectionMatrix()
 }
 function travelled(){releaseFrame();activities.resetFloor();play.cancelRace()}
 const ctx={sites,byId,scene,cam,canvas,pos,notify:message,pause:pause07,site:api.site,render:api.render,
  warp,changeLight,light:api.light.state,direction:api.direction,physics:()=>physics,active:()=>active,
  enabled:()=>active&&!arrival.open&&!open&&!room.open&&!activities.open&&!guide.open&&!cabin.locked&&!photo&&!play.open&&!planes.open,
  name:()=>nickname||room.probe().ownName||'同学',people:room.people,npcs:()=>crowd?.state()||[],student:()=>player,
  send:room.send,online:()=>!!room.me(),me:room.me,catStamp:()=>activities.catStamp(),paper:()=>activities.paper(),
  tone:key=>play.tone(key),stage:step=>play.stage(step),
  scan(){
   if(room.seated||!grounded||cabin.locked)return false;
   if(riding)toggleBike();
   toggleBike(true);return electric;
  },
  start(){home();return activities.raceStart()},
  plan:()=>planes.planner(),shoot:()=>lens.shoot(),lesson:()=>lens.toggle(),book:()=>activities.book(),
  passenger:()=>room.seated,

  viewpoint({site,light,view:[x,y,X,Y,h,tilt,fov]}){
   // Fixed, tested locations only. Map clicks retain the roof exclusion in warp().
   const px=x+(site==='n'?198.7:-400),pz=y+(site==='n'?-2130:-600);
   const ground=physics.ground(px,pz,h+.06);
   if(cabin.locked||ground==null||abs(ground-h)>.27){message('此处暂时无法落脚');return}
   travelled();cabin.cancel();room.detach();aboard=false;menu(false);entranceView=false;
   if(riding)toggleBike();
   if(site!==api.site())api.walk(site);
   spawn=target=stops.filter(s=>s.site===site).sort((a,b)=>hypot(a.sx-px,a.sz-pz)-hypot(b.sx-px,b.sz-pz))[0];
   inputReset();pos.set(px,ground,pz);grounded=true;velocity.setScalar(0);vy=speed=bikeVel=0;
   if(!first)view();
   orient07(atan2(X-x,y-Y),tilt);api.light.select(light);
   cam.fov=fov;cam.updateProjectionMatrix();framing=true;
   game.needsShadow=true;room.arrive();stampUI();tick(0,0);
   message('已对齐取景点 · 移动恢复日常视野')
  },
  travel(x,z,a,n){
   if(n===6){jumpTo(stops.find(p=>p.id==='s_lib'));return}
   if(!warp(z < -1000?'n':'s',x,z)){message('请在传送地图上另选附近的道路');return}
   if(riding)toggleBike();
   orient07(a,n===7?.21:n===8?-.39:n===4||n===5?-.03:n>=9?-.17:-.13);tick(0,0);
  }
 };
 const play=play09(ctx),activities=recess(ctx),planes=planes09(ctx),lens=photo09(ctx);
 const cabin=elevator(sites.s,pos,{pause:pause07,orient:orient07,notify:message,onTrip:activities.ride});
 const guide=floorGuide({pos,
  pause(){menu(false);bikeVel=speed=0;velocity.setScalar(0)},
  travel(i,h){
   travelled();cabin.cancel();room.detach();aboard=false;
   if(riding)toggleBike();
   if(i<0){jumpTo(stops.find(p=>p.id==='s_lib'));return}
   const x=-165.62,z=-210.50,y=physics.ground(x,z,h+.24);
   if(y==null||abs(y-h)>.24){message('电梯前厅暂时无法到达');return}
   pos.set(x,y,z);orient07(PI,first?.015:.04);
   vy=speed=bikeVel=0;grounded=true;velocity.setScalar(0);
   student.root.rotation.y=-yaw;game.needsShadow=true;tick(0,0);
   message('已到达图书馆 '+(i+1)+' 层');
  }
 });
 const actions={KeyI:play.menu,KeyK:()=>lens.toggle(),KeyX:()=>lens.shoot(),KeyZ:play.horn,KeyU:play.scan,
  KeyH:changeLight,KeyQ:()=>activities.book(),KeyL:()=>guide.toggle(),KeyF:interact,KeyT:()=>$('tele').click(),KeyG:()=>$('wide').click(),KeyC:character,KeyB:toggleBike,KeyE:()=>cabin.act()||planes.act()||lens.act()||activities.act()||collect(),KeyV:view,KeyN:changeSite,KeyM:()=>menu(!open),
  Digit7:()=>{if(!arrival.open)$('goSouthGate').click()},KeyR:home,Space:jump,Escape:()=>open?menu(false):leave()};
 for(let i=1;i<=6;i++)actions['Digit'+i]=()=>jumpTo(options()[i-1]);
 const movement=new Set(['KeyW','KeyA','KeyS','KeyD','ArrowUp','ArrowDown','ArrowLeft','ArrowRight','ShiftLeft','ShiftRight']);
 window.addEventListener('keydown',e=>{
  if(!active||room.open||arrival.open||e.metaKey||e.ctrlKey||e.altKey||e.isComposing)return;
  const c=e.code;
  if(activities.open||planes.open||play.open)return;
  if(cabin.locked&&cabin.key(c)){e.preventDefault();return}
  if(guide.open){if(c==='KeyL'&&!e.repeat)guide.toggle();return}
  if(photo){
   if(!e.repeat&&(c==='Escape'||c==='KeyF'))photoMode();
   else if(!e.repeat&&c==='KeyC')character();
   else if(!e.repeat&&c==='KeyH')changeLight();
   else if(!e.repeat&&c==='Space')picture();
   return
  }
  if(!movement.has(c)&&!actions[c])return;
  e.preventDefault();
  if(open&&!['Escape','KeyM','KeyN'].includes(c)&&!c.startsWith('Digit'))return;
  if(actions[c]){if(!e.repeat)actions[c]()}else keys.add(c)
 });
 window.addEventListener('keyup',e=>keys.delete(e.code));
 window.addEventListener('blur',inputReset);
 canvas.addEventListener('pointerdown',e=>{
  if(!active)return;
  if(open){menu(false);return}
  if(drag)return;
  canvas.setPointerCapture(e.pointerId);drag={id:e.pointerId,x:e.clientX,y:e.clientY};
 });
 canvas.addEventListener('pointermove',e=>{
  if(!active||drag?.id!==e.pointerId)return;
  if(document.body.classList.contains('turn'))turn(e.clientY-drag.y,drag.x-e.clientX);
  else turn(e.clientX-drag.x,e.clientY-drag.y);
  drag.x=e.clientX;drag.y=e.clientY
 });
 canvas.addEventListener('lostpointercapture',e=>{if(drag?.id===e.pointerId)drag=null});
 canvas.addEventListener('wheel',e=>{if(photo){photoDistance=clamp(photoDistance+e.deltaY*.0018,.49,4);$('zoomW').textContent=photoDistance<1.4?'全身':'近景';return}if(active&&!first)dist=clamp(dist+e.deltaY*.003,2,7.4)},{passive:true});
 const joy=$('joy');
 function joystick(e){
  const rect=joy.getBoundingClientRect(),x=e.clientX-rect.left-rect.width/2,z=rect.top+rect.height/2-e.clientY;
  const r=max(34,hypot(x,z));if(document.body.classList.contains('turn')){joyX=-z/r;joyF=x/r}else{joyX=x/r;joyF=z/r}
  joy.firstElementChild.style.transform='translate('+(joyX*32)+'px,'+(-joyF*32)+'px)';
 }
 joy.onpointerdown=e=>{joy.setPointerCapture(e.pointerId);stick=e.pointerId;joystick(e)};
 joy.onpointermove=e=>{if(e.pointerId===stick)joystick(e)};
 joy.onlostpointercapture=e=>{if(e.pointerId===stick){joyX=joyF=0;stick=null;joy.firstElementChild.style.transform=''}};

  const pressed=c=>keys.has(c)?1:0;
 function tick(dt,t){
  scene.fog=api.light.fog;
  const pilot=room.follow(dt);
  const free=active&&!photo&&!open&&!arrival.open&&!room.open&&!guide.open&&!activities.open&&!play.open&&!planes.open&&!pilot;
  cabin.update(dt,free&&api.site()==='s');
  activities.update(free&&!cabin.locked&&$('callCar').hidden,t,dt);
  const boost=activities.buff()>0?1.23:1;
  const w=clamp(pressed('KeyW')+pressed('ArrowUp')-pressed('KeyS')-pressed('ArrowDown')+joyF,-1,1);
  const d=pressed('KeyD')-pressed('KeyA'), arrows=pressed('ArrowRight')-pressed('ArrowLeft');
  if(framing&&(w||d||arrows||joyX||riding||!grounded||pilot))releaseFrame();
  const steer=clamp(arrows+(riding?d:0)+joyX,-1,1);
  const sprint=keys.has('ShiftLeft')||keys.has('ShiftRight')||abs(joyF)>.95;
  yaw+=steer*(riding?1.88:2.15)*dt;
  forward.set(sin(yaw),0,-cos(yaw));
  aim.copy(forward);
  if(riding){
   const cruise=electric?(sprint?23:18):(sprint?17:12);
   const thrust=electric?(play.empty?0:3.18):1.87;
   const speedGoal=pressed('Space')||!thrust?0:(w>0?cruise*boost:3.15)*w;
   bikeVel+=(speedGoal-bikeVel)*(1-exp(-dt*(pressed('Space')?9:w<0?5.4:w>0&&thrust?thrust:1.68)));
   velocity.copy(forward).multiplyScalar(bikeVel)
  }else{
   aim.multiplyScalar(w);aim.x+=cos(yaw)*d;aim.z+=sin(yaw)*d;
   if(aim.lengthSq()>1)aim.normalize();
   velocity.lerp(aim.multiplyScalar(boost*(sprint?4.55:1.65)),1-exp(-dt*(grounded?12:5)));
  }
  if(open||guide.open||activities.open||planes.open||play.open||cabin.locked||arrival.open||room.open||pilot){velocity.setScalar(0);bikeVel=0}
  if(pilot){
   if(!aboard){yaw=-pilot.a;pitch=first?.035:.098;$('rideW').querySelector('span').textContent='下后座'}
   else yaw+=atan2(sin(driverAngle-pilot.a),cos(driverAngle-pilot.a));
   driverAngle=pilot.a;
   pos.set(pilot.x,pilot.y,pilot.z);grounded=true;electric=riding=false;
   student.root.rotation.y=pilot.a;
  }else if(aboard){
   $('rideW').querySelector('span').textContent='召唤单车';
   const v=student.root.rotation.y;
   for(let i=0;i<16;i++)physics.step(pos,delta.set(cos(v)*.072,0,-sin(v)*.072),false,true);
  }
  aboard=!!pilot;
  arrival.prompt(room.prompt());
  const oldX=pos.x,oldZ=pos.z;
  const steps=max(1,Math.ceil(dt*velocity.length()/.126),Math.ceil(dt/.024)),ds=dt/steps;
  for(let i=0;i<steps;i++){
   delta.copy(velocity).multiplyScalar(ds);
   if(delta.lengthSq()>.00000001)physics.step(pos,delta,riding,grounded);
   if(!pilot&&!cabin.locked)cabin.guard();
   if(cabin.locked)break;
   if(!grounded||delta.lengthSq()>.00000001){
    const floor=physics.ground(pos.x,pos.z,pos.y+.007)??0;
    vy-=13.55*ds;pos.y+=vy*ds;
    if(pos.y<=floor){pos.y=floor;grounded=true;vy=0}else grounded=false;
   }
  }
  if(riding&&grounded&&(atDorm(pos)||insideLibrary(pos)||atLibrarySteps(pos)||studySpace(pos)||atWing(pos))){
    toggleBike();message('已收车，请步行进入');
  }
  if(entranceView&&!photo&&!riding&&pos.x< -105){
    const approach=T.MathUtils.smoothstep(-pos.x,108,125);
    pitch=T.MathUtils.lerp(-.195,first?0:.055,approach);
    if(approach===1)entranceView=false;
  }
  if(dt>0)speed=hypot(pos.x-oldX,pos.z-oldZ)/dt;
  if(pilot)speed=pilot.speed;
  if(riding&&abs(bikeVel)>1&&speed<.02)bikeVel=0;
  $('speed').textContent=round(speed*3.6);
  const composition=cam.aspect>1.2?clamp((photoDistance-.89)/1.53,0,1):0;
  const lateral=min(.58,.319*cam.aspect)*composition;
  const heading=photo?yaw+PI+Math.atan(lateral):yaw+(!riding&&d?atan2(w<0?-d:d,abs(w)):0);
  const offset=-heading-student.root.rotation.y;
  if(!pilot)student.root.rotation.y+=atan2(sin(offset),cos(offset))*(1-exp(-dt*12));
  bob+=dt*speed*4*PI/(1.4+1.22*T.MathUtils.smoothstep(speed,2.1,4.8));
  const lift=first&&!riding&&!pilot&&grounded?min(1,speed/1.7)*.013*sin(bob):0;
  gaze.copy(forward).multiplyScalar(cos(pitch));gaze.y=-sin(pitch);
  // Ease the camera across individual risers without changing foot contact.
  if(cabin.locked||!grounded||!dt||abs(pos.y-cameraY)>.43)cameraY=pos.y;
  else cameraY=T.MathUtils.damp(cameraY,pos.y,14,dt);
  if(photo){
   const h=clamp((photoDistance-.89)/1.53,0,1);
   focus.copy(pos);focus.y+=(riding?1.52:student.face)-.74*h;
   gaze.set(sin(yaw+photoYaw)*cos(photoPitch),-sin(photoPitch),-cos(yaw+photoYaw)*cos(photoPitch));
   desired.copy(focus).addScaledVector(gaze,-photoDistance);
   desired.addScaledVector(aim.set(cos(yaw+photoYaw),0,sin(yaw+photoYaw)),-lateral*photoDistance);
   cam.position.copy(physics.shorten(focus,desired));
   fill.position.copy(pos).addScaledVector(gaze,-1.35);fill.position.y+=1.76;
  }else if(first||cabin.aboard){
   cam.position.copy(pos);cam.position.y=cameraY+(riding?1.54+player*.05:student.face)+lift;
   if(riding)cam.position.addScaledVector(forward,-.117);
   if(pilot){
    cam.position.copy(pos).add(aim.set(.26,1.68,.50).applyAxisAngle(delta.set(0,1,0),pilot.a));
   }
  }else{
   focus.copy(pos);focus.y=cameraY+1.52;
   desired.copy(focus).addScaledVector(gaze,-dist);
   desired.y+=.58;
   cam.position.copy(physics.shorten(focus,desired));
  }
  cam.lookAt(aim.copy(cam.position).add(gaze));
  student.root.visible=photo||first||cabin.aboard||focus.distanceTo(cam.position)>.55;
  student.update({passenger:!!pilot,electric,lit:lit(),dt:open?0:dt,speed:(riding?bikeVel:w)*speed<0?-speed:speed,riding,grounded,first:(first||cabin.aboard)&&!photo,steer:clamp(steer+frameTurn,-1,1)});
  room.tick(dt);
  crowd?.update(pos,api.site(),t,api.quality(),showPeople&&active&&!photo&&!arrival.open&&!cabin.locked);
  play.tick(dt,{active,electric,riding,speed,grounded,angle:student.root.rotation.y,lit:lit(),pilot:!!pilot,visible:free&&!cabin.locked});
  planes.tick(dt,t);
  lens.tick(dt,t);
  frameTurn*=exp(-dt*12);
  if(target){
   glider.position.y=2.92+.14*sin(t*2.3);
   glider.rotation.set(.23,t*1.23,.22*sin(t*1.5));
   $('distance').textContent=round(distance(target))+' m';
   const angle=atan2(target.x-pos.x,pos.z-target.z)-yaw;
   $('bearing').style.transform='rotate('+angle+'rad)';
  }
  guide.update(active&&!photo&&!open&&!aboard&&!cabin.locked);
  nearest()
 }
 if(api.capture)game.probe={
  state:()=>({active,site:api.site(),pos:pos.toArray(),yaw,pitch,first,photo,riding,electric,grounded,speed,player,wide,aboard,framing,fov:cam.fov,near:near?.id,target:target?.id,checks:[...checks]}),
  play:play.state,plane:()=>planes.state(),photo09:()=>lens.state(),people:()=>crowd?.state(),lift:cabin.state,activity:activities.state,room:room.probe,
  tick(seconds,start=0){for(let i=0;i<round(seconds*60);i++)tick(1/60,start+i/60)},
  gotoIndex(i){jumpTo(stops[i])},
  pose(x,y,z,a,b=0){
    cabin.cancel();inputReset();entranceView=false;velocity.setScalar(0);speed=vy=bikeVel=0;grounded=true;
    pos.set(x,physics.ground(x,z,y+.05)??y,z);
    yaw=a;pitch=b;student.root.rotation.y=-yaw;game.needsShadow=true;tick(0,0)
  },
  face(a,b=0){yaw=a;pitch=b;tick(0,0)},
  inspect:()=>stops.map(p=>[p.id,p.y,physics.ground(p.sx,p.sz,2)]),
 };
 return game
}
