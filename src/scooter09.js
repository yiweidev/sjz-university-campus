import * as T from 'three';
import {mergeGeometries} from 'three/addons/utils/BufferGeometryUtils.js';
import {RoundedBoxGeometry} from 'three/addons/geometries/RoundedBoxGeometry.js';

// Right-handed rider frame. Share one mesh kit with the parked vehicles and
// remote players, in the mint, cream, graphite palette of scooters08.py.
const rubber=0x222930,metal=0xa6b7b7,mint=0x82c7bb,seat=0x423833,white=0xfff1ce;
const enamel=new T.MeshStandardMaterial({vertexColors:true,roughness:.4,metalness:.13});
function batch(draw){
 const parts=[];
 function add(g,color,x,y,z,rx=0,ry=0,rz=0){
  if(g.index)g=g.toNonIndexed();
  g.deleteAttribute('uv');
  const c=new T.Color(color),n=g.attributes.position.count,colors=new Float32Array(n*3);
  for(let i=0;i<n;i++)c.toArray(colors,3*i);
  g.setAttribute('color',new T.BufferAttribute(colors,3));
  parts.push(g.rotateX(rx).rotateY(ry).rotateZ(rz).translate(x,y,z));
 }
 const box=(c,x,y,z,w,h,d,r=0,rx=0)=>add(r?new RoundedBoxGeometry(w,h,d,1,r):new T.BoxGeometry(w,h,d),c,x,y,z,rx);
 const rod=(c,x,y,z,r,h,rx=0,rz=0)=>add(new T.CylinderGeometry(r,r,h,12),c,x,y,z,rx,0,rz);
 draw(box,rod,add);
 const g=mergeGeometries(parts);
 parts.forEach(value=>value.dispose());
 return g;
}
let kit;
function makeKit(){
 const body=batch((b,r)=>{
   b(mint,0,.254,-.086,.394,.16,.98,.062);
   b(rubber,0,.341,-.18,.39,.025,.6,.01);
   b(mint,0,.55,.363,.354,.461,.684,.082);
   b(white,0,.613,.396,.367,.073,.654,.028);
   b(seat,0,.818,.225,.317,.131,.48,.062);
   b(seat,0,.738,.676,.30,.088,.392,.043);
   b(metal,0,.671,.703,.301,.022,.43);
   b(0xc93b2e,0,.607,.767,.245,.082,.075,.031);
   b(0x2a6190,0,.493,.806,.208,.112,.016);
   for(const s of [-1,1]){
    b(metal,s*.116,.287,.476,.048,.079,.397,.015);
    b(rubber,s*.177,.334,.551,.133,.03,.106);
    b(metal,s*.177,.791,.815,.019,.191,.022);
    b(rubber,s*.182,.897,.82,.032,.028,.169);
    b(rubber,s*.126,.343,-.139,.044,.017,.413);
   }
 });
 const steer=batch((b,r)=>{
   r(metal,0,.823,.053,.031,.71,.12);
   for(const s of [-1,1]){
    r(metal,s*.067,.445,.021,.023,.43,.148);
    r(rubber,s*.284,1.119,.126,.024,.139,0,Math.PI/2);
    r(rubber,s*.224,1.223,.058,.009,.196,.048,-s*.21);
    b(metal,s*.25,1.32,.055,.107,.067,.031,.014);
    b(0xf19a4d,s*.139,.955,-.066,.037,.051,.037,.014);
   }
   b(mint,0,.682,.054,.303,.612,.159,.063,.256);
   b(mint,0,1.074,.092,.385,.131,.188,.062);
   r(rubber,0,1.12,.126,.018,.606,0,Math.PI/2);
   b(0x18343a,0,1.144,.134,.178,.028,.07,.012);
   b(0x5be5dc,0,1.16,.134,.112,.003,.032);
   b(white,0,.52,-.009,.167,.058,.43,.025);
   b(rubber,0,.798,-.163,.354,.033,.234);
   for(let i=0;i<4;i++){
    for(const s of [-1,1]){
     b(rubber,s*.174,.822+i*.041,-.163,.013,.016,.234);
     b(rubber,0,.822+i*.041,-.273+s*.004,.354,.014,.012);
     b(rubber,s*.17,.882,-.266,.016,.186,.016);
    }
   }
 });
 const wheel=batch((b,r,add)=>{
   add(new T.TorusGeometry(.201,.047,8,26),rubber,0,0,0,0,Math.PI/2);
   r(metal,0,0,0,.158,.05,0,Math.PI/2);
   r(rubber,0,0,0,.135,.061,0,Math.PI/2);
   r(metal,0,0,0,.062,.086,0,Math.PI/2);
   for(let i=0;i<4;i++)b(metal,0,0,0,.072,.277,.014,0,Math.PI*i/4);
 });
 return {body,steer,wheel,lens:new T.CylinderGeometry(.063,.062,.053,20).rotateX(Math.PI/2)};
}
export function moped(root){
 kit??=makeKit();
 const shell=new T.Group(),fork=new T.Group();
 function mesh(parent,g,m=enamel){
  const ob=new T.Mesh(g,m);ob.castShadow=ob.receiveShadow=true;parent.add(ob);return ob;
 }
 root.add(shell);shell.add(fork);
 fork.position.z=-.55;
 mesh(shell,kit.body);mesh(fork,kit.steer);
 const front=mesh(fork,kit.wheel),rear=mesh(shell,kit.wheel);
 front.position.y=rear.position.y=.249;rear.position.z=.55;
 const lens=mesh(fork,kit.lens,new T.MeshStandardMaterial({color:white,emissive:white}));
 lens.position.set(0,1.074,-.021);
 return {shell,set(turn,roll,lit){
   fork.rotation.y=turn;
   front.rotation.x=rear.rotation.x=roll;
   lens.material.emissiveIntensity=lit?2.4:.08;
 }};
}

export const stands=[[-5.13,505.36],[-32.92,385.13]];
export function stations(ctx){
 const group=new T.Group();
 ctx.sites.s.add(group);
 // Place the shelter beside the aisle, not on top of the parking transfer.
 const shelter=new T.Mesh(batch((b,r)=>{
   for(const x of [-31.32,-26.62])for(const z of [384.3,386.37])r(0x35595d,x,1.4,z,.053,2.63);
   b(0x296361,-28.97,2.752,385.32,5.28,.109,2.83,.036,-.042);
   b(white,-28.97,2.66,386.71,5.15,.058,.07);
   for(let i=0;i<9;i++)b(metal,-31.42+.61*i,2.82,385.32,.03,.029,2.78,0,-.042);
   b(0x365954,-29,1.047,384.31,4.7,.061,.062);
   for(let i=0;i<4;i++)b(white,-30.8+i*1.15,1.051,384.31,.144,.195,.096);
 }),enamel);
 shelter.castShadow=shelter.receiveShadow=true;group.add(shelter);
 for(let j=0;j<4;j++){
   const parked=moped(group);parked.shell.position.set(-30.76+j*1.143,.121,385.31);
   parked.shell.rotation.y=Math.PI-.23;parked.set(-.14,0,false);
 }
 const signs=[];
 for(let j=0;j<2;j++){
   const c=document.createElement('canvas');c.width=512;c.height=204;
   const g=c.getContext('2d');g.fillStyle='#0d4949';g.fillRect(0,0,512,204);
   g.fillStyle='#ffe5a6';g.font='bold 62px "Microsoft YaHei"';g.fillText(j?'充电车棚':'骑行驿站',32,84);
   g.fillStyle='#f1f8ea';g.font='39px "Microsoft YaHei"';g.fillText(j?'满电出发':'扫码骑行',34,158);
   // Fictional, offline station mark. Never visits an external URL.
   g.fillRect(323,23,158,158);g.fillStyle='#10312f';
   for(let i=0;i<17;i++)for(let k=0;k<17;k++){
     const u=(i+6)%17,v=(k+6)%17;
     if(i<6&&k<6||i>=11&&k<6||i<6&&k>=11){
       if(![0,5].includes(u%6)&&![0,5].includes(v%6)&&((i%11===1||k%11===1)||(i%11===4||k%11===4)))continue;
     }else if(Math.sin(i*37+k*7.2)<0)continue;
     g.fillRect(334+i*8,34+k*8,8,8);
   }
   const map=new T.CanvasTexture(c);map.colorSpace=T.SRGBColorSpace;
   const plaque=new T.Mesh(new T.BoxGeometry(j?2.86:1.22,j?1.14:.486,.073),new T.MeshBasicMaterial({map}));
   plaque.position.set(j?-29.03:-3.43,j?2.02:1.61,j?386.498:504.65);
   group.add(plaque);signs.push(plaque);
   if(!j)group.add(new T.Mesh(batch((b)=>b(metal,-3.43,.895,504.615,.059,1.512,.06)),enamel));
 }
 // A single local, shadowless cone. Leave it attached to keep shader variants stable.
 const beam=new T.SpotLight(0xffedc6,0,26,.446,.43,1.48);
 beam.castShadow=false;ctx.scene.add(beam,beam.target);
 return {beam,tick(s){
   const south=ctx.site()==='s',p=ctx.pos;
   group.visible=south&&Math.abs(p.x)<150&&p.z>240;
   const [x,z]=stands[1],charge=south&&Math.hypot(x-p.x,z-p.z)<5.4;
   const shop=south&&Math.hypot(p.x+4.9,p.z-504.52)<4.4;
   const lit=s.active&&s.electric&&s.lit;
   beam.intensity=lit?82:0;
   if(lit){
    const dx=-Math.sin(s.angle),dz=-Math.cos(s.angle);
    beam.position.set(p.x+.82*dx,p.y+1.09,p.z+.82*dz);
    beam.target.position.set(p.x+8.2*dx,p.y-.59,p.z+8.2*dz);
    beam.target.updateMatrixWorld();
   }
   return charge?2:shop?1:0;
 }};
}
