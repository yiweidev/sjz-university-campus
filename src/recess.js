import * as T from 'three';
import views13 from '../data/views13.json';
import {entrances12,wayfinding12,entryCount} from './levels12.js';
import {mergeGeometries} from 'three/addons/utils/BufferGeometryUtils.js';
import {shangde as sd,insideShangde} from './places11.js';

const $=id=>document.getElementById(id);
const {PI,abs,hypot,max,min,sin,cos}=Math;
const height=[.18,5.3,9.8,14.3,18.8,23.3,27.8,32.3];
const trips=[
 ['尚知楼','心理与物理',112,-273,0,117.335,-318.525],
 ['尚学楼','历史与文学',112,-172,PI,117.335,-126.475],
 ['尚德楼','地方文献与自然',sd.x+35,sd.z+6,-Math.PI/2,sd.x+6.247,sd.z-13.22],
 ['实训楼','陶艺烧制',121,-394,0,121,-417],
 ['南门','街角漫步',10.4,515,0,10.4,491.3],
 ['好想来','校园补给',-11.3,506.2,0,-11.3,500.1],
 ['图书馆','寻书与乘梯',-93,-217,-PI/2,-165.62,-210.4],
 ['北区憩园','荷灯与校猫',565.3,-1997.4,.65,562,-2002],
 ['学生公寓','六人间与七人间',147,417.8,0,147,409],
 ['第一食堂','南区 · 餐饮窗口',61,390,0],
 ['第二食堂','南区 · 特色餐饮',56,445,0],
 ['文体中心','篮球与羽毛球馆',184,31,PI/2],
 ['北区综合楼','门厅与阶梯教室',412.7,-1828,PI],
 ['北区图书馆','共享阅读空间',409.7,-1973,PI],
 ['蜜雪冰城','进店左侧点单，右侧取茶',206.77,512,0],
 ['珠峰大街','石家庄学院站',293,-249,1.05],
 ['北区校门','裕华东路',406.7,-2050,0],
 ['生活服务楼','超市与快递驿站',-65,441,-PI/2],
 ['行知讲堂','教师职业技能实训中心',485.7,-1903,PI],
 ['南区北门','槐安东路',-50,-502,0],
 ['南区东南门','珠峰大街南段',295,317,PI/2],
 ['北区南门','湘江道',416.2,-1603,PI],
 ['漓江道口','东门以南',298,-163.5,PI/2],
 ['中心喷泉','主轴 · 日景与夜灯',-39,-224,PI/2],
 ['行政楼','南立面 · 三柱门架',176,-256,.932],
 ['林下庭院','生活区 · 停车场南侧',-36,431,PI/2],
 ['憩园亭廊','北区 · 双亭与花木',555.9,-2000,.206],
 ['尚美楼','西侧教学组团',-80,-329,-PI/2]
];
// Teaching activity examples, not entries from the university circulation database.
// 3F–8F south wing, oak end caps of shelves 08–13 in scripts/reading.py.
const works=[
 ['B842.1 / 03','知觉的颜色','社科一区','当两块相同的灰色相遇，背景会改变我们的感受。',-200.63,'#30336b'],
 ['K928 / 12','古道与城','社科二区','山谷、河流与驿站，串联起一座城的记忆。',-197.85,'#863d31'],
 ['O4 / 17','光的旅途','自然科学','白光穿过棱镜时，不同波长的光走向不同方向。',-195.07,'#123c56'],
 ['I207.2 / 05','月下读诗','综合一区','举头望明月，低头思故乡。　李白《静夜思》',-192.29,'#39355b'],
 ['N49 / 21','星空下的校园','综合二区','地球自转，让我们看见群星绕天极缓缓旋转。',-187.7,'#143255'],
 ['K922.2 / 08','燕赵旧影','地方文献库','从石家庄学院出发，读一页燕赵地方文献。',-184.92,'#824b2f']
];
const courses=[[0,2],[1,3],[5,4]];
const snacks=[['薯片',-11.95,494.6],['火腿肠',-10.65,492.2],['冰镇饮料',-11.3,490.55],['收银台',-6.4,498.2]];
const paperNames=['素纸','鎏金纸','星夜荧光纸'];
const glazes=[['定窑白瓷',0xfff1cf,'#f0ddad'],['天青釉',0x7cc4c9,'#84b9bf'],['钧红釉',0xbb3f46,'#ac4147']];
const icons=[
 'M4 3h16l-1 3v12l1 3H4l1-3V6zm1 3h14M5 18h14M9 14a3 3 0 1 1 4-4m2 0a3 3 0 1 1-4 4',
 'M5 18l-2 1 2 2 1-2M18 5l1-2 2 2-2 1M6 12l6-6a4 4 0 0 1 6 6l-6 6a4 4 0 0 1-6-6zm2 0 4 4',
 'M4 6h16M6 6l2 15h8l2-15m-7 0 1-4h4M7 10l10 6',
 'M3 5q4-2 9 1 5-3 9-1v14q-5-2-9 1-5-3-9-1zm9 1v14M6 10l3 1m6 0 3-1'
];
const shop=p=>p.x>-19.5&&p.x<-3.1&&p.z>=488.8&&p.z<500.85;
export const studySpace=p=>shop(p)||insideShangde(p)||
 (abs(p.x-121)<18.6&&p.z>=-421.5&&p.z< -406.5)||
 (abs(p.x-112)<13&&((p.z>=-321&&p.z< -292.6)||(p.z>=-152.4&&p.z< -124)));
const distance=(p,x,z)=>hypot(p.x-x,p.z-z);
const zone=(parent,x=0,y=0,z=0)=>{
 const g=new T.Group();g.position.set(x,y,z);parent.add(g);return g;
};
function mesh(g,geo,mat,x=0,y=0,z=0){
 const o=new T.Mesh(geo,mat);
 o.position.set(x,y,z);g.add(o);return o;
}
function label(g,x,y,z,w,h,width,height,draw,yaw=0){
 const cvs=document.createElement('canvas');
 cvs.width=width;cvs.height=height;draw(cvs.getContext('2d'),width,height);
 const tex=new T.CanvasTexture(cvs);tex.colorSpace=T.SRGBColorSpace;
 const o=mesh(g,new T.PlaneGeometry(w,h),new T.MeshBasicMaterial({map:tex,toneMapped:false}),x,y,z);
 o.rotation.y=yaw;
 return o;
}
function line(c,str,x,y,size,color='#fff9de',align='left',width=999){
 c.fillStyle=color;c.textAlign=align;c.textBaseline='middle';
 c.font='bold '+size+'px "Microsoft YaHei", sans-serif';c.fillText(str,x,y,width);
}
function path(c,points,color){
 c.fillStyle=color;c.beginPath();
 for(const [x,y] of points)c.lineTo(x,y);
 c.closePath();c.fill();
}
function dot(c,x,y,r,color){
 c.fillStyle=color;c.beginPath();c.arc(x,y,r,0,2*PI);c.fill();
}

// Emissive art is painted once per lecture and lives on the actual screen.
function slide(c,i){
 const [code,title,topic,caption,,ink]=works[i];
 const gold='#edc27e',pale='#f6ead5';
 c.fillStyle=ink;c.fillRect(0,0,1024,512);
 for(let j=0;j<24;j++){
  c.fillStyle='#ffefa50b';c.fillRect(41*j,0,1,512);c.fillRect(0,41*j,1024,1);
 }
 if(i===0){
  c.fillStyle='#f6bc6d';c.fillRect(600,132,185,229);
  c.fillStyle='#251839';c.fillRect(785,132,185,229);
  for(const x of [693,876])dot(c,x,244,57,'#959595');
 }else if(i===2){
  path(c,[[654,338],[748,152],[843,338]],'#d0f7fc');
  for(const [j,t] of ['#f7726c','#ffad61','#ffe685','#98da9c','#51c5ee','#b4a0ff'].entries()){
   path(c,[[779,229],[1024,190+j*24],[1024,215+j*24]],t);
  }
  path(c,[[506,194],[779,229],[775,236],[506,201]],'#fff');
 }else{
  if(i===4){
   for(let j=0;j<12;j++){
    c.strokeStyle=['#ffe2b9','#d6effb','#b6cffc'][j%3];
    c.lineWidth=2;c.beginPath();c.arc(801,226,37+15*j,j,j+3.6);c.stroke();
   }
  }else dot(c,797,190,107,gold);
  for(let j=0;j<4;j++){
   const p=[[485,404],[1024,404]];
   for(let k=0;k<28;k++){
    const x=1025-k*20;p.push([x,258+j*36-sin(x*.008+3*j)*41+19*sin(k*.7-j)]);
   }
   path(c,p,['#ffedc4c9','#e4b57e','#784441',ink][j]);
  }
  for(let j=0;j<80;j++)dot(c,554+(j*79)%456,24+(j*149)%231,j%3*.75,pale);
 }
 c.fillStyle=gold;c.fillRect(56,58,13,40);
 line(c,'石家庄学院   /   尚德讲坛',88,79,28,pale);
 line(c,title,55,221,73,pale);
 line(c,topic+'    ·    '+code,59,314,27,gold);
 c.fillStyle='#132630';c.fillRect(0,403,1024,109);
 line(c,caption,56,457,28,pale,'left',924);
}
function projection(group){
 let panel=null;
 return index=>{
  if(!panel)panel=label(group,0,4.314,-8.273,9.51,4.92,1024,512,c=>slide(c,index));
  else {
   const tex=panel.material.map;
   slide(tex.image.getContext('2d'),index);tex.needsUpdate=true;
  }
  panel.name='尚德讲坛 · '+works[index][1];
 };
}

function bookMarker(group,i){
 const [code,title,topic,,z,color]=works[i];
 const pin=zone(group,-160.98,height[i+2],z);
 label(pin,0,1.86,0,.82,.505,512,320,(c,w,h)=>{
  c.fillStyle=color;c.fillRect(0,0,w,h);
  c.strokeStyle='#f1c989';c.lineWidth=4;c.strokeRect(9,9,w-18,h-18);
  line(c,(i+3)+'F  /  架 '+String(i+8).padStart(2,'0')+'    '+topic,32,63,39,'#ffd491');
  line(c,title,31,151,60);
  line(c,code,33,246,49);
 },PI/2);
 const book=zone(pin,.08,1.123);
 book.rotation.y=PI/2;book.rotation.x=-.12;
 const jacket=new T.MeshStandardMaterial({color,roughness:.55});
 mesh(book,new T.BoxGeometry(.24,.335,.075),jacket,0,.17);
 label(book,0,.17,.039,.238,.332,180,250,(c,w,h)=>{
  c.fillStyle=color;c.fillRect(0,0,w,h);
  for(let j=0;j<4;j++)dot(c,93,165,52-j*11,['#f1d9b0','#b88459','#65a298',color][j]);
  line(c,title,91,52,24,'#fff9de','center',160);
  line(c,code,91,224,17,'#f1d9b0','center');
 });
 return {pin,book};
}

// Continuous, hollow wheel-thrown ceramic profile. The three integer controls
// describe radii; a whole pot transfers as three bytes and a glaze index.
function vessel([a,b,c,glaze],preview=false){
 const foot=.072+a*.00038,body=.134+b*.00046,lip=.054+c*.0005;
 const profile=[[0,0],[foot,0],[foot+.004,.018],[foot,.036],[body*.94,.171],[body,.273],
  [body*.917,.36],[lip*.81,.515],[lip*.90,.597],[lip,.617],[lip,.632],
  [lip-.016,.631],[lip*.88-.016,.593],[lip*.81-.016,.515],[body*.917-.016,.36],[body-.016,.273],
  [body*.94-.016,.171],[foot-.02,.052],[0,.051]].map(([x,y])=>new T.Vector2(x,y));
 const points=new T.SplineCurve(profile).getPoints(preview?78:47);
 for(const v of points){v.x=max(0,v.x);v.y=max(0,v.y)}
 const geo=new T.LatheGeometry(points,preview?60:32);
 const paint=new T.Color(glazes[glaze][1]),rust=new T.Color(0xb67f44),ivory=new T.Color(0xf5e6ce);
 const color=new T.Color(),colors=[];
 for(let i=0;i<geo.attributes.position.count;i++){
  const h=geo.attributes.position.getY(i),x=geo.attributes.position.getX(i);
  const streak=.063*sin(x*46+sin(h*18))+.021*cos(h*344);
  color.copy(paint).lerp(ivory,.088+streak+.24*max(0,h-.43));
  if(h<.026||h>.625||abs(h-.536)<.005)color.lerp(rust,.71);
  colors.push(color.r,color.g,color.b);
 }
 geo.setAttribute('color',new T.Float32BufferAttribute(colors,3));
 return new T.Mesh(geo,new T.MeshStandardMaterial({vertexColors:true,roughness:.24,metalness:.08,side:T.DoubleSide,emissive:paint,emissiveIntensity:.115}));
}
function release(g){
 const materials=new Set(),shapes=new Set();
 g.traverse(o=>{if(o.isMesh){materials.add(o.material);shapes.add(o.geometry)}});
 for(const m of materials){m.map?.dispose();m.dispose()}
 for(const shape of shapes)shape.dispose();
 g.clear();
}
function exhibitions(south){
 // Existing display cases in the east wing of the B building have free
 // centre shelves. The new low plinths line the 1F culture foyer.
 const training=zone(south),culture=zone(south);
 training.name='实训楼 · 陶艺展廊';culture.name='一楼 · 公共文化空间';
 const pots=[zone(training),zone(culture)];
 const timber=new T.MeshStandardMaterial({color:0x86503a});
 const brass=new T.MeshStandardMaterial({color:0xd6a15b});
 const base=new T.MeshStandardMaterial({color:0xe3d5b9});
 for(let i=0;i<3;i++){
  const mount=zone(culture,-181.7+i*2.29,.18,-212.72);
  mesh(mount,new T.BoxGeometry(1.19,.84,.95),timber,0,.42);
  mesh(mount,new T.BoxGeometry(1.23,.041,.99),brass,0,.853);
  mesh(mount,new T.BoxGeometry(1.25,.09,1.01),base,0,.91);
  label(mount,0,.46,-.479,.98,.253,384,96,(c,w,h)=>{
   c.fillStyle='#2b4b46';c.fillRect(0,0,w,h);line(c,'石院陶坊   /   0'+(i+1),w/2,h/2,38,'#f5d7a2','center');
  },PI);
 }
 let shown=[];
 function render(list){
  if(shown.length===list.length&&list.every((it,j)=>it===shown[j]))return;
  shown=list;
  // Clone each pot for the second location, sharing the lathe and nameplate.
  release(pots[0]);pots[1].clear();
  list.forEach(({params,name},i)=>{
   const ceramic=vessel(params);ceramic.name='校陶 · '+name;
   const here=zone(pots[0],127.487+i*4.399,1.231,-410.09);
   here.add(ceramic);
   const plaque=label(here,0,.109,.367,.556,.21,384,144,(c,w,h)=>{
    c.fillStyle='#143333';c.fillRect(0,0,w,h);
    c.strokeStyle='#caac71';c.lineWidth=4;c.strokeRect(7,7,w-14,h-14);
    line(c,glazes[params[3]][0],w/2,42,39,'#e5be7e','center');
    line(c,name,w/2,98,36,'#fffcde','center',330);
   });
   plaque.rotation.x=-.21;
   const there=here.clone();there.rotation.y=PI;there.position.set(-181.7+i*2.29,1.135,-212.72);
   pots[1].add(there);
  });
 }
 return {render,update(pos){
  training.visible=pos.y<4.8&&distance(pos,130,-413)<31;
  culture.visible=pos.y<4.97&&distance(pos,-179,-213)<43;
 },state:()=>({count:shown.length,authors:shown.map(s=>s.name),models:pots.map(g=>g.children.filter(k=>k.children[0].geometry.type==='LatheGeometry').length)})};
}

// Local low-poly animals. A rigid part is a single draw call even when it
// contains several colours, spots, legs or whiskers.
function sculpture(parent,parts){
 const pieces=parts.map(([hue,x,y,z,a,b,c,shape='round',tilt=0])=>{
  const g=shape==='round'?new T.SphereGeometry(1,10,7):new T.ConeGeometry(1,2,shape==='ear'?4:9);
  g.scale(a,b,c);g.rotateZ(tilt);g.translate(x,y,z);
  const color=new T.Color(hue),N=g.attributes.position.count,colors=new Float32Array(N*3);
  for(let i=0;i<N;i++)color.toArray(colors,i*3);
  g.setAttribute('color',new T.BufferAttribute(colors,3));return g;
 });
 const merged=mergeGeometries(pieces);
 for(const piece of pieces)piece.dispose();
 return mesh(parent,merged,new T.MeshStandardMaterial({vertexColors:true,roughness:.67,emissive:0x191812}));
}
function catModel(home,coat){
 const cat=zone(home),body=zone(cat),head=zone(body,0,.355,.211),tail=zone(body,0,.263,-.235);
 const white=0xfff1db,ink=0x2b2629,rose=0xf79590;
 sculpture(body,[[coat,0,.237,0,.138,.132,.279],[white,0,.215,.169,.113,.124,.106]]);
 const feet=[];
 for(const s of [-1,1]){
  const leg=zone(body);
  const parts=[];
  for(const d of [-1,1]){
   parts.push([coat,s*d*.074,.148,d*.157,.046,.122,.052],[white,s*d*.074,.047,d*.157+.015,.045,.044,.069]);
  }
  sculpture(leg,parts);feet.push(leg);
 }
 const face=[[coat,0,0,0,.154,.151,.134],[white,0,-.058,.087,.099,.07,.063],
  [rose,0,-.034,.147,.019,.015,.012],[ink,0,-.064,.146,.007,.018,.005]];
 for(const s of [-1,1]){
  face.push([coat,.104*s,.108,.001,.071,.103,.063,'ear',-.218*s],
   [rose,.105*s,.131,.032,.041,.055,.029,'ear',-.218*s],
   [ink,.062*s,.007,.122,.026,.033,.014],[white,.056*s,.018,.135,.009,.009,.005],
   [white,.034*s,-.06,.109,.051,.035,.041],[0xb4653c,.08*s,.097,.077,.018,.036,.01,'round',-.52*s]);
  for(const d of [-1,1])face.push([white,.118*s,-.053+d*.014,.12,.081,.003,.005,'round',s*d*.13]);
 }
 sculpture(head,face);
 sculpture(tail,[[coat,0,.06,-.056,.037,.09,.061],[coat,0,.158,-.09,.034,.087,.042],[white,0,.24,-.091,.036,.052,.042]]);
 const mark=mesh(body,new T.OctahedronGeometry(.043),new T.MeshBasicMaterial({color:0xff986b}),0,.684,0);
 mark.visible=false;
 const shadow=mesh(cat,new T.CircleGeometry(.25,15),new T.MeshBasicMaterial({color:0x241914,transparent:true,depthWrite:false,opacity:.21}),0,.009,0);
 shadow.scale.y=1.52;shadow.rotation.x=-PI/2;
 return (t,walk,fed)=>{
  head.rotation.y=.22*sin(t*.97);head.rotation.x=fed?-.24+.14*sin(4*t):-.062+.081*sin(1.8*t);
  body.position.y=.008*(1+sin(t*3))+(walk?.021*abs(sin(10*t)):0);
  feet[0].position.z=walk?.078*sin(t*10):0;feet[1].position.z=-feet[0].position.z;
  tail.rotation.z=.72*sin(3.7*t);tail.rotation.x=-.22+.27*cos(2*t);
  mark.visible=fed;mark.position.y=.695+.039*sin(3*t);mark.rotation.y=t;
 };
}
function animals(ctx){
 const {sites,pos}=ctx,step=new T.Vector3();
 const cats=[['s',-101,-213.3,'桂花',0xd57f39],['s',-13.3,502.98,'米粒',0xe3a459],['n',562,-2002,'小满',0x62586a]]
  .map(([site,x,z,name,color])=>{
   const root=zone(sites[site],x,.14,z);
   root.name=name;root.visible=false;
   return {root,site,x,z,name,friend:0,animate:catModel(root,color),ready:false};
  });
 const pond=zone(sites.n,569,.26,-2001.4);pond.name='憩园 · 锦鲤';
 const fish=[];
 for(let i=0;i<6;i++){
  const g=zone(pond),tone=[0xf14f28,0xffb32a,0xdc6b30][i%3];
  sculpture(g,[[0xf6e4b5,0,0,0,.066,.059,.233],[tone,0,.024,.132,.057,.042,.064],
   [tone,.017,.027,-.052,.049,.036,.076],[0x39271d,-.025,.041,.173,.009,.01,.01],
   [0x39271d,.025,.041,.173,.009,.01,.01],[0xffb33e,-.077,.007,.03,.042,.01,.042],[0xffb33e,.077,.007,.03,.042,.01,.042]]);
  const fin=sculpture(g,[[tone,-.032,0,-.032,.05,.016,.08],[tone,.032,0,-.032,.05,.016,.08]]);
  fin.position.z=-.217;fish.push({g,fin});
 }
 let lastFed=null;
 function update(t,dt,site){
  pond.visible=site==='n'&&distance(pos,569,-2001.4)<23;
  if(pond.visible)fish.forEach(({g,fin},i)=>{
   const k=t*(.34+.039*i)+i*2.83;
   g.position.set((1.97+.073*i)*sin(k),.042*sin(2*k),(1.15+.077*i)*cos(k));
   g.rotation.y=Math.atan2(1.49*cos(k),-sin(k));fin.rotation.y=.55*sin(6*t+2*i);
  });
  let nearest=null;
  for(const cat of cats){
   const {root,x,z,animate}=cat,p=root.position;
   const far=distance(pos,p.x,p.z)>31||cat.site!==site;
   if(cat.friend>0){
    cat.friend=max(0,cat.friend-dt);
    if(far||!cat.friend){cat.friend=0;cat.ready=false;p.set(x,.14,z)}
   }
   root.visible=!far&&abs(pos.y-p.y)<6.7;
   if(!root.visible)continue;
   const physics=ctx.physics();
   if(!cat.ready&&physics){p.y=physics.ground(x,z,.65)??.14;cat.ready=true}
   const d=distance(pos,p.x,p.z),dx=pos.x-p.x,dz=pos.z-p.z;
   const walk=cat.friend>0&&d>1.48&&!!physics;
   if(walk){
    step.set(dx,0,dz).multiplyScalar(min(.109,2.84*dt,d-1.46)/d);
    physics.step(p,step);
    p.y=physics.ground(p.x,p.z,p.y+.21)??p.y;
   }
   root.rotation.y=Math.atan2(dx,dz);animate(t,walk,cat.friend>0);
   if(d<2.81&&abs(pos.y-p.y)<.7&&!cat.friend)nearest=cat;
  }
  return nearest;
 }
 return {update,feed(cat){cat.friend=90;lastFed=cat},
  state:()=>lastFed?{name:lastFed.name,seconds:lastFed.friend,pos:lastFed.root.position.toArray()}:null};
}

// Render only while the wheel is open. The tiny preview shares its WebGL
// context between sessions, and reuses the exact profile shown in both halls.
function wheel(){
 const scene=new T.Scene(),camera=new T.PerspectiveCamera(32,1,.01,15);
 camera.position.set(.66,.779,1.243);camera.lookAt(0,.303,0);
 const renderer=new T.WebGLRenderer({alpha:true,antialias:true,powerPreference:'low-power'});
 renderer.setSize(354,354,false);renderer.domElement.ariaLabel='旋转器型预览';
 const light=new T.DirectionalLight(0xfff0d6,2.83),rim=new T.DirectionalLight(0xc2eaff,3.8);
 light.position.set(2,3,2);rim.position.set(-2,2,-3);scene.add(light,rim,new T.HemisphereLight(0xe0f9ff,0xc9b091,1.48));
 const wheel=zone(scene),sample=zone(wheel);
 mesh(wheel,new T.CylinderGeometry(.315,.316,.05,42),new T.MeshStandardMaterial({color:0x8b5338}),0,-.025);
 mesh(wheel,new T.CylinderGeometry(.316,.316,.011,42),new T.MeshStandardMaterial({color:0xd0a151}),0,-.032);
 mesh(wheel,new T.BoxGeometry(.047,.008,.07),new T.MeshStandardMaterial({color:0xfed6a7}),0,.002,.27);
 let raf=0,previous=-100;
 function paint(t){
  if(t-previous>38){wheel.rotation.y=t*.001;renderer.render(scene,camera);previous=t}
  raf=requestAnimationFrame(paint);
 }
 return {open(){ $('kiln09').append(renderer.domElement);paint(performance.now())},
  shape(q){release(sample);sample.add(vessel(q,true));renderer.render(scene,camera)},
  close(){cancelAnimationFrame(raf);release(sample);renderer.domElement.remove()}
 };
}

// Preserve earned 0.7 stamps separately from the six new reading records.
const key='sjzc-pocket-09',legacy='sjzc-recess-07';
function read(key,fallback){
 try{return JSON.parse(localStorage.getItem(key))??fallback}catch{return fallback}
}
const validClay=p=>Array.isArray(p)&&p.length===4&&p.every((n,i)=>Number.isInteger(n)&&n>=0&&n<=(i===3?2:255));
const trimName=x=>Array.from(String(x||'石院同学')).slice(0,12).join('');
export function recess(ctx){
 const {sites,pos,notify,pause,travel}=ctx;
 const stored=read(key,{}),stamps=read(legacy,[]);
 const scores=new Set(Array.isArray(stamps)?stamps.filter(i=>Number.isInteger(i)&&i>=0&&i<7):[]);
 const basket=new Set(),food=snacks.slice(0,3).map((_,i)=>T.MathUtils.clamp(stored.food?.[i]|0,0,9));
 const complete=new Set(works.map((_,i)=>i).filter(i=>stored.complete?.includes?.(i)));
 let master=validClay(stored.master?.params)?{params:stored.master.params,name:trimName(stored.master.name)}:null;
 const peers=[];
 let kitty=!!stored.kitty,buff=0,loan=null,access=-1,halfFloor=-1,pending=null,selected=2;
 let goal=-1,current=-1,spot=-1,action='',nearCat=null,peer=null,preview=null,previewOpen=false;
 let teaOrder=false;
 let show=-1,tipKey='',inventoryKey='',lastLabel='',lastNotice='',lastPeerCheck=-1;
 const folio=()=>complete.size===0?0:complete.has(5)||complete.size>=2?2:1;
 const company=animals(ctx),gallery=exhibitions(sites.s),stage=zone(sites.s,sd.x+13,0,sd.z-18),speak=projection(stage);
 stage.rotation.y=Math.PI/2;
 const marker=zone(sites.s),shelves=works.map((_,i)=>bookMarker(marker,i));
 const pin=zone(ctx.scene),hoop=mesh(pin,new T.TorusGeometry(.145,.023,7,25),new T.MeshBasicMaterial({color:0xffcc75}));
 const ember=mesh(pin,new T.OctahedronGeometry(.084),new T.MeshBasicMaterial({color:0xff793f}));
 pin.visible=false;
 function arrange(){gallery.render((master?[master,...peers]:peers).slice(0,3))}
 arrange();
 function save(){
  try{
   localStorage.setItem(legacy,JSON.stringify([...scores]));
   localStorage.setItem(key,JSON.stringify({food,master,kitty,complete:[...complete]}));
  }catch{
   if(!lastNotice)notify(lastNotice='本次进度保存在当前页面');
  }
 }
 function stamp(i){
  if(i>=0&&i<7)scores.add(i);
  goal=-1;save();
 }
 function resetFloor(){access=halfFloor=-1}
 function ride(level){access=level;halfFloor=-1;stamp(6)}
 // On stairs the half landing sits between the two return flights. Getting
 // there and then walking out at the next full landing authorizes that level.
 function ascend(){
  if(pos.x< -174||pos.x> -163.5||pos.z< -228.2||pos.z> -222.1)return;
  if(pos.x< -170.68){
   halfFloor=height.findIndex((y,i)=>abs(pos.y-(height[i+1]+y)*.5)<.3);
  }else if(halfFloor>=0&&pos.x> -164.95){
   const at=height.findIndex(y=>abs(y-pos.y)<.34);
   if(at===halfFloor||at===halfFloor+1){access=at;halfFloor=-1}
  }
 }
 function assign(i,course){
  loan={index:i,course,collected:false};goal=6;resetFloor();
  notify(works[i][0]+' · 图书馆 '+(i+3)+'F　按 Q 前往');
 }
 function raceStart(){assign(0,0)}
 function collect(){
  const i=loan.index;
  if(access!==i+2){notify('请乘客梯或走楼梯到 '+(i+3)+'F，楼层直达不计入借阅');return}
  loan.collected=true;goal=2;ctx.stage('book');
  notify('已借到《'+works[i][1]+'》 · 前往尚德楼报告厅');
 }
 function present(){
  const {index:i,course}=loan;
  show=i;speak(i);complete.add(i);loan=null;stamp(course);
  notify('讲坛已亮屏 · 获得'+paperNames[folio()]+'　按 P 试飞');
  ctx.stage('talk');
 }
 function feed(i){
  if(!nearCat||!available(i)||i>1)return;
  food[i]--;company.feed(nearCat);kitty=true;save();
  notify(nearCat.name+'跟上来了 · 获得明信片「猫友印章」');nearCat=null;
 }
 function drink(i){
  if(!available(i))return;
  food[i]--;buff=90;save();notify('已享用'+snacks[i][0]+' · 步行和骑行加速 90 秒');
 }
 function give(i){
  if(!peer||pending||!available(i))return;
  pending={target:peer.id,item:i,time:performance.now()};
  if(!ctx.send('gift',[peer.id])){pending=null;notify('暂时没有送出 · 请和同伴靠近再试')}
  else notify('正在递给'+trimName(peer.name));
 }
 const available=i=>food[i]-(pending?.item===i?1:0)>0;
 const meal=()=>[selected,2,0,1].find(available);
 function event(type,data){
  if(type==='reset'){peers.length=0;arrange();pending=peer=null}
  if(type==='clay'){
   const params=data.slice(0,4),name=trimName(data[4]);
   if(!validClay(params))return;
   const old=peers.findIndex(a=>a.name===name);
   if(old>=0)peers.splice(old,1);
   peers.unshift({params,name});peers.splice(2);arrange();
  }
  if(type==='given'&&pending&&pending.target===data[0]){
   const i=pending.item;pending=null;food[i]=max(0,food[i]-1);save();notify('已把'+snacks[i][0]+'送给同伴');
  }
  if(type==='refused'&&pending){pending=null;notify('赠送未完成 · 靠近同伴再试')}
  if(type==='gift'){buff=90;notify(trimName(data[0])+'送来补给 · 一起加速 90 秒')}
 }
 $('travelTools').insertAdjacentHTML('beforeend','<button id="passport" title="课间护照与快速前往">护照<kbd>Q</kbd></button>');
 $('walkUI').insertAdjacentHTML('beforeend',`
 <section id="pocket09" aria-label="校园随身口袋" hidden>
   <div><b>随身口袋</b><span id="boost09"></span></div>
   <section class="slots09">${icons.map((path,i)=>`<button data-slot="${i}"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="${path}"/></svg><span></span><b></b></button>`).join('')}</section>
 </section>
 <button id="activity" class="contextAction" hidden></button>
 <div id="clue07" hidden></div>
 <dialog id="recess" class="actionPanel" aria-label="课间护照">
  <div class="libHead"><div><small id="recessCount"></small><h2 id="recessTitle"></h2></div>
   <button id="closeRecess" aria-label="关闭">×</button></div>
  <div id="recessBody"></div>
 </dialog>`);
 const modal=$('recess'),body=$('recessBody'),trigger=$('activity'),tip=$('clue07'),bag=$('pocket09');
 const slots=[...bag.querySelectorAll('[data-slot]')];
 function closePreview(){
  if(previewOpen){preview.close();previewOpen=false}
 }
 function dialog(title,html){
  closePreview();pause();
  $('recessTitle').textContent=title;
  $('recessCount').textContent='石院课间护照　/　'+scores.size+' 枚印章';
  body.innerHTML=html;
  if(!modal.open)modal.showModal();
 }
 function go(n){
  modal.close();floorGoal=null;goal=n;const [,,x,z,a]=trips[n];travel(x,z,a,n);
 }
 function hint(){
  if(!loan)return '到教学楼讲台领取索书单，乘梯或走楼梯取书，再到尚德楼报告厅开讲。';
  if(loan.collected)return '《'+works[loan.index][1]+'》已借出 · 尚德楼进门右转，走上报告厅讲台。';
  const i=loan.index;
  return '图书馆 '+(i+3)+'F · '+works[i][2]+' · '+(i+8)+' 号架　'+works[i][0];
 }
 let floorGoal=null;
 function guide13(){
   dialog('跟着照片走石院','<p>选择取景点，自动切入第一人称和对应天光。移动即可恢复原视野。传送会结束本轮计时赛。</p><section id="wings12"></section><button class="sub09" id="back13">返回课间护照</button>');
   views13.forEach((v,i)=>{
     const b=document.createElement('button');
     b.dataset.view13=v.id;
     const source=v.source??(['hall','n-wing'].includes(v.id)?'俯视影像 · 立面推定':i<2?'校方照片 · 层位推定':i===2?'校方照片 · 内装推定':i<6?'现场照片 · 南门外':'校园实景 · 近似视角');
     b.innerHTML='<b>'+String(i+1).padStart(2,'0')+'</b><span>'+v.title+'<small>'+source+'</small></span><i>'+(v.light==='night'?'星夜':'晴昼')+' ›</i>';
     b.onclick=()=>{modal.close();goal=-1;floorGoal=null;ctx.viewpoint(v)};
     $('wings12').appendChild(b);
   });
   $('back13').onclick=book;
 }
 function guide12(){
   dialog('按楼找教室','<p>选一栋楼到门口，跟随指引步行上楼。楼层为游戏开放范围，室内布局含推定。</p><section id="wings12"></section><button class="sub09" id="back12">返回课间护照</button>');
   entrances12($('wings12'),(key,x,z,a)=>{
     modal.close();goal=-1;floorGoal=key;travel(x,z,a,12);
   });
   $('back12').onclick=book;
 }
 function book(){
  dialog('下课铃响了',`<p>${hint()}</p><button id="levels12" type="button">楼层导览　·　${entryCount} 处入口与上楼路线　›</button><button id="views13" type="button">实景取景　·　${views13.length} 处固定视角　›</button><section id="tripList"></section>
   <div class="index09"><span>开讲　${complete.size} / 6</span><span>${paperNames[folio()]}</span><span>${kitty?'已盖猫友印章':'带零食去找猫'}</span></div>
   ${scores.size===7?'<div class="medal07">✦ 石院漫游家 ✦</div>':''}`);
  $('levels12').onclick=guide12;
  $('views13').onclick=guide13;
  trips.forEach(([name,task],n)=>{
   const el=document.createElement('button');el.dataset.trip=n;
   const next=loan?(loan.collected?2:6):-1;
   const label=next===n?(n===6?'乘梯取书':'上台开讲'):task;
   el.innerHTML='<b>'+(scores.has(n)?'✓':n<7?'0'+(n+1):['北','寝','餐','食','体','讲','阅','饮','站','门','驿','知','槐','南','湘','漓','泉','政','庭','廊','美'][n-7]||name[0])+'</b><span>'+name+'<small>'+label+'</small></span>';
   el.classList.toggle('earned',scores.has(n));el.classList.toggle('next09',next===n);
   el.onclick=()=>go(n);$('tripList').appendChild(el);
  });
 }
 function pocket(i){
  if(i===3){
   const title=loan?'《'+works[loan.index][1]+'》':'寻书开讲';
   dialog(title,`<p>${hint()}</p><p>${loan&&!loan.collected?'乘梯到站后，向东找到南北长廊，向南走进阅览区。书架有金色标记。楼层直达不会解锁借阅。':'第二次开讲不同的主题，或完成地方文献课题，可获得星夜荧光纸。'}</p>
    <button class="main07" id="goal09">${loan?(loan.collected?'去尚德楼':'前往南图'):'查看课间护照'}</button>
    ${loan?'<button class="sub09" id="cancel09">归还并放弃当前书单</button>':''}`);
   $('goal09').onclick=()=>loan?go(loan.collected?2:6):book();
   if(loan)$('cancel09').onclick=()=>{loan=null;goal=-1;resetFloor();modal.close();notify('书单已退回')};
  }else if(!available(i)){
   dialog(snacks[i][0],'<p>到好想来拿取薯片、火腿肠或冰镇饮料，再到进门右侧的收银台结账。</p><button class="main07" id="buy09">前往好想来</button>');
   $('buy09').onclick=()=>go(5);
  }else{
   selected=i;
   dialog(snacks[i][0]+' × '+food[i],`<p>享用后提升步行与骑行速度 90 秒。靠近同伴按 E 赠送加速。再次享用会刷新计时。</p>
    ${i===2?'':'<p>也可以去南图台阶边、好想来门口或憩园找校猫。</p>'}
    <button class="main07" id="use09">${i===2?'喝一罐':'吃一份'} · 加速 90 秒</button>
    ${nearCat&&i<2?'<button class="sub09" id="feed09">喂给'+nearCat.name+'</button>':''}
    ${peer&&!pending?'<button class="sub09" id="give09"></button>':''}`);
   $('use09').onclick=()=>{modal.close();drink(i)};
   if($('feed09'))$('feed09').onclick=()=>{modal.close();feed(i)};
   if($('give09')){
    $('give09').textContent='送给'+trimName(peer.name);
    $('give09').onclick=()=>{modal.close();give(i)};
   }
  }
 }
 slots.forEach((el,i)=>el.onclick=()=>pocket(i));
 function inventory(){
  const q=food.join(',')+'/'+Math.ceil(buff)+'/'+(loan?.index??-1)+'/'+loan?.collected+'/'+folio()+'/'+pending?.item;
  if(q===inventoryKey)return;
  inventoryKey=q;
  $('boost09').textContent=buff?'加速 '+Math.ceil(buff)+'s':'';
  slots.forEach((btn,i)=>{
   const title=i===3?(loan?loan.collected?'馆藏书':'索书单':paperNames[folio()]):snacks[i][0];
   const count=i===3?(loan?loan.collected?'✓':(loan.index+3)+'F':''):food[i];
   btn.classList.toggle('full',i===3?!!loan||folio()>0:available(i));
   btn.children[1].textContent=title==='冰镇饮料'?'冰饮':title==='星夜荧光纸'?'荧光纸':title;
   btn.children[2].textContent=count;btn.title=btn.ariaLabel=title+(count!==''?'　'+count:'');
  });
 }
 function craft(){
  const p=master?.params.slice()??[102,154,86,1];
  dialog('陶瓷设计 · 拉坯烧制',`<div class="kilnLayout09"><div id="kiln09"></div><div class="knobs09">
   ${['圈足','器腹','瓶口'].map((s,i)=>`<label>${s}<input type="range" min="0" max="255" data-curve="${i}" value="${p[i]}"><output>${p[i]}</output></label>`).join('')}
   <div id="glazes09">${glazes.map(([s,,color],i)=>`<button data-glaze="${i}" style="--glaze:${color}">${s}</button>`).join('')}</div>
   <button id="fire09" class="main07">落款烧制</button>
   </div></div><p>作品署名后会陈列在实训楼东侧展廊与南图一楼公共文化空间。再次烧制可换展。</p>`);
  preview??=wheel();previewOpen=true;preview.open();
  const glazeButtons=[...body.querySelectorAll('[data-glaze]')];
  function refresh(){
   preview.shape(p);
   glazeButtons.forEach((b,i)=>b.setAttribute('aria-pressed',String(i===p[3])));
  }
  body.querySelectorAll('[data-curve]').forEach((slider,i)=>slider.oninput=()=>{
   p[i]=+slider.value;slider.nextElementSibling.value=p[i];refresh();
  });
  glazeButtons.forEach((b,i)=>b.onclick=()=>{p[3]=i;refresh()});
  refresh();
  $('fire09').onclick=()=>{
   master={params:p.slice(),name:trimName(ctx.name())};stamp(3);arrange();ctx.send('clay',p.slice());
   modal.close();notify(glazes[p[3]][0]+'已出窑 · 进门右转看署名作品');
  };
 }
 $('passport').onclick=book;$('closeRecess').onclick=()=>modal.close();
 modal.onclose=()=>{closePreview();$('passport').blur()};

 function act(){
  if(trigger.hidden||modal.open||!action)return false;
  if(action==='loan'){
   if(loan)pocket(3);
   else{
    const options=courses[current];
    assign(options.find(i=>!complete.has(i))??options[0],current);
   }
  }else if(action==='speak')present();
  else if(action==='borrow')collect();
  else if(action==='clay')craft();
  else if(action==='gate'){stamp(4);notify('南门印章 · 出校向右看好想来的转角红招牌')}
  else if(action==='order14'){
   if(food[2]>=9){notify('冰饮格已满，先享用或分享一杯');return true}
   teaOrder=true;notify('已点一杯鲜柠檬水 · 沿柜台到右侧取茶');
  }else if(action==='take14'){
   if(!teaOrder||food[2]>=9){notify('冰饮格已满，请先享用或分享');return true}
   teaOrder=false;food[2]++;save();notify('鲜柠檬水已装入冰饮格 · 可享用或赠送同伴');
  }
  else if(action==='basket'){basket.add(spot);notify('篮里有'+basket.size+'件 · 还可以继续逛或去收银台')}
  else if(action==='pay'){
   if(!basket.size){notify('先到货架取一件零食');return true}
   const got=[];
   for(const i of basket){
    if(food[i]>=9)continue;
    food[i]++;got.push(i);basket.delete(i);
   }
   if(!got.length){notify('口袋里同类补给最多 9 份 · 请先享用或分享');return true}
   stamp(5);notify(got.map(i=>snacks[i][0]).join('、')+'已放进口袋');
   if(got.includes(2))ctx.stage('drink');
  }else if(action==='feed'){
   const snack=[selected,1,0].find(i=>i<2&&available(i));
   if(snack!==undefined)feed(snack);else notify('米粒和朋友喜欢小零食 · 到好想来补给');
  }else if(action==='gift')give(meal());
  else return false;
  trigger.hidden=true;action='';inventory();return true;
 }
 trigger.onclick=()=>{act();trigger.blur()};
 function update(visible,t,dt=0){
  if(pending&&performance.now()-pending.time>3000){pending=null;notify('未收到赠送确认，物品已保留')}
  const site=ctx.site(),south=site==='s';
  const running=ctx.active();
  buff=max(0,buff-dt);
  gallery.update(pos);
  stage.visible=south&&show>=0&&running&&pos.y<9.1&&distance(pos,stage.position.x,stage.position.z)<41;
  marker.visible=running&&distance(pos,-161,-194)<42;
  if(marker.visible)shelves.forEach(({pin,book},i)=>{
   pin.visible=abs(pos.y-height[i+2])<3.9;
   book.visible=!(loan?.collected&&loan.index===i);
  });
  if(running)nearCat=company.update(t,dt,site);
  if(south&&loan&&!loan.collected)ascend();
  if(!modal.open&&visible&&(t<lastPeerCheck||t-lastPeerCheck>.115||lastPeerCheck<0)){
   lastPeerCheck=t;
   let best=3.5;peer=null;
   if(meal()!==undefined)for(const p of ctx.people()){
    const d=hypot(p.x-pos.x,p.y-pos.y,p.z-pos.z);
    if(d<best){best=d;peer=p}
   }
  }
  current=spot=-1;action='';pin.visible=false;
  bag.hidden=!visible;
  if(!visible){trigger.hidden=tip.hidden=true;return}
  inventory();
  let tx,tz,py=pos.y+1.38,label='',note='';
  if(south&&pos.y<2.1){
   let index=-1;
   for(let i=0;i<6;i++){
    const [,,,,,x,z]=trips[i],d=distance(pos,x,z);
    if(d<(i===2?42:27)){index=i;tx=x;tz=z}
    if(i<5&&d<(i===2?3.7:i===3?2.88:2.4)){
     current=i;
     if(i<3){
      if(i===2&&loan?.collected){action='speak';label='开讲 · '+works[loan.index][1]}
      else{action='loan';label=loan?'查看索书单':'领索书单'}
     }else if(i===3){action='clay';label='陶艺烧制'}
     else{action='gate';label='南门盖章'}
    }
   }
   if(pos.x>200&&pos.x<214&&pos.z>490.96&&pos.z<500.79){
    tx=teaOrder?209.58:204.42;tz=495.91;
    note=teaOrder?'鲜柠檬水 · 到右侧取茶':'蜜雪冰城 · 到左侧屏幕点单';
    if(distance(pos,tx,tz)<1.85&&pos.z>495.28){
      action=teaOrder?'take14':'order14';label=teaOrder?'取茶 · 装入冰饮格':'点单 · 鲜柠檬水';
    }
   }else if(shop(pos)){
    const remaining=snacks.findIndex((_,i)=>!basket.has(i));
    [,tx,tz]=snacks[remaining];
    note=snacks.slice(0,3).map(([s],i)=>(basket.has(i)?'✓ ':'○ ')+s).join('　');
    note+=basket.size?'　右侧收银台结账':'';
    let best=1.82;
    snacks.forEach(([,x,z],i)=>{
     const d=distance(pos,x,z);
     if(d<best&&!basket.has(i)){best=d;spot=i;current=5}
    });
    if(spot>=0){action=spot===3?'pay':'basket';label=spot===3?'结账 · '+basket.size+' 件':'拿取'+snacks[spot][0]}
   }else if(index===0||index===1){
    const crossing=index===0?-317.25:-127.75;
    if(pos.x<114.01){tx=112;tz=crossing;note='沿中央走廊到底，进东侧教室'}
    else note=loan?hint():'走近讲台按 E 领取索书单';
   }else if(index===2){
    if(pos.z>sd.z-4.8){tz=sd.z-(pos.x>sd.x+14.68?-6:5);tx=sd.x+11.28;note='进门向右 · 穿过侧门到学术报告厅'}
    else note=loan?.collected?'把馆藏书带到舞台左侧讲台':loan?hint():show>=0?'讲坛开演中 · 还可以再领一本书':'舞台左侧讲台 · 领取索书单';
   }else if(index===3)note='正前方拉坯 · 进门右转可到作品展廊';
   else if(index===5)note='红色招牌下方是入口';
   else if(goal>=0&&goal<6){
    const [name,,,,,x,z]=trips[goal];const d=distance(pos,x,z);
    if(d<66)note=name+'　'+Math.round(d)+' m';
   }
  }
  if(south&&loan&&!loan.collected&&distance(pos,-159,-216)<68){
   const i=loan.index,here=abs(pos.y-height[i+2])<.68;
   note=hint();
   if(here){
    if(access!==i+2)note='请先乘梯或走楼梯到 '+(i+3)+'F · 直达不能解锁借阅';
    else if(pos.x< -160.76&&pos.z< -203.7)note='出轿厢右转 · 向东走至南北长廊';
    else if(pos.z< -203.7)note='沿长廊向南 · '+(i+8)+' 号书架在右手边';
    tx=pos.z< -204?-157.42:-160.8;tz=pos.x< -160.76&&pos.z< -203.7?-210.42:works[i][4];
    if(distance(pos,-160.98,works[i][4])<2.4){
     current=6;label='借阅 · '+works[i][1];action='borrow';tx=undefined;
    }
   }else if(abs(pos.y-5.3)<.66&&pos.x< -142){
    tx=-165.62;tz=-210.46;
   }
  }else if(south&&goal===6&&distance(pos,-126,-217)<48){
   note='图书馆 · 穿过门厅，在中庭左侧乘梯';
  }
  if(!action&&peer&&!pending&&meal()!==undefined){
   action='gift';label='送给'+trimName(peer.name)+' · '+snacks[meal()][0];
  }
  if(!action&&nearCat&&(available(0)||available(1))){
   action='feed';label='投喂'+nearCat.name;
  }
  if(nearCat&&!action&&!note)note=nearCat.name+'在看你 · 有小零食吗？';
  if(south&&!note&&pos.x>108&&pos.x<278&&pos.z>345&&pos.z<465){
   const center=356+46*Math.round((pos.z-356)/46);
   const dx=pos.x-(pos.x<193?147:239);
   if(center<=448&&Math.abs(dx)<39&&Math.abs(pos.z-center)<10){
    const floor=Math.max(1,Math.min(6,Math.round((pos.y-.168)/3.23)+1));
    const room=Math.abs(dx)>2.4&&Math.abs(dx)<6.72&&Math.abs(pos.z-center)>1.42;
    note='公寓 '+floor+'F · '+(room?(dx<0?'六人间':'七人间')+'　示范寝室':'进门向左六人间，向右七人间 · 中央楼梯');
   }else if(goal===8)note='向北进入学生公寓，沿中央楼梯上楼';
  }
  if(!action){
   const way=wayfinding12(pos,floorGoal);
   if(way&&!(south&&pos.x>200&&pos.x<214&&pos.z>490.96&&pos.z<500.79)){note=way;tx=tz=null}
  }
  if(loan&&!note)note=hint();
  if(tx!=null){
   pin.visible=true;pin.position.set(tx,py+.093*sin(t*2.8),tz);
   hoop.rotation.y=t*1.3;ember.rotation.y=t*2;
  }
  tip.hidden=!note;if(note&&tipKey!==note){tip.textContent=note;tipKey=note}
  trigger.hidden=!label;
  if(label&&lastLabel!==label){
   lastLabel=label;const k=document.createElement('kbd');k.textContent='E';
   trigger.replaceChildren(label+' ',k);
  }
 }
 return {book,update,act,event,ride,resetFloor,raceStart,buff:()=>buff,paper:folio,catStamp:()=>kitty,
  get open(){return modal.open},
  state:()=>({current,spot,action,teaOrder,basket:[...basket],scores:[...scores],food:[...food],buff,kitty,paper:folio(),loan,access,
   show,screen:stage.visible,master,exhibits:gallery.state(),cat:company.state(),pending:!!pending})};
}
