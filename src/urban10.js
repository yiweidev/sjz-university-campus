import * as T from 'three';

// All bounds are in the same east/up/south frame as the walking controller.
// Setting visible never changes physics. A rider can approach at full speed.
const interiors={
 s_lifeservice_inside:[61,364,37,21,5], s_dining2_inside:[56,428,37,16,5],
 s_hall_in:[220,31,30,34,16], n_libinside:[409.7,-1939,12,12,6],
 n_xingzhi_in:[485.7,-1886,12,9,8], n_hallinside:[412.7,-1804,23,19,7]
};
const exteriorOnly=/^[ns]_(city10|iron10|apron10|orn10|orn11|adjacent11)/;
const mass=/^SJ_(city10|vision10|redwall10|sky10|road10)$/;
export function cityDetail(dark,warm){
 const groups=new Map(),materials=new Map();
 function prepare(o,id,source){
   const far=id?.endsWith('_city10'),inside=interiors[id];
   const letters=/_type|字牌/.test(source.name+' '+source.parent?.name);
   o.userData.campusLetters=letters;
   o.userData.visualOnly=letters||exteriorOnly.test(id)||o.material.name==='SJ_lamp';
   if(o.userData.visualOnly)o.castShadow=false;
   if(far)o.receiveShadow=false;
   if(inside||far||id?.endsWith('_iron10')||id?.endsWith('_apron10')){
     if(!groups.has(id))groups.set(id,[]);
     groups.get(id).push(o);
   }
   const mat=o.material,name=mat.name;
   const pane=name==='SJ_foodglaze'||name==='SJ_glass10';
   const sport=/^SJ_sport(floor|elm|edge)$/.test(name);
   const lit=!!inside||/^(s_lifeservice|s_dining2|s_mixue10|s_service10|s_hall)$/.test(id);
   const skyline=far&&mass.test(name);
   if(!lit&&!pane&&!skyline)return;
   const tag=[id,name].join('/');
   if(!materials.has(tag)){
     const m=mat.clone();
     // A clone does not inherit the GLTF material's wrapped onBeforeCompile.
     m.userData={};
     if(pane){
       m.transparent=true;m.opacity=name==='SJ_foodglaze'?.24:.47;
       m.depthWrite=false;m.roughness=.19;m.metalness=.22;
     }
     if(lit&&name==='SJ_lamp'){
       m.emissive.setHex(0xfff0d8);m.emissiveIntensity=.79;
     }
     if(sport)m.roughness=.39;
     materials.set(tag,m);
   }
   o.material=materials.get(tag);
   if(pane)o.castShadow=false;
   return {skyline,inside,sport,pane};
 }
 function finish(m,t){
   if(!t||m.userData.urban)return;
   m.userData.urban=true;
   const source=m.onBeforeCompile,key=m.customProgramCacheKey();
   const {skyline,inside,sport,pane}=t;
   if(!skyline&&!inside&&!sport&&!pane)return;
   m.customProgramCacheKey=()=>key+'/urban1/'+[skyline,sport,pane,inside?.[4]].join('/');
   m.onBeforeCompile=function(s,r){
     source.call(this,s,r);
     s.uniforms.cityNight=dark;s.uniforms.cityWarm=warm;
     s.vertexShader='varying vec3 cityP,cityN;\n'+s.vertexShader.replace('#include <project_vertex>',`
       cityP=(modelMatrix*vec4(transformed,1.)).xyz;
       cityN=normalize(mat3(modelMatrix)*objectNormal);
       #include <project_vertex>`);
     s.fragmentShader='varying vec3 cityP,cityN; uniform float cityNight,cityWarm;\n'+s.fragmentShader.replace('#include <opaque_fragment>',`
      vec2 facade10=vec2(abs(cityN.x)>.65?cityP.z:cityP.x,cityP.y);
      ${skyline?`
        vec2 bay=facade10/vec2(3.54,3.15);
        vec2 px=max(fwidth(bay),vec2(.001));
        vec2 win=1.-smoothstep(vec2(.30,.262)-px*.52,vec2(.30,.262)+px*.52,abs(fract(bay)-.5));
        float mask=win.x*win.y*(1.-abs(cityN.y));
        float seed=fract(sin(dot(floor(bay),vec2(23.319,41.947)))*3488.094);
        vec3 tint=mix(vec3(.09,.16,.209),vec3(.31,.44,.49),seed);
        tint=mix(tint,vec3(.46,.225,.11),cityWarm*.58);
        tint=mix(tint,mix(vec3(.006,.013,.025),vec3(.97,.608,.265),step(.82,seed)),cityNight);
        outgoingLight=mix(outgoingLight,tint,.87*mask);
        outgoingLight*=.74+.26*smoothstep(0.,11.,cityP.y);
      `:''}
      ${pane?`
        vec3 view10=normalize(cameraPosition-cityP);
        float f10=pow(1.-clamp(abs(dot(view10,cityN)),0.,1.),2.7);
        outgoingLight+=mix(vec3(.24,.41,.49),vec3(.99,.53,.25),cityWarm)*(.19+.67*f10)*(1.-cityNight);
        diffuseColor.a+=f10*.32;
      `:''}
      ${sport?`
        vec2 wood10=cityP.xz*vec2(6.7,.56);
        wood10.y+=floor(wood10.x)*.382;
        float w10=fract(sin(dot(floor(wood10),vec2(127.1,311.7)))*4275.12);
        float seam=smoothstep(.46,.50,max(abs(fract(wood10)-.5).x,abs(fract(wood10)-.5).y));
        outgoingLight*=.966+.082*w10+.024*sin(974.*cityP.x+2.84*sin(cityP.z*4.2))-.12*seam;
      `:''}
      ${inside?`
        vec2 delta10=fract(cityP.xz/vec2(5.8,4.7))-.5;
        float pool10=.16*exp(-10.*dot(delta10,delta10));
        outgoingLight+=diffuseColor.rgb*vec3(1.,.935,.79)*(.175+pool10+cityNight*.59);
      `:''}
      #include <opaque_fragment>`);
   };
 }
 function update(camera,walking,site,quality){
   const {x,y,z}=camera.position,fast=quality==='流畅';
   for(const [id,items] of groups){
     if(id[0]!==site)continue;
     const b=interiors[id];
     let show=true;
     if(b){
       const d=Math.hypot(Math.max(0,Math.abs(x-b[0])-b[2]),Math.max(0,Math.abs(z-b[1])-b[3]),Math.max(0,y-b[4]));
       show=d<(id.startsWith('n_')?235:fast?62:112);
     }else if(id.endsWith('_city10'))show=walking||y<320;
     else show=walking||y<410;
     for(const o of items)o.visible=show;
   }
 }
 return {prepare,finish,update,visible:()=>[...groups].filter(([id,list])=>list[0]?.visible&&list[0].parent?.visible).map(([id])=>id)};
}

// All contact pools in a room share one distance-faded instanced draw.
// The stamps are in metres on the actual floors and stepped seating rows.
export function roomShadows(sites){
 const batches=[];
 const plane=new T.PlaneGeometry(1,1);plane.rotateX(-Math.PI/2);
 const material=new T.ShaderMaterial({
  vertexShader:`varying vec2 p;
    void main(){p=(uv-.5)*2.;gl_Position=projectionMatrix*modelViewMatrix*instanceMatrix*vec4(position,1.);}`,
  fragmentShader:`varying vec2 p;
    void main(){
     vec2 r=abs(p); float d=length(max(r-vec2(.22,.18),0.));
     float alpha=.29*(1.-smoothstep(.04,.77,d))+.145*(1.-smoothstep(.18,.91,length(p)));
     gl_FragColor=vec4(.045,.072,.084,alpha);
    }`,
  transparent:true,depthWrite:false,polygonOffset:true,polygonOffsetFactor:-1,polygonOffsetUnits:-1
 });
 function add(id,list){
  const mesh=new T.InstancedMesh(plane,material,list.length),m=new T.Matrix4();
  list.forEach(([x,y,z,w,d],i)=>mesh.setMatrixAt(i,m.makeScale(w,1,d).setPosition(x,y+.006,z)));
  mesh.userData.visualOnly=true;
  mesh.name='Floor occlusion / '+id;
  sites[id[0]].add(mesh);batches.push([id,mesh]);
 }
 for(const second of [false,true]){
  const list=[],x=second?56:61,z=second?421.2:351.7;
  for(const s of [-1,1]){
   for(const dx of [3.26,5.97,10.02,13.60,17.55,21.28]){
    if(s<0&&dx>21)continue;
    for(let i=0;i<(second?3:5);i++){
     const y=z+5.16+i*(second?3.15:3.91);
     if(!second&&s<0&&dx<17&&i>0)continue;
     list.push([x+s*dx,second?.511:.524,y,3.36,3.76],[x+s*dx,.511,y,.74,2.62]);
    }
   }
  }
  for(let j=0;j<8;j++)list.push([x+5.8*(j-3.5),.511,z+.57,8.67,3.32]);
  if(!second)for(const sign of [-1,1]){
    for(const x of [1.62,3.783])for(let i=0;i<5;i++)list.push([50.5+x*sign,.524,363.63+3.052*i,2.67,3.18]);
    list.push([50.5+sign*6.04,.524,367.83,2.63,13.67]);
  }
  add(second?'s_dining2_inside':'s_lifeservice_inside',list);
 }
 const hall=[],library=[],arena=[];
 for(const s of [-1,1]){
  for(let i=0;i<8;i++){
   const level=.837+.155*(7-i)+.026;
   hall.push([412.7+s*5.1,level,323.59-2130+1.472*i,10.92,1.5]);
  }
  library.push([409.7+s*5.744,.76,188.55-2130,6.31,2.85]);
  for(let i=0;i<2;i++)library.push([409.7+s*5.43,.76,192.31+2.71*i-2130,6.03,3.83]);
  for(const j of [-1,1])for(const dz of [8.39,20.65]){
   arena.push([220+13.97*s,1.164,31+j*dz,3.48,15.56]);
  }
  arena.push([220,1.168,31+s*13.3,3.55,4.62]);
 }
 add('n_hallinside',hall);add('n_libinside',library);add('s_hall_in',arena);
 return (cam,site)=>{
   for(const [id,mesh] of batches){
     const [x,z,w,d,h]=interiors[id],p=cam.position;
     mesh.visible=id[0]===site&&Math.abs(p.x-x)<w+24&&Math.abs(p.z-z)<d+24&&p.y<h+3;
   }
 };
}
