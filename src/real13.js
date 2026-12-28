// Site-specific finishes and suspended light panels. No remote textures,
// frame readbacks or gameplay / network work. Drop canvas buffers on exit.
import * as T from 'three';
import {aggregate} from './patina11.js';

const visited=new WeakSet();
export function finish13(m,night,warm){
 if(visited.has(m))return;
 visited.add(m);
 const key=m.name.slice(3);
 if(key==='towerGold13'){
   m.emissive.setHex(0xf3b749);m.emissiveIntensity=.45;m.metalness=.44;m.roughness=.37;return;
 }
 if(key==='hallLamp13'){
   m.emissive.setHex(0xfffbed);m.emissiveIntensity=1.94;return;
 }
 const surface=/^(upTile12|stoneware13)$/.test(key)?'tile':
   /^(upWalnut12|upOak12|rgb5c282a|rgbbb8065|rgbd2a899)$/.test(key)?'wood':
   /^(gatewhite|gatepave|gatewalk|rgbeceae2|rgbd4d3cc)$/.test(key)?'gate':
   /^(rgb36434b|rgb31404a|dormglass|blueglass|upWindow12|shopglass)$/.test(key)?'pane':
   /^(mint13|milk13|hallInk13|office13|citrus13|pewter13|teal13|skyGlass13)$/.test(key)?'furnishing':
   /^(soffit13|cladding13)$/.test(key)?'zinc':'';
 if(!surface)return;
 if(surface==='furnishing'||surface==='wood'||surface==='tile')m.roughness=.44;
 const prev=m.onBeforeCompile,k=m.customProgramCacheKey();
 m.customProgramCacheKey=()=>k+'/site13/'+surface;
 m.onBeforeCompile=function(s,r){
   prev.call(this,s,r);
   Object.assign(s.uniforms,{dust13:{value:aggregate()},night13:night,warm13:warm});
   s.vertexShader='varying vec3 rp13,rn13;\n'+s.vertexShader.replace('#include <project_vertex>',`
      rp13=(modelMatrix*vec4(transformed,1.)).xyz;
      rn13=normalize(mat3(modelMatrix)*objectNormal);
      #include <project_vertex>`);
   s.fragmentShader=`varying vec3 rp13,rn13;uniform sampler2D dust13;uniform float night13,warm13;
`+s.fragmentShader.replace('#include <opaque_fragment>',`
    {
      vec3 pos=rp13,n=normalize(rn13),v=normalize(cameraPosition-pos),h=reflect(-v,n);
      vec2 q=abs(n.y)>.65?pos.xz:vec2(abs(n.x)>.62?pos.z:pos.x,pos.y);
      float facing=1.-abs(dot(n,v));
      float fres=facing*facing;
      vec3 tint=texture2D(dust13,q*.615).rgb-.5;
      float dust=texture2D(dust13,q*.044).a-.5;
      ${surface==='tile'?`
        vec2 uv=q/.82;vec2 pixel=fwidth(uv);
        vec2 border=1.-smoothstep(vec2(.0008),pixel+.004,abs(fract(uv+.5)-.5));
        float joint=max(border.x,border.y)*max(0.,1.-4.*max(pixel.x,pixel.y));
        float stone=.044*sin(1.5*q.x+q.y*2.32+dust*.91+1.12*sin(q.x*.81-q.y*.64));
        float mottling=.036*tint.r+.048*dust+stone;
        vec3 ground=outgoingLight*(1.+mottling-.28*joint);
        if(pos.z>348.&&pos.z<380.&&pos.x>29.&&pos.x<93.){
          vec2 roof=q+h.xz*(3.395/max(h.y,.12));
          vec2 panel=abs(fract(roof/vec2(5.73,4.54))-.5);
          float glow=1.-smoothstep(.04,.28,panel.y+.38*panel.x);
          ground+=vec3(.112,.135,.145)*glow*(.27+fres);
          vec2 under=vec2(pos.x-50.5,pos.z-369.42);
          ground+=vec3(.089,.116,.139)*exp(-.068*dot(under,under));
          ground+=vec3(.051,.088,.106)*smoothstep(5.,5.4,pos.y)*(1.-smoothstep(2.1,4.6,abs(pos.x-55.564)));
        }
        outgoingLight=ground;`:surface==='furnishing'?`
        float low=.38+.62*smoothstep(.01,.94,mod(pos.y+.01,5.38));
        vec3 bounce=mix(vec3(.17,.201,.212),vec3(.29,.32,.36),.5+.5*n.y);
        outgoingLight+=diffuseColor.rgb*bounce*low+(.068+.046*dust)*fres;
        outgoingLight*=.983+.037*tint.g+.022*dust;
        outgoingLight+=.032*smoothstep(.82,.99,h.y);`:surface==='wood'?`
        float run=q.x*2.67+.052*sin(5.1*q.y+q.x*.92)+.055*dust;
        float grain=texture2D(dust13,vec2(run,.049*q.y)).b-.5;
        outgoingLight=outgoingLight*vec3(1.19,1.11,1.05)*(.99+.166*grain+.055*dust);
        outgoingLight+=diffuseColor.rgb*.163+vec3(.088,.065,.057)*fres;
        outgoingLight+=vec3(.081,.059,.049)*pow(abs(h.y),5.);`:surface==='gate'?`
        vec2 road=pos.xz-vec2(10.4,491.3);
        float edge=smoothstep(.15,.52,pos.y);
        float pool=exp(-.048*dot(road-vec2(-3.9,4.7),road-vec2(-3.9,4.7)))+
                    .71*exp(-.077*dot(road-vec2(5.4,2.4),road-vec2(5.4,2.4)))+
                    .38*exp(-.029*dot(road-vec2(.2,10.3),road-vec2(.2,10.3)));
        outgoingLight*=.97+.123*tint.r+.077*dust+.03*edge;
        outgoingLight+=night13*(vec3(.34,.364,.324)*pool+vec3(.18,.142,.099)*edge);
        if(abs(n.y)>.6)outgoingLight+=vec3(.097,.088,.071)*fres*(1.-night13);`:surface==='pane'?`
        float tree=.074+.052*sin(17.*h.x+5.*h.z)+.022*sin(46.*h.z+99.*h.x);
        float sky=smoothstep(tree-.027,tree+.013,h.y);
        vec3 horizon=mix(vec3(.044,.092,.072),mix(vec3(.422,.58,.727),vec3(.92,.516,.268),warm13*.72),sky);
        outgoingLight=outgoingLight*(.935+.013*tint.r)+horizon*(.132+.307*fres)*(1.-.89*night13);
        outgoingLight+=vec3(.044,.065,.088)*night13*fres;`:`
        outgoingLight*=.97+.059*tint.r+.095*dust;
        outgoingLight+=vec3(.093,.113,.138)*fres*(1.-.64*night13);`}
    }
    #include <opaque_fragment>`);
 };
}

function canvas(w,h,draw){
 const el=document.createElement('canvas');el.width=w;el.height=h;
 const c=el.getContext('2d');
 let s=131209;
 const rng=()=>((s=Math.imul(s,1664525)+1013904223)>>>0)/4294967296;
 draw(c,w,h,rng);
 const tex=new T.CanvasTexture(el);
 tex.colorSpace=T.SRGBColorSpace;tex.anisotropy=4;
 return tex;
}
function skylight(c,w,h,r){
 const g=c.createLinearGradient(0,0,0,h);
 g.addColorStop(0,'#4594dc');g.addColorStop(.53,'#7bc3f7');g.addColorStop(1,'#d9f2ff');
 c.fillStyle=g;c.fillRect(0,0,w,h);
 for(let j=0;j<26;j++){
   const ox=r()*w,oy=r()*h;
   for(let i=0;i<27;i++){
     const x=ox+(r()-.5)*310,y=oy+(r()-.5)*103,b=26+74*r();
     const a=c.createRadialGradient(x,y,0,x,y,b);
     a.addColorStop(0,'#ffffff46');a.addColorStop(.49,'#ffffff2a');a.addColorStop(1,'#ffffff00');
     c.fillStyle=a;c.fillRect(x-b,y-b,b*2,b*2);
   }
 }
 for(let j=0;j<24;j++){
   const side=j%2?1:-1,y=r()*h;
   const x=side===1?0:w,d=side*(58+116*r()),m=(r()-.5)*342;
   c.lineWidth=3;c.beginPath();c.moveTo(x,y);c.quadraticCurveTo(x+d*.72,y+m*.22,x+d,y+m);
   c.strokeStyle='#587146';c.stroke();
   for(let i=0;i<86;i++){
     const t=r(),u=x+d*(1.44*t-.44*t*t)+(r()-.5)*114,v=y+m*(.44*t+.56*t*t)+(r()-.5)*83;
     c.fillStyle=['#9fd638','#529938','#7fbc27','#d2e657','#51944d'][i%5];
     c.beginPath();c.ellipse(u,v,6+r()*12,2+r()*5,r()*3,0,Math.PI*2);c.fill();
   }
 }
 for(const [x,y,s] of [[.66,.38,.94],[.42,.54,.74],[.56,.59,.42],[.36,.77,.91],[.55,.23,.52]]){
   c.save();c.translate(x*w,h*y);c.rotate(-.26);c.scale(s,s);
   c.beginPath();c.moveTo(-54,-17);c.bezierCurveTo(-15,-16,-11,2,0,8);
   c.bezierCurveTo(17,-14,46,-21,65,-15);c.quadraticCurveTo(26,-13,2,18);
   c.quadraticCurveTo(-28,-9,-54,-17);c.fillStyle='#5d7b82';c.fill();
   c.strokeStyle='white';c.lineWidth=3;c.stroke();c.restore();
 }
}

function screen(c,w,h,r){
 // Original on-screen graphic, composed from the campus colonnade and plaza.
 const g=c.createLinearGradient(0,0,0,h);
 g.addColorStop(0,'#3269a1');g.addColorStop(.62,'#a9daeb');g.addColorStop(.64,'#568764');g.addColorStop(1,'#144451');
 c.fillStyle=g;c.fillRect(0,0,w,h);
 function box(x,y,a,b,color){c.fillStyle=color;c.fillRect(x,y,a,b)}
 for(let i=0;i<4;i++){
   const x=350+125*i,y=140-i*13;
   box(x,y,158,150,'#e9e1cc');
   for(let j=0;j<4;j++)box(x+9,y+11+j*32,134,18,'#377290');
 }
 box(813,53,158,253,'#cb7556');box(800,47,196,12,'#fff8d8');
 for(let i=0;i<7;i++)box(831+i*18,73,11,210,'#773e39');
 box(411,166,365,112,'#fdf7e5');box(417,174,354,88,'#306482');
 for(let i=0;i<28;i++)box(424+12.3*i,175,2,87,'#d2e8ed');
 for(let i=0;i<170;i++){
   c.fillStyle=['#5b9459','#3e7953','#b2c765','#71ad4c'][i%4];
   c.beginPath();c.arc(r()*w,270+41*r(),6+r()*17,0,Math.PI*2);c.fill();
 }
 c.fillStyle='#f1d6ae';c.beginPath();c.moveTo(546,301);c.lineTo(616,301);c.lineTo(1024,406);c.lineTo(216,406);c.fill();
 const shade=c.createLinearGradient(0,0,535,0);
 shade.addColorStop(0,'#0b2449ed');shade.addColorStop(1,'#18395400');
 box(0,0,535,h,shade);
 c.fillStyle='#fff5df';c.font='bold 55px "Microsoft YaHei",sans-serif';c.fillText('石院时光',49,187);
 c.font='20px sans-serif';c.fillText('SHIJIAZHUANG  UNIVERSITY',52,231);
 box(53,112,71,4,'#f9cc78');
 c.font='bold 24px sans-serif';c.fillStyle='#ffe3a4';c.fillText('校园影像   /   南校区',53,351);
}
function inscription(c,w,h){
 c.translate(w/2,h/2);c.scale(.87,.87);c.fillStyle='#1e4351';c.textAlign='center';
 const words='SHIJIAZHUANG   UNIVERSITY';
 c.font='bold 49px Georgia,serif';
 for(let i=0;i<words.length;i++){
   const a=(i-(words.length-1)/2)*.129;
   c.save();c.rotate(a);c.fillText(words[i],0,-348);c.restore();
 }
 c.font='bold 62px "Microsoft YaHei",sans-serif';c.fillStyle='#933d31';
 Array.from('石家庄学院').forEach((letter,i)=>{
   c.save();c.rotate((i-2)*-.28);c.fillText(letter,0,405);c.restore();
 });
}
export function details13(site){
 let current=0,tiles=[];
 function add(texture,w,h,x,y,z,down=false,alpha=false){
   const mat=new T.MeshBasicMaterial({map:texture,toneMapped:false,transparent:alpha,depthWrite:!alpha});
   const mesh=new T.Mesh(new T.PlaneGeometry(w,h),mat);
   mesh.name='Canteen • '+(down?'ceiling':'display');
   mesh.position.set(x,y,z);if(down)mesh.rotation.x=Math.PI/2;
   mesh.userData.visualOnly=true;site.add(mesh);tiles.push(mesh);
 }
 function update(p){
   const room=p&&p.x>24&&p.x<98&&p.z>345&&p.z<384&&p.y<9.21?(p.y<5.29?1:2):0;
   if(room===current)return;
   for(const m of tiles){site.remove(m);m.material.map.dispose();m.material.dispose();m.geometry.dispose()}
   current=room;tiles=[];
   if(room===1){
     add(canvas(1024,406,screen),7.291,2.878,50.5,2.54,360.396);
     add(canvas(768,768,inscription),3.72,3.72,50.5,3.931,369.42,true,true);
   }else if(room===2){
     add(canvas(640,2048,skylight),6.031,20.199,55.564,8.515,366.47,true);
   }
 }
 update.state=()=>({room:current,panels:tiles.length,visual:tiles.every(m=>m.userData.visualOnly)});
 return update;
}
