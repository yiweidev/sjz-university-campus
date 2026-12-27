import * as T from 'three';
import {mergeGeometries} from 'three/addons/utils/BufferGeometryUtils.js';
import {postcard} from './postcard.js';
import {hasSelected} from './selected.js';
import {shangde as sd} from './places11.js';

// All locations use the rendered map's world coordinates (east, up, south).
const V=T.Vector3;
const pond=new V(569,.44,-2001.4), rx=3.1, rz=2.25;
const lanterns=[[0,0],[-1.66,.38],[1.46,-.59],[.86,.99],[-.82,-1.31]];
const subjects=[
 {title:'晨光同行',period:'晨光',key:'dawn',site:'s',spot:[-96.3,-210.3],tip:'南图东广场朝西，用广角仰拍钟楼，靠近迎面走来的同学'},
 {title:'逆光拾影',period:'黄昏',key:'sunset',site:'s',spot:[17,502],tip:'南门外朝西，框进夕阳和转角红招牌，或逆光拍尚德楼塔顶'},
 {title:'憩园荷灯',period:'星夜',key:'night',site:'n',spot:[570.2,-1997.3],tip:'在北区憩园池边按 E 放灯，低头将荷灯和水面一同入镜'}
];
const el=id=>document.getElementById(id);
function surface(w,h){
 const c=document.createElement('canvas');c.width=w;c.height=h;return c;
}
function contain(g,image,x,y,w,h){
 const s=Math.min(w/image.width,h/image.height),a=image.width*s,b=image.height*s;
 g.drawImage(image,x+(w-a)/2,y+(h-b)/2,a,b);
}

// Small water garden placed inside the open paved court east of the twin pavilions.
// Transparent ripples keep the local koi visible. No environment maps or shadow passes.
function waterGarden(parent){
 const root=new T.Group(),lights=new T.Group();
 root.name='憩园 · 许愿池';root.position.copy(pond);root.add(lights);parent.add(root);
 function mesh(g,m){
  const obj=new T.Mesh(g,m);root.add(obj);return obj;
 }
 const disk=new T.CircleGeometry(1,56).rotateX(-Math.PI/2);
 const bottom=mesh(disk,new T.MeshBasicMaterial({color:0x25524e}));
 bottom.position.y=-.322;bottom.scale.set(rx,1,rz);
 const profile=[[.999,-.322],[.999,.058],[1.008,.087],[1.055,.087],[1.064,.058],[1.064,-.334]]
  .map(([x,y])=>new T.Vector2(x,y));
 const rim=mesh(new T.LatheGeometry(profile,56),new T.MeshStandardMaterial({color:0xb6b1a2,side:T.DoubleSide}));
 rim.scale.set(rx,1,rz);rim.receiveShadow=true;
 const uniforms={uTime:{value:0},uNight:{value:0},uLit:{value:0}};
 const water=mesh(disk,new T.ShaderMaterial({transparent:true,depthWrite:false,uniforms,
  vertexShader:`varying vec2 st;
  void main(){
   st=position.xz;
   gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);
  }`,
  fragmentShader:`varying vec2 st;
  uniform float uTime,uNight,uLit;
  void main(){
   vec2 p=st*vec2(3.1,2.25);
   float t=uTime;
   float rip=sin(p.y*33.+sin(p.x*5.+t)+t*1.57)*.45+sin(p.y*20.-sin(p.x*8.+t*.65)-t*.83)*.55;
   float gleam=smoothstep(.45,1.,rip);
   vec3 base=mix(vec3(.066,.43,.42),vec3(.009,.064,.098),uNight);
   base+=vec3(.16,.27,.29)*gleam;
   base*=1.-.53*smoothstep(.8,1.,length(st));
   vec3 reflection=vec3(0.);
   if(uLit>.01){
    ${lanterns.map(([x,z])=>`{
      vec2 d=p-vec2(${x.toFixed(2)},${z.toFixed(2)});
      float h=length(d);
      float ring=pow(.5+.5*cos(h*37.-t*3.5),9.)*(1.-smoothstep(.25,.86,h));
      reflection+=vec3(1.,.49,.084)*(.24*ring+exp(-abs(d.x+rip*.07)*6.-abs(d.y)*2.8)*(.68+gleam*1.8));
    }`).join('')}
   }
   gl_FragColor=vec4(base+reflection*uLit,.48+.22*gleam);
   #include <tonemapping_fragment>
   #include <colorspace_fragment>
  }`}));
 water.scale.set(rx,1,rz);
 const leaves=[];
 for(let i=0;i<16;i++){
  const a=i*2.4,r=.69+(i%4)*.053,w=.113+.021*(i%6);
  leaves.push(new T.CircleGeometry(w,17,a,Math.PI*1.84).rotateX(-Math.PI/2)
   .translate(rx*r*Math.sin(a),.006+(i%3)*.003,rz*r*Math.cos(a)));
 }
 mesh(mergeGeometries(leaves),new T.MeshBasicMaterial({color:0x538565}));
 leaves.forEach(g=>g.dispose());
 // A single merged, vertex-coloured blossom is shared by all five lanterns.
 const petals=[];
 function tint(part,color){
  const c=new T.Color(color),colors=[];
  for(let i=0;i<part.attributes.position.count;i++)colors.push(c.r,c.g,c.b);
  part.setAttribute('color',new T.Float32BufferAttribute(colors,3));
  petals.push(part);
 }
 for(let row=0;row<2;row++){
  for(let k=0;k<9;k++){
   const a=Math.PI*2*(k+row*.5)/9;
   const petal=new T.SphereGeometry(1,9,6)
    .scale(.059,.023,row ? .107 : .14).rotateX(row ? -.91 : -.43)
    .translate(0,row ? .109 : .074,row ? .092 : .135).rotateY(a);
   tint(petal,row?0xffc1a0:0xf16f6b);
  }
 }
 tint(new T.SphereGeometry(1,12,8).scale(.045,.116,.045).translate(0,.184,0),0xfff8aa);
 const bloom=new T.Mesh(mergeGeometries(petals),new T.MeshBasicMaterial({vertexColors:true}));
 petals.forEach(g=>g.dispose());
 const halo=surface(64,64),g=halo.getContext('2d'),glow=g.createRadialGradient(32,32,0,32,32,32);
 glow.addColorStop(0,'#ffffca');glow.addColorStop(.2,'#ffc75a99');glow.addColorStop(1,'#ff9d3400');
 g.fillStyle=glow;g.fillRect(0,0,64,64);
 const sprite=new T.Sprite(new T.SpriteMaterial({map:new T.CanvasTexture(halo),blending:T.AdditiveBlending,
  transparent:true,depthWrite:false}));
 sprite.position.y=.21;sprite.scale.setScalar(.97);bloom.add(sprite);
 for(const [x,z] of lanterns){
  const flower=bloom.clone();flower.position.set(x,0,z);lights.add(flower);
 }
 return (t,lit,dark)=>{
  uniforms.uTime.value=t;uniforms.uNight.value=dark;
  uniforms.uLit.value=lit?1:0;
  lights.visible=lit;
  if(lit)lights.children.forEach((flower,i)=>{
   flower.position.y=.021+.012*Math.sin(t*2+i);
   flower.rotation.y=Math.sin(t*.62+i)*.25;
   flower.children[0].scale.setScalar(.94+.091*Math.sin(i*7+t*6));
  });
 };
}

// Reuse the three oak frames on the south wall from scripts/reading.py.
// A player can replace a print by shooting it again. Only local thumbnails persist.
function gallery(parent){
 const root=new T.Group();
 root.name='南图 1F · 我的光影展';parent.add(root);
 const canvas=subjects.map(()=>surface(640,696));
 const frames=canvas.map((c,i)=>{
  const texture=new T.CanvasTexture(c);
  texture.colorSpace=T.SRGBColorSpace;
  const obj=new T.Mesh(new T.PlaneGeometry(1.704,1.875),
   new T.MeshBasicMaterial({map:texture,toneMapped:false}));
  obj.rotation.y=Math.PI;
  obj.position.set(-161.53-i*2.73,1.846,-179.878);
  obj.name=subjects[i].title;root.add(obj);
  return obj;
 });
 return (idx,who,image)=>{
  const g=canvas[idx].getContext('2d'),task=subjects[idx];
  const paper='#fbf3df',ink='#273f3b',gold='#a87932';
  g.fillStyle=paper;g.fillRect(0,0,640,696);
  g.textAlign='center';
  function label(str,y,size,color=ink,font='Microsoft YaHei'){
   g.font='600 '+size+'px '+font+',sans-serif';
   g.fillStyle=color;g.fillText(str,320,y,554);
  }
  label('石 院 光 影    /    0'+(idx+1),64,23,gold);
  label(task.title,135,54,ink,'KaiTi');
  if(image){
   g.fillStyle=ink;g.fillRect(23,171,594,338);
   contain(g,image,28,176,584,328);
  }else{
   const c=['#f3c18a','#ed9664','#416682'][idx];
   const grad=g.createLinearGradient(0,177,0,506);
   grad.addColorStop(0,c);grad.addColorStop(1,ink);
   g.fillStyle=grad;g.fillRect(28,176,584,328);
   g.fillStyle=paper;g.beginPath();g.arc(320,271,29,0,Math.PI*2);g.fill();
   for(let j=0;j<4;j++){
    g.strokeStyle='#eadcbe';g.lineWidth=1.85;
    g.beginPath();
    for(let x=0;x<=584;x++)g.lineTo(x+28,362+7*j+Math.sin(x*.022+j*.47)*17);
    g.stroke();
   }
   label('等待第一张作品',454,26,paper);
  }
  label(image?who+'   摄':['南图台阶与钟楼','尚德楼或南门','北校区憩园'][idx],573,36);
  g.fillStyle=gold;g.fillRect(292,603,56,3);
  label(image?task.period+'   ·   校园摄影课':'按 K 取景    /    X 快门',652,22,gold);
  frames[idx].material.map.needsUpdate=true;
 };
}

export function photo09(ctx){
 const {cam,pos,sites,canvas}=ctx;
 const hud=el('walkUI'),ui=document.createElement('aside');
 ui.id='lens09';ui.hidden=true;ui.setAttribute('aria-label','摄影课取景框');
 ui.innerHTML=`
  <div id="lensGuide09">
   <div id="lensHeader09"><b>摄影课</b>
    ${subjects.map((s,i)=>`<button data-shot="${i}">${s.title}</button>`).join('')}
    <button id="lensClose09" title="收起取景框 K" aria-label="收起取景框">×</button></div>
   <div id="lensCaption09"></div>
   <div id="lensTools09">
    <button id="lensJump09">机位附近</button>
    <button id="lensSky09"></button>
    <button id="lensLantern09" hidden>放荷灯 E</button>
    <button id="lensSnap09">快门 X</button>
   </div>
  </div>
  <div id="lensEdges09"><i></i><i></i><i></i><i></i></div>`;
 hud.append(ui);
 const tabs=[...ui.querySelectorAll('[data-shot]')];
 const works=[null,null,null],installed=new Set();
 let lit=false,selected=0,opened=false,owner=null,clock=0,refresh=0,updateWater,paint;
 function record(i){return 'sjzc:photo09:'+owner+':'+i}
 function hang(i){
  if(!paint)return;
  paint(i,owner,works[i]);
  if(works[i])installed.add(i);
 }
 function identify(){
  const id=ctx.name()||'漫游者';
  if(owner===id)return;
  owner=id;lit=false;
  works.fill(null);installed.clear();
  for(let i=0;i<subjects.length;i++){
   hang(i);
   try{
    const data=localStorage.getItem(record(i));
    if(!/^data:image\/jpeg;base64,/.test(data))continue;
    const img=new Image();
    img.onload=()=>{
     if(id!==owner||works[i])return;
     works[i]=img;hang(i);
    };
    img.src=data;
   }catch{/* Private windows may disable persistence. */}
  }
 }
 const center=new V(),testP=new V(),d=new V(),sunP=new V(),view=new V();
 function inFrame(point,margin=.965){
  testP.copy(point).project(cam);
  return Math.abs(testP.x)<=margin&&Math.abs(testP.y)<=margin&&Math.abs(testP.z)<=1;
 }
 function visible(x,y,z,tolerance=.51){
  center.set(x,y,z);
  if(!inFrame(center))return false;
  // Reuse the physics BVH instead of raster readback or another scene tree.
  const end=ctx.physics()?.shorten(cam.position,center);
  return !end||end.distanceToSquared(center)<tolerance*tolerance;
 }
 function person(x,y,z){
  const range=Math.hypot(cam.position.x-x,cam.position.z-z);
  return range>1.05&&range<21&&visible(x,y+1.44,z)&&visible(x,y+1.05,z);
 }
 function nearPond(){
  return ctx.site()==='n'&&Math.hypot(pos.x-pond.x,pos.z-pond.z)<6.7&&pos.y<2;
 }
 function current(){
  const {period}=ctx.light();
  return subjects.findIndex(t=>t.period===period);
 }
 function check(i){
  const task=subjects[i],miss=hint=>({ok:false,hint}),win={ok:true,hint:'构图达标 · 拍下作品，挂入南图 1F 摄影展'};
  if(!task)return miss('晴昼自由拍摄 · 点击时光按钮切换摄影课时段');
  if(ctx.site()!==task.site||Math.hypot(pos.x-task.spot[0],pos.z-task.spot[1])>(i===1?60:45)){
   if(i!==1||ctx.site()!=='s'||Math.hypot(pos.x-(sd.x-28),pos.z-(sd.z+6))>78)return miss(task.tip);
  }
  if(task.period!==ctx.light().period)return miss('切换到'+task.period+' · '+task.tip);
  cam.updateMatrixWorld();
  if(i===0){
   if(!visible(-130.21,44.1,-199.8,.7))return miss('南图广场向西，开 G 广角，抬高镜头纳入钟楼');
   for(let j=0;j<4;j++){
    if(!visible(-108.86-4.76*j,1.11+1.28*j,-217,.64))
     return miss('退到广场，稍压低视线，让四段台阶都入镜');
   }
   const wave=ctx.npcs().some(n=>n.wave&&person(...n.pos));
   if(!wave&&!ctx.people().some(p=>person(p.x,p.y,p.z)))
    return miss('靠近迎面走来的同学，拍到挥手瞬间，或让队友站到台阶前');
   return win;
  }
  if(i===1){
   const dir=ctx.direction();
   cam.getWorldDirection(view);d.copy(dir).setY(0).normalize();
   const cosine=view.setY(0).normalize().dot(d);
   sunP.copy(cam.position).addScaledVector(dir,100);
   if(cosine<.9||!inFrame(sunP))return miss('迎向西偏南的落日，镜头和阳光方位角相差应小于 26°');
   // Sample the red corner sign and the vertical silhouette of the street facade,
   // or the upper white relief bands of Shangde's tower and the wall below.
   const street=(visible(-2.87,3.92,497.6)||visible(-2.99,3.92,500.99))
    &&visible(-2.72,8.41,500.47,.91);
   const tower=(visible(sd.x-20.01,22.8,sd.z+8)||visible(sd.x-28,22.83,sd.z+16.79))
    &&(visible(sd.x-20.03,18.43,sd.z+8)||visible(sd.x-28,18.33,sd.z+16.82));
   return street||tower?win:miss('把南门口红色转角招牌与楼身，或尚德楼的白色塔冠摄入画面');
  }
  if(!lit)return miss(nearPond()?'在水边按 E 放一盏许愿荷灯':'前往北区憩园，靠近双亭东侧的水池');
  const seen=lanterns.filter(([x,z])=>visible(pond.x+x,pond.y+.18,pond.z+z)).length;
  if(seen<2||!visible(pond.x,pond.y,pond.z)||!visible(pond.x,pond.y,pond.z+1.26))
   return miss('稍退几步，压低镜头，让水面和至少两盏荷灯入镜');
  return win;
 }

 function act(){
  if(!nearPond()||lit||current()!==2)return false;
  lit=true;refresh=0;ctx.tone('bell');
  updateWater?.(clock,lit,ctx.light().dark);
  ctx.notify('许愿荷灯已点亮 · 让荷灯和水面同框，按 X 拍摄');
  return true;
 }
 function capture(image){
  identify();
  const i=current(),result=check(i);
  ctx.tone('shutter');
  if(!result.ok){
   ctx.notify(opened?result.hint:'已拍下此刻 · K 查看摄影课题');
   return '';
  }
  const w=720,h=Math.max(1,Math.round(w*image.height/image.width));
  const print=surface(w,h);
  print.getContext('2d').drawImage(image,0,0,w,h);
  works[i]=print;hang(i);refresh=0;
  let saved=true;
  try{localStorage.setItem(record(i),print.toDataURL('image/jpeg',.86))}
  catch{saved=false}
  ctx.notify(subjects[i].title+' · '+(saved?'金印已盖，作品已在南图 1F 南墙展出':'已展出，本次关闭页面后不保留'));
  return subjects[i].title;
 }
 function shoot(){
  if(!ctx.active())return;
  ctx.render();
  const image=surface(canvas.width,canvas.height);
  image.getContext('2d').drawImage(canvas,0,0);
  const stamp=capture(image);
  const credit=['© OpenStreetMap contributors'];
  if(hasSelected())credit.push('Girl 5 & Boy 7 · Reddit Rabbit · CC BY 4.0 · 校园改编');
  const card=postcard(image,{byId:ctx.byId,pos,site:ctx.site(),period:ctx.light().period,
   credit,stamp,cat:ctx.catStamp()});
  card.toBlob(blob=>{
   if(!blob){ctx.notify('照片保存失败，请稍后重试');return}
   const link=document.createElement('a'),url=URL.createObjectURL(blob);
   link.href=url;link.download='石院明信片-'+(stamp||ctx.light().period)+'-'+Date.now()+'.png';
   link.click();setTimeout(()=>URL.revokeObjectURL(url),5000);
  },'image/png');
 }
 function describe(){
  const {period}=ctx.light(),result=check(selected);
  tabs.forEach((button,i)=>{
   button.setAttribute('aria-pressed',String(selected===i));
   button.classList.toggle('exhibited',!!works[i]);
  });
  ui.classList.toggle('framed',result.ok);
  const caption=el('lensCaption09');
  if(caption.textContent!==result.hint)caption.textContent=result.hint;
  el('lensSky09').textContent=period+' H';
  el('lensLantern09').hidden=!nearPond()||lit||current()!==2;
 }
 function tick(dt){
  identify();
  clock+=dt;
  if(ctx.site()==='n'&&Math.hypot(pos.x-pond.x,pos.z-pond.z)<48){
   updateWater??=waterGarden(sites.n);
   updateWater(clock,lit,ctx.light().dark);
  }
  if(!paint&&ctx.site()==='s'&&pos.y<5&&Math.hypot(pos.x+164.26,pos.z+179.86)<56){
   paint=gallery(sites.s);
   subjects.forEach((_,i)=>hang(i));
  }
  const show=opened&&ctx.enabled();
  if(ui.hidden===show){
   ui.hidden=!show;hud.classList.toggle('composing09',show);
  }
  if(!show)return;
  refresh-=dt;
  if(refresh<=0){refresh=.116;describe()}
 }
 function toggle(){
  opened=!opened;
  if(opened){
   selected=current();
   if(selected<0)selected=Math.max(0,works.findIndex(w=>!w));
  }
  refresh=0;tick(0);
 }
 tabs.forEach((button,i)=>button.onclick=()=>{selected=i;describe()});
 el('lensClose09').onclick=toggle;
 el('lensSnap09').onclick=shoot;
 el('lensSky09').onclick=()=>{ctx.changeLight();describe()};
 el('lensJump09').onclick=()=>{
  const {site,spot}=subjects[selected];
  if(!ctx.warp(site,...spot))ctx.notify('附近没有合适的落脚点');
  refresh=0;
 };
 el('lensLantern09').onclick=()=>{act();describe()};
 function state(){
  const i=current();
  return {opened,selected,lit,nearPond:nearPond(),current:i,...check(i),
   works:works.map(Boolean),installed:[...installed],gallery:!!paint};
 }
 return {tick,act,state,shoot,capture,toggle};
}
