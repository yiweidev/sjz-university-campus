import * as T from 'three';
import {mergeGeometries} from 'three/addons/utils/BufferGeometryUtils.js';

// Coordinates are in metres, north is -Z. Only affect the new entrance materials.
const finishes=new WeakSet();
const ground=`
 vec2 p=gateP.xz;
 vec2 pixel=fwidth(p);
 float coarse=random08(floor(p*3.1));
 float grit=(random08(floor(p*134.))-.5)*(1.-smoothstep(.005,.028,max(pixel.x,pixel.y)));
 float glow=exp(-length((p-vec2(-11.3,501.1))*vec2(.22,.58)))+
            exp(-length(p-vec2(5.72,494.1))*.41)+.65*exp(-length(p-vec2(17.9,491.7))*.52);
 totalEmissiveRadiance+=ng08*glow*vec3(.48,.34,.205);
`;
const effects={
 rgb888987:`
 vec2 p=gateP.xz;
 vec2 fw=fwidth(p);
 float grit=(random08(floor(p*106.))-.5)*(1.-smoothstep(.008,.035,max(fw.x,fw.y)));
 float grain=random08(floor(p*12.))-.5;
 float dust=sin(.61*p.x+sin(p.y*.8))*sin(p.y*.78+.51*p.x);
 float track=abs(abs(mod(p.x+56.99,16.)-8.)-1.);
 diffuseColor.rgb*=.918+.29*grit+.06*grain+.036*dust-.065*(1.-smoothstep(.04,.64,track));
 `,
 rgb304e60:`
 vec3 eye=normalize(cameraPosition-gateP);
 vec3 sky=reflect(-eye,inverseTransformDirection(normal,viewMatrix));
 float line=smoothstep(.08,.31,sky.y+.07*sin(23.*sky.x+sin(sky.z*18.)));
 float edge=pow(1.-abs(dot(normal,normalize(vViewPosition))),2.);
 vec3 tint=mix(vec3(.041,.055,.037),vec3(.26,.42,.60),line);
 totalEmissiveRadiance+=(1.-ng08)*tint*(.42+.67*edge);
 `,
 gatewalk:ground+`
 vec2 cells=p/.40;
 vec2 tile=fract(cells);
 float alt=mod(dot(floor(cells),vec2(1.)),2.);
 vec2 uv=mix(tile,tile.yx,alt)*vec2(1.,2.);
 vec2 d=min(fract(uv),1.-fract(uv))*vec2(.4,.2);
 vec2 edge=smoothstep(vec2(.002),vec2(.007)+mix(pixel,pixel.yx,alt),d);
 float stone=random08(floor(cells)*3.+floor(uv));
 float near=1.-smoothstep(.04,.13,max(pixel.x,pixel.y));
 diffuseColor.rgb*=mix(vec3(.86,.89,.9),mix(vec3(.72,.80,.84),vec3(1.16,1.07,1.),stone)*(.62+.38*edge.x*edge.y),near)+grit*.26;
 `,
 gatepave:ground+`
 vec2 d=abs(fract((p-vec2(10.4,491.3))/4.58+.5)-.5)*4.58;
 d+=.0025*sin(p.yx*4.)+.003*coarse;
 vec2 seam=smoothstep(vec2(.003),vec2(.014)+pixel,d);
 float track=abs(abs(p.x-10.4)-1.04);
 float wear=.065*(1.-smoothstep(.07,.54,track));
 diffuseColor.rgb*=.58+.4*seam.x*seam.y+.04*(coarse-.5)+grit*.27-wear+.023*sin(.5*p.x+sin(4.*p.y));
 `,
 dormglass:`
 vec2 uv=vec2(gateP.x+gateP.z,gateP.y);
 float pane=random08(floor(uv*vec2(.78,.308)));
 float room=random08(floor(uv*vec2(.27,.308)));
 float fr=pow(1.-abs(dot(normal,normalize(vViewPosition))),2.);
 diffuseColor.rgb*=.45+.37*pane;
 totalEmissiveRadiance+=mix(vec3(.2,.27,.34)*(.15+.64*fr+gateP.y*.009),
      mix(vec3(.006,.013,.024),vec3(1.,.68,.36)*(.31+.43*pane),smoothstep(.54,.65,room)),ng08);
 `,
 gatewhite:'totalEmissiveRadiance+=ng08*vec3(.22,.19,.16)*(.5+.5*smoothstep(.2,3.2,gateP.y));',
 rgbeceae2:'totalEmissiveRadiance+=ng08*vec3(.21,.18,.15);',
 rgb921522:'totalEmissiveRadiance+=ng08*vec3(.19,.007,.012);',
 rgb36434b:'totalEmissiveRadiance+=ng08*vec3(.13,.14,.12);'
};
for(const key of ['eaece9','acb6bf','272e38','67717b','355d87','a53936','c7b9a5','416466']){
 effects['rgb'+key]=`
 vec3 R=reflect(-normalize(cameraPosition-gateP),inverseTransformDirection(normal,viewMatrix));
 float refl=.078+.34*pow(1.-abs(dot(normal,normalize(vViewPosition))),3.);
 float shine=smoothstep(.05,.19,R.y)*(1.-smoothstep(.18,.39,R.y));
 diffuseColor.rgb*=.78+.22*smoothstep(.13,.83,gateP.y);
 totalEmissiveRadiance+=vec3(.61,.76,.92)*(1.-ng08*.86)*refl*(.32*smoothstep(.07,.47,R.y)+.84*shine);`;
}
export function gateFinish(m,dark){
 const key=m.name.replace(/^SJ_/,'').toLowerCase();
 if(!Object.hasOwn(effects,key)||finishes.has(m))return;
 finishes.add(m);
 m.customProgramCacheKey=()=> 'gate08/'+key;
 m.onBeforeCompile=sh=>{
  sh.uniforms.ng08=dark;
  sh.vertexShader='varying vec3 gateP;\n'+sh.vertexShader.replace('#include <project_vertex>',
    'gateP=(modelMatrix*vec4(transformed,1.)).xyz;\n#include <project_vertex>');
  sh.fragmentShader=`varying vec3 gateP;
   uniform float ng08;
   float random08(vec2 q){
     vec3 p=fract(q.xyx*vec3(.1031,.11369,.13787));
     p+=dot(p,p.yzx+19.19);
     return fract((p.x+p.y)*p.z);
   }
   `+sh.fragmentShader.replace('#include <emissivemap_fragment>',
   '#include <emissivemap_fragment>\n{\n'+effects[key]+'\n}');
 };
}

// Two sliding leaves behind the fixed sections. The centre line is the
// through route, so a fast cyclist or a teleport must never meet a closed leaf.
export function shutters(site){
 const bits=[],centre=10.405,span=2.545;
 function bar(x,y,w,h,d){bits.push(new T.BoxGeometry(w,h,d).translate(x,y,0))}
 for(const y of [.298,1.568])bar(0,y,span,.108,.114);
 for(const x of [-1.22,1.22]){
  bar(x,.917,.105,1.438,.137);
  bits.push(new T.CylinderGeometry(.092,.092,.16,12).rotateX(Math.PI/2).translate(x,.177,0));
 }
 for(let i=-6;i<=6;i++)bar(i*.17,.93,.043,1.174,.057);
 const geometry=mergeGeometries(bits),metal=new T.MeshStandardMaterial({color:0x3d484f,roughness:.52,metalness:.23});
 bits.forEach(g=>g.dispose());
 const gate=new T.Group();
 const leaves=[-1,1].map(sign=>{
  const mesh=new T.Mesh(geometry,metal);
  mesh.castShadow=mesh.receiveShadow=true;
  gate.add(mesh);
  return {mesh,sign};
 });
 gate.position.set(centre,0,491.13);
 site.add(gate);
 let open=0,hold=0;
 function update(pos,dt,peer){
  const dx=pos?Math.abs(pos.x-centre):Infinity,dz=pos?Math.abs(pos.z-491.3):Infinity;
  gate.visible=dx<80&&dz<80;
  if(peer||(dx<5.8&&dz<11))hold=.9;
  else hold=Math.max(0,hold-dt);
  const minGap=dx<3.25?1-T.MathUtils.smoothstep(dz,2.5,10):0;
  open=Math.max(minGap,T.MathUtils.clamp(open+dt*(hold?1.25:-.76),0,1));
  for(const {mesh,sign} of leaves)mesh.position.x=sign*(span*.5+2.61*T.MathUtils.smoothstep(open,0,1));
  return open;
 }
 update(null,0,false);
 update.state=()=>open;
 return update;
}
