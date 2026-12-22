import * as T from 'three';
import {facePoint,slices,steps} from './face-shape.js';
import skinSamples from './complexion.json' with {type:'json'};
const {cos,sin,PI,abs,pow}=Math, V=(...v)=>new T.Vector3(...v), TAU=2*PI;
export function createLook(m=0) {
 const pieces={}, colours=new Map();
 let seed=53;const rnd=()=>((seed=Math.imul(1664525,seed)+1013904223>>>0)/4294967296);
 const skin=m?0xe4c1b4:0xf8d5c9, fabric=m?0x21252a:0x514239,deep=m?0x14161a:0x392e29,coal=0x18191f;
 const cloth=m?0x24252b:0x403734,cream=0xfff9ee,silver=0xc9ccda,hair=m?0xdcdbe6:0x211f22;
 const col=c=>{if(!colours.has(c))colours.set(c,new T.Color(c));return colours.get(c)};
 let cur;
 const use=k=>{cur=pieces[k]??={P:[],C:[],I:[]}};
 function vertex(p,c){
  const colour=typeof c==='number'?col(c):c;
  cur.P.push(...p);cur.C.push(colour.r,colour.g,colour.b)
 }
 function grid(rows,n,fn,loop=true,reverse=false){
  const base=cur.P.length/3;
  for(let i=0;i<rows;i++)for(let j=0;j<n;j++){
   const k=base+i*n+j,b=base+i*n+(j+1)%n;
   const [p,c]=fn(i,j);vertex(p,c);
   if(i<rows-1&&(loop||j<n-1)){
    if(!reverse)cur.I.push(k,k+n,b,b,k+n,b+n);
    else cur.I.push(k,b,k+n,b,b+n,k+n);
   }
  }
 }
 // Ascending horizontal cross sections. Coordinates are in metres.
 function loft(c,rings,n=32,shape=null){
  grid(rings.length,n,(i,j)=>{
   const [y,w,d,z=0,x=0]=rings[i],a=j*TAU/n;
   let p=[x+w*sin(a),y,z-d*cos(a)];
   return shape?shape(p,c,a,i):[p,c]
  })
 }
 function oval(c,x,y,z,w,h,d,n=16){
  loft(c,Array.from({length:13},(_,i)=>{let a=(i-6)*PI/12;return [y+h*sin(a),w*cos(a),d*cos(a),z,x]}),n)
 }
 function curve(c,path,r,w=1,steps=12,n=7){
  let s=new T.CatmullRomCurve3(path.map(v=>V(...v))),axis=null;
  const frames=[];
  for(let i=0;i<=steps;i++){
   const t=i/steps,p=s.getPoint(t),d=s.getTangent(t);
   if(!axis){axis=abs(d.z)<.92?V(0,0,1):V(1,0,0)}
   let u=V().crossVectors(d,axis).normalize(),v=V().crossVectors(u,d).normalize();axis=v;
   frames.push([p,u,v,typeof r==='number'?r:r(t)]);
  }
  grid(steps+1,n,(i,j)=>{
   let [p,u,v,h]=frames[i],a=TAU*j/n;
   return [p.clone().addScaledVector(u,h*w*cos(a)).addScaledVector(v,h*sin(a)).toArray(),c];
  })
 }
 function patch(c,pts){
  const start=cur.P.length/3;
  for(let p of pts)vertex(p,c);
  for(let i=1;i<pts.length-1;i++)cur.I.push(start,start+i+1,start+i)
 }
 use('head');
 const bytes=atob(skinSamples[m]), shade=new T.Color();
 grid(steps+1,slices,(i,j)=>{
   const {x,y,z}=facePoint(i,j,m),k=3*(i*slices+j);
   return [[x/1000,y/1000,z/1000],shade.setRGB(bytes.charCodeAt(k)/255,bytes.charCodeAt(k+1)/255,bytes.charCodeAt(k+2)/255,T.SRGBColorSpace)]
 });
 for(let s of [-1,1]){
  oval(skin,.081*s,-.021,.003,.015,.029,.017);
  oval(0xcf9d8d,.092*s,-.022,-.004,.005,.018,.009);
  if(m&&s>0){
   oval(silver,s*.089,-.046,-.005,.004,.005,.004);
   curve(silver,[[s*.089,-.045,-.004],[s*.089,-.058,-.002],[s*.089,-.045,.007]],.0016);
  }
  curve(m?0x8a7c7c:0x433230,[[s*.015,.016,-.096],[s*.034,.021,-.094],[s*.051,.018,-.085]],t=>.0018*sin(PI*t),1.3)
 }
 // Eyelids, sclera and iris follow the cheek surface instead of a flat decal.
 for(const s of [-1,1]){
  function eye(i,j){
   const t=j/72, v=i/28, h=pow(Math.max(0,sin(t*PI)),.74);
   const x=(.016+t*.035), y=(m?.004:.002)*(t-.5)+(m?.0084:.0114)*(v-.44)*h-.0008;
   const f=facePoint((y*1000+110)*steps/234,(.5+Math.asin(x/(m?.084:.081))/TAU)*slices,m);
   return [x*s,y,f.z*.001-.0014-.003*h*sin(v*PI)]
  }
  grid(29,73,(i,j)=>{
   const p=eye(i,j),dx=(abs(p[0])-.033)*1000,dy=(p[1]-.00045)*1000;
   const r=Math.hypot(dx,dy)*.88;
   let c=i>21?0xba998b:i<5?0xe1c8b7:0xe4d7ce;
   if(r<6.55)c=m?0x233339:0x302222;
   if(r<5.77)c=m?(dy<-.4?0x7394a4:0x405f72):(dy<-.4?0x977344:0x644126);
   if(r<3.15)c=0x201a21;
   if((dx-2*s)**2+(dy-1.75)**2<1.24)c=0xfff9ef;
   return [p,c]
  },false,s<0);
  for(const edge of [0,28]){
   let pts=Array.from({length:13},(_,j)=>eye(edge,j*6));pts.forEach(p=>p[2]-=.00065);
   if(edge)pts.push([pts[12][0]+s*.004,pts[12][1]+.003,pts[12][2]+.0017]);
   curve(edge?0x44292a:0x9e6654,pts,t=>(edge?.00145:.00062)*pow(sin(t*PI),.58),1,22);
  }
 }

 // Back of the hair, crown and individually swept locks.
 loft(hair,[[-.067,.063,.053,.054],[-.015,.094,.083,.037],[.034,.097,.102,.019],[.07,.095,.104,.011],[.1,.076,.085,.01],[.124,.048,.057,.003],[.133,.005,.009,.003]],48);
 if(!m){
  loft(0x211f21,[[-.309,.082,.035,.118],[-.282,.133,.048,.12],[-.199,.139,.054,.115],[-.102,.119,.054,.091],[-.025,.097,.064,.065],[.045,.088,.063,.047]],64,
   (p,c,a,i)=>{p[2]+=.004*sin(11*a+i*.5);p[1]+=.007*cos(7*a);return [p,c]});
 }
 const hairCols=m?[0xd8d6e4,0xc9c8d8,0xf4f3ff,0xc0bdcc,0xe5e5f0,0xf7f5fe]:[0x211f23,0x18181b,0x2c292a,0x272426,0x1c1b1a,0x343031];
 const lock=(path,r,aspect=1.65)=>curve(hairCols[Math.floor(rnd()*6)],path,t=>r*(.08+Math.pow(Math.sin(PI*t),.66))*(1-.55*t),aspect,16,8);
 for(let s of [-1,1]){
  for(let i=0;i<23;i++){
   let f=(i+.2)/23, a=f*1.7-.08,xx=s*sin(a), zz=cos(a);
   let u=rnd()*.009;
   lock([[s*.004,.128,.005],[xx*.056,.116+u,zz*.083],[xx*.096,.064,zz*.12],[xx*.098,.005,zz*.122],
    ...(m?[[xx*.075,-.045-rnd()*.038,zz*.103]]:[[xx*.111,-.106,zz*.091+.058],[xx*.151,-.211,zz*.066+.108],[xx*.137,-.29-rnd()*.05,zz*.042+.12]])],m?.013:.011,1.55)
  }
  for(let i=0;i<19;i++){
    let a=i/18, f=rnd()*.008;
    let path=[[s*(.004+.015*a),.127+f,.012-.051*a],[s*(.064-.019*a),.115+f,-.042-.039*a],
     [s*(.099-.024*a),.063+f,-.009-.078*a],[s*(.105-.018*a),.004,-.009-.077*a]];
    if(m)path.push([s*(.087+.016*rnd()),-.026+.054*rnd(),-.043-.033*a]);
    else if(i<10)path.push([s*.112,-.105,.011-.006*a],[s*.147,-.187,.025],[s*(.126+.026*rnd()),-.26-rnd()*.075,.056]);
    else path.push([s*(.094+.019*a),-.094,-.058],[s*(.122+.017*rnd()),-.155,-.11],[s*(.095+.042*rnd()),-.224-rnd()*.069,-.137]);
    lock(path,m?.011:.009,1.44)
  }
 }
 // A short straight fringe versus layered asymmetric silver bangs.
 for(let i=0;i<(m?43:35);i++){
  let a=i/(m?42:34)*2-1,k=abs(a),s=a<0?-1:1;
  const x=a*.084,y=m?.019-.038*(a>.06?1:.01)+.009*k-.014*rnd():.011+.013*k-.055*Math.pow(k,5)+rnd()*.009;
  const roots=m?.035*(1-k)+a*.023:a*.022;
  const endX=m?x+.018*(rnd()-.54):x;
  lock([[roots,.122+rnd()*.009,-.022],[a*.052+(m?.014:0),.109+rnd()*.008,-.072],[x*.88+(m?.013:0),.068+rnd()*.006,-.113+.029*k*k],
     [x+(m?.007:0),.031,-.113+.024*k*k],[endX,y,-.103+.021*k*k]],m?.0087:.0044,m?1.52:1.31)
 }
 if(m) for(let i=0;i<16;i++){
  let a=rnd()*2-1;
  lock([[.028,.12,-.028],[a*.048+.02,.134,-.054],[a*.091,.081,-.092],[a*.108,.047,-.088],[a*.117,.028+rnd()*.034,-.074]],.0073)
 }
 if(!m)for(let s of [-1,1])for(let i=0;i<11;i++){
 let v=i/10;
 lock([[s*.03,.115,-.046],[s*.066,.071,-.085],[s*(.071+.016*v),.004,-.074],[s*(.086+.013*v),-.061,-.058],[s*(.086+.02*v),-.154,-.104],[s*(.124+.027*v),-.209,-.146],[s*(.104+.041*v),-.286-rnd()*.065,-.156]],.0053,1.55)
 }
 if(m)for(let i=0;i<23;i++){
  const u=i/22;
  lock([[-.027,.129,.018],[.026-.103*u,.135,-.035],[.084-.155*u,.091,-.087],[.118-.18*u,.052,-.067]],.0063,1.69)
 }
 use('torso');
 loft(skin,[[.346,.077,.069,-.022],[.455,.073,.072,-.012],[.493,.047,.05],[.552,.046,.049],[.602,.061,.053]],32);
 const fold=(p,c,a,i)=>{let d=.004*sin(a*9+.3*i)+.004*cos(a*5-.3*i);p[2]-=cos(a)*d;p[0]+=sin(a)*d;return[p,c]};
 if(m){
  loft(deep,[[-.09,.044,.088],[-.06,.145,.114],[.003,.172,.122],[.101,.134,.097],[.12,.13,.095]],40);
  loft(fabric,[[.047,.151,.113],[.065,.173,.131],[.09,.183,.137],[.128,.166,.124],[.21,.169,.119],[.319,.184,.126],[.403,.204,.111],[.438,.173,.099],[.479,.081,.083]],64,fold);
  loft(0x101114,[[.027,.16,.119],[.061,.161,.12]]);
  curve(silver,[[.039,.063,-.123],[.096,-.052,-.129],[.161,-.158,-.061],[.169,-.046,.031]],.0024,1,26);
  for(let k=0;k<21;k++)oval(0xcacacf,.041+.0059*k,.057-.011*k,-.13+.00017*k*k,.0035,.0031,.0031,8);
  patch(skin,[[-.049,.485,-.088],[.049,.485,-.088],[.039,.389,-.142],[-.005,.291,-.146],[-.042,.383,-.142]]);
  curve(0x0c0f13,[[-.052,.45,-.114],[-.039,.364,-.144],[-.007,.292,-.145],[-.004,.11,-.139]],.006);
  patch(0x191d21,[[-.145,.33,-.087],[-.054,.328,-.129],[-.056,.229,-.124],[-.104,.223,-.104],[-.146,.229,-.085]]);
  for(let i=0;i<4;i++)oval(0x48474a,-.005,.1+.054*i,-.14,.005,.005,.003,8);
 }else{
  // Alternating pleat ridges and recessed valleys.
  loft(cloth,[[-.217,.23,.165],[-.213,.23,.165],[-.152,.214,.158],[-.039,.191,.147],[.072,.166,.127],[.107,.14,.106]],112,(p,c,a,i)=>{
   let k=(Math.round(a*112/TAU)%4),r=(k===0||k===1?.008:-.008)*(1-i/6);
   p[0]+=r*sin(a);p[2]-=r*cos(a);p[1]+=.005*sin(6*a)*(1-i/6);
   return [p,k<2?0x514740:0x3a322f]});
  loft(cream,[[.104,.132,.108],[.199,.141,.111],[.33,.151,.121],[.415,.163,.107],[.46,.071,.067]]);
  let card=[[-.033,.197,.154],[-.021,.2,.158],[.047,.193,.155],[.072,.19,.148],[.128,.183,.136],[.254,.18,.134],[.342,.181,.136],[.408,.188,.11],[.45,.126,.081],[.457,.086,.07]];
  grid(card.length,129,(i,j)=>{
   let [y,w,d]=card[i],start=.192+(i<5?.045:.019)+.08*Math.sin(i*.6), a=start+(TAU-start*2)*j/128;
   let rib=(i<3?.0025:.0009)*Math.cos(64*a)+.0035*sin(a*9-.42*i);
   return [[(w+rib)*sin(a),y-.018*(1-cos(a)), -(d+rib)*cos(a)],i<3?deep:fabric];
  },false);
  for(let s of [-1,1]){
   curve(deep,card.map(([y,w,d],i)=>[s*(.036+.013*sin(i*.6)),y,-d*.985]),.012,.95,22);
   for(let k=0;k<5;k++)oval(s===1?0x483326:0x433b32,s*(.046+.01*sin(k)),.072+k*.067,-.143,.009,.009,.004);
  }
  patch(0x50423e,[[-.017,.415,-.124],[.02,.413,-.124],[.018,.34,-.144],[.024,.132,-.158],[0,.091,-.158],[-.022,.131,-.158],[-.012,.332,-.143]]);
  oval(0x403733,0,.413,-.128,.024,.026,.015);
  oval(0xb0824c,-.107,.272,-.112,.026,.026,.012);
  oval(0xe1ded1,-.107,.272,-.12,.021,.021,.01);
  oval(0x964630,-.107,.273,-.127,.012,.013,.006);
  // Canvas satchel and broad shoulder strap.
  const strap=[[-.139,.413,-.088],[-.132,.448,.002],[-.123,.421,.095],[.02,.211,.167],[.167,.018,.147],[.196,-.065,.069],[.173,-.012,-.076],[.087,.098,-.142],[.011,.217,-.163],[-.094,.358,-.134],[-.139,.413,-.088]];
  curve(0xe1bb8c,strap,.007,2.92,55);
  const bag=[[ -.237,.028,.063,.033,.199],[-.221,.051,.103,.033,.199],[-.17,.064,.109,.032,.199],[-.077,.057,.107,.03,.199],[-.042,.04,.095,.032,.223],[-.031,.009,.07,.032,.199]];
  loft(0xd6b184,bag,40,fold);
  oval(0xe8c9a0,.252,-.088,-.001,.027,.067,.111);
  oval(0x916646,.272,-.115,-.004,.011,.024,.019);
  for(let s of [-1,1])oval(0xc28a45,.193,-.048,.035+s*.082,.012,.018,.012)
 }
 for(let s of [-1,1]){
  patch(m?0x161a1d:cream,[[s*.049,.477,-.058],[s*.115,.418,-.107],[s*.064,.378,-.14],[s*(m?.046:.009),.433,-.126]]);
  curve(m?0x333539:0xe3dcd2,[[s*.052,.476,-.058],[s*.048,.463,-.079],[s*(m?.046:.009),.433,-.125]],.0046);
 }
 if(!m){
  loft(0xf4f0de,[[.412,.089,.081,-.008],[.438,.081,.087,-.008],[.469,.065,.073,-.007],[.478,.063,.063,-.004]]);
 } else{
  loft(deep,[[.422,.087,.091],[.457,.087,.081],[.488,.073,.071]],38,(p,c,a)=>{if(cos(a)>.71)p[2]+=.04;return [p,c]})
 }
 use('sleeve');
 loft(fabric,[[-.325,.054,.057],[-.31,.062,.063],[-.261,.064,.062],[-.122,.064,.064],[-.036,.064,.067],[.012,.061,.063],[.039,.038,.046],[.049,.008,.01]],32,fold);
 use('forearm');
 loft(fabric,[[-.299,.038,.038],[-.279,.042,.043],[-.216,.044,.044],[-.209,.061,.065],[-.187,.07,.071],[-.14,.064,.067],[-.101,.068,.068],[-.035,.062,.061],[.007,.062,.063],[.031,.038,.04],[.042,.006,.007]],32,fold);
 for(let k=0;k<4;k++)loft(deep,[[-.289+k*.02,.043,.044],[-.285+k*.02,.043,.044]]);
 use('hand');
 oval(skin,0,-.013,0,.028,.046,.036);
 for(let i=-1.5;i<2;i++)oval(skin,0,-.065+abs(i)*.007,i*.015,.009,.042,.009,10);
 oval(skin,-.016,-.028,-.027,.014,.033,.018,12);
 use('thigh');
 if(m)loft(cloth,[[-.434,.069,.073],[-.404,.08,.085],[-.36,.081,.084],[-.3,.073,.089],[-.15,.089,.101],[-.021,.088,.105],[.038,.066,.086]],32,fold);
 else loft(skin,[[-.438,.021,.027],[-.418,.044,.049],[-.365,.048,.051],[-.291,.06,.065],[-.214,.066,.069],[-.209,.066,.069],[-.088,.065,.07],[-.012,.06,.07],[.013,.057,.054]],32,(p,c,a,i)=>[p,i>=5?0x403733:c]);
 if(!m)loft(0x433a35,[[-.224,.073,.08],[-.215,.074,.081],[-.108,.077,.086],[.009,.077,.081]],32,fold);
 use('shin');
 if(m)loft(cloth,[[-.388,.048,.059],[-.36,.063,.076],[-.326,.075,.085],[-.304,.071,.081],[-.267,.076,.077],[-.193,.076,.079],[-.118,.078,.086],[-.047,.077,.08],[.001,.079,.085],[.035,.056,.056]],32,fold);
 else{
  loft(skin,[[-.156,.043,.043],[-.1,.044,.047],[-.05,.042,.043],[.002,.045,.048],[.027,.036,.038],[.038,.017,.02]]);
  loft(0x49403c,[[-.405,.037,.038],[-.365,.04,.041],[-.335,.036,.04],[-.299,.033,.037],[-.254,.036,.04],[-.173,.047,.054,.009],[-.12,.049,.05,.004],[-.105,.047,.048]]);
  loft(deep,[[-.14,.05,.054,.006],[-.135,.052,.054,.006],[-.108,.051,.051,.004],[-.104,.048,.049,.004]]);
  for(let k=0;k<3;k++)loft(0x403634,[[-.352+k*.016,.037,.04],[-.348+k*.016,.041,.043],[-.342+k*.016,.036,.039]]);
 }
 use('shoe');
 loft(m?0x0e1013:0xc9b9a5,[[-.094,.053,.131,-.05],[-.088,.063,.139,-.05],[-.061,.064,.141,-.05],[-.052,.062,.138,-.05]],32);
 loft(m?0x22232a:0xfaf3e9,[[-.053,.061,.136,-.05],[-.038,.063,.134,-.05],[-.023,.062,.125,-.046],[.001,.055,.097,-.022],[.027,.052,.063,.001],[.042,.044,.049,.001]],32);
 for(let i=0;i<5;i++){
  let z=-.113+i*.015,y=-.01+i*.008;
  curve(m?0x4a4548:0xd8c7b9,[[-.037,y,z],[0,y+.011,z-.01],[.037,y,z]],.0035,1,6);
 }
 for(let [k,{P,I,C}] of Object.entries(pieces)){
  let g=new T.BufferGeometry();g.setIndex(I);g.setAttribute('position',new T.Float32BufferAttribute(P,3));g.setAttribute('color',new T.Float32BufferAttribute(C,3));g.computeVertexNormals();
  pieces[k]=g
 }
 return pieces
}
