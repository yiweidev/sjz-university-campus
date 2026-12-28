import * as T from 'three';

const $ = id => document.getElementById(id);
const V = T.Vector3;
const {sin, cos, atan2, hypot, max, min, abs, round, exp} = Math;
const {clamp, smoothstep} = T.MathUtils;
const DEG = Math.PI / 180;
const labels = ['宣纸', '鎏金纸', '星夜荧光纸'];
const palettes = [
 [0xffecd1,0xfffcf4,0xb95727,0xeb833d],
 [0xeb9f38,0xffdf83,0xb46429,0xfff3bd],
 [0x70cadf,0xadf7eb,0x4068b0,0xe5fffa]
];
const breezes = {
 '晴昼':[.58,.18], '黄昏':[.78,-.46], '星夜':[-.19,.28], '晨光':[-.66,-.34]
};
// Metres relative to the south plan origin (400, 600), from site.py and
// campus.py. A pair of sail lights is at the two ends of each section.
const sails = [-64,14,84,160,236];
const roofs = [-299.8,-145.2];
const axis=new V(0,1,0);
const message15 = text => Array.from(String(text).normalize('NFC')
 .replace(/[\u0000-\u001f\u007f-\u009f\u202a-\u202e\u2066-\u2069]/gu,'')).slice(0,15).join('');
const tenth = x => round(x*10)/10;
const cm = x => round(x*100)/100;

// Each sheet has a centre keel, unequal ridge/valley folds and two raised
// winglets. The materials and position buffers are shared by all 12 landings.
function sheets(){
 const vertices=[], tints=[];
 function tri(t,a,b,c){
  vertices.push(...a,...b,...c);
  tints.push(t,t,t);
 }
 for(const s of [-1,1]){
  const tip=[0,.018,-.436],root=[0,-.088,.207],fold=[s*.043,.006,.154];
  const mid=[s*.094,.019,.174],wing=[s*.307,.046,.252];
  const hinge=[s*.227,.04,.06],winglet=[s*.343,.105,.247];
  tri(2,tip,root,fold);
  tri(3,tip,fold,mid);
  tri(s===1?0:1,tip,mid,hinge);
  tri(s===1?0:1,mid,hinge,wing);
  tri(2,wing,hinge,winglet);
  tri(3,[s*.133,.029,.166],[s*.24,.042,.19],[s*.181,.035,.132]);
 }
 const positions=new T.Float32BufferAttribute(vertices,3);
 return palettes.map((palette,i)=>{
  const geometry=new T.BufferGeometry();
  geometry.setAttribute('position',positions);
  const colors=palette.map(color=>new T.Color(color));
  geometry.setAttribute('color',new T.Float32BufferAttribute(tints.flatMap(t=>colors[t].toArray()),3));
  geometry.computeVertexNormals();
  return new T.Mesh(geometry,new T.MeshStandardMaterial({
   vertexColors:true,side:T.DoubleSide,roughness:i===1?.29:.75,metalness:i===1?.31:0,
   emissive:[0x32190e,0x86490d,0x348ab2][i],emissiveIntensity:.24
  }));
 });
}

// A fixed length strip and one sprite draw. Only the local flight animates.
function streamers(){
 const group=new T.Group(), size=34, path=Array.from({length:size},()=>new V());
 const strip=new T.BufferGeometry(), stars=new T.BufferGeometry();
 const verts=new T.BufferAttribute(new Float32Array(size*6),3).setUsage(T.DynamicDrawUsage);
 const dots=new T.BufferAttribute(new Float32Array(size*3),3).setUsage(T.DynamicDrawUsage);
 const fade=[], indices=[];
 for(let i=0;i<size;i++){
  for(let j=0;j<2;j++)fade.push(1,1,1,(1-i/(size-1))*.66);
  if(i){const k=i*2;indices.push(k-2,k-1,k,k,k-1,k+1)}
 }
 strip.setAttribute('position',verts);strip.setAttribute('color',new T.Float32BufferAttribute(fade,4));
 strip.setIndex(indices);stars.setAttribute('position',dots);
 const tex=document.createElement('canvas');tex.width=tex.height=48;
 const g=tex.getContext('2d');
 g.fillStyle='#fff';g.beginPath();
 for(let j=0;j<8;j++){
  const r=j%2?4:23;g.lineTo(24+cos(j*Math.PI/4)*r,24+sin(j*Math.PI/4)*r);
 }
 g.closePath();g.fill();
 const ribbon=new T.Mesh(strip,new T.MeshBasicMaterial({
  vertexColors:true,transparent:true,side:T.DoubleSide,depthWrite:false,blending:T.AdditiveBlending
 }));
 const glints=new T.Points(stars,new T.PointsMaterial({
  size:.173,map:new T.CanvasTexture(tex),color:0xa9f7ff,transparent:true,depthWrite:false,blending:T.AdditiveBlending
 }));
 ribbon.frustumCulled=glints.frustumCulled=false;
 group.add(ribbon,glints);group.visible=false;
 let timer=0;
 function reset(p){for(const q of path)q.copy(p);timer=0}
 function draw(flight,dt,period){
  const {p,age,paper,heading}=flight;
  const luminous=paper===2&&period==='星夜';
  const warm=period==='黄昏'||paper===1;
  group.visible=age>.065;
  glints.visible=luminous;
  const m=ribbon.material;
  m.color.set(luminous?0x6dfbff:warm?0xffa137:0xf8f1d8);
  m.opacity=luminous||warm?.94:.24;
  timer+=dt;
  if(timer>=.035){
   path.unshift(path.pop().copy(p));timer%=.035;
  }
  path[0].copy(p);
  for(let i=0;i<size;i++){
   const u=path[i],r=(.023+.009*sin(i*.5))*(1+i/size)*(warm?1.75:1);
   for(let side=0;side<2;side++){
    const dx=side?1:-1;
    verts.setXYZ(i*2+side,u.x+dx*r*cos(heading),u.y+dx*r*.53,u.z+dx*r*sin(heading));
   }
   if(luminous)dots.setXYZ(i,u.x+.135*sin(i*1.78-age*5),u.y+.128*cos(i*2.2+age*3),u.z+.162*sin(i*.82+age));
  }
  verts.needsUpdate=true;if(luminous)dots.needsUpdate=true;
 }
 return {group,reset,draw};
}

const ui=`
 <div id="planeDock" hidden>
   <button id="planePlan" class="dark" title="O 选择纸张、写漂流签，长按 P 放飞">
    <svg viewBox="0 0 28 24" width="22" height="19" fill="none" aria-hidden="true">
     <path d="M1 10 26 2 19 21 11 16 7 20 8 14Z" fill="#fa9e52" stroke="none"/>
     <path d="M8 14 26 2 11 16 7 20Z" fill="#ffedbc" stroke="none"/>
    </svg><span>纸飞机</span><kbd>O</kbd>
   </button>
   <div class="dark" id="planeBeacon" hidden><svg viewBox="0 0 16 16" aria-hidden="true"><path d="M8 1 15 15 8 11 1 15Z" fill="currentColor"/></svg><span></span></div>
   <button id="paperTake" class="dark" hidden><span></span><kbd>E</kbd></button>
   <section id="flightStrip" class="dark" hidden>
    <div><span id="flightStage"></span><b id="flightMetric"></b></div>
    <div class="paperTrack"><i></i></div>
    <small id="flightClue"></small>
    <button id="chasePlane" hidden>跟随镜头 <kbd>J</kbd></button>
   </section>
 </div>
 <dialog id="paperDesk" aria-labelledby="paperTitle">
  <div class="paperHead">
    <div><small>石院邮局　 /　空中接力</small><h2 id="paperTitle">折一架纸飞机</h2></div>
    <button id="paperClose" aria-label="关闭纸飞机面板">×</button>
  </div>
  <div class="paperStats"><span id="paperWeather"></span><span id="paperPB"></span></div>
  <div class="paperOptions">${labels.map((s,i)=>'<button data-sheet="'+i+'"><i></i>'+s+'</button>').join('')}</div>
  <label class="paperLine"><input id="paperNote" placeholder="写一句话，留给下一棒" autocomplete="off" aria-label="漂流签寄语"><small id="paperCount">0 / 15</small></label>
  <div class="paperPitch"><label for="paperAngle">仰角 <b id="paperDegrees">+12°</b></label><input id="paperAngle" type="range" min="-12" max="60" value="12"><label><input type="checkbox" id="autoChase">跟拍</label></div>
  <p id="paperHelp"></p>
  <div class="paperBottom"><button id="savePaper">收好 · 按 P 蓄力</button><button id="sendPaper"><i></i><span>按住蓄力 · 松手放飞</span></button></div>
 </dialog>`;

export function planes09(ctx){
 const {cam,scene,pos}=ctx;
 const bank=sheets(), glyph=new T.Mesh(new T.RingGeometry(.385,.422,36),
  new T.MeshBasicMaterial({color:0xffc15d,side:T.DoubleSide,transparent:true,opacity:.88,depthWrite:false}));
 glyph.rotation.x=-Math.PI/2;
 const path=streamers(), wing=bank[0].clone();
 wing.visible=false;scene.add(path.group,wing);
 $('walkUI').insertAdjacentHTML('beforeend',ui);
 const panel=$('paperDesk'),dock=$('planeDock'),btn=$('sendPaper'),note=$('paperNote');
 const mini=$('flightStrip'),pickup=$('paperTake'),followButton=$('chasePlane');
 const optics=new V(),right=new V(),launchPos=new V(),target=new V(),velocity=new V(),temp=new V();
 const records=new Map();
 let selected=0,flying=null,relay=null,charge=null,follow=false,nearest=null,pending=0;
 const beacon=$('planeBeacon');
 let visibleNote=null;
 let serial=0,age=0,timeout=0,landing=null,endCard=-1,best=0,blink=0;
 const keep='sjzc-flight-best-09';
 try{best=clamp(Number(localStorage.getItem(keep))||0,0,500)}catch{}
 const onSouth=()=>ctx.site()==='s';
 const side=()=>onSouth()?0:1;
 const available=()=>clamp(ctx.paper()|0,0,2);
 const sheet=()=>relay?relay.paper:min(available(),selected);
 const pitch=()=>clamp(Number($('paperAngle').value)-Math.asin(clamp(-cam.getWorldDirection(optics).y,-1,1))/DEG,-22,69);
 const speed=()=>charge?clamp(max(charge.time,(performance.now()-charge.at)*.001)/1.3,0,1):0;
 function text(id,s){const el=$(id);if(el.textContent!==s)el.textContent=s}
 function fitNote(){
  if(!relay)note.value=message15(note.value);
  text('paperCount',Array.from(note.value).length+' / 15');
 }
 note.oninput=e=>{if(!e.isComposing)fitNote()};
 note.oncompositionend=fitNote;
 function setOptions(){
  text('paperDegrees',(pitch()>=0?'+':'')+round(pitch())+'°');
  text('paperPB','最佳 '+best.toFixed(1)+' m');
  const {period}=ctx.light(),wind=breezes[period]||breezes['晴昼'];
  text('paperWeather',period+'　'+(wind[0]>0?'向东':'向西')+' '+hypot(...wind).toFixed(1)+' m/s');
  text('paperTitle',relay?'接力 · 第 '+(relay.legs+1)+' 棒':'折一架纸飞机');
  for(const b of panel.querySelectorAll('[data-sheet]')){
   const i=Number(b.dataset.sheet);
   b.disabled=relay?i!==sheet():i>available();
   b.setAttribute('aria-pressed',String(i===sheet()));
   b.title=b.disabled?'在尚德楼完成寻书开讲后解锁':labels[i];
   b.onclick=()=>{selected=i;setOptions()};
  }
  note.readOnly=!!relay;
  if(relay)note.value=relay.message;
  fitNote();
  let hint='在南图二层平台向东放飞。白天飞过广场喷泉会被托起，穿过两盏风帆灯之间或圆形天窗可加速。';
  if(relay)hint='已飞 '+relay.total.toFixed(1)+' 米。沿用上一棒的纸张和寄语，松手续飞，里程将累加。';
  else if(!available())hint+=' 去尚德楼开讲，解锁新纸张。';
  else hint+=' 黄昏留金痕，星夜用荧光纸点亮星轨。';
  text('paperHelp',hint);
 }
 function planner(){
  if(panel.open){panel.close();return}
  if(flying){toggle();return}
  if(!ctx.active()||charge)return;
  ctx.pause();
  setOptions();panel.showModal();
 }
 $('planePlan').onclick=planner;
 $('paperAngle').oninput=setOptions;
 $('paperClose').onclick=$('savePaper').onclick=()=>panel.close();
 $('autoChase').onchange=()=>{follow=$('autoChase').checked};
 panel.addEventListener('close',()=>{if(charge?.pointer!=null)cancel()});
 function toggle(){
  if(!flying)return;
  follow=!follow;
  $('autoChase').checked=follow;
  followButton.firstChild.nodeValue=follow?'回到人物 ':'跟随镜头 ';
 }
 followButton.onclick=toggle;
 function showWing(i){
  wing.geometry=bank[i].geometry;
  wing.material=bank[i].material;
  wing.visible=true;
 }
 function arm(pointer=null){
  if(charge||flying||!ctx.active())return;
  if(pending){ctx.notify('正在接收上一棒');return}
  if(!panel.open&&!ctx.enabled())return;
  charge={at:performance.now(),time:0,pointer};
  endCard=0;blink=0;
  showWing(sheet());
  if(pointer!=null)btn.setPointerCapture(pointer);
 }
 function cancel(){
  charge=null;
  if(!flying)wing.visible=false;
  btn.querySelector('i').style.transform='scaleX(0)';
  btn.querySelector('span').textContent='按住蓄力 · 松手放飞';
 }
 function launch(){
  if(!charge)return;
  if(!ctx.active()||(!panel.open&&!ctx.enabled())){cancel();return}
  const strength=speed(),a=pitch()*DEG;
  const yaw=atan2(optics.x,-optics.z);
  fitNote();cancel();if(panel.open)panel.close();
  const start=launchPos.copy(pos);start.y+=1.52;
  const offset=target.set(sin(yaw)*.68,.02,-cos(yaw)*.68).add(start);
  const p=ctx.physics().shorten(start,offset);
  if(p.distanceToSquared(start)<.18){ctx.notify('离墙太近，换个方向放飞');return}
  const initial=6.4+11.6*strength;
  velocity.set(sin(yaw)*cos(a),sin(a),-cos(yaw)*cos(a)).multiplyScalar(initial);
  const paper=sheet(),message=relay?.message||message15(note.value).trim();
  flying={p,v:velocity,site:side(),origin:p.clone(),age:0,paper,message,relay,heading:yaw,bank:0,
   height:p.y,meters:0,sailed:0,thermal:false,sky:false,boost:'',until:0,drop:false};
  relay=null;note.value='';showWing(paper);wing.position.copy(p);
  path.reset(p);
  followButton.firstChild.nodeValue=follow?'回到人物 ':'跟随镜头 ';
  ctx.tone('flight');
  blink=0;
 }
 btn.onpointerdown=e=>{if(e.isPrimary&&e.button===0){e.preventDefault();arm(e.pointerId)}};
 btn.onpointerup=e=>{if(charge?.pointer===e.pointerId)launch()};
 btn.onpointercancel=btn.onlostpointercapture=e=>{if(charge?.pointer===e.pointerId)cancel()};
 btn.onkeydown=e=>{if(e.code==='Space'||e.code==='Enter'){e.preventDefault();arm()}};
 btn.onkeyup=e=>{if(charge&&(e.code==='Space'||e.code==='Enter'))launch()};
 window.addEventListener('keydown',e=>{
  if(e.ctrlKey||e.altKey||e.metaKey||e.isComposing||e.repeat||!ctx.active())return;
  if(e.target.matches?.('input,textarea,[contenteditable]'))return;
  if(panel.open){
   if(e.code==='KeyP'){e.preventDefault();arm()}
   else if(e.code==='KeyO')panel.close();
   return;
  }
  if(!ctx.enabled())return;
  if(e.code==='KeyP')arm();
  else if(e.code==='KeyJ')toggle();
  else if(e.code==='KeyO')planner();
  else return;
  e.preventDefault();
 });
 window.addEventListener('keyup',e=>{if(e.code==='KeyP'&&charge?.pointer===null)launch()});
 window.addEventListener('blur',cancel);

 function flash(f,label){
  f.boost=label;f.until=f.age+1.74;blink=0;
  ctx.tone('flight');
 }
 // Semi-implicit Euler with bounded substeps. Lift is normal to the relative
 // wind, drag is parallel to it. A shallow trim curve allows the initial pitch
 // to trade airspeed for altitude before settling into a slightly nose-down glide.
 function integrate(f,dt,period){
  const {p,v}=f,phys=ctx.physics();
  const b=breezes[period]||breezes['晴昼'];
  const windX=b[0]+.22*sin(f.age*2.44+p.z*.13);
  const windZ=b[1]+.19*cos(f.age*1.7+p.x*.19);
  const south=f.site===0;
  const radius=south?hypot(p.x+16,p.z+223):Infinity;
  const thermal=period==='晴昼'?(1-smoothstep(radius,5,12))*(1-smoothstep(p.y,13,23)):0;
  if(!f.thermal&&thermal>.1){f.thermal=true;flash(f,'喷泉热气流')}
  // A skylight draws a local updraft under the lip of the cantilever.
  // Only an actual crossing of the gridded roof can trigger the impulse.
  const skylight=south&&abs(p.x-116)<17.8?min(...roofs.map(z=>hypot(p.x-116,p.z-z))):Infinity;
  const loft=skylight<18&&p.y>7&&p.y<24.7&&!f.sky?10:0;
  if(f.drop){
   v.y=max(-5.5,v.y-9.81*dt);
  }else{
   const u=temp.set(v.x-windX,v.y-thermal*3.75,v.z-windZ);
   const span=hypot(u.x,u.z);
   const air=max(.1,u.length()),slope=atan2(u.y,span);
   const q=.8*air*air,cl=clamp(.25*(7/air)**1.24-.143*slope,.007,.49);
   const lift=q*cl,drag=q*(.015+.26*cl*cl);
   const gust=windX*cos(f.heading)+windZ*sin(f.heading);
   const bank=clamp(.128*gust+.064*sin(f.age*2.15)+thermal*.21,-.37,.37);
   f.bank+=(bank-f.bank)*(1-exp(-dt*5));
   const unit=right.set(u.z,0,-u.x).normalize();
   const up=optics.crossVectors(u,unit).normalize();
   v.addScaledVector(u,-drag*dt/air).addScaledVector(up,lift*cos(f.bank)*dt)
    .addScaledVector(unit,lift*sin(f.bank)*dt*.19);
   v.y+=(loft-9.81)*dt;
   // A sail pair is crossed once per flight, in either direction.
   if(south&&p.y<12.75&&p.z>-259&&p.z< -187){
    for(let i=0;i<sails.length;i++){
     if(f.sailed&(1<<i))continue;
     const h=p.x-sails[i];
     if(h*(h+v.x*dt)>0||abs(v.x)<1.1)continue;
     f.sailed|=1<<i;
     v.x*=1.19;v.y+=.86;
     flash(f,'风帆灯加速');
    }
   }
  }
  const next=target.copy(p).addScaledVector(v,dt);
  const stop=phys.shorten(p,next);
  const blocked=stop.distanceToSquared(next)>1e-8;
  const floor=phys.ground(next.x,next.z,max(p.y,next.y)+.015);
  f.age+=dt;
  if(floor==null&&phys.ground(next.x,next.z,max(5,p.y+2))==null){
   // The model has a finite shoreline. Leave notes on the last valid ground.
   const edge=phys.ground(p.x,p.z,p.y+.16);
   if(edge!=null)p.y=edge;
   return true;
  }
  if(floor!=null&&next.y<=floor+.108&&v.y<=0){
   p.copy(next);p.y=floor;return true;
  }
  if(blocked){
   if(f.drop||v.y<=0&&floor!=null&&p.y-floor<.34){
    p.y=phys.ground(p.x,p.z,p.y+.016)??p.y;
    return true;
   }
   // Clip a solid wall or a skylight slat, lose forward speed and flutter down.
   f.drop=true;v.set(0,-.42,0);
  }else{
   if(skylight<10.65&&!f.sky&&(p.y-24.27)*(next.y-24.27)<=0){
    f.sky=true;
    v.x+=5.7*sin(f.heading);v.z-=5.7*cos(f.heading);
    v.y+=1.5;flash(f,'天窗穿越');
   }
   p.copy(next);
  }
  if(!f.drop)f.heading=atan2(v.x,-v.z);
  f.height=max(f.height,p.y);
  f.meters=hypot(p.x-f.origin.x,p.z-f.origin.z);
  if(f.meters>495||f.age>72){
   p.y=phys.ground(p.x,p.z,p.y+.12)??p.y;
   return true;
  }
  return false;
 }

 function remove(id){
  const r=records.get(id);if(!r)return;
  scene.remove(r.model);records.delete(id);
  if(nearest===r)nearest=null;
  if(visibleNote===r)visibleNote=null;
 }
 function event(type,data){
  if(type==='reset'){
   for(const id of records.keys())remove(id);
   pending=0;relay=null;flying=null;landing=null;endCard=-1;
   path.group.visible=false;cancel();note.value='';
   if(panel.open)panel.close();
   return;
  }
  const [id,owner]=data;
  if(type==='take'){
   const r=records.get(id);
   if(r&&owner===ctx.me()){
    relay=r;pending=0;endCard=0;
    ctx.notify('第 '+(r.legs+1)+' 棒 · 按住 P 续飞');
   }
   remove(id);
   return;
  }
  if(type==='lost'){
   if(pending===id)pending=0;
   ctx.notify('这架纸飞机暂时无法接力');
   return;
  }
  if(type!=='land'||records.has(id))return;
  const [, ,site,x,y,z,total,paper,message,legs]=data;
  if(!bank[paper]||![x,y,z,total].every(Number.isFinite))return;
  if(records.size>=12)remove(records.keys().next().value);
  const model=new T.Group(),body=bank[paper].clone(),ring=glyph.clone();
  body.position.y=.095;body.rotation.y=id*2.39;ring.position.y=.017;
  model.position.set(x,y,z);model.add(body,ring);
  model.visible=false;scene.add(model);
  records.set(id,{id,owner,site,x,y,z,total,paper,message:message15(message),legs,model});
 }
 function act(){
  if(!nearest||relay||flying||charge||!ctx.online())return false;
  if(!pending){
   pending=nearest.id;timeout=age+3.5;
   ctx.send('take',[pending]);
  }
  return true;
 }
 pickup.onclick=act;
 function finish(f){
  const {site,p,paper,message,origin}=f;
  const distance=cm(hypot(p.x-origin.x,p.z-origin.z));
  landing={x:cm(p.x),y:cm(p.y),z:cm(p.z),distance,site,paper,message,
   total:cm(distance+(f.relay?.total||0)),legs:(f.relay?.legs||0)+1,
   peak:tenth(f.height),seconds:tenth(f.age),sails:f.sailed,thermal:f.thermal,sky:f.sky};
  flying=null;wing.visible=false;path.group.visible=false;
  if(distance>best){
   best=distance;landing.pb=true;
   try{localStorage.setItem(keep,String(best))}catch{}
  }
  blink=0;endCard=age+5.5;
  if(ctx.online()){
   const ok=ctx.send('land',[site,cm(p.x),cm(p.y),cm(p.z),distance,paper,message,f.relay?.id||0]);
   if(ok===false){
    relay=f.relay;
    ctx.notify('未能送出漂流签，请重新放飞');
   }
  }else event('land',[--serial,0,site,p.x,p.y,p.z,distance,paper,message,1]);
 }
 function track(f){
  const {p,v,heading}=f;
  wing.position.copy(p);
  const up=atan2(v.y,hypot(v.x,v.z));
  wing.rotation.set(clamp(up+.064,-1.25,1.3),-heading,f.bank,'YXZ');
  if(!follow||!ctx.enabled())return;
  const focus=optics.copy(p);focus.y+=.06;
  const offset=target.set(-2.55*sin(heading),1.08-1.15*sin(up),2.55*cos(heading)).add(focus);
  cam.position.copy(ctx.physics().shorten(focus,offset));
  cam.lookAt(target.set(.93*sin(heading),.54*sin(up),-.93*cos(heading)).add(focus));
 }
 function findNearest(){
  let best=3.1*3.1,guide=62*62;
  nearest=visibleNote=null;
  for(const r of records.values()){
   const d=r.model.position.distanceToSquared(pos);
   r.model.visible=r.site===side()&&d<62*62;
   if(!r.model.visible||r.owner===ctx.me()||!ctx.online()||flying||charge||relay)continue;
   r.model.children[1].scale.setScalar(1+.11*sin(age*3+r.id));
   if(d<best){best=d;nearest=r}
   if(d<guide){guide=d;visibleNote=r}
  }
  if(pending&&age>=timeout)pending=0;
 }
 function show(){
  const active=ctx.enabled()&&!panel.open;
  dock.hidden=!active;
  if(!active)return;
  pickup.hidden=!nearest;
  beacon.hidden=!!nearest||!visibleNote;
  if(!beacon.hidden){
   const p=visibleNote.model.position;
   cam.getWorldDirection(optics);
   const a=atan2(p.x-pos.x,pos.z-p.z)-atan2(optics.x,-optics.z);
   beacon.firstChild.style.transform='rotate('+a+'rad)';
   const dy=p.y-pos.y;
   beacon.lastChild.textContent='接力来信 · '+round(pos.distanceTo(p))+' m'+(abs(dy)<3?'':dy>0?' ↑':' ↓');
  }
  if(nearest)pickup.firstChild.textContent=pending?'接收中…':'接第 '+(nearest.legs+1)+' 棒'+(nearest.message?' · '+nearest.message:'');
  mini.hidden=!charge&&!flying&&endCard<age&&!relay;
  $('planePlan').hidden=!!charge||!!flying;
  const label=relay?'接力放飞':'纸飞机 · 长按 P';
  const title=$('planePlan').querySelector('span');
  if(title.textContent!==label)title.textContent=label;
  if(mini.hidden)return;
  followButton.hidden=!flying;
  const progress=mini.querySelector('i');
  if(charge){
   text('flightStage','蓄力 · '+labels[sheet()]);
   text('flightMetric',round(100*speed())+'%');
   text('flightClue','仰角 '+round(pitch())+'°  ·  拖动瞄准，松开放飞');
   progress.style.transform='scaleX('+speed()+')';
  }else if(flying){
   const f=flying;
   text('flightStage',f.age<f.until?f.boost:f.drop?'触墙滑落':'第 '+((f.relay?.legs||0)+1)+' 棒');
   text('flightMetric',f.meters.toFixed(1)+' m');
   text('flightClue','高度 '+f.p.y.toFixed(1)+' m　航速 '+f.v.length().toFixed(1)+' m/s');
   progress.style.transform='scaleX('+min(1,f.v.length()/18)+')';
  }else if(relay){
   text('flightStage','第 '+(relay.legs+1)+' 棒接力');
   text('flightMetric',relay.total.toFixed(1)+' m');
   text('flightClue',relay.message||'按住 P 蓄力，松手放飞');
   progress.style.transform='scaleX(1)';
  }else if(landing){
   text('flightStage',landing.pb?'个人新纪录':'本次滑翔');
   text('flightMetric',landing.distance.toFixed(1)+' m');
   text('flightClue',(landing.legs>1?'接力累计 '+landing.total.toFixed(1)+' m · ':'')+'最佳 '+best.toFixed(1)+' m');
   progress.style.transform='scaleX('+min(1,landing.distance/max(best,.01))+')';
  }
 }
 function tick(dt){
  age+=dt;
  const period=ctx.light().period;
  bank[2].material.emissiveIntensity=period==='星夜'?1.28:.16;
  if(charge){
   if(!panel.open&&!ctx.enabled()){cancel()}
   else{
    charge.time+=dt;
    const a=pitch(),yaw=atan2(optics.x,-optics.z);
    wing.visible=!panel.open;
    wing.position.copy(cam.position).addScaledVector(optics,1.04)
      .addScaledVector(right.crossVectors(optics,axis).normalize(),.36);
    wing.position.y-=.33;
    wing.rotation.set(a*DEG,-yaw,.12,'YXZ');
    if(panel.open){
     btn.querySelector('i').style.transform='scaleX('+speed()+')';
     btn.querySelector('span').textContent=round(speed()*100)+'% · 松手放飞';
    }
   }
  }
  if(flying){
   const f=flying;
   if(f.site!==side()){
    // A flight cannot cross the gap between campus coordinate systems.
    relay=f.relay;flying=null;wing.visible=false;path.group.visible=false;
   }else{
    const n=max(1,Math.ceil(dt*90));
    if(dt>0)for(let i=0;i<n;i++){
     if(integrate(f,dt/n,period)){finish(f);break}
    }
    if(flying){track(f);path.draw(f,dt,period)}
   }
  }
  if(records.size)findNearest();
  if(!dt||age>=blink||dock.hidden===ctx.enabled()){
   show();blink=age+.055;
  }
 }
 const snapshot=r=>r&&({id:r.id,site:r.site,x:r.x,y:r.y,z:r.z,paper:r.paper,
  message:r.message,total:r.total,legs:r.legs,owner:r.owner});
 function state(){
  return {charging:!!charge,charge:speed(),open:panel.open,follow,available:available(),paper:sheet(),
   flying:!!flying,pos:flying?.p.toArray(),speed:flying?.v.length(),distance:flying?.meters,peak:flying?.height,
   tail:path.group.visible,stars:path.group.visible&&path.group.children[1].visible,
   landing,best,records:[...records.values()].map(snapshot),near:snapshot(nearest),relay:snapshot(relay),pending};
 }
 return {tick,act,event,state,planner,get open(){return panel.open}};
}
