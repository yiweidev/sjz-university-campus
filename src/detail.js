import * as T from 'three';

// Material detail in metres. Use screen-space derivatives to avoid distant shimmer.
export function decorate(m,night){
 const type=/^SJ_(brick|pier10|courtbrick|rgbad5744|rgbad6048|rgbab5844|rgbb55649|rgbbb6651|rgbbd5c4c|rgbae6847|rgbdfc3b4|rgb633224|rgb633326)$/i.test(m.name)?1:
 /^SJ_(walk|curb|rgbc8bead|rgbd9d3c3|stone|rgbb28a79|pebble)$/i.test(m.name)?2:
 m.name==='SJ_road'?3:/^SJ_(glass|pane|dark|blueglass|jadeglass)/.test(m.name)?4:
 /^SJ_(marble|ivory|rim|pearl|tile|granite|roofred|rgbece7d8|rgbe1d8c5|rgbd4c5b1|rgbeae7de|rgbe5d6be|rgb6c84a6|roof|slate)/i.test(m.name)?5:
 /^SJ_(lawn|hedge)|^Flora/.test(m.name)?6:0;
 if(!type||m.userData.fine)return;
 m.userData.fine=true;
 const sub=m.name==='SJ_pebble'?1:m.name==='SJ_blueglass'?1:m.name==='SJ_jadeglass'?2:
  m.name==='SJ_tile'?1:m.name==='SJ_granite'?2:m.name==='SJ_roofred'?3:0;
 const source=m.onBeforeCompile,key=m.customProgramCacheKey();
 m.customProgramCacheKey=()=>key+'-surface-'+type+'-'+sub+'-'+m.name;
 if(type===4)m.roughness=sub?.22:.30;
 if(type===1&&!/^SJ_rgb(dfc3b4|633224|633326)$/i.test(m.name))m.color.set(m.name==='SJ_rgbae6847'?0xb86b47:0xa84b3d);
 if(type===2&&m.name==='SJ_walk')m.color.set(0xd2cec4);
 if(type===3)m.color.set(0x636a6e);
 if(type===5&&sub===1){m.roughness=.45;m.color.set(0xf4f2ec)}
 if(type===5&&sub===3){m.roughness=.38;m.color.set(0x94392a)}
 if(type===6&&m.name==='SJ_lawn')m.color.set(0x7fa04f);
 m.onBeforeCompile=function(sh,renderer){
   source.call(this,sh,renderer);
   sh.uniforms.edNight=night;
   sh.vertexShader='varying vec3 edP; varying vec3 edN;\n'+sh.vertexShader.replace('#include <project_vertex>',`
     vec4 edLocal = vec4(transformed,1.);
     #ifdef USE_INSTANCING
       edLocal=instanceMatrix*edLocal;
     #endif
     edP = (modelMatrix*edLocal).xyz;
     edN = normalize(mat3(modelMatrix)*objectNormal);
     #include <project_vertex>`);
   sh.fragmentShader='varying vec3 edP; varying vec3 edN; uniform float edNight;\n'+`
    float edHash(vec2 p){vec3 v=fract(p.xyx*.1031);v+=dot(v,v.yzx+33.33);return fract((v.x+v.y)*v.z);}
    float edNoise(vec2 uv){
      vec2 i=floor(uv), t=fract(uv);t=t*t*(3.-2.*t);
      return mix(mix(edHash(i),edHash(i+vec2(1,0)),t.x),mix(edHash(i+vec2(0,1)),edHash(i+vec2(1)),t.x),t.y);
    }
    float edLine(vec2 p,vec2 w){
      vec2 pix=max(fwidth(p),vec2(.00001)),dist=abs(fract(p+.5)-.5);
      vec2 g=(1.-smoothstep(w-pix*.5,w+pix*.5,dist))*clamp(2.*w/pix,0.,1.);
      return max(g.x,g.y);
    }
   `+sh.fragmentShader.replace('#include <color_fragment>',`
    #include <color_fragment>
    vec3 en=abs(normalize(edN));vec2 uvW=en.y>.64?edP.xz:vec2(en.x>en.z?edP.z:edP.x,edP.y);
    float nearW=1.-smoothstep(38.,154.,length(cameraPosition-edP));
    float speck=(edHash(floor(uvW*105.))-.5)*(1.-smoothstep(.007,.045,length(fwidth(uvW))));
    float drift=edNoise(uvW*.46)-.5;
    #if ED_TYPE==1
      vec2 brick=uvW/vec2(.245,.078);
      float row=floor(brick.y);brick.x+=.5*mod(row,2.);
      float mortar=edLine(brick,vec2(.016,.045));
      float baked=edHash(floor(brick))-.5;
      diffuseColor.rgb*=1.+.16*drift+nearW*(baked*.28+.13*speck);
      diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.53,.43,.35),.46*mortar*nearW);
    #elif ED_TYPE==2
      #if ED_SUB==1
        vec2 peb=uvW*14.5;
        vec2 pid=floor(peb),pf=fract(peb)-.5;
        float ph=edHash(pid);
        float pr=length(pf-.18*vec2(ph-.5,edHash(pid+7.3)-.5));
        float stoneMask=1.-smoothstep(.26,.41,pr);
        vec3 pCol=diffuseColor.rgb*(.76+.46*ph);
        diffuseColor.rgb=mix(diffuseColor.rgb*.58,pCol,mix(.55,stoneMask,nearW));
      #else
        vec2 slabs=uvW/vec2(.84,.57);
        float joint=edLine(slabs,vec2(.0032,.0052));
        diffuseColor.rgb*=1.+drift*.065+nearW*(.085*(edHash(floor(slabs))-.5)-.52*joint+.12*speck);
        diffuseColor.rgb*=1.-.19*nearW*edLine(uvW/4.0,vec2(.0018));
      #endif
    #elif ED_TYPE==3
      diffuseColor.rgb*=.86+.10*drift+nearW*(.42*speck+.08*edNoise(uvW*16.));
    #elif ED_TYPE==4
      vec3 sight=normalize(edP-cameraPosition),rf=reflect(sight,normalize(edN));
      vec2 bay=uvW/vec2(1.48,1.62);
      float shade=edHash(floor(bay)),mullion=edLine(bay,vec2(.0085,.0065));
      float skyBlend=smoothstep(-.08,.34,rf.y+.025*drift);
      #if ED_SUB==1
        vec3 viewTone=mix(vec3(.035,.19,.33),vec3(.24,.64,.89),skyBlend);
      #elif ED_SUB==2
        vec3 viewTone=mix(vec3(.03,.19,.16),vec3(.21,.64,.52),skyBlend);
      #else
        vec3 viewTone=mix(vec3(.027,.078,.11),vec3(.29,.51,.64),skyBlend);
      #endif
      vec2 ref=rf.xz/max(rf.y+.15,.105)*2.5;
      viewTone+=skyBlend*.29*smoothstep(.50,.77,edNoise(ref)*.72+edNoise(ref*3.2)*.28);
      viewTone+=vec3(.12,.14,.15)*pow(1.-abs(dot(sight,normalize(edN))),2.7);
      float skyline10=.075+.22*edNoise(vec2(floor(13.*(rf.x+rf.z)),.25));
      float reflect10=(1.-smoothstep(skyline10-.055,skyline10+.055,rf.y))*.61;
      viewTone=mix(viewTone,vec3(.048,.096,.115)+.046*edNoise(ref),reflect10);
      viewTone*=.68+shade*.38+.13*drift;
      float blind=step(.68,shade)*(1.-smoothstep(.002,.08,length(fwidth(uvW))))*nearW;
      viewTone=mix(viewTone,vec3(.31,.35,.34),blind*(.18+.08*cos(uvW.y*77.)));
      diffuseColor.rgb=mix(diffuseColor.rgb,viewTone,(.76+.08*float(ED_SUB>0))*(1.-edNight));
      diffuseColor.rgb*=1.-.70*mullion;
    #elif ED_TYPE==5
      #if ED_SUB==1
        vec2 ctile=uvW/vec2(.26,.12);
        ctile.x+=.5*mod(floor(ctile.y),2.);
        float grout=edLine(ctile,vec2(.012,.024));
        diffuseColor.rgb*=1.+.032*drift+nearW*(.038*(edHash(floor(ctile))-.5)+.05*speck-.22*grout);
      #elif ED_SUB==2
        float crystal=edNoise(uvW*26.)*.55+edNoise(uvW*74.)*.45;
        float strata=edNoise(vec2(uvW.x*.7,uvW.y*2.4))-.5;
        diffuseColor.rgb*=.88+.18*strata+nearW*(.24*(crystal-.5)+.18*speck);
      #elif ED_SUB==3
        float furrow=.5+.5*cos(uvW.x*34.9);
        float course=edLine(vec2(0.,uvW.y/.24),vec2(.0,.028));
        diffuseColor.rgb*=.80+.32*furrow+.08*drift-nearW*.22*course;
      #else
        vec2 board=uvW/vec2(1.3,.7);
        float seam=edLine(board,vec2(.0028,.004));
        diffuseColor.rgb*=1.+.052*drift+nearW*(.064*(edHash(floor(board))-.5)+.09*speck-.34*seam);
      #endif
    #elif ED_TYPE==6
      #if ED_FOLIAGE == 1
        if(length(cameraPosition-edP)<4.5)discard;
      #endif
      #if ED_FOLIAGE == 1
        // Vary the edges and lighting of leaf clusters, with distance filtering.
        vec2 leaves=(edP.xz+vec2(.21,.87)*edP.y)*6.8;
        float clusters=edNoise(leaves);
        float clarity=1.-smoothstep(.4,1.7,length(fwidth(leaves)));
        float flecks=edNoise(leaves*2.7);
        float pores=mix(.5,.61*clusters+.39*flecks,clarity);
        if(pores<.249&&edP.y>1.95)discard;
        diffuseColor.rgb*=.63+.33*drift+.89*pores+nearW*.22*speck;
        diffuseColor.rgb+=vec3(.058,.088,.008)*smoothstep(.5,.82,pores)*(1.-edNight);
      #else
        diffuseColor.rgb*=.92+.28*drift+nearW*(.30*speck+.20*(edNoise(uvW*6.)-.5));
      #endif
    #endif
    if(en.y<.65){
      float foot=.57+.32*smoothstep(.05,.49,edP.y)+.11*smoothstep(.42,2.48,edP.y);
      diffuseColor.rgb*=foot;
    }
    if(edN.y<-.45)diffuseColor.rgb*=.88+.06*drift;
   `);
   sh.defines.ED_TYPE=type;
   sh.defines.ED_SUB=sub;
   sh.defines.ED_FOLIAGE=m.name.startsWith('Flora')?1:0;
 };
}

export function skyDome(scene,dark,direction,warm,clock){
 const sky=new T.Mesh(new T.SphereGeometry(1350,32,20),new T.ShaderMaterial({
  side:T.BackSide,depthWrite:false,depthTest:true,fog:false,uniforms:{night:dark,sunDir:direction,warm,seconds:clock},
  vertexShader:'varying vec3 vDir; void main(){ vDir=position;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }',
  fragmentShader:`varying vec3 vDir;uniform float night,warm,seconds;uniform vec3 sunDir;
  float h(vec2 p){vec3 v=fract(p.xyx*.1031);v+=dot(v,v.yzx+33.33);return fract((v.x+v.y)*v.z);}
  float n(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1)),f.x),f.y);}
  void main(){
   vec3 d=normalize(vDir);float t=max(0.,d.y);
   float align=max(0.,dot(d,sunDir)),horizon=1.-smoothstep(.01,.52,t);
   vec2 q=d.xz/(t+.10)*2.1+vec2(seconds*.006,seconds*.001);
   mat2 spin=mat2(.8,-.6,.6,.8);
   float cloud=.48*n(q)+.28*n(spin*q*2.1)+.16*n(q*4.3)+.08*n(spin*q*10.);
   float cover=smoothstep(.475,.76,cloud)*smoothstep(.03,.22,t);
   vec3 zenith=mix(vec3(.074,.27,.63),vec3(.046,.085,.23),warm);
   vec3 low=mix(vec3(.715,.844,.912),mix(vec3(.70,.33,.29),vec3(1.81,.57,.132),align),warm);
   vec3 color=mix(low,zenith,smoothstep(0.,.86,pow(t,.66)));
   vec3 rim=mix(vec3(.97,.96,.94),mix(vec3(.55,.195,.155),vec3(1.4,.59,.22),align),warm);
   color=mix(color,rim*(1.21-.38*cover),.77*cover);
   vec3 halo=mix(vec3(1.,.82,.55),vec3(1.,.40,.095),warm);
   float disc=1.-smoothstep(.014,.017,length(d-sunDir));
   color+=halo*(.39*pow(align,14.)+1.33*pow(align,180.)+10.*disc)*(1.-.62*cover);
   color+=vec3(.30,.094,.038)*warm*horizon*pow(align,4.);
   vec3 starlight=mix(vec3(.036,.064,.134),vec3(.002,.005,.031),smoothstep(.04,.64,t));
   if(night>.01){
    vec2 sp=d.xz/(t+1.)*187.;
    float seed=h(floor(sp)),sz=max(length(fwidth(sp))*.45,.08);
    float star=(1.-smoothstep(.025,.085+sz,length(fract(sp)-.5)))*min(1.,.17/sz);
    starlight+=vec3(.62,.74,1.)*star*step(.965,seed)*smoothstep(.06,.36,t)*(.7+.28*sin(seconds*1.17+seed*1100.));
    starlight+=vec3(.34,.49,.8)*(.115*pow(align,60.)+.20*pow(align,860.));
    starlight+=vec3(1.8,1.96,2.4)*(1.-smoothstep(.019,.021,length(d-sunDir)))*(.66+n(d.xz*133.)*.54);
    starlight=mix(starlight,vec3(.027,.04,.085),cover*.51);
   }
   color=mix(color,starlight,night);
   gl_FragColor=vec4(color,1.);
   #include <tonemapping_fragment>
   #include <colorspace_fragment>
  }`
 }));
 sky.frustumCulled=false;sky.renderOrder=12;sky.visible=false;scene.add(sky);return sky;
}
