import * as T from 'three';
import {createAvatar} from './avatar.js';

// Peers share model buffers and textures, never a skeleton or local progress.
function unpack(buffer) {
 const view=new DataView(buffer),list=[];
 if(buffer.byteLength%20||buffer.byteLength>180)return list;
 for(let i=0;i<view.byteLength;i+=20){
   const bits=view.getUint8(i+19);
   list.push([view.getUint32(i,true),view.getInt32(i+4,true)/1000,
     view.getInt16(i+12,true)/100,view.getInt32(i+8,true)/1000,
     view.getInt16(i+14,true)/10000,view.getInt16(i+16,true)/1000,
     bits&1,bits&16?2:bits>>1&1,bits>>2&1,view.getInt8(i+18)/100,bits>>3&1]);
 }
 return list;
}

export function createRoom({scene,cam,state,notify,reset,choose,spread,event=()=>{},light}){
 const $=id=>document.getElementById(id);
 const hud=$('walkUI');
 hud.insertAdjacentHTML('beforeend',`
  <button class="dark" id="meet" aria-haspopup="dialog"><i></i><span>第一视角</span></button>
  <dialog id="lobby" aria-labelledby="lobbyTitle">
   <div class="lhead"><strong id="lobbyTitle">从谁的视角出发？</strong><button id="exitLobby" aria-label="关闭">×</button></div>
   <div class="choose"><button id="povGirl"><em>01</em>女生 · 红蝴蝶结</button><button id="povBoy"><em>02</em>男生 · 红领带</button></div>
   <p>按 C 换角色，V 切换视角，B 骑车。拖动画面环顾四周。</p>
   <div id="together" hidden>
    <h3><span id="roomTitle">校园大厅</span> <small id="peerCount"></small></h3>
    <button id="publicJoin">进入公共大厅</button>
    <div id="friends" hidden>
     <div id="invitation" hidden><code id="myCode"></code><button id="copyRoom">复制房间码</button></div>
     <button id="makeRoom">新建好友房</button>
     <form id="joinRoom"><input id="roomCode" minlength="10" maxlength="16" required placeholder="输入 10 位好友房间码" aria-label="好友房间码" autocomplete="off" autocapitalize="characters" spellcheck="false"><button>加入</button></form>
     <button id="returnHall" hidden>返回公共大厅</button>
    </div>
    <p id="roomState" role="status">同房玩家能看到你的昵称和动作。请使用化名。</p>
    <button id="disconnect" hidden>切换为单人</button>
   </div>
  </dialog>`);
 const lobby=$('lobby'),tag=$('meet'),form=$('joinRoom'),status=$('roomState');
 const peers=new Map(),pool=[],sample=new T.Vector3();
 let socket=null,me=0,sendAt=0,enabled=false,people=0;
 let driver=0,passenger=0,pending=0,ownName='';
 let wanted=false,code='',latest={},switching=false,lastPost='',repeatAt=0;
 const label=()=>{
   const title=code?'好友房':'大厅';
   tag.querySelector('span').textContent=me?title+' · '+people+' 人':enabled?'角色 · 联机':'第一视角';
   tag.classList.toggle('online',!!me);
   $('roomTitle').textContent=me&&code?'好友房':'校园大厅';
   $('peerCount').textContent=me?people+' 人在线  ·  同校区 '+(latest.campus||1)+' 人':'';
 };
 const help=status.textContent;
 function busy(on){
   switching=on;
   for(const b of $('together').querySelectorAll('button'))b.disabled=on;
 }
 function ready(ok){
   $('publicJoin').hidden=ok;$('friends').hidden=$('disconnect').hidden=!ok;
   $('invitation').hidden=$('returnHall').hidden=!code;
   $('makeRoom').hidden=!!code;$('myCode').textContent=code;
   busy(false);label();
 }
 function drop(id){
   const p=peers.get(id);if(!p)return;
   scene.remove(p.obj.root);p.node.remove();peers.delete(id);pool.push(p);
 }
 function clear(){
   for(const id of peers.keys())drop(id);
   if(me)event('reset',[]);
   me=people=driver=passenger=pending=0;sendAt=0;ownName='';code='';latest={};lastPost='';ready(false);
 }
 function leave(){
   wanted=false;const active=socket;socket=null;active?.close(1000);clear();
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
 function post(force=false){
   if(!me||switching||socket?.readyState!==1||socket.bufferedAmount>4096)return;
   const s=state(),n=v=>Math.round(v*1000)/1000;
   const packet=JSON.stringify([n(s.pos.x),n(s.pos.y),n(s.pos.z),n(Math.atan2(Math.sin(s.a),Math.cos(s.a))),
    n(T.MathUtils.clamp(s.speed,-30,30)),s.player,s.electric?2:+s.riding,+s.grounded,n(s.steer),s.site]);
   const now=performance.now();
   if(!force && packet===lastPost && now<repeatAt)return;
   lastPost=packet;repeatAt=now+1200;
   socket.send(packet);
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
   pending=p.id;post(true);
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
 function receive(list,{names={},seats={},online}={}){
   const seen=new Set(),taken=new Set(Object.values(seats));
   const now=performance.now(),s=state();
   const indices=new Set(list.map(row=>row[0]));
   for(const id of peers.keys())if(!indices.has(id))drop(id);
   for(const row of list){
     if(!Array.isArray(row)||row.length!==11||!row.every(Number.isFinite))continue;
     const [id,x,y,z,a,speed,player,bike,grounded,steer,site]=row;
     if(id===me||id<1||seen.size>=8||seen.has(id))continue;
     seen.add(id);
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
     if(next!==driver)notify(next?'正在搭乘 '+pilot.name+' 的车 · F 下车':'后座行程结束');
     if(other!==passenger)notify(other?peers.get(other).name+' 已坐上后座':'后座同伴已下车');
     driver=next;passenger=other;
   }
   const count=online||1+peers.size;
   if(people!==count){people=count;label()}
 }
 function tick(dt){
   if(!me)return;
   const now=performance.now();
   if(now>=sendAt){post();sendAt=now+65}
   const s=state();
   cam.updateMatrixWorld();
   const occupied=[],width=hud.clientWidth,height=hud.clientHeight;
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
     p.obj.update({dt,speed:paired?s.speed:p.speed,riding:!!p.bike,electric:p.bike===2,lit:light?.(),grounded:!!p.grounded,steer:p.steer,passenger:!!p.driver});
     if(ds>70*70||Math.abs(root.position.y-s.pos.y)>3.45||s.photo||(paired&&s.first))continue;
     sample.set(0,2.05,p.driver?.66:0).applyQuaternion(root.quaternion).add(root.position).project(cam);
     if(Math.abs(sample.x)>.95||Math.abs(sample.y)>.94||sample.z>1||sample.z< -1)continue;
     const x=width*.5*(1+sample.x);
     let y=height*.5*(1-sample.y);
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
 function move(command){
   if(switching||!me||socket?.readyState!==1)return;
   busy(true);status.textContent='正在切换…';socket.send(JSON.stringify(command));
 }
 $('makeRoom').onclick=()=>move({create:true});
 $('returnHall').onclick=()=>move({room:''});
 form.onsubmit=e=>{
   e.preventDefault();
   const token=$('roomCode').value.toUpperCase().replace(/[\s-]/g,'');
   if(!/^[A-Z2-9]{10}$/.test(token)){status.textContent='请输入 10 位字母和数字组成的房间码。';return}
   move({room:token});
 };
 $('copyRoom').onclick=async()=>{
   const token=code;
   try{await navigator.clipboard.writeText(token);if(token===code)status.textContent='已复制房间码，发给好友就能一起玩。'}
   catch{
     const r=document.createRange();r.selectNodeContents($('myCode'));
     const sel=window.getSelection();sel.removeAllRanges();sel.addRange(r);
     status.textContent='已选中房间码，请手动复制。';
   }
 };
 function connect(){
   if(!enabled||socket||!wanted)return;
   const ws=new WebSocket((location.protocol==='https:'?'wss://':'ws://')+location.host+'/ws');
   ws.binaryType='arraybuffer';socket=ws;status.textContent='正在加入…';busy(true);
   const alarm=setTimeout(()=>{if(socket===ws&&!me)ws.close()},8000);
   ws.onopen=()=>{if(socket===ws)ws.send(JSON.stringify({join:'public',name:state().name,compact:1,actions:9}))};
   ws.onmessage=message=>{
     if(socket!==ws)return;
     if(message.data instanceof ArrayBuffer){
       if(me&&!switching)receive(unpack(message.data),latest);
       return;
     }
     const data=JSON.parse(message.data);
     if(Array.isArray(data)){
       if(me&&!switching)event(data[0],data.slice(1));
       return;
     }
     if(data.hello){
       const wasPrivate=!!code,wasJoined=!!me;
       clearTimeout(alarm);clear();me=data.hello;people=1;code=data.room||'';
       if(!wasJoined)spread(me);
       ready(true);post(true);$('roomCode').value='';
       status.textContent=code?'仅分享给好友。最后一人离开后，房间码自动失效。':'按 1 到校门集合，步行靠近自行车按 F 搭乘。';
       if(!code)lobby.close();
       if(wasJoined)notify(code?'已进入好友房':wasPrivate?'已返回公共大厅':'已加入大厅');
     }else if(data.roomError){
       busy(false);status.textContent=data.roomError==='later'?'操作频繁，请稍后再试。':'房间码不存在或已失效，仍在原房间。';
     }else if(me&&data.rideResult){
       const result=data.rideResult;
       if(pending<0&&result!=='off')return;
       if(result==='ok'&&pending>0&&peers.has(pending)){
         driver=pending;notify('正在搭乘 '+peers.get(driver).name+' 的车 · F 下车');
       }else if(result!=='off')notify(result==='full'?'后座已有人，试试另一辆车':'请靠近同校区的车再按 F');
       pending=0;
     }else if(me&&data.names){
       const changed=latest.campus!==data.campus||people!==data.online;
       latest=data;people=data.online;if(changed)label();
       if(Array.isArray(data.players))receive(data.players,data);
     }
   };
   ws.onclose=()=>{
     clearTimeout(alarm);if(socket!==ws)return;
     socket=null;clear();wanted=false;
     const msg='连接已断开，当前为单人漫游。可在「角色 · 联机」重新加入。';
     status.textContent=msg;if(!lobby.open)notify(msg);
   };
 }
 function enter(){wanted=true;connect()}
 $('publicJoin').onclick=enter;
 if((location.protocol==='https:'||['127.0.0.1','localhost','[::1]'].includes(location.hostname)) &&
     !location.hostname.endsWith('.github.io')&&/^\/(index\.html)?$/.test(location.pathname)){
   fetch('/healthz',{cache:'no-store',credentials:'omit',redirect:'error'}).then(r=>r.ok?r.json():null).then(info=>{
     if(info?.ok&&info.protocol===2){enabled=true;$('together').hidden=false;label();connect()}
   }).catch(()=>{});
 }
 window.addEventListener('pagehide',leave);
 return {tick,enter,leave,interact,prompt,detach,follow,
   me:()=>me,
   people:()=>[...peers.values()].filter(p=>p.obj.root.visible).map(p=>({id:p.id,name:p.name,x:p.target.x,y:p.target.y,z:p.target.z})),
   send(type,data){
    if(!me||switching||socket?.readyState!==1||socket.bufferedAmount>4096)return false;
    post(true);
    socket.send(JSON.stringify([type,...data]));
    return true;
   },
   anyNearby(test){for(const p of peers.values())if(p.obj.root.visible&&test(p.obj.root.position))return true;return false},
   arrive(){if(me){detach();spread(me)}},
   get seated(){return !!driver},
   get open(){return lobby.open},
   probe:()=>({me,people,driver,passenger,ownName,prompt:prompt(),
     peers:[...peers].map(([id,p])=>[id,p.site,p.bike,p.obj.root.visible,p.obj.root.position.toArray(),p.name,p.driver])})};
}
