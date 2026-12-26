// Each solid book block from reading.py is divided into covers and labels in
// world metres. A whole shelf has one surface even when seen at arm's length.
const variants = ['845445', '41615d', '526587', 'a67e47'];

export function bindSpines(m) {
  const variant = variants.indexOf(m.name.replace(/^SJ_rgb/, '').toLowerCase());
  if (variant < 0) return false;
  if (m.userData.hasSpines) return true;
  m.userData.hasSpines = true;
  m.roughness = .67;
  const before = m.onBeforeCompile;
  const previousKey = m.customProgramCacheKey();
  m.customProgramCacheKey = () => previousKey + '/library-books/' + variant;
  m.onBeforeCompile = function(shader, renderer) {
    before.call(this, shader, renderer);
    const vary = 'varying vec3 spineWorld;varying vec3 spineFace;\n';
    shader.vertexShader = vary + shader.vertexShader.replace('#include <project_vertex>', `
      spineWorld=(modelMatrix*vec4(transformed,1.)).xyz;
      spineFace=mat3(modelMatrix)*objectNormal;
      #include <project_vertex>`);
    shader.fragmentShader = vary + `
      float spineHash(vec2 p) {
        vec3 q=fract(p.xyx*vec3(.1031,.1030,.0973));
        q+=dot(q,q.yzx+33.33);
        return fract((q.x+q.y)*q.z);
      }
      float spineStripe(float x,float center,float halfSize,float aa){
        return 1.-smoothstep(halfSize-aa,halfSize+aa,abs(x-center));
      }
    ` + shader.fragmentShader.replace('#include <color_fragment>', `
      #include <color_fragment>
      {
        vec3 orientation=abs(normalize(spineFace));
        float s=orientation.x>orientation.z?spineWorld.z:spineWorld.x;
        float up=spineWorld.y;
        float deck=up<5.3?.18:5.3+4.5*floor((up-5.3)/4.5);
        float row=floor((up-deck-.11)/.322);
        float h=up-deck-.12-row*.322;
        float width=${variant === 3 ? '.066' : '.043'};
        float u=(s+row*.317)/width;
        float lane=floor(u*.5),t=fract(u*.5);
        float split=.5+${variant === 3 ? '.025' : '.385'}*(spineHash(vec2(lane,row+deck+.52))-.5);
        float f=t<split?t/split:(t-split)/(1.-split);
        float dx=clamp(fwidth(u)*.5/(t<split?split:1.-split),.001,1.);
        float dy=clamp(fwidth(up),.0001,.03);
        float detail=1.-smoothstep(.17,1.,dx);
        vec2 cell=vec2(2.*lane+step(split,t),row+deck);
        float p=spineHash(cell), q=spineHash(cell+4.81);
        float inner=spineStripe(f,.5,.44,dx);
        float edge=smoothstep(.0,.21,f)*(1.-smoothstep(.85,1.,f));
        vec3 paper=vec3(.84,.745,.55), ink=vec3(.036,.043,.054);
        vec3 tint=diffuseColor.rgb;
        ${variant === 3 ? `
          // Archive bindings with a dark title cartouche and gold tooling.
          tint*=.72+.44*q;
          tint=mix(tint,vec3(.063,.031,.022),spineStripe(h,.176,.062,dy));
          float gild=spineStripe(h,.049,.003,dy)+spineStripe(h,.11,.003,dy)
                    +spineStripe(h,.244,.003,dy);
          tint=mix(tint,vec3(.94,.61,.22),min(1.,gild));
        ` : `
          // Different editions, with a few horizontal classification bands.
          if(p<.19)tint=vec3(.56,.109,.051);
          else if(p<.37)tint=vec3(.038,.154,.222);
          else if(p<.64)tint=vec3(.81,.77,.64);
          else if(p<.74)tint=vec3(.05,.24,.182);
          else if(p<.82)tint=vec3(.72,.403,.114);
          tint*=.62+.53*q;
          float mark=.038+.018*p;
          tint=mix(tint,paper,spineStripe(h,mark,.022,dy)*inner);
          tint=mix(tint,ink,spineStripe(h,mark-.002,.003,dy)*spineStripe(f,.5,.31,dx));
          tint=mix(tint,vec3(.67,.105,.027),spineStripe(h,.078,.006,dy)*step(.63,q));
          tint=mix(tint,vec3(.012),smoothstep(.216+.041*q,.223+.041*q,h));
        `}
        float glyph=spineHash(cell+vec2(floor(h*73.),floor(f*7.)));
        float letter=spineStripe(h,.15+.026*q,.025+.031*p,dy)*
                     spineStripe(f,.5,.13+.15*q,dx)*
                     (.6+.4*cos(445.*h+q*13.))*(1.-smoothstep(.002,.012,dy))*
                     smoothstep(.12,.46,glyph);
        tint=mix(tint,${variant === 3 ? 'paper' : '(p>=.37&&p<.64?ink:paper)'},letter);
        tint*=.42+.36*inner+.23*edge+.085*spineStripe(f,.12,.042,dx);
        tint*=.78+.22*spineStripe(h,.126,.109,dy+.017);
        vec3 average=mix(diffuseColor.rgb,vec3(.31,.255,.192),.5);
        diffuseColor.rgb=orientation.y>.6?paper*.68:mix(average,tint,detail);
      }`);
  };
  m.needsUpdate = true;
  return true;
}
