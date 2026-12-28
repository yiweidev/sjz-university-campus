import {aggregate} from './patina11.js';
import * as T from 'three';

// Reuse one small grain texture across both campuses. Court meshes carry
// the collision, and the fine wire is filtered out beyond a few metres.
const done=new WeakSet();
export function finish14(o){
 const m=o.material,n=m.name.slice(3);
 if(n==='displayGlass14'){
   m.transparent=true;m.depthWrite=false;m.opacity=.128;m.roughness=.094;
   o.userData.visualOnly=true;o.castShadow=false;return;
 }
 if(n==='skyVault14'||n==='star14'){
   o.userData.visualOnly=true;o.castShadow=false;
   if(done.has(m))return;
   done.add(m);m.side=T.DoubleSide;
   if(n==='star14'){m.emissive.setHex(0xa5d8ff);m.emissiveIntensity=1.6;return}
   // Integrate the projection in the actual curved surface. Animated by
   // camera movement only. No time-driven sky uploads or extra render pass.
   m.customProgramCacheKey=()=>'/vault14';
   m.onBeforeCompile=s=>{
     s.uniforms.dust14={value:aggregate()};
     s.vertexShader='varying vec3 sky14;\n'+s.vertexShader.replace('#include <project_vertex>',
       'sky14=(modelMatrix*vec4(transformed,1.)).xyz;\n#include <project_vertex>');
     s.fragmentShader=`varying vec3 sky14;uniform sampler2D dust14;
       float stars14(vec2 p,float cut){
         vec3 h=texture2D(dust14,(floor(p)+.5)/128.).rgb;
         vec2 d=fract(p)-.14-.72*h.xy;
         return smoothstep(cut,1.,h.z)*(.71*exp(-dot(d,d)*480.)+.19*exp(-dot(d,d)*55.));
       }
       `+s.fragmentShader.replace('#include <opaque_fragment>',`
         vec3 starDir=normalize(sky14-vec3(67.439,8.569,-314.485));
         vec2 skyUv=starDir.xz/(1.+starDir.y);
         float lat=dot(starDir,normalize(vec3(.48,.42,-.9)));
         float density=texture2D(dust14,skyUv*.061).b*.56+texture2D(dust14,skyUv*.197).g*.32+texture2D(dust14,skyUv*.59).b*.12;
         float galaxy=exp(-13.*lat*lat)*smoothstep(.22,.8,density);
         float lights=stars14(skyUv*56.,.78)+stars14(skyUv*132.+vec2(.35,4.),.91);
         vec3 galaxyCol=mix(vec3(.102,.076,.266),vec3(.079,.205,.396),starDir.x*.5+.5);
         outgoingLight=mix(vec3(.032,.098,.218),vec3(.003,.008,.055),smoothstep(.0,.88,starDir.y))+galaxy*galaxyCol;
         outgoingLight+=vec3(.887,.92,1.)*lights*(1.22+2.9*galaxy);
         #include <opaque_fragment>
       `);
   };
   return;
 }
 if(!/^(apron|bond|asphalt|net|hedge|belt|kerb|drain)14$/.test(n))return;
 if(n==='net14')o.castShadow=false;
 if(done.has(m))return;
 done.add(m);
 const net=n==='net14',leaf=/^(hedge|belt)/.test(n);
 if(net){m.side=T.DoubleSide;m.transparent=true;m.depthWrite=false;m.forceSinglePass=true}
 const prev=m.onBeforeCompile,key=m.customProgramCacheKey();
 m.customProgramCacheKey=()=>key+'/courts/'+n;
 m.onBeforeCompile=function(s,renderer){
   prev.call(this,s,renderer);
   s.uniforms.grain14={value:aggregate()};
   s.vertexShader='varying vec3 siteP14;\n'+s.vertexShader.replace('#include <project_vertex>','siteP14=(modelMatrix*vec4(transformed,1.)).xyz;\n#include <project_vertex>');
   let shader=net?`
    vec2 q14=vec2(siteP14.x+siteP14.z,siteP14.y);
    q14=vec2(q14.x+q14.y,q14.x-q14.y)*8.;
    vec2 grid14=abs(fract(q14)-.5)/max(fwidth(q14),vec2(.0001));
    float fade14=smoothstep(.12,.72,max(fwidth(q14.x),fwidth(q14.y)));
    diffuseColor.a*=mix(1.-smoothstep(.12,.78,min(grid14.x,grid14.y)),.135,fade14);
    if(diffuseColor.a<.01)discard;
   `:`
    vec2 a14=siteP14.xz+vec2(.68,.39)*siteP14.y;
    vec3 g14=texture2D(grain14,a14*.542).rgb-.5;
    diffuseColor.rgb*=1.+dot(g14,vec3(.14,.085,.06));
   `;
   if(leaf)shader+='diffuseColor.rgb*=.76+texture2D(grain14,a14*.038).r*.46;';
   if(n==='apron14'||n==='bond14'){
     shader+='vec2 cell14=a14*'+(n==='apron14'?'vec2(1.25,2.5);':'vec2(3.15,6.3);cell14.x+=.5*mod(floor(cell14.y),2.);')+`
       vec2 fw14=max(fwidth(a14)*vec2(2.,4.),vec2(.001));
       vec2 edge14=abs(fract(cell14+.5)-.5);
       vec2 seam14=1.-smoothstep(vec2(.004),vec2(.012)+fw14,edge14);
       float grout14=max(seam14.x,seam14.y)*(1.-smoothstep(.02,.38,max(fw14.x,fw14.y)));
       diffuseColor.rgb*=1.-.26*grout14+.105*(texture2D(grain14,(floor(cell14)+.5)/128.).g-.5);
     `;
   }
   s.fragmentShader='varying vec3 siteP14; uniform sampler2D grain14;\n'+s.fragmentShader.replace('#include <color_fragment>','#include <color_fragment>\n'+shader);
 };
}
