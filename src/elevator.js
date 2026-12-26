import * as T from 'three';
import plan from '../data/library.json';
const {floors,titles}=plan;
const X=-165.62,Z=-208.45;
const $=s=>document.getElementById(s);
const ease=u=>u*u*(3-2*u);
const clamp=T.MathUtils.clamp;

// North-facing opening. The deck and the two moving sets of doors are
// independent from the static BVH. The car owns movement in the well.
export function elevator(site,pos,{pause,orient,notify,onTrip}){
 const shaft=new T.Group(),car=new T.Group();
 shaft.position.set(X,0,Z);site.add(shaft);shaft.add(car);
 const mat=(color,shine=.25)=>new T.MeshStandardMaterial({color,metalness:.26,roughness:.31,emissive:color,emissiveIntensity:shine});
 const steel=mat(0x9da7a4,.41),dark=mat(0x193632),trim=mat(0xc4a46b,.72),glass=mat(0x294e51,.42),oak=mat(0xad7956,.56),enamel=mat(0xe0d9c7,.63);
 const bright=new T.MeshBasicMaterial({color:0xfff8e0}),mint=new T.MeshBasicMaterial({color:0x86ffd5});
 const grain=document.createElement('canvas');grain.width=64;grain.height=512;
 const brushed=grain.getContext('2d');
 for(let j=0;j<512;j++){
   const v=Math.round(187+23*Math.sin(j*7239.32)+9*Math.sin(j*.017));
   const gg=brushed.createLinearGradient(0,0,64,0);
   for(const [p,a] of [[0,.84],[.16,1.07],[.4,.91],[.83,1.12],[1,.96]]){
    const c=Math.min(255,Math.round(a*v));gg.addColorStop(p,'rgb('+c+','+c+','+c+')');
   }
   brushed.fillStyle=gg;brushed.fillRect(0,j,64,1);
 }
 steel.map=new T.CanvasTexture(grain);steel.emissiveIntensity=.23;
 const cube=new T.BoxGeometry();
 function box(parent,x,y,z,w,h,d,material){
  const m=new T.Mesh(cube,material);m.position.set(x,y,z);m.scale.set(w,h,d);
  m.layers.enable(6);parent.add(m);return m;
 }
 function group(parent,y){
  const g=new T.Group();parent.add(g);g.position.y=y;return g;
 }
 // A common, live floor indicator on all landings and inside the car.
 const paper=document.createElement('canvas');paper.width=512;paper.height=132;
 const g=paper.getContext('2d'),texture=new T.CanvasTexture(paper);
 texture.colorSpace=T.SRGBColorSpace;
 const display=new T.MeshBasicMaterial({map:texture});
 const screen=(parent,x,y,z,w,turn=0)=>{
   const plane=new T.Mesh(new T.PlaneGeometry(w,w*132/512),display);
   plane.rotation.y=turn;plane.position.set(x,y,z);plane.layers.enable(6);parent.add(plane);
 };
 function doors(parent,z,outer){
  return [-1,1].map(side=>{
   const d=group(parent,0);
   box(d,0,1.33,z,1.10,2.66,.052,steel);
   box(d,-side*.53,1.33,z,.026,2.66,.061,dark);
   for(const i of [-1,1])box(d,i*.46,1.33,z,.012,2.62,.06,trim);
   for(const y of [.18,2.48])box(d,0,y,z,1.045,.018,.058,trim);
   if(outer)box(d,0,1.41,z-.029,.76,.008,.012,enamel);
   return d;
  });
 }
 const landings=floors.map(h=>{
  const frame=group(shaft,h);
  box(frame,0,3.15,-.024,1.62,.46,.08,dark);
  screen(frame,0,3.15,-.071,1.52,Math.PI);
  box(frame,1.55,1.38,-.228,.32,.625,.083,dark);
  for(const y of [1.28,1.5])box(frame,1.55,y,-.278,.14,.11,.024,mint);
  return {frame,doors:doors(frame,-.023,true)};
 });
 const inner=doors(car,.393,false);
 box(car,0,-.061,1.396,2.56,.122,2.788,enamel);
 for(const x of [-1.13,1.13])box(car,x,.002,1.415,.037,.006,2.38,trim);
 for(const z of [.235,2.59])box(car,0,.002,z,2.29,.006,.037,trim);
 box(car,0,1.39,2.754,2.55,2.78,.071,oak);
 for(let i=-6;i<=6;i++)box(car,i*.19,1.375,2.707,.014,2.74,.032,trim);
 box(car,0,1.75,2.67,1.97,1.11,.079,dark);
 screen(car,0,1.76,2.623,1.72,Math.PI);
 box(car,0,1.03,2.60,2.45,.062,.081,trim);
 box(car,0,2.79,1.4,2.56,.08,2.79,enamel);
 box(car,0,2.731,1.41,2.27,.045,2.22,bright);
 for(const side of [-1,1]){
  box(car,side*1.26,1.38,1.39,.063,2.76,2.73,glass);
  for(const z of [.34,1.13,1.91,2.62])box(car,side*1.211,1.375,z,.033,2.74,.033,trim);
  box(car,side*1.139,1.02,1.39,.08,.067,2.51,trim);
  box(car,side*1.204,2.54,1.41,.028,.025,2.51,bright);
  box(car,side*1.19,1.49,.69,.024,.91,.46,dark);
  for(let k=0;k<8;k++)box(car,side*1.171,1.22+Math.floor(k/2)*.16,.61+(k%2)*.16,.025,.10,.10,k===1?mint:enamel);
 }
 box(car,0,2.652,.41,2.50,.155,.22,dark);
 box(car,0,2.497,.49,1.28,.331,.099,dark);
 screen(car,0,2.49,.545,1.12);
 box(car,0,2.666,.519,1.76,.022,.047,mint);
 // A continuous lining covers the open space between floors.
 for(const s of [-1,1])box(shaft,s*1.292,18,1.41,.014,36,2.8,dark);
 box(shaft,0,18,2.795,2.58,36,.015,dark);
 $('walkUI').insertAdjacentHTML('beforeend',`
 <button id="callCar" class="contextAction" hidden></button>
 <dialog id="liftPanel" class="actionPanel" aria-label="轿厢选层">
 <div class="libHead"><div><small>图书馆 · 客梯 01</small><h2>选择到达楼层</h2></div><button id="liftClose" aria-label="关闭选层">×</button></div>
 <section id="liftLevels"></section>
 <button id="getOut">开门并走出电梯</button>
 </dialog>`);
 const panel=$('liftPanel'),trigger=$('callCar');
 let phase='closed',at=1,to=1,progress=0,aperture=0,Y=floors[1],time=0,timeout=0;
 let mode='',requested=-1,shown='',lastText='',sound,wasRiding=false;
 function chime(){
  if(!sound||sound.state!=='running')return;
  for(let k=0;k<2;k++){
   const o=sound.createOscillator(),v=sound.createGain(),t=sound.currentTime+k*.15;
   o.frequency.value=k?659.25:880;
   v.gain.setValueAtTime(0,t);v.gain.linearRampToValueAtTime(.045,t+.015);v.gain.exponentialRampToValueAtTime(.0001,t+.57);
   o.connect(v);v.connect(sound.destination);o.start(t);o.stop(t+.6);
  }
 }
 function activateSound(){
  try{if(!sound&&window.AudioContext)sound=new AudioContext();sound?.resume().catch(()=>{})}catch{}
 }
 const buttons=titles.map((title,i)=>{
  const button=document.createElement('button');
  button.innerHTML='<strong>'+(i+1)+'</strong><span>'+title+'</span>';
  button.onclick=()=>choose(i);$('liftLevels').appendChild(button);return button;
 });
 const riding=()=>mode==='in'||mode==='enter'||mode==='exit';
 const hall=()=>floors.findIndex(h=>Math.abs(h-pos.y)<.29);
 const near=()=>Math.abs(pos.x-X)<4.98&&pos.z>=Z-4.9&&pos.z<Z+.18&&hall()>=0;
 const aligned=()=>Math.abs(pos.x-X)<.77;
 const change=next=>{phase=next;progress=0};
 function open(){
  change('opening');timeout=6;
 }
 function choose(i){
  if(mode!=='in'||phase!=='open'||i<0||i>7)return;
  panel.close();pause();
  if(i===at){exit();return}
  to=i;change('closing');wasRiding=true;
 }
 function showPanel(){
  if(mode!=='in'||phase!=='open'||panel.open)return;
  buttons.forEach((b,i)=>b.setAttribute('aria-current',String(at===i)));
  $('liftPanel').querySelector('h2').textContent='当前 '+(at+1)+'F · 请选择楼层';
  pause();panel.showModal();
 }
 function exit(){
  if(mode!=='in'||phase!=='open')return;
  panel.close();pause();orient(0,.025);mode='exit';time=0;
 }
 function enter(){
  if(!near()||phase!=='open'||at!==hall())return;
  if(Math.abs(pos.x-X)>.78||pos.z<Z-1.78){
    mode='approach';time=0;fromX=pos.x;fromZ=pos.z;
  }else{mode='enter';time=0;fromZ=pos.z;fromX=pos.x}
  pause();orient(Math.PI,.02);timeout=8;
 }
 function act(){
  if(trigger.hidden)return false;
  activateSound();
  if(mode==='in'){if(phase==='open')showPanel();return true}
  if(mode||!near())return true;
  const h=hall();
  if(phase==='open'&&h===at){enter();return true}
  if(phase==='open'||phase==='closed')notify('已呼梯，开门后向前走或再按 E 进厢');
  requested=h;
  if(phase==='closed'||phase==='open'){
    to=h;if(at===h)open();else change('closing');
  }else if(phase==='closing'&&h===at)open();
  return true;
 }
 trigger.onclick=()=>{act();trigger.blur()};
 $('liftClose').onclick=()=>panel.close();
 $('getOut').onclick=exit;
 const level=()=>floors.reduce((k,h,i)=>Math.abs(h-Y)<Math.abs(floors[k]-Y)?i:k,0);
 function updateMesh(){
  car.position.y=Y;
  for(const [i,l] of landings.entries()){
   l.frame.visible=Math.abs(floors[i]-pos.y)<7;
   l.doors.forEach((d,k)=>{d.position.x=(k?1:-1)*(.55+(i===at?aperture:0)*1.12)});
  }
  inner.forEach((d,k)=>{d.position.x=(k?1:-1)*(.55+aperture*1.12)});
  const cur=level(),label=phase==='moving'?(to>at?'↑':'↓')+'  '+(cur+1)+'F   /   '+(to+1)+'F':(cur+1)+'F    '+(phase==='open'?'开门':phase==='closing'?'关门':'客梯');
  if(label!==shown){
    shown=label;g.fillStyle='#10201e';g.fillRect(0,0,512,132);
    g.fillStyle='#c2ffde';g.font='bold 69px Arial,Microsoft YaHei';g.textAlign='center';g.textBaseline='middle';g.fillText(label,256,69);
    texture.needsUpdate=true;
  }
 }
 let fromX=X,fromZ=Z;
 function update(dt,visible){
  shaft.visible=Math.abs(pos.x-X)<54&&Math.abs(pos.z-Z)<51;
  if(!shaft.visible&&!mode){trigger.hidden=true;return}
  if(phase==='opening'||phase==='closing'){
   const opening=phase==='opening';
   if(!opening&&!mode&&aligned()&&hall()===at&&pos.z>Z-.36&&pos.z<Z+.20)open();
   aperture=clamp(aperture+(phase==='opening'?1:-1)*dt/.84,0,1);
   if(aperture===1&&phase==='opening'){
    change('open');timeout=6;chime();
    if(requested===at)requested=-1;
    if(mode==='in'&&wasRiding){
     wasRiding=false;onTrip(at);notify((at+1)+' 层到了 · '+titles[at]);exit();
    }
   }else if(aperture===0&&phase==='closing'){
    if(at!==to)change('moving');else change('closed');
   }
  }else if(phase==='moving'){
   const span=floors[to]-floors[at],duration=1.12+Math.abs(span)/4.75;
   progress=Math.min(1,progress+dt/duration);Y=floors[at]+span*ease(progress);
   if(progress===1){at=to;open()}
  }else if(phase==='open'&&!mode){
   timeout-=dt;
   if(timeout<=0&&(!near()||!aligned()||pos.z<Z-.77))change('closing');
  }else if(phase==='closed'&&requested>=0){
   to=requested;if(at===to)open();else change('moving');
  }
  if(mode){
   time+=dt;
   if(mode==='approach'){
    const u=ease(Math.min(1,time/.84));
    pos.x=T.MathUtils.lerp(fromX,X,u);pos.z=T.MathUtils.lerp(fromZ,Z-1.04,u);
    if(u===1){fromZ=pos.z;fromX=X;mode='enter';time=0}
   }else if(mode==='enter'){
    const u=ease(Math.min(1,time/1.1));
    pos.x=T.MathUtils.lerp(fromX,X,u);pos.z=T.MathUtils.lerp(fromZ,Z+1.998,u);pos.y=Y;
    if(u===1){mode='in';time=0;orient(0,-.106);showPanel()}
   }else if(mode==='exit'){
    const u=ease(Math.min(1,time/1.18));pos.set(X,Y,Z+1.998-u*3.768);
    if(u===1){mode='';timeout=4;pause()}
   }else pos.set(X,Y,Z+1.998);
  }
  updateMesh();
  const show=visible&&(mode||near());
  trigger.hidden=!show||panel.open;
  if(!show)return;
  const h=hall(),label=mode==='exit'?'走出电梯':mode==='enter'||mode==='approach'?'进入轿厢':
    phase==='moving'?(to>at?'上行 ↑ ':'下行 ↓ ')+(level()+1)+'F　→　'+(to+1)+'F':
    phase==='opening'?'正在开门':phase==='closing'?'正在关门':mode==='in'?'选择楼层':
    phase==='open'&&h===at?'进入轿厢 · 选层':'呼叫电梯 · '+(h+1)+'F';
  const html=label+((phase==='open'||phase==='closed')&&(!mode||mode==='in')?' <kbd>E</kbd>':'');
  if(html!==lastText){trigger.innerHTML=html;lastText=html}
 }
 function cancel(){
  if(panel.open)panel.close();
  if(mode){pos.set(X,floors[level()],Z-1.78);mode=''}
  wasRiding=false;requested=-1;trigger.hidden=true;
 }
 return {act,update,cancel,get open(){return panel.open},get locked(){return !!mode},
  get aboard(){return riding()},get moving(){return phase==='moving'},
  key(c){
   if(!mode)return false;
   const digit=/^(?:Digit|Numpad)([1-8])$/.exec(c);
   if(digit&&mode==='in'&&phase==='open'){choose(+digit[1]-1);return true}
   if(c==='Escape'){if(panel.open)panel.close();else exit();return true}
   if(c==='KeyE'){showPanel();return true}
   return !['KeyR','KeyV','KeyG'].includes(c);
  },
  guard(){
   if(mode||Math.abs(pos.x-X)>1.12||pos.z<Z-.41||pos.z>Z+1.35)return;
   if(phase==='open'&&at===hall()&&aligned()){if(pos.z>=Z-.305)enter();return}
   pos.z=Math.min(pos.z,Z-.34);
  },
  state:()=>({phase,mode,at,to,Y,aperture})
 };
}
