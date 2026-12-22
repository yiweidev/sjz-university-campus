import * as T from 'three';

// Material detail in metres. Use screen-space derivatives to avoid distant shimmer.
export function decorate(m,night){
 const type=/^SJ_(brick|rgbad5744|rgbad6048|rgbab5844|rgbb55649|rgbbb6651|rgbbd5c4c|rgbae6847)$/i.test(m.name)?1:
 /^SJ_(walk|curb|rgbc8bead|rgbd9d3c3|stone|rgbb28a79)$/i.test(m.name)?2:
 m.name==='SJ_road'?3:/^SJ_(glass|pane|dark)/.test(m.name)?4:
 /^SJ_(marble|ivory|rim|pearl|rgbece7d8|rgbe1d8c5|rgbd4c5b1|roof|slate)/i.test(m.name)?5:
 /^SJ_(lawn|hedge)|^Flora/.test(m.name)?6:0;
 if(!type||m.userData.fine)return;
 m.userData.fine=true;
 const source=m.onBeforeCompile,key=m.customProgramCacheKey();
 m.customProgramCacheKey=()=>key+'-surface-'+type+'-'+m.name;
 if(type===4)m.roughness=.32;
 if(type===1)m.color.set(m.name==='SJ_rgbae6847'?0xb46a46:0xa54c3f);
 if(type===2&&m.name==='SJ_walk')m.color.set(0xccc8bf);
 if(type===6&&m.name==='SJ_lawn')m.color.set(0x85a153);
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
      float mortar=edLine(brick,vec2(.015,.043));
      float baked=edHash(floor(brick))-.5;
      diffuseColor.rgb*=1.+.18*drift+nearW*(baked*.32+.14*speck);
      diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.47,.36,.27),.44*mortar*nearW);
    #elif ED_TYPE==2
      vec2 slabs=uvW/vec2(.84,.57);
      float joint=edLine(slabs,vec2(.003,.005));
      diffuseColor.rgb*=1.+drift*.07+nearW*(.081*(edHash(floor(slabs))-.5)-.55*joint+.13*speck);
      diffuseColor.rgb*=1.-.18*nearW*edLine(uvW/4.0,vec2(.0016));
    #elif ED_TYPE==3
      diffuseColor.rgb*=.84+.11*drift+nearW*(.45*speck+.08*edNoise(uvW*16.));
    #elif ED_TYPE==4
      vec3 sight=normalize(edP-cameraPosition),rf=reflect(sight,normalize(edN));
      vec2 bay=uvW/vec2(1.49,1.62);
      float shade=edHash(floor(bay)),mullion=edLine(bay,vec2(.008,.006));
      float skyBlend=smoothstep(-.065,.31,rf.y+.02*drift);
      vec3 viewTone=mix(vec3(.027,.073,.102),vec3(.285,.505,.625),skyBlend);
      vec2 ref=rf.xz/max(rf.y+.15,.105)*2.6;
      viewTone+=skyBlend*.26*smoothstep(.52,.78,edNoise(ref)*.72+edNoise(ref*3.2)*.28);
      viewTone+=vec3(.10,.11,.12)*pow(1.-abs(dot(sight,normalize(edN))),3.);
      viewTone*=.64+shade*.42+.15*drift;
      float blind=step(.66,shade)*(1.-smoothstep(.002,.08,length(fwidth(uvW))))*nearW;
      viewTone=mix(viewTone,vec3(.29,.32,.30),blind*(.22+.09*cos(uvW.y*77.)));
      diffuseColor.rgb=mix(diffuseColor.rgb,viewTone,.71*(1.-edNight));
      diffuseColor.rgb*=1.-.73*mullion;
    #elif ED_TYPE==5
      vec2 board=uvW/vec2(1.3,.7);
      float seam=edLine(board,vec2(.0028,.004));
      diffuseColor.rgb*=1.+.052*drift+nearW*(.064*(edHash(floor(board))-.5)+.09*speck-.34*seam);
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
        diffuseColor.rgb*=.61+.33*drift+.89*pores+nearW*.22*speck;
        diffuseColor.rgb+=vec3(.058,.088,.008)*smoothstep(.5,.82,pores)*(1.-edNight);
      #else
        diffuseColor.rgb*=.91+.29*drift+nearW*(.31*speck+.21*(edNoise(uvW*6.)-.5));
      #endif
    #endif
    if(en.y<.65)diffuseColor.rgb*=.78+.22*smoothstep(.2,2.5,edP.y);
   `);
   sh.defines.ED_TYPE=type;
   sh.defines.ED_FOLIAGE=m.name.startsWith('Flora')?1:0;
 };
}

export function skyDome(scene,dark){
 const sky=new T.Mesh(new T.SphereGeometry(1350,32,20),new T.ShaderMaterial({
  side:T.BackSide,depthWrite:false,depthTest:true,fog:false,uniforms:{night:dark},
  vertexShader:'varying vec3 vDir; void main(){ vDir=position;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }',
  fragmentShader:`varying vec3 vDir;uniform float night;
  float h(vec2 p){vec3 v=fract(p.xyx*.1031);v+=dot(v,v.yzx+33.33);return fract((v.x+v.y)*v.z);}
  float n(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1)),f.x),f.y);}
  void main(){
   vec3 d=normalize(vDir);float t=max(0.,d.y);vec2 q=d.xz/(t+.105)*2.15;
   float cloud=.52*n(q)+.26*n(q*2.1)+.14*n(q*4.3)+.08*n(q*9.7);
   vec3 color=mix(vec3(.715,.844,.912),vec3(.083,.31,.65),smoothstep(0.,.85,pow(t,.57)));
   color=mix(color,vec3(.98,.965,.93),.72*smoothstep(.48,.765,cloud)*smoothstep(.02,.24,t));
   color+=vec3(1.,.82,.55)*.55*pow(max(0.,dot(d,normalize(vec3(510.,880.,430.)))),55.);
   color=mix(color,mix(vec3(.037,.069,.118),vec3(.002,.006,.026),smoothstep(0.,.62,t)),night);
   gl_FragColor=vec4(color,1.);
   #include <colorspace_fragment>
  }`
 }));
 sky.frustumCulled=false;sky.renderOrder=12;sky.visible=false;scene.add(sky);return sky;
}
