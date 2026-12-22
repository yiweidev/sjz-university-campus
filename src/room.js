import * as T from 'three';
import {createAvatar} from './avatar.js';

// Peers share model buffers and textures, never a skeleton or local progress.
export function createRoom({scene,cam,state,notify,reset,choose,spread}){
 const $=id=>document.getElementById(id);
 const hud=$('walkUI');
 hud.insertAdjacentHTML('beforeend',`
  <button class="dark" id="meet" aria-haspopup="dialog"><i></i><span>第一视角</span></button>
  <dialog id="lobby" aria-labelledby="lobbyTitle">
   <div class="lhead"><strong id="lobbyTitle">从谁的视角出发？</strong><button id="exitLobby" aria-label="关闭">×</button></div>
   <div class="choose"><button id="povGirl"><em>01</em>女生 · 红蝴蝶结</button><button id="povBoy"><em>02</em>男生 · 红领带</button></div>
   <p>按 C 换角色，V 切换视角，B 骑车。拖动画面环顾四周。</p>
   <div id="together" hidden>
    <h3>好友同行 <small>最多 5 人</small></h3>
    <form id="joinRoom"><input id="roomCode" minlength="8" maxlength="64" type="password" required placeholder="输入房间口令" aria-label="房间口令" autocomplete="off"><button>加入</button></form>
    <p id="roomState" role="status">加入后昵称和动作会显示给同伴。请使用昵称。靠近同伴的自行车，按 F 坐上后座，再按一次下车。</p>
    <button id="disconnect" hidden>离开房间</button>
   </div>
  </dialog>`);
 const lobby=$('lobby'),tag=$('meet'),form=$('joinRoom'),status=$('roomState');
 const peers=new Map(),pool=[],sample=new T.Vector3();
 let socket=null,me=0,sendAt=0,enabled=false,people=0;
 let driver=0,passenger=0,pending=0,ownName='';
 const label=()=>{tag.querySelector('span').textContent=me?'同行 '+people+'/5':enabled?'角色 · 联机':'第一视角';tag.classList.toggle('online',!!me)};
 const help=status.textContent;
 function ready(ok){form.hidden=ok;$('disconnect').hidden=!ok;form.querySelector('button').disabled=false;label()}
 function drop(id){
   const p=peers.get(id);if(!p)return;
   scene.remove(p.obj.root);p.node.remove();peers.delete(id);pool.push(p);
 }
 function clear(){
   for(const id of peers.keys())drop(id);
   me=people=driver=passenger=pending=0;sendAt=0;ownName='';ready(false);
 }
 function leave(){
   const active=socket;socket=null;active?.close(1000);clear();
   status.textContent=help;$('roomCode').value='';
 }
 function acquire(id){
   let p=pool.pop();
   if(!p){
     const node=document.createElement('span');node.className='peerTag';
     p={obj:createAvatar(),node,target:new T.Vector3(),from:new T.Vector3()};
   }
   p.node.hidden=true;p.node.textContent='';
   p.obj.root.visible=false;p.site=-1;p.id=id;p.driver=0;p.t=0;
   scene.add(p.obj.root);hud.append(p.node);peers.set(id,p);return p;
 }
 function post(){
   if(!me||socket?.readyState!==1||socket.bufferedAmount>4096)return;
   const s=state(),n=v=>Math.round(v*1000)/1000;
   socket.send(JSON.stringify([n(s.pos.x),n(s.pos.y),n(s.pos.z),n(Math.atan2(Math.sin(s.a),Math.cos(s.a))),
    n(T.MathUtils.clamp(s.speed,-20,20)),s.player,+s.riding,+s.grounded,n(s.steer),s.site]));
 }
 function closest(){
   if(!me||driver||pending)return null;
   const s=state();
   if(s.riding||!s.grounded||s.photo)return null;
   let which=null,range=2.8;
   for(const p of peers.values()){
     if(!p.bike||!p.grounded||p.occupied||s.site!==p.site)continue;
     const d=p.target.distanceTo(s.pos);
     if(d<=range){which=p;range=d}
   }
   return which;
 }
 function detach(){
   if(!me||socket?.readyState!==1||pending<0||(!driver&&!pending&&!passenger&&!state().riding))return;
   pending=-1;driver=passenger=0;
   socket.send(JSON.stringify({ride:0}));
 }
 function interact(){
   if(pending)return true;
   if(driver){detach();notify('已从后座下车');return true}
   const p=closest();
   if(!p||socket?.readyState!==1)return false;
   pending=p.id;post();
   socket.send(JSON.stringify({ride:p.id}));
   return true;
 }
 function prompt(){
   if(driver)return '下后座';
   const p=closest();
   return p?'搭乘 '+p.name:'';
 }
 // Keep both riders on *one* interpolated transform. Interpolating each
 // avatar independently introduces an offset on turns and under packet loss.
 function track(p,now){
   const t=T.MathUtils.clamp((now-p.t)/p.ms,0,1),root=p.obj.root;
   root.position.lerpVectors(p.from,p.target,t);
   const turn=p.a-p.fromA;
   root.rotation.y=p.fromA+Math.atan2(Math.sin(turn),Math.cos(turn))*t;
   return root;
 }
 function follow(){
   const bike=peers.get(driver);
   if(!bike)return null;
   const {position:{x,y,z},rotation}=track(bike,performance.now());
   return {x,y,z,a:rotation.y,speed:bike.speed};
 }
 function receive(list,names={},seats={}){
   const seen=new Set(),taken=new Set(Object.values(seats));
   const now=performance.now(),s=state();
   let same=0;
   for(const row of list){
     if(!Array.isArray(row)||row.length!==11||!row.every(Number.isFinite))continue;
     const [id,x,y,z,a,speed,player,bike,grounded,steer,site]=row;
     if(id===me||id<1||id>5||seen.has(id))continue;
     seen.add(id);if(site===s.site)same++;
     const p=peers.get(id)||acquire(id);
     p.target.set(x,y,z);
     const root=p.obj.root;
     if(p.site!==site||root.position.distanceToSquared(p.target)>100){
       p.obj.root.position.copy(p.target);p.obj.root.rotation.y=a;
     }
     p.from.copy(root.position);p.fromA=root.rotation.y;
     p.ms=T.MathUtils.clamp(now-p.t,60,150);p.t=now;
     const name=typeof names[id]==='string'?names[id]:'同学 '+id;
     Object.assign(p,{site,a,speed,bike,grounded,steer,name,driver:seats[id]||0,occupied:taken.has(id)});
     const title=name+(p.driver?' · 后座':'');
     if(p.node.textContent!==title)p.node.textContent=title;
     p.obj.select(player);
   }
   for(const id of peers.keys())if(!seen.has(id))drop(id);
   ownName=names[me]||'同学 '+me;
   if(!pending){
     const pilot=peers.get(seats[me]);
     const next=pilot?.bike&&s.site===pilot.site?pilot.id:0;
     const other=[...peers.values()].find(p=>p.driver===me)?.id||0;
     if(next!==driver)notify(next?'正在搭乘 '+pilot.name+' 的自行车 · F 下车':'后座行程结束');
     if(other!==passenger)notify(other?peers.get(other).name+' 已坐上后座':'后座同伴已下车');
     driver=next;passenger=other;
   }
   const count=1+peers.size;
   if(people!==count){people=count;label()}
   const msg=ownName+'，同校区还有 '+same+' 人。按 1 到校门集合，靠近自行车按 F 搭乘，再按 F 下车。';
   if(status.textContent!==msg)status.textContent=msg;
 }
 function tick(dt){
   if(!me)return;
   const now=performance.now();
   if(now>=sendAt){post();sendAt=now+65}
   const s=state();
   cam.updateMatrixWorld();
   const occupied=[];
   for(const p of peers.values()){
     const root=p.obj.root;
     const paired=p.id===driver||p.id===passenger;
     if(paired){
       root.position.copy(s.pos);root.rotation.y=s.a;
     }else if(p.driver&&peers.has(p.driver)){
       const bike=track(peers.get(p.driver),now);
       root.position.copy(bike.position);root.rotation.y=bike.rotation.y;
     }else track(p,now);
     const ds=root.position.distanceToSquared(s.pos);
     root.visible=s.site===p.site&&ds<220*220&&(paired||ds>.19);
     p.node.hidden=true;
     if(!root.visible)continue;
     p.obj.update({dt,speed:paired?s.speed:p.speed,riding:!!p.bike,grounded:!!p.grounded,steer:p.steer,passenger:!!p.driver});
     if(ds>70*70||s.photo||(paired&&s.first))continue;
     sample.set(0,2.05,p.driver?.66:0).applyQuaternion(root.quaternion).add(root.position).project(cam);
     if(Math.abs(sample.x)>.95||Math.abs(sample.y)>.94||sample.z>1||sample.z< -1)continue;
     const x=innerWidth*.5*(1+sample.x);
     let y=innerHeight*.5*(1-sample.y);
     const half=10+p.node.textContent.length*5.5;
     while(occupied.some(([a,b,w])=>Math.abs(a-x)<w+half&&Math.abs(b-y)<25))y-=26;
     occupied.push([x,y,half]);
     p.node.style.left=x+'px';p.node.style.top=y+'px';p.node.hidden=y<25;
   }
 }
 tag.onclick=()=>{reset();lobby.showModal()};
 $('exitLobby').onclick=()=>lobby.close();
 lobby.onclose=()=>{reset();$('roomCode').value='';tag.blur()};
 $('povGirl').onclick=()=>{choose(0);lobby.close()};
 $('povBoy').onclick=()=>{choose(1);lobby.close()};
 $('disconnect').onclick=()=>{leave();notify('已恢复单人漫游');lobby.close()};
 form.onsubmit=e=>{
   e.preventDefault();if(!enabled||socket)return;
   const ws=new WebSocket((location.protocol==='https:'?'wss://':'ws://')+location.host+'/ws');
   socket=ws;status.textContent='正在加入…';form.querySelector('button').disabled=true;
   let secret=$('roomCode').value;$('roomCode').value='';
   const alarm=setTimeout(()=>{if(socket===ws&&!me)ws.close()},8000);
   ws.onopen=()=>{if(socket===ws){ws.send(JSON.stringify({join:secret,name:state().name}));secret=''}};
   ws.onmessage=event=>{
     if(socket!==ws)return;
     const data=JSON.parse(event.data);
     if(data.hello&&!me){
       me=data.hello;people=1;clearTimeout(alarm);spread(me);ready(true);post();
       lobby.close();notify('已加入房间 · '+(state().name||'同学 '+me));
     }else if(me&&data.rideResult){
       const result=data.rideResult;
       if(pending<0&&result!=='off')return;
       if(result==='ok'&&pending>0&&peers.has(pending)){
         driver=pending;notify('正在搭乘 '+peers.get(driver).name+' 的自行车 · F 下车');
       }else if(result!=='off')notify(result==='full'?'后座已有人，试试另一辆车':'请靠近同校区的自行车再按 F');
       pending=0;
     }else if(me&&Array.isArray(data.players))receive(data.players,data.names,data.seats);
   };
   ws.onclose=e=>{
     clearTimeout(alarm);secret='';if(socket!==ws)return;
     const msg=e.code===4001?'口令不正确，请重试':e.code===4002?'房间已满，最多 5 人':'连接已断开，当前为单人漫游';
     socket=null;clear();status.textContent=msg;if(!lobby.open)notify(msg);
   };
 };
 if((location.protocol==='https:'||['127.0.0.1','localhost','[::1]'].includes(location.hostname)) &&
     !location.hostname.endsWith('.github.io')&&/^\/(index\.html)?$/.test(location.pathname)){
   fetch('/healthz',{cache:'no-store',credentials:'omit',redirect:'error'}).then(r=>r.ok?r.json():null).then(info=>{
     if(info?.ok&&info.capacity===5){enabled=true;$('together').hidden=false;label()}
   }).catch(()=>{});
 }
 window.addEventListener('pagehide',leave);
 return {tick,leave,interact,prompt,detach,follow,
   arrive(){if(me){detach();spread(me)}},
   get seated(){return !!driver},
   get open(){return lobby.open},
   probe:()=>({me,people,driver,passenger,ownName,prompt:prompt(),
     peers:[...peers].map(([id,p])=>[id,p.site,p.bike,p.obj.root.visible,p.obj.root.position.toArray(),p.name,p.driver])})};
}
