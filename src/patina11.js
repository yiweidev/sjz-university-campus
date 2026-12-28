import * as T from 'three';

// Tiled, mip-filtered grain for clipped greenery and wet/dry promenade pavers.
// The two channels are generated once and never leave the browser.
let texture;
export function aggregate(){
 if(texture)return texture;
 const n=128,p=new Uint8Array(n*n*4);
 let s=493103;
 const r=()=>((s=(Math.imul(s,1103515245)+12345)>>>0)>>>24);
 for(let i=0;i<p.length;i+=4){
  p[i]=r();p[i+1]=r();p[i+2]=r();p[i+3]=r();
 }
 texture=new T.DataTexture(p,n,n,T.RGBAFormat);
 texture.name='Promenade grain 128';
 texture.wrapS=texture.wrapT=T.RepeatWrapping;
 texture.minFilter=T.LinearMipmapLinearFilter;texture.magFilter=T.LinearFilter;
 texture.generateMipmaps=true;texture.needsUpdate=true;
 return texture;
}
const set=new WeakSet();
export function finish11(m,night,warm,clock){
 if(set.has(m))return;
 const n=m.name.slice(3);
 const hedge=/^(leafShade|leafFresh|leafOlive|leafTip|pineDeep|pineMid|pineLight|hedge|axisTurf|bark11)$/.test(n);
 const paving=/^(axisPave|axisRed|axisRing|axisWet|axisGrate|axisGranite|slabGrey|axisRim)$/.test(n);
 const lamp=/^(stepLight|axisLamp|windowLit11)$/.test(n);
 if(!hedge&&!paving&&!lamp)return;
 set.add(m);
 const wet=n==='axisWet',slit=n==='axisGrate',red=n==='axisRed';
 const prev=m.onBeforeCompile,k=m.customProgramCacheKey();
 m.customProgramCacheKey=()=>k+'/garden11/'+[hedge,lamp,wet,slit,red].join('.');
 m.onBeforeCompile=function(sh,renderer){
  prev.call(this,sh,renderer);
  Object.assign(sh.uniforms,{garden11:{value:aggregate()},dusk11:night,sun11:warm,z11:clock});
  sh.vertexShader='varying vec3 sc11;\n'+sh.vertexShader.replace('#include <project_vertex>',`
   sc11=(modelMatrix*vec4(transformed,1.)).xyz;
   #include <project_vertex>`);
  sh.fragmentShader='varying vec3 sc11;uniform sampler2D garden11; uniform float dusk11,sun11,z11;\n'+sh.fragmentShader;
  sh.fragmentShader=sh.fragmentShader.replace('#include <opaque_fragment>',`
   {
    vec3 nv=inverseTransformDirection(normal,viewMatrix);
    vec2 uv=abs(nv.y)>.61?sc11.xz:vec2(abs(nv.x)>.61?sc11.z:sc11.x,sc11.y);
    vec2 deck=sc11.xz+vec2(16.,223.);
    float radius=length(deck);
    float nearby=1.-smoothstep(44.,129.,length(cameraPosition-sc11));
    ${lamp?`
      vec3 source=mix(vec3(1.44,.83,.38),vec3(.21,1.1,1.68),float(radius<11.2));
      outgoingLight+=source*(.19+2.38*dusk11);
    `:hedge?`
      vec2 leafUv=uv+vec2(.041*sin(uv.y*18.67),.069*cos(uv.x*21.3));
      leafUv=mat2(.883,-.47,.47,.883)*leafUv;
      vec4 micro=texture2D(garden11,leafUv*.287);
      float clusters=texture2D(garden11,leafUv*.053).z-.5;
      vec2 flecks=texture2D(garden11,leafUv*.81).xy-.5;
      float tips=smoothstep(.4,.87,micro.a);
      float shade=mix(.77,.94,smoothstep(.22,1.04,sc11.y));
      outgoingLight*=shade*(.80+.73*clusters+nearby*(.36*flecks.x+.28*flecks.y+.25*micro.y+.29*tips));
      outgoingLight+=diffuseColor.rgb*(.29+.31*micro.b)*(1.-dusk11)*nearby;
      outgoingLight+=vec3(.085,.124,.025)*tips*micro.r*nearby*(1.-dusk11)*smoothstep(-.75,.46,nv.y);
    `:`
      vec4 sand=texture2D(garden11,uv*.874);
      float weather=texture2D(garden11,uv*.0066).g-.5;
      vec2 p=uv*2.;
      vec2 dp=max(fwidth(p),vec2(.0001));
      vec2 d=abs(fract(p+.5)-.5);
      vec2 mask=(1.-smoothstep(vec2(.005)-dp*.5,vec2(.005)+dp*.5,d))*min(vec2(1.),.01/dp);
      float joint=max(mask.x,mask.y);
      float tile=texture2D(garden11,(floor(p)+.5)/128.).x-.5;
      outgoingLight*=1.+weather*.117+nearby*(.133*tile-.53*joint+.253*(sand.r-.5)+.121*(sand.g-.5));
      ${slit?`
       float inside=step(radius,10.4);
       float u=mix(abs(nv.x)>.6?uv.y:uv.x,atan(deck.y,deck.x)*max(radius,.1),inside);
       float band=abs(fract(u*16.2)-.5);
       outgoingLight+=vec3(.163,.167,.177)*smoothstep(.32,.46,band)*nearby*(1.-dusk11);
      `:''}
      ${wet?`
       vec3 view=normalize(cameraPosition-sc11);
       float shine=pow(1.-clamp(dot(view,nv),.0,1.),3.);
       float wave=sin(radius*13.-z11*4.+weather*8.)*.5+.5;
       float drops=texture2D(garden11,uv*.045+vec2(z11*.008,z11*.003)).y;
       vec3 sky=mix(vec3(.22,.46,.64),vec3(.91,.366,.125),sun11);
       sky=mix(sky,vec3(.021,.124,.23),dusk11);
       outgoingLight=mix(outgoingLight*.61,sky,shine*(.24+.37*drops)+.071*wave);
       float glint=smoothstep(.6,.975,drops)*wave*nearby;
       outgoingLight+=mix(vec3(.105,.117,.132),vec3(.09,.42,.52),dusk11)*glint;
      `:''}
    `}
   }
   #include <opaque_fragment>`);
 };
}

// Two metre grids in one R8 mip pyramid. Its largest level is about 2 MiB.
// Decode the existing meshes once, without fetching or keeping a second map.
const courtyards={value:null};
const shaded=new WeakSet();
function tintGround(m){
 if(shaded.has(m))return;
 if(!/^SJ_(road|lawn|walk|pebble|curb|granite|road10|axisTurf|axisPave|axisGranite|axisRim|axisRed|paving|stone|slate|resbrick|brick|tile11|facadePale|slabGrey|redwall10|apron10|gatepave|gateconcrete|axisWet|libstone|terrace11|park11|gardenStone11|libTread11)$/i.test(m.name))return;
 shaded.add(m);
 const prev=m.onBeforeCompile,key=m.customProgramCacheKey();
 m.customProgramCacheKey=()=>key+'/court-occlusion11';
 m.onBeforeCompile=function(shader,renderer){
  prev.call(this,shader,renderer);
  shader.uniforms.scCourts11=courtyards;
  shader.vertexShader='varying vec3 court11;\n'+shader.vertexShader.replace('#include <project_vertex>',
    'court11=(modelMatrix*vec4(transformed,1.)).xyz;\n#include <project_vertex>');
  shader.fragmentShader='uniform sampler2D scCourts11;varying vec3 court11;\n'+shader.fragmentShader
   .replace('#include <opaque_fragment>',`
   if(court11.y<3.6){
    vec2 metre=court11.xz+(court11.z< -1000.?vec2(-20.,3460.):vec2(512.,642.));
    vec2 maskUV=metre/vec2(1024.,2048.);
    vec2 edge=min(metre,vec2(1024.,2048.)-metre);
    float fade=(1.-smoothstep(.18,3.6,court11.y))*smoothstep(0.,12.,min(edge.x,edge.y));
    float foot=textureLod(scCourts11,maskUV,.65).r;
    float penumbra=textureLod(scCourts11,maskUV,2.04).r;
    float diffuseShadow=textureLod(scCourts11,maskUV,3.85).r;
    float shelter=fade*dot(vec3(foot,penumbra,diffuseShadow),vec3(.235,.259,.183));
    outgoingLight*=vec3(1.)-shelter*vec3(.88,.79,.68);
   }
   #include <opaque_fragment>`);
 };
}

export function landscape11(renderer,sites){
 const rt=new T.WebGLRenderTarget(1024,2048,{format:T.RedFormat,type:T.UnsignedByteType,
  magFilter:T.LinearFilter,minFilter:T.LinearMipmapLinearFilter,depthBuffer:false,stencilBuffer:false,generateMipmaps:true});
 rt.texture.name='Ground contact from campus roofs';
 courtyards.value=rt.texture;
 const pass=new T.Scene(),cam=new T.OrthographicCamera(-1,1,1,-1,.1,200);
 pass.background=new T.Color(0);
 const mat=new T.ShaderMaterial({
  side:T.DoubleSide,depthWrite:false,depthTest:false,blending:T.NoBlending,
  vertexShader:`varying float above;
  void main(){
   vec3 p=(modelMatrix*vec4(position,1.)).xyz;
   vec2 metre=p.xz+(p.z< -1000.?vec2(-20.,3460.):vec2(512.,642.));
   above=p.y;
   gl_Position=vec4(metre/vec2(512.,1024.)-1.,0.,1.);
  }`,
  fragmentShader:`varying float above;
  void main(){
   if(above<.49)discard;
   gl_FragColor=vec4(1.);
  }`
 });
 const lazy=[],bounds=new T.Box3(),center=new T.Vector3();
 for(const [campus,site] of Object.entries(sites)){
  for(const ob of site.children){
   if(!ob.isMesh||ob.isInstancedMesh)continue;
   const id=ob.userData.pid||'',name=ob.material.name;
   if(!id)continue;
   const interior=/(_inside|_in$|_F[1-8]$|inside$)/.test(id);
   const managed=interior||/_(city10|iron10|apron10)$/.test(id);
   if(!interior)tintGround(ob.material);
   const g=ob.geometry;
   if(!g.boundingBox)g.computeBoundingBox();
   bounds.copy(g.boundingBox).applyMatrix4(ob.matrix);
   if(!ob.userData.visualOnly&&!interior&&bounds.max.y>.51&&bounds.min.y<15&&
      !/^(SJ_(lamp|needle|lamp11|gold|pearl|libstrip|gatewire|signblue|reslight|resdoor|resoak|rescloth))$/.test(name)){
    const tile=new T.Mesh(g,mat);
    tile.matrixAutoUpdate=false;tile.frustumCulled=false;tile.matrix.copy(ob.matrix);
    tile.matrixWorldNeedsUpdate=true;pass.add(tile);
   }
   if(managed)continue;
   // Omit small pieces only after they subtend a few pixels. A hidden mesh
   // still participates in ray picking, collision and the navigation grid.
   const size=bounds.getSize(center).length();
   const letters=ob.userData.campusLetters;
   let radius=letters?Math.min(354,Math.max(34,size*59)):0;
   if(/^SJ_(ac11|acFan11|acCase11|louvre11|respipe11|rope11|line11|acDrain11|sticker11|libSlit11|libTread11|libJoint11|cupric11|paint11|letterbox11|rose11)$/.test(name))radius=84;
   else if(id.startsWith('s_res')&&/^SJ_(rescloth|resoak|resjade|resdoor|reslight)$/.test(name))radius=70;
   else if(/_[a-z]*orn11/.test(id))radius=121;
   else if(id.includes('_yard14_')&&!letters)radius=id.includes('gate')?170:118;
   else if(id==='s_lab'&&name==='SJ_slate')radius=214;
   if(!radius)continue;
   lazy.push({ob,campus,b:bounds.clone(),radius});
  }
 }
 const previous=renderer.getRenderTarget(),auto=renderer.autoClear,shadow=renderer.shadowMap.needsUpdate;
 try{
  renderer.autoClear=true;renderer.setRenderTarget(rt);renderer.render(pass,cam);
 }finally{
  renderer.setRenderTarget(previous);renderer.autoClear=auto;renderer.shadowMap.needsUpdate=shadow;
  pass.clear();mat.dispose();
 }
 let prevSite,lastScale=0,visible=0;
 const last=new T.Vector3(1e4,0,0);
 function update(cam,site,quality,walking){
   const p=cam.position,scale=(quality==='流畅'?.68:quality==='超清'?1.35:1)*(walking?1:.77);
   if(prevSite===site&&lastScale===scale&&last.distanceToSquared(p)<3.2)return;
   prevSite=site;lastScale=scale;last.copy(p);visible=0;
   for(const {ob,b,campus,radius} of lazy){
    if(campus!==site)continue;
    ob.visible=b.distanceToPoint(p)<radius*scale*(ob.visible?1.055:1);
    if(ob.visible)visible++;
   }
 }
 return {update,state:()=>({visible,managed:lazy.length,masks:[rt.width,rt.height]})};
}

// Combine the large, fixed building shells into one draw per distant block.
// Keep each real roof profile, courtyards and window colour. The threshold is
// based on triangle area in square metres. Nothing is simplified in the BVH.
export function distantBuildings11(sites,night){
 const distant=new T.MeshLambertMaterial({vertexColors:true,side:T.DoubleSide});
 distant.customProgramCacheKey=()=> 'distant blocks 11';
 distant.onBeforeCompile=sh=>{
  sh.uniforms.window11=night;
  sh.fragmentShader='uniform float window11;\n'+sh.fragmentShader.replace('#include <emissivemap_fragment>',`
    #include <emissivemap_fragment>
    float glass11=smoothstep(.016,.069,diffuseColor.b-diffuseColor.r);
    totalEmissiveRadiance+=glass11*mix(vec3(.022,.051,.071),vec3(.13,.095,.06),window11);
  `);
 };
 const batches=[],cameraVP=new T.Matrix4(),frustum=new T.Frustum();
 let size=0,drawn=0;
 for(const [campus,site] of Object.entries(sites)){
  const ids=new Map();
  for(const ob of site.children){
    const id=ob.userData.pid;
    if(!ob.isMesh||ob.isInstancedMesh||!id||!(/^(s_(admin|east|sdwing11|west|study|learn|lab|hall|lifeservice|dining2|service10|frontage|activity11|res\d+_\d+)|n_(life|hall|lib|east|side|chem11|approach11|wings))$/.test(id)))continue;
    const batch=ids.get(id)??{campus,full:[],box:new T.Box3(),far:false};
    batch.full.push(ob);batch.box.union(new T.Box3().setFromObject(ob));ids.set(id,batch);
  }
  for(const [id,batch] of ids){
   const pts=[],rgb=[],v0=new T.Vector3(),v1=new T.Vector3(),v2=new T.Vector3();
   const ab=new T.Vector3(),ac=new T.Vector3();
   const minArea=id.startsWith('s_res')?.28:.41;
   for(const ob of batch.full){
    if(ob.userData.campusLetters||ob.material.transparent)continue;
    const {index,attributes:{position:p}}=ob.geometry,c=ob.material.color;
    const take=(v,i)=>v.fromBufferAttribute(p,index?index.getX(i):i).applyMatrix4(ob.matrix);
    const count=index?index.count:p.count;
    for(let j=0;j<count;j+=3){
     take(v0,j);take(v1,j+1);take(v2,j+2);
     if(Math.max(v0.y,v1.y,v2.y)<.29)continue;
     ab.subVectors(v1,v0);ac.subVectors(v2,v0);
     if(ab.cross(ac).lengthSq()<4*minArea*minArea)continue;
     for(const v of [v0,v1,v2]){
      pts.push(v.x,v.y,v.z);rgb.push(Math.round(c.r*255),Math.round(c.g*255),Math.round(c.b*255));
     }
    }
   }
   if(pts.length<108)continue;
   const shell=new T.BufferGeometry();
   shell.setAttribute('position',new T.Float32BufferAttribute(pts,3));
   shell.setAttribute('color',new T.Uint8BufferAttribute(rgb,3,true));
   shell.computeVertexNormals();shell.computeBoundingSphere();
   const proxy=new T.Mesh(shell,distant);
   proxy.name='Exterior LOD / '+id;proxy.userData.visualOnly=true;proxy.visible=false;
   proxy.matrixAutoUpdate=false;site.add(proxy);
   batch.proxy=proxy;batch.saved=new Uint8Array(batch.full.length);
   batch.factor=/res|frontage|approach|dining/.test(id)?.83:1;
   batches.push(batch);size+=pts.length/9;
  }
 }
 function update(cam,site,walking,quality){
  if(walking){
   cam.updateMatrixWorld();
   frustum.setFromProjectionMatrix(cameraVP.multiplyMatrices(cam.projectionMatrix,cam.matrixWorldInverse));
  }
  const radius=quality==='流畅'?113:quality==='超清'?280:182;
  drawn=0;
  for(const b of batches){
   const d=b.box.distanceToPoint(cam.position);
   const far=site===b.campus&&walking&&d>radius*b.factor*(b.far?.94:1.06);
   if(far&&!b.far)b.full.forEach((ob,i)=>b.saved[i]=+ob.visible);
   if(far)b.full.forEach(ob=>{ob.visible=false});
   else if(b.far)b.full.forEach((ob,i)=>{ob.visible=!!b.saved[i]});
   b.far=far;b.proxy.visible=far&&frustum.intersectsBox(b.box);
   if(b.proxy.visible)drawn++;
  }
 }
 return {update,state:()=>({drawn,total:batches.length,faces:size})};
}
