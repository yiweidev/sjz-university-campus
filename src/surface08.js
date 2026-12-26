import * as T from 'three';

// One tileable, linear data map for all masonry and paving. R is coarse
// mottling, G is aggregate and BA hold two slopes. Mips filter all channels,
// including the slopes, before a highlight is evaluated on a grazing surface.
const patched=new WeakSet();
let grain;
function aggregate(){
 if(grain)return grain;
 const size=256,pixels=new Uint8Array(size*size*4);
 let seed=86719;
 const random=()=>((seed=Math.imul(1664525,seed)+1013904223>>>0)>>>24);
 const field=new Uint8Array(size*size);
 for(let i=0;i<field.length;i++)field[i]=random();
 for(let y=0;y<size;y++)for(let x=0;x<size;x++){
  const i=(y*size+x)*4;
  const dx=field[y*size+((x+1)&255)]-field[y*size+((x+255)&255)];
  const dy=field[((y+1)&255)*size+x]-field[((y+255)&255)*size+x];
  pixels[i]=random();pixels[i+1]=field[i>>2];
  pixels[i+2]=(dx+255)>>1;pixels[i+3]=(dy+255)>>1;
 }
 grain=new T.DataTexture(pixels,size,size,T.RGBAFormat);
 grain.name='Campus masonry and paving';
 grain.wrapS=grain.wrapT=T.RepeatWrapping;
 grain.magFilter=T.LinearFilter;grain.minFilter=T.LinearMipmapLinearFilter;
 grain.generateMipmaps=true;grain.needsUpdate=true;
 return grain;
}

// ED_TYPE 1, 2, 3 and 5 use the metre-based coordinates from detail.js.
// Keep window, terrain, lettering, interior props and library shaders intact.
export function refineSurface(m,id){
 if(patched.has(m)||id?.startsWith('s_lib')||!m.userData.fine)return;
 if(!/^SJ_(brick|road|curb|walk|stone|ivory|tile|granite|marble|rgb(ad5744|ad6048|ab5844|b55649|bb6651|bd5c4c|ae6847|b28a79))$/i.test(m.name))return;
 patched.add(m);
 const prev=m.onBeforeCompile,key=m.customProgramCacheKey(),map=aggregate();
 m.customProgramCacheKey=()=>key+'/surface08';
 m.onBeforeCompile=function(sh,renderer){
  prev.call(this,sh,renderer);
  if(![1,2,3,5].includes(sh.defines.ED_TYPE))return;
  sh.uniforms.surfaceGrain08={value:map};
  sh.fragmentShader='uniform sampler2D surfaceGrain08;\n'+sh.fragmentShader
   // Fade the old high-frequency pattern when a row occupies < 3 pixels.
   // Use unshifted UVs as the filtering metric, even on a running bond.
   .replace('float speck=',`
    float footprint08=max(fwidth(uvW).x,fwidth(uvW).y);
    #if ED_TYPE==1
      nearW*=1.-smoothstep(.022,.065,footprint08);
    #elif ED_TYPE==5 && ED_SUB==1
      nearW*=1.-smoothstep(.033,.10,footprint08);
    #elif ED_TYPE==3
      nearW*=1.-smoothstep(.025,.07,footprint08);
    #else
      nearW*=1.-smoothstep(.13,.42,footprint08);
    #endif
    float speck=`)
   .replace('#include <normal_fragment_maps>',`#include <normal_fragment_maps>
   {
    vec4 sand=texture2D(surfaceGrain08,uvW*.597);
    float stain=texture2D(surfaceGrain08,uvW*.0061).r-.5;
    float grit=sand.g-.5;
    vec2 slope=(sand.ba-.5);
    #if ED_TYPE==3
      // A fine aggregate, slightly different aggregate densities between pours.
      float wear=texture2D(surfaceGrain08,uvW*.0013).r-.5;
      diffuseColor.rgb*=1.+.23*stain+.54*grit+.13*wear;
      roughnessFactor=clamp(.80+.16*wear+.22*grit,.55,.97);
      slope*=.31;
    #else
      #if ED_TYPE==1
        vec2 pitch=vec2(.245,.078);
        vec2 bond=brick;
        float tint=baked*nearW;
        diffuseColor.rgb*=vec3(1.+.05*tint,1.-.11*tint,1.-.19*tint);
        diffuseColor.rgb*=1.+.13*stain+.23*grit;
        vec2 groove=vec2(.0042);
        slope*=.14;
        roughnessFactor=.83+.12*grit;
      #elif ED_TYPE==2
        vec2 pitch=vec2(.84,.57),bond=slabs;
        vec2 groove=vec2(.003);
        diffuseColor.rgb*=1.+.085*stain+.19*grit;
        slope*=.095;
        roughnessFactor=.71+.12*stain+.17*grit;
      #else
        #if ED_SUB==1
          vec2 pitch=vec2(.26,.12),bond=ctile;
        #else
          vec2 pitch=vec2(1.3,.7),bond=uvW/pitch;
        #endif
        vec2 groove=vec2(.0026);
        diffuseColor.rgb*=1.+.065*stain+.13*grit;
        slope*=.072;
      #endif
      // Recessed joint plus a bevel that catches the actual directional light.
      // At a distance the relief softens separately on each axis.
      vec2 edge=(fract(bond+.5)-.5)*pitch;
      vec2 width=max(fwidth(uvW),vec2(.0002));
      vec2 band=abs(edge)-groove;
      vec2 bevel=(1.-smoothstep(vec2(.0),width+.003,abs(band)))*min(vec2(1.),.004/width);
      slope-=sign(edge)*bevel*.36;
      vec2 cavity=(1.-smoothstep(-width,width+.001,band))*min(vec2(1.),2.*groove/width);
      float joint08=max(cavity.x,cavity.y);
      diffuseColor.rgb*=1.-.23*joint08;
      roughnessFactor=mix(roughnessFactor,.94,joint08);
      if(en.y<.5){
        float base=1.-smoothstep(.12,.76+.18*stain,edP.y);
        float rain=texture2D(surfaceGrain08,vec2(uvW.x*.013,uvW.y*.00081)).r-.5;
        diffuseColor.rgb*=1.-.18*base+rain*(.036+.13*base);
      }
    #endif
    vec3 u=en.y>.64||en.x<=en.z?vec3(1.,0.,0.):vec3(0.,0.,1.);
    vec3 v=en.y>.64?vec3(0.,0.,1.):vec3(0.,1.,0.);
    normal=normalize(normal+mat3(viewMatrix)*(slope.x*u+slope.y*v));
   }`);
 };
}
