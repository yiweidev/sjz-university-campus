import * as T from 'three';

// Metres. Horizontal rings run from the front toward the character's right.
// Each shell is generated on the same pivot as its corresponding IK joint.
export function tailor({m,use,loft,oval,curve,patch,grid,skin,cream,silver,rnd}) {
 const {PI,cos,sin,abs,max,min,sqrt}=Math, tau=2*PI, signs=[-1,1];
 const fabric=m?0x222729:0x604234, deep=m?0x101619:0x412a22;
 const cloth=m?0x191d22:0x46372f, amber=0xd59a54, bark=0x654125, milk=0xeae3d6;
 const hues=new Map();
 function tinted(c,t){
   if(!hues.has(c))hues.set(c,new T.Color(c));
   return hues.get(c).clone().multiplyScalar(t);
 }
 function applique(c,pts,back=false){
   let area=0;
   for(let i=0;i<pts.length;i++){
    const q=pts[(i+1)%pts.length];
    area+=pts[i][0]*q[1]-q[0]*pts[i][1];
   }
   patch(c,(area<0)!==back?[...pts].reverse():pts);
 }
 function line(c,path,r=.0014,steps=14){curve(c,path,r,1,steps,6)}
 function ripple(p,c,a,i,strength=1){
   const creases=.0032*sin(6*a+i*.34)+.0029*cos(10*a-i*.21)+.0018*sin(13*a+.1*i);
   p[0]+=strength*creases*sin(a);p[2]-=strength*creases*cos(a);
   return [p,tinted(c,1+25*creases*strength)];
 }
 function fastener(x,y,z,r,c,highlight){
   oval(c,x,y,z,r,r,.0026,10);
   oval(highlight,x,y,z-.002,r*.68,r*.68,.0016,10);
   for(const s of signs)oval(c,x+s*r*.26,y,z-.0036,r*.13,r*.13,.00074,6);
 }
 use('torso');
 // 160 neck vertices. The next 6 x 112 vertices are the deformable skirt.
 loft(skin,[[.267,.036,.068,-.034],[.407,.072,.064,-.033],
  [.478,.049,.051,-.011],[.53,.044,.05,-.005],[.603,.056,.057,-.007]],32,
   (p,c,a,i)=>[p,tinted(c,[.59,.86,.86,.83,.79][i])]);
 if(!m){
  loft(cloth,[[-.222,.219,.163],[-.218,.22,.164],[-.172,.214,.16],[-.073,.19,.147],[.053,.158,.119],[.122,.131,.108]],112,(p,c,a,i)=>{
   const j=Math.round(a*112/tau)%4,h=1-i/6;
   const r=([.009,.006,-.011,-.01][j]+.003*sin(7*a))*h;
   p[0]+=r*sin(a); p[2]-=r*cos(a); p[1]+=(.004*sin(5*a)+.003*cos(9*a))*h;
   return [p,tinted(c,[1.37,1.16,.55,.8][j]*(i===0?.6:1))];
  });
  // Ivory shirt inset and silk placket, held beneath the cardigan.
  loft(0xf6f1e9,[[.107,.133,.115],[.174,.137,.11],[.278,.142,.125],[.342,.145,.118],[.409,.147,.104],[.449,.097,.085],[.474,.062,.069]],48);
  loft(milk,[[.423,.075,.082,-.006],[.45,.072,.082,-.006],[.48,.064,.073,-.004],[.486,.056,.064,-.003]],40);
  for(let s of signs)line(0xd3c9b7,[[s*.019,.156,-.115],[s*.021,.269,-.125],[s*.023,.32,-.121],[s*.024,.41,-.104]],.0009);
 }else{
  // The seat is tucked inside both legs and the belt. Rear seam hangs below the front.
  loft(cloth,[[-.112,.029,.038,.034],[-.081,.098,.083,.021],[-.042,.143,.104,.01],
    [.007,.162,.115],[.054,.155,.112],[.096,.145,.105],[.1,.122,.096]],64,
    (p,c,a,i)=>{if(i<3)p[1]+=.07*max(0,cos(a))**2;return [p,c]});
  loft(0x0c1115,[[.018,.154,.112],[.022,.161,.117],[.061,.16,.117],[.065,.152,.111]],64);
  for(let i=0;i<8;i++){
   let a=(i+.5)*tau/8;
   line(cloth,[[.156*sin(a),.016,-.113*cos(a)],[.164*sin(a),.035,-.121*cos(a)],[.157*sin(a),.064,-.117*cos(a)]],.006,5);
  }
  line(0x8f8d83,[[-.022,.026,-.119],[.022,.026,-.119],[.022,.049,-.119],[-.022,.049,-.119],[-.022,.026,-.119]],.0025,20);
 }
 // Front opening is cut into the shirt mesh. No flat skin patch over the lapels.
 // Sections store height, width, depth, slit half width, radial creasing.
 const block=m?[
  [.044,.151,.113,0,.38],[.052,.157,.118,0,.65],[.071,.177,.126,0,1.42],
  [.082,.18,.128,0,1.57],[.109,.171,.122,0,1.31],[.137,.166,.119,0,1.21],
  [.222,.157,.116,0,.89],[.276,.166,.122,0,.78],[.297,.169,.123,.005,.75],
  [.321,.171,.123,.021,.62],[.371,.177,.12,.036,.48],[.401,.182,.111,.043,.33],
  [.42,.178,.108,.046,.26],[.438,.156,.1,.047,.18],[.457,.109,.089,.043,.08],
  [.473,.071,.079,.03,.07],[.487,.062,.066,.021,0]]
  :[[-.027,.182,.148,.052,.1],[-.024,.187,.151,.052,.12],[-.014,.191,.152,.051,.25],
    [.024,.19,.149,.047,.45],[.039,.19,.149,.044,.48],[.051,.192,.155,.041,.8],
    [.068,.194,.155,.042,1.15],[.097,.186,.148,.043,1.05],[.156,.168,.132,.045,.8],
    [.204,.166,.131,.046,.83],[.255,.17,.136,.049,.8],[.298,.176,.14,.054,.82],
    [.331,.177,.135,.061,.8],[.383,.175,.121,.07,.64],[.408,.167,.111,.076,.48],
    [.425,.155,.102,.077,.35],[.444,.111,.085,.066,.23],[.458,.08,.071,.058,.06]];
 function shell(i,u){
   const [y,w,d,cut,amount]=block[i];
   const start=Math.asin(cut/w);
   const a=start+(tau-2*start)*u, front=max(0,cos(a));
   const rib=!m&&i<=4, t=m?0:(rib?.0025:.0006)*cos(u*tau*72);
   const k=sin(8*a-i*.195)+.5*sin(11*a+i*.45)+.67*sin(14*a-.06*i);
   const wrinkle=amount*(.004*k+.003*cos(a*3))*min(1,5*abs(sin(a)));
   let hang=m?(.053*(1-front)*max(0,1-i/6)+.013*sin(6*a+i*.51)*max(0,1-i/7)):.009*(1-cos(a))+.004*cos(8*a)*amount;
   return [(w+t+wrinkle)*sin(a),y-hang,-(d+t+wrinkle)*cos(a)];
 }
 const N=m?112:180;
 grid(block.length,N+1,(i,j)=>{
   let u=j/N, p=shell(i,u);
   const contrast=m?1+.13*sin(10*tau*u+.42*i):.88+.21*rnd()+.08*Math.cos(j*2.39+3*i);
   return [p,tinted(!m&&i<=4?0x4d3227:fabric,contrast)];
 },false);
 const edge=(s,i)=>shell(i,s>0?0:1);
 if(m){
  // Lined shirt underfold, fastening strip, topstitched left patch pocket.
  for(const s of signs){
    grid(10,4,(i,j)=>{
      const t=j/3,[x,y,z]=edge(s,i+7);
      return [[x+s*.012*t,y,z-.001+.006*t*t],tinted(0x111618,1+t*.6)];
    },false,s<0);
    line(0x111416,block.slice(7).map((_,i)=>edge(s,i+7)),.003,24);
  }
  for(const s of signs)line(s>0?0x373b3d:deep,block.slice(0,9).map(([y,w,d])=>[.008*s,y,-d-.002]),.0015);
  for(const i of [2,5,6,7]){
    const [y,,d]=block[i];fastener(.001,y,-d-.003,.0057,0x111212,0x575553)
  }
  const pocket=[[-.132,.325,-.088],[-.054,.325,-.123],[-.054,.241,-.118],[-.086,.224,-.105],[-.129,.238,-.085]];
  applique(0x202527,pocket);
  line(0x0e1213,[pocket[0],[-.092,.325,-.111],pocket[1]],.003);
  line(0x393a38,[...pocket.slice(1),pocket[0]],.0013,20);
  // Fine yoke across shoulder blades.
  line(0x111416,[[-.158,.363,.058],[-.10,.355,.099],[0,.348,.125],[.1,.355,.099],[.158,.363,.058]],.0017,24);
  // Articulated silver links drape from the waist to the right side seam.
  const chain=new T.CatmullRomCurve3([[.052,.042,-.121],[.083,-.063,-.129],[.127,-.121,-.112],[.173,-.155,-.081],[.19,-.083,-.033],[.168,.012,.013]].map(p=>new T.Vector3(...p)));
  for(let i=0;i<42;i++){
    const u=(i+.5)/42,p=chain.getPointAt(u),v=chain.getTangentAt(u);
    const cross=new T.Vector3(0,0,1).cross(v).normalize().applyAxisAngle(v,i%2?1.09:.19);
    line(i%3?silver:0x8d8b86,Array.from({length:9},(_,j)=>{
      const t=j*PI/4;return p.clone().addScaledVector(v,.0073*cos(t)).addScaledVector(cross,.0035*sin(t)).toArray()
    }),.00105,10)
  }
 }else{
  for(const s of signs){
   const edgePoints=block.map((_,i)=>edge(s,i));
   grid(block.length,10,(i,j)=>{
     const [x,y,z]=edgePoints[i],v=j/9;
     return [[x+s*(v-.3)*.025,y,z-.0055*sin(PI*v)+.012*v*v-.002],tinted(deep,j%2?.94:1.28)];
   },false,s<0);
   line(0x744b30,edgePoints.map(([x,y,z])=>[x-.005*s,y,z-.003]),.0016,32);
   line(0x37251b,edgePoints.map(([x,y,z])=>[x+.018*s,y,z+.003]),.0025,32);
   for(const i of [3,7,9,11,13]){
     const [x,y,z]=edgePoints[i];
     if(s<0)fastener(x-.005,y,z-.009,.0095,0x291e18,0x865533);
     else line(0x311e17,[[x+.005,y-.006,z-.008],[x+.005,y+.006,z-.008]],.0017,5);
   }
  }
  // Bias-cut tie with folded knot and woven diagonal accents.
  loft(0x463735,[[.082,.001,.002,-.15,.007],[.108,.024,.006,-.145,.007],
    [.165,.021,.006,-.132,.004],[.267,.017,.006,-.141],[.339,.014,.006,-.135,-.002],
    [.407,.011,.006,-.124]],24);
  loft(0x392e29,[[.387,.01,.006,-.126],[.397,.018,.013,-.126],[.421,.026,.014,-.119],[.43,.01,.008,-.109]],20);
  for(let k=0;k<2;k++)line(0x957259,[[-.014,.114+k*.008,-.149],[.005,.121+k*.008,-.151],[.027,.128+k*.008,-.144]],.0014);
  // Shield-shaped embroidered patch. Warm border, enamel field and open book.
  const emblem=(size,z)=>[[-.023,.017],[0,.023],[.023,.017],[.02,-.005],[0,-.024],[-.02,-.005]].map(([u,v])=>[-.107+u*size,.277+v*size,z-.51*u*size]);
  applique(amber,emblem(1,-.118));applique(0xf3dfac,emblem(.85,-.12));applique(0xa9422c,emblem(.72,-.122));
  for(let s of signs)applique(milk,[[0,0],[.01,.003],[.01,-.005],[0,-.01]].map(([x,y])=>[-.107+s*x,.278+y,-.124-.51*x*s]));
  oval(amber,-.107,.285,-.124,.003,.003,.002,8);
 }
 // Paired rolled collars. Rounded, supported triangles continue around the neck.
 for(const s of signs){
   const pts=m?[[.023,.485,-.062],[.062,.47,-.052],[.115,.411,-.091],[.068,.387,-.127],[.042,.433,-.117]]
       :[[.009,.471,-.078],[.062,.461,-.052],[.098,.411,-.101],[.056,.38,-.129],[.012,.426,-.117]];
   const flap=pts.map(([x,y,z])=>[x*s,y,z-.003]);
   applique(m?0x141a1b:0xf6efe0,flap);
   line(m?0x2d3334:0xc8bca5,[...flap,flap[0]],.0017,33);
 }
