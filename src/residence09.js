import * as T from 'three';
import {mergeGeometries} from 'three/addons/utils/BufferGeometryUtils.js';
import {RoundedBoxGeometry} from 'three/addons/geometries/RoundedBoxGeometry.js';

const veneer=0xdcb083,sage=0x44675f,cream=0xf7eed7,steel=0xb9c8c6;
const palette=[0x415979,0x678a8a,0xc4836c,0x60465b,0x789b74,0xd5a04b];
const paint=new T.MeshStandardMaterial({vertexColors:true,roughness:.7});
const finished=new WeakSet();
export function residenceFinish(m,dark){
 if(finished.has(m)||!m.name.startsWith('SJ_res'))return;
 finished.add(m);
 const type=m.name.slice(6);
 if(type==='light'){m.emissive.setHex(0xffedc5);m.emissiveIntensity=1.85;return}
 m.customProgramCacheKey=()=> 'dorm09'+type;
 m.onBeforeCompile=sh=>{
   sh.uniforms.night09=dark;
   sh.vertexShader='varying vec3 house;\n'+sh.vertexShader.replace('#include <project_vertex>','house=(modelMatrix*vec4(transformed,1.)).xyz;\n#include <project_vertex>');
   sh.fragmentShader='uniform float night09; varying vec3 house;\n'+sh.fragmentShader.replace('#include <emissivemap_fragment>',`#include <emissivemap_fragment>
   {
    vec3 p=house;
    float h=mod(p.y-.156,3.23);
    ${type==='glass'?`
     float k=fract(sin(dot(floor(vec2(p.x/4.52,p.y/3.23)),vec2(12.1,63.9)))*1363.);
     totalEmissiveRadiance+=mix(vec3(.09,.14,.19)*(.35+k),vec3(.87,.52,.31)*smoothstep(.4,.52,k),night09);`
    :type==='brick'?`
     vec2 uv=vec2(p.z+p.x,p.y)/vec2(.264,.084);
     float fade=1.-smoothstep(.38,1.56,max(fwidth(uv.x),fwidth(uv.y)));
     uv.x+=.5*mod(floor(uv.y),2.);
     vec2 seam=abs(fract(uv+.5)-.5);
     diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.47,.31,.25),fade*.38*(1.-smoothstep(.008,.057,min(seam.x*3.,seam.y))));`
    :`float lamp=.26+.23*exp(-.52*pow(abs(mod(p.x+1.2,4.52)-2.26),2.));
     diffuseColor.rgb*=.82+.18*smoothstep(.04,.58,h);
     ${type==='floor'?`
      vec2 uv=p.xz/.607,seam=abs(fract(uv+.5)-.5);
      vec2 edge=smoothstep(vec2(.001),vec2(.005)+fwidth(uv),seam);
      diffuseColor.rgb*=.83+.17*edge.x*edge.y;`:''}
     totalEmissiveRadiance+=diffuseColor.rgb*lamp*vec3(1.,.94,.86);`}
   }`);
 };
}
function bedroom(seven){
 const parts=[];
 function ob(g,c,x,y,z,rz=0){
  if(g.index)g=g.toNonIndexed();
  g.deleteAttribute('uv');
  const rgb=new T.Color(c),data=new Float32Array(g.attributes.position.count*3);
  for(let i=0;i<data.length;i+=3)rgb.toArray(data,i);
  g.setAttribute('color',new T.BufferAttribute(data,3));
  parts.push(g.rotateZ(rz).translate(x,y,z));
 }
 function box(c,x,y,z,w,h,d,r=0){
  ob(r?new RoundedBoxGeometry(w,h,d,1,r):new T.BoxGeometry(w,h,d),c,x,y,z);
 }
 function cylinder(c,x,y,z,r,h){ob(new T.CylinderGeometry(r,r,h,10),c,x,y,z)}
 function books(x,y,z,num,dir){
  for(let i=0;i<num;i++){
   const h=.196+.088*(i%3)/3;
   box(palette[(i+dir+2)%6],x,y+h/2,z+i*.047,.168,h,.039);
   box(cream,x-dir*.086,y+h*.34,z+i*.047,.006,.014,.036);
  }
 }
 for(const s of [-1,1]){
  for(let i=0;i<2;i++){
   const v=2.84+i*2.176,loft=s===1&&!i;
   if(loft&&!seven){
     box(veneer,1.977,1.571,v,.205,1.488,1.964);
     for(let j=0;j<3;j++){
      box(cream,1.91,1.019+.416*j,v,.358,.038,1.973);
      books(1.81,1.038+.416*j,v-.794,9,1);
     }
   }
   if(!loft||seven){
    for(const k of [-1,1]){
     box(sage,s*2.068,1.026,v+k*.991,.046,2.052,.041);
     for(let j=0;j<3;j++)box(sage,s*1.598,1.742+j*.14,v+k*.989,.927,.026,.021);
    }
    for(let j=0;j<5;j++)box(sage,s*1.105,.317+j*.285,v+.768,.031,.029,.371);
    for(const k of [.578,.973])box(sage,s*1.105,.911,v+k,.032,1.72,.032);
    for(const k of [1.659,1.928])box(sage,s*1.108,k,v-.224,.026,.039,1.476);
    for(let j=0;j<5;j++)box(sage,s*1.108,1.812,v-.943+j*.351,.028,.261,.026);
   }
   for(let n=loft?1:0;n<((!loft||seven)?2:1);n++){
    const y=n?1.734:.472,accent=palette[(i*2+n+(s+1)*2+Number(seven))%6];
    box(steel,s*1.606,y-.139,v,.975,.043,2.05);
    box(cream,s*1.621,y+.048,v-.736,.648,.095,.343,.046);
    box(accent,s*1.622,y+.047,v+.21,.865,.088,1.302,.042);
    box(cream,s*1.622,y+.089,v-.334,.866,.019,.099,.007);
    for(let j=0;j<4;j++)box(cream,s*1.622,y+.093,v+.494+j*.064,.844,.007,.016);
    if(!n)box(0x576d7b,s*1.698,.152,v-.303,.645,.29,.73,.045);
   }
  }
  for(let j=0;j<2;j++){
   const v=6.611+.893*j;
   box(steel,s*1.257,.455,v,.38,.076,.372,.026);
   for(const a of [-1,1])for(const b of [-1,1])box(sage,s*1.257+a*.136,.219,v+b*.134,.03,.438,.032);
   box(sage,s*1.092,.625,v,.035,.392,.357);
   box(cream,s*1.746,.793,v,.25,.018,.208);
   box(palette[j+2],s*1.718,.809,v+.032,.224,.016,.17);
   books(s*1.988,.785,v-.36,7,s);
   cylinder(0x467771,s*1.699,.846,v+.231,.039,.131);
   cylinder(steel,s*1.746,.987,v-.283,.014,.403);
   cylinder(cream,s*1.746,1.193,v-.283,.098,.094);
  }
  for(let i=0;i<7;i++)box(i%2?0x748fa5:0x819db0,s*(1.47+i*.084),1.765,8.144-(i%2)*.057,.085,1.79,.068);
  box(sage,s*1.992,.732,3.908,.26,1.41,.082);
 }
 box(cream,0,2.614,7.736,.948,.283,.245,.039);
 box(0x495450,0,2.518,7.608,.784,.042,.022);
 for(let i=0;i<8;i++)box(0xbcc9cb,0,2.547+i*.019,7.608,.843,.008,.012);
 // Shared study alcove. The two stool backs stay clear of the centre aisle.
 for(const z of [2.43,3.27]){
  box(0x597b74,1.207,.419,z,.347,.091,.398,.029);
  for(const k of [-1,1])box(steel,1.207,.208,z+k*.151,.213,.407,.035);
  books(1.934,.799,z-.368,6,1);
  box(0xe3dbb8,1.581,.811,z,.358,.017,.245);
 }
 const g=mergeGeometries(parts);parts.forEach(p=>p.dispose());return g;
}
export function residenceDetails(site){
 let cache;
 const detail=new T.Group();site.add(detail);detail.visible=false;
 return pos=>{
   if(!pos){detail.visible=false;return}
   const x=pos.x<193?147:239,z=356+46*Math.round((pos.z-356)/46);
   const level=Math.round((pos.y-.168)/3.23);
   detail.visible=level>=0&&level<6&&z>=356&&z<=448&&Math.abs(pos.x-x)<19&&Math.abs(pos.z-z)<14;
   if(!detail.visible)return;
   if(!cache){
    cache=[bedroom(false),bedroom(true)];
    const tint=paint.clone();tint.emissive.setHex(0x292620);
    for(const side of [-1,1])for(const wing of [-1,1]){
     const m=new T.Mesh(cache[Number(wing>0)],tint);
     m.position.x=4.57*wing;m.scale.z=side;
     m.receiveShadow=true;detail.add(m);
    }
   }
   detail.position.set(x,.168+level*3.23,z);
 };
}
