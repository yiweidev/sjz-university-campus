import * as T from 'three';
import {gunzipSync} from 'fflate';
import plan from '../data/library.json';
import {bindSpines} from './book-spines.js';

const {floors,titles}=plan;
export const atLibrarySteps=p=>p.x>=-128&&p.x< -105.65&&Math.abs(p.z+217)<17.72&&p.y<5.6;
export const insideLibrary=p=>p.x>=-188.25&&p.x< -127.84&&p.z>-257.5&&p.z< -176.5&&
  (p.x < -140.7||(p.y>4.4&&p.y<9.73&&Math.abs(p.z+217)<18.05));
const currentFloor=y=>Math.max(0,floors.findLastIndex(h=>h<=y+.33));
export const nearDoor=(p,r=6)=>Math.abs(p.x+128)<r&&Math.abs(p.y-5.3)<1.65&&Math.abs(p.z+217)<2.7;
const floorAO=new T.DataTexture(gunzipSync(Uint8Array.from(atob(plan.ao),c=>c.charCodeAt(0))),320,3200,T.RedFormat);
floorAO.minFilter=floorAO.magFilter=T.LinearFilter;floorAO.needsUpdate=true;

// World-space details stay the same size across split GLB primitives.
export function libraryFinish(m,night,warm={value:0}){
 const n=m.name.replace(/^SJ_/,'');
 const book=bindSpines(m);
 const clear=n==='libclear',glass=n==='libpane',stone=n==='libstone',tile=n==='libceramic';
 const wood=/^(libwood|rgb(d8aa73|985f39|bd8c60|c49362|a47750|ac7b4b|b48b61|d5ac7c|c79b68))$/i.test(n);
 const ceiling=n==='libceiling',lamp=n==='libstrip';
 if(clear){
   m.transparent=true;m.opacity=.34;m.depthWrite=false;m.roughness=.13;m.metalness=.25;
   m.emissive.set(0x30596a);return;
 }
 if(lamp){m.emissive.set(0xfff3d9);m.emissiveIntensity=1.6;return}
 if(glass){m.metalness=.17;m.roughness=.15;m.side=T.DoubleSide}
 if(tile||stone)m.roughness=tile?.29:.65;
 const prev=m.onBeforeCompile,k=m.customProgramCacheKey();
 m.customProgramCacheKey=()=>k+'/lib6/'+[book,glass,stone,tile,wood,ceiling].join('-');
 m.onBeforeCompile=function(sh,r){
  prev.call(this,sh,r);
  sh.uniforms.libAO={value:floorAO};sh.uniforms.libNight=night;sh.uniforms.libWarm=warm;
  if(tile)Object.assign(sh.uniforms,{libMirror:reflection.texture,libVP:reflection.view,libHeight:reflection.height});
  sh.vertexShader='varying vec3 lPos;\n'+sh.vertexShader.replace('#include <project_vertex>',
    'lPos=(modelMatrix*vec4(transformed,1.)).xyz;\n#include <project_vertex>');
  sh.fragmentShader=(tile?'uniform mat4 libVP;uniform float libHeight;uniform sampler2D libMirror;':'')+'varying vec3 lPos;uniform sampler2D libAO;uniform float libNight,libWarm;\n'+sh.fragmentShader.replace('#include <emissivemap_fragment>',`#include <emissivemap_fragment>
  vec3 L=normalize(cameraPosition-lPos);
  vec3 LN=inverseTransformDirection(normal,viewMatrix);
  vec3 ln=abs(LN);
  vec2 uv=ln.y>.65?lPos.xz:vec2(ln.x>ln.z?lPos.z:lPos.x,lPos.y);
  float fl=lPos.y<5.26?0.:clamp(1.+floor((lPos.y-5.26)/4.50),1.,7.);
  float baseY=fl<.5?.18:5.30+(fl-1.)*4.5;
  float distY=lPos.y-baseY;
  vec2 local=lPos.xz+vec2(190.,260.);
  vec2 cell=mod(local-vec2(3.,4.5),7.)-3.5;
  float pool=exp(-dot(cell*vec2(.80,1.),cell)*.26);
  float dust=fract(52.982*fract(dot(floor(uv*381.),vec2(.06711,.00584))));
  float nearDetail=1.-smoothstep(4.,24.,distance(lPos,cameraPosition));
  float sill=1.-smoothstep(.018,.45,max(0.,distY));
  vec3 floorEcho=vec3(0.);
  float wallLight=exp(-min(abs(local.y-3.),abs(local.y-83.))*.23);
  float indoors=(1.-smoothstep(-129.,-127.,lPos.x))*step(lPos.y,36.79)*(1.-step(9.48,lPos.y)*smoothstep(-141.,-140.5,lPos.x));
  float dayGlow=wallLight*(1.-libNight);
  ${glass?`
  vec2 g=uv/vec2(1.46,1.85);
  vec2 f=fract(g),dG=max(fwidth(g),vec2(.0005));
  vec2 lines=smoothstep(vec2(.002),.008+dG,min(f,1.-f));
  float pane=lines.x*lines.y;
  float facet=fract(sin(dot(floor(g),vec2(32.724,21.37)))*2143.63);
  vec3 ray=reflect(-L,LN);
  float rim=clamp(.38+ray.y*.96+facet*.076,0.,1.);
  float spring=.06*sin(ray.z*23.+ray.x*11.)+.027*sin(ray.z*55.);
  vec3 reflection=mix(vec3(.033,.095,.12),mix(vec3(.43,.71,.82),vec3(.09,.38,.79),rim),smoothstep(-.19,.12,ray.y+spring));
  reflection=mix(reflection,mix(vec3(.72,.26,.082),vec3(.105,.135,.27),smoothstep(-.15,.5,ray.y)),libWarm*.74);
  vec3 skyReflect=mix(reflection,vec3(.012,.047,.108)+smoothstep(.8,1.,facet)*vec3(.58,.31,.074),libNight);
  float inner=(1.-step(-141.1,cameraPosition.x))*step(-188.,cameraPosition.x)*step(-257.,cameraPosition.z)*(1.-step(-177.,cameraPosition.z));
  float skyline=.5+.23*sin(ray.z*40.)+.18*cos(ray.x*71.)+.05*sin(ray.x*420.);
  float city=(1.-smoothstep(.04,.07,abs(ray.y+.10)))*.19+step(ray.y,skyline*.23-.14)*.32;
  skyReflect*=mix(vec3(.55,.82,1.01)*(1.-city),vec3(.89,1.,1.14),inner);
  diffuseColor.rgb*=.17;
  totalEmissiveRadiance+=skyReflect*(.38+.62*pane)*(.82+facet*.19);
  `:`
  float shine=0.;
  ${tile||stone?`
  vec2 g=uv/${tile?'vec2(.98,.98)':'vec2(.72,.88)'};
  vec2 kf=fract(g);
  vec2 aa=max(fwidth(g),vec2(.0005));
  vec2 cuts=smoothstep(vec2(.001),vec2(.006)+aa,min(kf,1.-kf));
  float seam=mix(1.,cuts.x*cuts.y,1.-smoothstep(.055,.3,max(aa.x,aa.y)));
  float block=fract(sin(dot(floor(g),vec2(54.67,43.21)))*1724.99);
  float haze=sin(uv.y*21.+sin(uv.x*6.)*1.8+4.*sin(uv.x*.8));
  diffuseColor.rgb*=mix(.58,1.,seam)*(.956+block*.074+haze*.014);
  ${stone?`
  float run=lPos.z+.05*sin(lPos.x*3.);
  float water=sin(run*2.7)+sin(run*6.8)*.66+.3*sin(run*15.5)+sin(run*1.2)*.55;
  float rain=smoothstep(.68,2.1,water)*(.73+.27*sin(lPos.x*2.+run));
  float stairs=step(-125.,lPos.x)*step(lPos.x,-107.3);
  float edge=fract((lPos.y-.18)/.16);
  diffuseColor.rgb*=(.94+(dust-.5)*.26*nearDetail-block*.076)
    *(1.-stairs*(rain*.40+(1.-ln.y)*(.04+.23*exp(-edge*7.))));
  `:`
  vec2 aoUV=vec2(local.x/64.,(fl+clamp((local.y-3.)/80.,.001,.999))/8.);
  float ao=texture2D(libAO,aoUV).r;
  diffuseColor.rgb*=ao*ao*(.90+.11*pool);
  if(abs(lPos.y-libHeight)<.025&&LN.y>.9){
    vec4 proj=libVP*vec4(lPos,1.);
    vec2 tuv=.5+.5*proj.xy/max(.0001,proj.w);
    vec2 border=smoothstep(vec2(0.),vec2(.04),min(tuv,1.-tuv));
    float weight=border.x*border.y*pow(1.-clamp(L.y,0.,1.),2.)*.36*ao;
    vec3 reflected=textureLod(libMirror,tuv,1.6+max(L.y,0.)*1.7).rgb;
    diffuseColor.rgb*=1.-weight;
    floorEcho=reflected*weight*seam;
  }
  vec2 refPos=local-4.20*L.xz/max(.08,L.y);
  vec2 rc=abs(mod(refPos-vec2(3.,4.5),7.)-3.5);
  float blur=.16+.16/(.25+L.y);
  shine=exp(-max(0.,rc.x-1.3)*3.-rc.y*rc.y/(blur*blur))*.14*ao*ao*max(0.,LN.y);
  `}
  `:''}
  ${wood?`
  vec2 grain=ln.y>.5?uv:uv.yx;
  float r=grain.y+.016*sin(grain.x*4.+grain.y*3.)+.007*sin(grain.x*13.);
  float veins=sin(r*137.+1.3*sin(r*71.))+sin(r*302.+4.*sin(r*29.));
  diffuseColor.rgb*=.92+.096*veins*nearDetail+.06*sin(r*17.)+(dust-.5)*.15*nearDetail;
  `:''}
  ${ceiling?`
  vec2 grid=uv/.60;
  vec2 c=smoothstep(vec2(.002),vec2(.009)+fwidth(grid),abs(fract(grid+.5)-.5));
  float framing=mix(.58,1.,c.x*c.y);
  diffuseColor.rgb*=mix(.84,.93*framing,1.-smoothstep(8.,26.,distance(cameraPosition,lPos)));
  `:''}
  diffuseColor.rgb*=1.-indoors*(.11+.34*sill*(1.-ln.y)+.14*(1.-pool));
  float upward=.5+.5*LN.y;
  vec3 bounce=mix(vec3(.205,.176,.151),vec3(.375,.34,.31),upward);
  totalEmissiveRadiance+=floorEcho+indoors*(diffuseColor.rgb*(bounce+pool*vec3(.46,.41,.36)+dayGlow*vec3(.29,.34,.44))*(.99-.13*libNight)+shine*vec3(1.,.96,.87));
  `}
  `);
 };
}

// Only draw the library into this small mirror. The rest of the campus,
// including distant tree batches, cannot contribute through the solid walls.
const reflection={
 texture:{value:null},view:{value:new T.Matrix4()},height:{value:-100}
};
function polishedFloor(site,scene,renderer,cam){
 const mirror=new T.PerspectiveCamera(),target=new T.WebGLRenderTarget(640,360,{minFilter:T.LinearMipmapLinearFilter,generateMipmaps:true});
 const direction=new T.Vector3(),eye=new T.Vector3(),lastPose=new T.Matrix4();
 const plane=new T.Plane(),clip=new T.Vector4(),farCorner=new T.Vector4();
 const layer=6;
 mirror.layers.set(layer);
 for(const o of site.children){
   if(o.userData.pid?.startsWith('s_lib')&&o.material.name!=='SJ_libceramic')o.layers.enable(layer);
 }
 for(const o of scene.children)if(o.isLight)o.layers.enable(layer);
 reflection.texture.value=target.texture;
 let lastDraw=0,lastFov=0;
 return (p,quality)=>{
   const h=p?floors[currentFloor(p.y)]:-100;
   if(!p||quality==='流畅'||cam.position.y<h+.25){
     reflection.height.value=-100;return;
   }
   const now=performance.now();
   cam.updateMatrixWorld();
   if(h===reflection.height.value&&lastFov===cam.fov&&
     (lastPose.equals(cam.matrixWorld)||now-lastDraw<(quality==='超清'?33:55)))return;
   lastPose.copy(cam.matrixWorld);lastDraw=now;lastFov=cam.fov;
   mirror.position.copy(cam.position);mirror.position.y=2*h-cam.position.y;
   cam.getWorldDirection(direction);direction.y*=-1;
   mirror.up.set(0,-1,0);
   mirror.lookAt(eye.copy(mirror.position).add(direction));
   mirror.fov=cam.fov+10;mirror.aspect=cam.aspect;mirror.far=105;
   mirror.near=.055;mirror.updateProjectionMatrix();mirror.updateMatrixWorld();
   reflection.view.value.multiplyMatrices(mirror.projectionMatrix,mirror.matrixWorldInverse);
   reflection.height.value=h;
   const output=renderer.getRenderTarget(),shadows=renderer.shadowMap.needsUpdate;
   // Oblique near plane in reflected camera space excludes lower storeys.
   plane.normal.set(0,1,0);plane.constant=-h-.012;
   plane.applyMatrix4(mirror.matrixWorldInverse);
   clip.set(plane.normal.x,plane.normal.y,plane.normal.z,plane.constant);
   farCorner.set(Math.sign(clip.x),Math.sign(clip.y),1,1).applyMatrix4(mirror.projectionMatrixInverse);
   clip.multiplyScalar(2/clip.dot(farCorner));
   const m=mirror.projectionMatrix.elements;
   m[2]=clip.x;m[6]=clip.y;m[10]=clip.z+1;m[14]=clip.w;
   try{
     renderer.shadowMap.needsUpdate=false;
     renderer.setRenderTarget(target);
     renderer.render(scene,mirror);
   }finally{
     renderer.setRenderTarget(output);
     renderer.shadowMap.needsUpdate=shadows;
   }
 };
}

export function libraryScene(site,scene,renderer,cam){
 const reflect=polishedFloor(site,scene,renderer,cam);
 const floorsByIndex=Array.from({length:8},()=>[]);
 for(const ob of site.children){
  const idx=ob.userData.pid?.match(/^s_lib_F([1-8])$/);
  if(idx)floorsByIndex[+idx[1]-1].push(ob);
 }
 const moving=new T.Group();site.add(moving);
 const mat=new T.MeshStandardMaterial({color:0xe8e9e4,roughness:.26,metalness:.36});
 const glass=new T.MeshStandardMaterial({color:0x62a8c9,transparent:true,opacity:.52,depthWrite:false,roughness:.13});
 const handle=new T.MeshStandardMaterial({color:0xf6c978,metalness:.44,roughness:.19});
 for(const d of [-1,1]){
  const panel=new T.Group();moving.add(panel);
  function b(y,z,w,h,material,x=0,depth=.073){
    const m=new T.Mesh(new T.BoxGeometry(depth,h,w),material);
    m.position.set(x,y,z);m.receiveShadow=true;panel.add(m);
  }
  b(1.33,0,1.21,2.62,glass);
  for(const s of [-1,1])b(1.33,s*.603,.053,2.66,mat);
  for(const y of [.10,1.15,2.634])b(y,0,1.24,.091,mat);
  b(1.21,-d*.446,.047,.84,handle,.1);
  panel.position.set(-127.66,5.305,-217+d*.625);
 }
 let aperture=0;
 return (p,dt,quality,visitor)=>{
  const inside=p&&insideLibrary(p);
  const desired=p&&(nearDoor(p,4.6)||visitor)?1:0;
  aperture=T.MathUtils.damp(aperture,desired,desired?8.8:3.7,Math.min(.12,dt));
  if(p&&nearDoor(p,1.28))aperture=1;
  for(const [i,panel] of moving.children.entries())panel.position.z=-217+(i?1:-1)*(.625+aperture*1.32);
  const floor=inside?currentFloor(p.y):1;
  for(let i=0;i<8;i++){
    const show=inside?Math.abs(i-floor)<=1||i===1:i===1&&p&&Math.abs(p.z+217)<35&&Math.abs(p.x+128)<52;
    for(const ob of floorsByIndex[i]){
      // The atrium remains open through the full height of the building.
      ob.visible=!!(show||inside&&/^SJ_lib(ceramic|ceiling|grey|wall|clear|wood|strip)$/.test(ob.material.name));
    }
  }
  reflect(inside?p:null,quality);
  return inside;
 };
}

export function floorGuide({pos,travel,pause}){
 const $=id=>document.getElementById(id);
 $('walkUI').insertAdjacentHTML('beforeend',`
 <button class="dark" id="libGuide" hidden aria-haspopup="dialog"></button>
 <dialog id="libMenu" aria-label="图书馆楼层导览">
 <div class="libHead"><div><small>SHIJIAZHUANG UNIVERSITY LIBRARY</small><h2>馆内导览</h2></div><button id="libClose" aria-label="关闭导览">×</button></div>
 <p>想坐电梯？选当前楼层前往梯厅，按 E 呼梯。下方各层也可快速传送。</p>
 <section id="floorList"></section>
 <button id="libExit">回到图书馆外阶前</button>
 </dialog>`);
 const menu=$('libMenu'),trigger=$('libGuide');
 const tags=['公共文化空间','服务台 · 读光里','A – F 类','G – K 类','N – X / Z 类','H – K 类','综合类 · 旧藏','地方文献 · 古籍'];
 const buttons=titles.map((title,i)=>{
   const el=document.createElement('button');
   el.innerHTML='<strong>'+(i+1)+'F</strong><span>'+title+'<small>'+tags[i]+'</small></span>';
   el.onclick=()=>{menu.close();travel(i,floors[i]);};
   $('floorList').append(el);return el;
 });
 trigger.onclick=()=>{pause();menu.showModal()};
 $('libClose').onclick=()=>menu.close();
 $('libExit').onclick=()=>{menu.close();travel(-1)};
 menu.onclose=()=>{trigger.blur();pause()};
 return {
  get open(){return menu.open},
  toggle(){if(menu.open)menu.close();else if(!trigger.hidden)trigger.click()},
  update(active){
   const inside=active&&insideLibrary(pos);
   const show=active&&(inside||nearDoor(pos,5.5)||atLibrarySteps(pos)||(Math.abs(pos.z+217)<12&&pos.x>=-106&&pos.x<-86));
   trigger.hidden=!show;if(!show)return;
   const level=inside?currentFloor(pos.y):1;
   if(trigger.dataset.level!==String(level)){
    trigger.dataset.level=String(level);
    trigger.innerHTML='<b>'+(level+1)+'F</b> 电梯与导览 <kbd>L</kbd>';
    buttons.forEach((el,i)=>el.setAttribute('aria-current',String(i===level)));
   }
  }
 }
}
