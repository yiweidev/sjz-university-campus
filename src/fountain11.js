import * as T from 'three';

// No image, simulation messages or per-frame buffer uploads. Each emission
// is a ballistic flight parametrised by its own release time. The rings are
// co-located with the 85 machined deck nozzles in scripts/axis11.py.
const rings=[[0,1],[1.82,12],[4.32,16],[7.12,24],[9.98,32]];
const shared=`
  uniform float t11,night11,warm11,px11,fade11;
  attribute vec4 origin11;
  attribute vec4 seed11;
  varying vec4 water11;
  const float G=9.81;
  const float TAU=6.2831853;
  float apex11(float ring,float theta,float release){
    float surge=.5+.5*sin(release*.68-.84*ring);
    float sweep=.5+.5*sin(theta*3.+release*1.5-ring);
    float arc=.5+.5*cos(release*.337);
    float rise=ring<.5?11.5:ring<1.5?8.1:ring<2.5?5.3:ring<3.5?3.72:2.63;
    return max(.09,rise*(.39+.5*surge+.11*arc)*mix(1.,.19+.81*sweep,smoothstep(.4,3.,ring)));
  }
  vec3 spray11(vec3 p,float h,float age,vec2 random11,vec2 lean){
    // Spread comes from the exit angle, gravity and a gentle east breeze.
    float sy=sqrt(2.*h*G);
    p.y+=age*(sy-.5*G*age);
    p.xz+=(lean*sy+random11)*age+vec2(.084,.024)*age*age;
    return p;
  }
  vec3 hue11(float ring,float theta,vec3 pt){
    float rim=clamp(1.-abs(dot(normalize(cameraPosition-pt),vec3(0.,1.,0.))),0.,1.);
    vec3 day=mix(vec3(.68,.85,.94),vec3(1.34,1.48,1.59),rim);
    day=mix(day,vec3(1.52,1.01,.55),warm11*.81);
    vec3 evening=mix(vec3(.14,.79,1.48),vec3(1.68,.71,.21),.5+.5*sin(theta*2.+ring*.86-.8*t11));
    return mix(day,evening,night11);
  }`;
const drops=`
  void main(){
    float ring=origin11.z,angle=origin11.w;
    float period=ring<.5?3.16:ring<1.5?2.67:ring<2.5?2.12:ring<3.5?1.79:1.51;
    float age=fract(t11/period+seed11.x)*period;
    float launch=t11-age;
    float h=apex11(ring,angle,launch)*(.80+.27*seed11.y);
    vec2 lean=-origin11.xy*.0029;
    vec2 swirl=vec2(sin(seed11.w*TAU),cos(seed11.w*TAU))*seed11.z*seed11.z;
    vec3 p=spray11(position,h,age,swirl*(.46+.33*seed11.y),lean);
    vec3 w=(modelMatrix*vec4(p,1.)).xyz;
    vec4 eye=modelViewMatrix*vec4(p,1.);
    float size=(.016+.037*seed11.y)*px11/max(1.,-eye.z);
    float a=(.34+.42*seed11.z)*fade11*smoothstep(.0,.15,p.y);
    a*=min(1.,size*1.84)*smoothstep(.46,1.35,-eye.z);
    gl_Position=projectionMatrix*eye;
    if(p.y<.0||a<.001)gl_Position=vec4(-2.,-2.,-2.,1.);
    gl_PointSize=clamp(size,1.38,9.5);
    water11=vec4(hue11(ring,angle,w),a);
  }`;
const streams=`
  void main(){
    float ring=origin11.z,angle=origin11.w;
    float v=seed11.x;
    float age=v*(ring<.5?1.17:ring<1.5?.86:ring<2.5?.59:ring<3.5?.45:.34);
    float h=apex11(ring,angle,t11-age);
    vec3 p=spray11(position,h,age,vec2(0.),-origin11.xy*.0029);
    vec3 w=(modelMatrix*vec4(p,1.)).xyz;
    vec4 eye=modelViewMatrix*vec4(p,1.);
    float breadth=(ring<.5?.078:.031)+.055*v;
    eye.x+=seed11.y*(breadth+.00039*max(0.,-eye.z));
    gl_Position=projectionMatrix*eye;
    float intensity=(.81-v*.46)*fade11*(1.-smoothstep(.27,1.,v));
    if(p.y<0.)intensity=0.;
    water11=vec4(hue11(ring,angle,w),intensity);
    cross11=vec2(seed11.y,v);
  }`;
const end=`
   #include <tonemapping_fragment>
   #include <colorspace_fragment>
  }`;
const mistFragment=`
  varying vec4 water11;
  void main(){
    vec2 q=gl_PointCoord-.5;
    float cover=1.-smoothstep(.025,.251,dot(q,q));
    gl_FragColor=vec4(water11.rgb,water11.a*cover);
  `+end;
const streamFragment=`
  varying vec4 water11;
  varying vec2 cross11;
  uniform float t11;
  void main(){
    float a=abs(cross11.x+.08*sin(cross11.y*32.-t11*6.));
    float f=.56+.32*sin(22.*cross11.y-t11*18.3);
    gl_FragColor=vec4(water11.rgb,water11.a*(1.-smoothstep(.31,1.,a))*mix(1.,f,cross11.y));
  `+end;

export function fountain11(parent,night,warm,centre){
 const group=new T.Group();
 group.name='Dry plaza fountain';group.position.set(centre[0],.22,-centre[1]);
 const uniforms={night11:night,warm11:warm,t11:{value:0},px11:{value:760},fade11:{value:1}};
 const jets=[];
 for(const [ring,[r,count]] of rings.entries()){
  for(let j=0;j<count;j++){
   const a=j*2*Math.PI/count;
   jets.push([Math.cos(a)*r,Math.sin(a)*r,ring,a]);
  }
 }
 let seed=824571;
 const random=()=>((seed=(Math.imul(1664525,seed)+1013904223)>>>0)/4294967296);
 function geometry(points){
   const pos=[],origins=[],seeds=[],indices=[];
   function write(o,u,v,w=0,l=0){
    pos.push(o[0],0,o[1]);origins.push(...o);seeds.push(u,v,w,l);
   }
   if(points){
     // Interleave all rings so the low-power draw range retains the whole shape.
     for(let i=0;i<150;i++)for(const o of jets){
      write(o,random(),random(),random(),random());
      if(o[2]<=1)write(o,random(),random(),random(),random());
      if(!o[2])for(let k=0;k<5;k++)write(o,random(),random(),random(),random());
     }
   }else{
     for(const o of jets)for(let j=0;j<=10;j++){
       const i=pos.length/3;
       write(o,j/10,-1);write(o,j/10,1);
       if(j)indices.push(i-2,i-1,i,i,i-1,i+1);
     }
   }
   const g=new T.BufferGeometry();
   for(const [n,data,dim] of [['position',pos,3],['origin11',origins,4],['seed11',seeds,4]])
     g.setAttribute(n,new T.Float32BufferAttribute(data,dim));
   if(!points)g.setIndex(indices);
   g.boundingSphere=new T.Sphere(new T.Vector3(0,4,0),13.8);
   return g;
 }
 const material=points=>new T.ShaderMaterial({
   uniforms,transparent:true,depthWrite:false,side:points?T.FrontSide:T.DoubleSide,
   forceSinglePass:true,vertexShader:shared+(points?drops:'varying vec2 cross11;\n'+streams),
   fragmentShader:points?mistFragment:streamFragment
 });
 const spray=new T.Points(geometry(true),material(true)),liquid=new T.Mesh(geometry(false),material(false));
 const total=spray.geometry.attributes.position.count;
 liquid.renderOrder=3;spray.renderOrder=4;
 group.add(liquid,spray);parent.add(group);
 function update(camera,site,quality,time,height){
   const d=camera.position.distanceTo(group.position),fast=quality==='流畅';
   const limit=fast?116:202;
   group.visible=site==='s'&&d<limit;
   if(!group.visible)return;
   uniforms.fade11.value=1-T.MathUtils.smoothstep(d,limit*.68,limit);
   uniforms.px11.value=height*.5*camera.projectionMatrix.elements[5];
   uniforms.t11.value=time;
   spray.geometry.setDrawRange(0,Math.floor(total*(fast?.32:d>79?.52:1)));
 }
 return {update,state:()=>({visible:group.visible,jets:jets.length,particles:group.visible?spray.geometry.drawRange.count:0,
  centre:group.position.toArray(),time:uniforms.t11.value})};
}
