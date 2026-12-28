// The floor manifest is generated from the same local axes, portals and
// landings as scripts/levels12.py. No separate floor or product downloads.
import * as T from 'three';
import wings from '../data/levels12.json';
const finished=new WeakSet();

export function finishLevel(m){
 if(finished.has(m)||!m.name.startsWith('SJ_up'))return;
 finished.add(m);
 const n=m.name.slice(5,-2);
 if(n==='Window'||n==='Glass'){
   m.transparent=true;m.depthWrite=false;m.opacity=n==='Window'?.22:.42;
   m.roughness=.18;m.side=T.DoubleSide;
 }else if(n==='Lamp'){
   m.emissive.setHex(0xfff3d8);m.emissiveIntensity=1.47;
 }else{
   m.emissive.copy(m.color).multiplyScalar(n==='Ceil'?.51:n==='Screen'?.65:.28);
   m.roughness=/Oak|Walnut|Tile/.test(n)?.49:.81;
 }
 if(!/^(Oak|Walnut|Tile|Cloth|Cream)$/.test(n))return;
 m.customProgramCacheKey=()=>'/up12/'+n;
 m.onBeforeCompile=s=>{
   s.vertexShader='varying vec3 levelP;\n'+s.vertexShader.replace('#include <worldpos_vertex>',
     '#include <worldpos_vertex>\nlevelP=(modelMatrix*vec4(transformed,1.)).xyz;');
   const effects={
    Tile:['vec2 t=levelP.xz/.8;','vec2 edge=abs(fract(t+.5)-.5);',
     'vec2 aa=max(vec2(.001),fwidth(t));','vec2 line=1.-smoothstep(vec2(.0),aa+.002,edge);',
     'diffuseColor.rgb*=1.-.33*max(line.x,line.y)*max(0.,1.-6.*max(aa.x,aa.y));',
     'vec2 pool=(fract(levelP.xz*.237)-.5)*2.;diffuseColor.rgb*=1.-.11*min(1.,dot(pool,pool));'].join('\n'),
    Cream:'diffuseColor.rgb*=.96+.04*cos(1.49*(levelP.x+levelP.z));',
    Cloth:'diffuseColor.rgb*=.83+.16*cos(48.*(levelP.x+levelP.z));'};
   const effect=effects[n]||'diffuseColor.rgb*=.95+.05*sin(110.*levelP.z+71.*levelP.y+sin(levelP.x*8.));';
   s.fragmentShader='varying vec3 levelP;\n'+s.fragmentShader.replace('#include <color_fragment>','#include <color_fragment>\n'+effect);
 };
}
function uv(w,p){
 const x=p.x-w.origin[0],z=p.z-w.origin[1];
 return [x*w.u[0]+z*w.u[1],x*w.v[0]+z*w.v[1]];
}
export function atWing(p){
 return wings.some(w=>{
   const [u,v]=uv(w,p);
   return u>-2.36&&u<w.span&&v>0&&v<w.depth&&p.y<w.levels.at(-1)+.3;
 });
}
export function print(c,t,x,y,size,fill='#fff9ec',align='center',width=1500){
 c.fillStyle=fill;c.font='bold '+size+'px "Microsoft YaHei","PingFang SC",sans-serif';
 c.textAlign=align;c.textBaseline='middle';c.fillText(t,x,y,width);
}
// All signs on one floor share an atlas. Identical packets use the same UVs.
export function panels(list,paint){
 const tiles=new Map(),width=1024;
 let x=0,y=0,row=0;
 for(const p of list){
   if(tiles.has(p.key))continue;
   const w=Math.min(1016,p.res||480),h=Math.max(32,Math.round(w*p.h/p.w));
   if(x+w+4>width){x=0;y+=row;row=0}
   tiles.set(p.key,{p,x:x+2,y:y+2,w,h});x+=w+4;row=Math.max(row,h+4);
 }
 const canvas=document.createElement('canvas');canvas.width=width;canvas.height=y+row;
 const c=canvas.getContext('2d');
 for(const t of tiles.values()){
   c.save();c.translate(t.x,t.y);c.beginPath();c.rect(0,0,t.w,t.h);c.clip();paint(c,t.p,t.w,t.h);c.restore();
 }
 const pos=[],coords=[],indices=[];
 for(const p of list){
   const {x,y,w,h}=tiles.get(p.key),i=pos.length/3;
   for(const [s,t] of [[-1,-1],[1,-1],[1,1],[-1,1]]){
     pos.push(p.x+p.nz*s*p.w/2,p.y+t*p.h/2,p.z-p.nx*s*p.w/2);
     coords.push((x+w/2+s*(w/2-1))/width,1-(y+h/2-t*(h/2-1))/canvas.height);
   }
   indices.push(i,i+1,i+2,i,i+2,i+3);
 }
 const tex=new T.CanvasTexture(canvas);tex.colorSpace=T.SRGBColorSpace;tex.anisotropy=4;
 const g=new T.BufferGeometry();g.setIndex(indices);
 g.setAttribute('position',new T.Float32BufferAttribute(pos,3));g.setAttribute('uv',new T.Float32BufferAttribute(coords,2));
 const mesh=new T.Mesh(g,new T.MeshBasicMaterial({map:tex,polygonOffset:true,polygonOffsetFactor:-1,polygonOffsetUnits:-1}));
 mesh.userData.visualOnly=true;
 return mesh;
}
export function releasePanels(mesh){
 mesh.removeFromParent();mesh.geometry.dispose();mesh.material.map?.dispose();mesh.material.dispose();
}
const sizes={print14:1.66,motto14:1.08,menu14:.94,entry14:.71,counter:.361,directory:1.63,strip:.335,plate:.408,food:.61,meeting:1.574,entry:.6,arrow:.36,spines:1.811,art:1.5,notice:1.014,monitor:.286,name:.336};
function hang(w,i){
 const list=w.details[i].boards.map(([u,v,h,size,title,kind,d],j)=>{
   const axis=w[d[1]],sgn=d[0]==='-'?-1:1;
   return {x:w.origin[0]+u*w.u[0]+v*w.v[0],y:w.levels[i]+h,z:w.origin[1]+u*w.u[1]+v*w.v[1],
     w:size,h:sizes[kind]||1.56,nx:sgn*axis[0],nz:sgn*axis[1],kind,title,key:['spines','monitor'].includes(kind)?title:j,
     res:kind==='monitor'?162:kind==='directory'?504:kind==='spines'?992:kind==='strip'?336:480};
 });
 return panels(list,(c,p,a,b)=>{
   const k=p.kind;let t=p.title;
   const fill=(color,x=0,y=0,w=a,h=b)=>{c.fillStyle=color;c.fillRect(x,y,w,h)};
   const label=(t,y,s,col='#fff6db')=>print(c,t,a/2,y,s,col,'center',a*.9);
   if(k==='motto14'||k==='entry14'){
     fill(k==='motto14'?'#823726':'#17496a');label(t,b*.52,b*.64,'#fee1a4');
   }else if(k==='menu14'){
     fill('#fff5de');fill('#be2336',0,0,a*.043,b);
     print(c,t,a*.36,b*.5,b*.34,'#9d2130','center',a*.56);
     fill('#d32a36',a*.74,b*.22,a*.119,b*.56);fill('#ffa937',a*.742,b*.14,a*.114,b*.13);
     fill('#fff5de',a*.766,b*.41,a*.067,b*.12);
   }else if(k==='print14'){
     // Original print series, painted in the room's disposable sign atlas.
     if(t==='树影'){
       fill('#fffcf2');fill('#946b39',a*.47,b*.41,a*.073,b*.41);
       for(let j=0;j<9;j++){
         c.fillStyle=['#76ae42','#a9cd39','#48a655'][j%3];c.beginPath();
         c.arc(a*(.29+.05*j),b*(.46-.24*Math.sin(j*.39)),b*.131,0,Math.PI*2);c.fill()
       }
       return;
     }
     const noon=t==='石院',sea=t==='风帆';
     fill(noon?'#d7e4de':sea?'#9dbdcc':'#ece1c8');
     c.fillStyle=sea?'#ffde92':'#ce6140';c.beginPath();c.arc(a*.71,b*.31,b*.126,0,Math.PI*2);c.fill();
     for(let r=0;r<5;r++){
       c.fillStyle=['#a0b7ac','#638a87','#3e7177','#254a56','#142e3e'][r];
       c.beginPath();c.moveTo(0,b);
       for(let j=0;j<=90;j++)c.lineTo(a*j/90,b*((sea?.57:.36)+r*.115+(sea?.023:.097)*Math.sin(j*.103+r*3)+.04*Math.cos(j*.17+r)));
       c.lineTo(a,b);c.fill();
     }
     if(noon){
       fill('#e7c083',a*.1,b*.34,a*.21,b*.43);fill('#ab523c',a*.29,b*.24,a*.19,b*.51);
       for(let j=0;j<4;j++)fill('#25414a',a*(.307+j*.041),b*.3,a*.019,b*.41);
     }else if(sea){
       c.fillStyle='#fff4cd';c.beginPath();c.moveTo(a*.52,b*.14);c.lineTo(a*.24,b*.66);c.lineTo(a*.52,b*.59);c.fill();
     }
     fill('#aa442a',a*.86,b*.8,a*.075,b*.103);print(c,t,a*.897,b*.855,b*.043);
   }else if(k==='name'){
     fill('#bf915f');label(t,b*.52,b*.78,'#562319');
   }else if(k==='notice'){
     fill('#583529');fill('#f2e8cd',3,3,a-6,b-6);fill('#203d46',6,6,a*.25,b-12);
     print(c,'石 院',a*.136,b*.38,b*.186);
     print(c,'校 园 简 讯',a*.136,b*.655,b*.127);
     for(let j=0;j<3;j++){
       const x=a*(.274+.24*j);fill('#fffcf4',x,9,a*.22,b-18);
       print(c,['楼层导览','活动日历','温馨提示'][j],x+a*.11,b*.206,b*.12,'#923f2f');
       if(j===0)print(c,t,x+a*.11,b*.401,b*.101,'#324846','center',a*.207);
       for(let r=j===0?2:0;r<7;r++)fill('#586368',x+8,b*(.355+.078*r),a*(.131+.049*(r%2)),1.75);
     }
   }else if(k==='monitor'){
     fill('#143d58');fill('#607f8e',0,0,a,b*.097);
     for(let j=0;j<7;j++)fill(j%2?'#7cbba9':'#eece8a',.09*a,b*(.19+.105*j),a*(.19+(j*17%5)*.062),2.1);
     print(c,t,a*.739,b*.52,b*.239,'#e0ebdd');
   }else if(k==='directory'){
     fill('#ebe5d8');fill('#702b31',0,0,a,78);
     label(w.name+'   /   楼层索引',41,30);
     const row=(b-96)/w.title.length;
     w.title.slice().reverse().forEach((s,n)=>{
       const y=79+row*(n+.5);print(c,(w.title.length-n)+'F',52,y,28,'#893f33');
       print(c,s,105,y,24,'#283945','left',a-118);fill('#bcb6a7',20,y+row/2,a-40,1);
     });
   }else if(k==='meeting'){
     fill('#9d1721');fill('#d48b54',0,b*.88,a,4);fill('#781622',0,b*.92,a,b*.08);
     label('石 家 庄 学 院',b*.25,19);
     label(t==='石家庄学院'?'学 术 交 流':w.key==='sx'&&i===2?t:'交 流 研 讨',b*.53,39);
     label(w.name+'  ·  '+(i+1)+'F',b*.75,16);
   }else if(k==='spines'){
     fill('#655341');
     const colors=['#b6a572','#d4d4bd','#f1d6ae','#457180','#953e38','#473f43','#99a28a','#47546d'];
     for(let j=0;j<5;j++){
       let x=0;
       for(let n=0;x<a;n++){
         const d=5+((n*11+j*3)%13),h=b/5-6-(n*31%7),y=(j+1)*b/5-h-2;
         fill(colors[(j*11+n+Math.floor(n/4)*5)%8],x,y,d-1,h);
         fill('#ede5cf',x+1,y+h*.72,d-3,4);fill('#423b3988',x+d/2,y+4,1,h*.45);x+=d;
       }
     }
     fill('#264245',a*.40,b*.40,a*.2,b*.19);label(t,b*.5,22);
   }else if(k==='counter'){
     fill('#fbf4d5');fill('#a43125',0,0,a*.039,b);fill('#b47032',0,b-5,a,5);
     label(t,b*.45,b*.61,'#753c21');
   }else if(k==='food'){
     fill(['#953421','#344a42','#6d2f2e','#285064'][t.charCodeAt(0)%4]);
     label('·    '+t+'    ·',b*.51,b*.61);
   }else if(k==='art'||!sizes[k]){
     fill(k==='art'?'#e9debd':k==='society'?'#a04735':'#174342');const col=k==='art'?'#733728':'#f8ecd0';
     label(t,b*.23,b*.215,col);c.strokeStyle=col;c.lineWidth=2;
     if(k==='geo'||k==='society'||k==='art'){
       for(let l=0;l<7;l++){c.beginPath();for(let n=0;n<120;n++)
         c.lineTo(a*(.09+.0068*n),b*(.62+.033*l+.075*Math.sin(n*.14+l*.3)+.028*Math.cos(n*.22)));
       c.stroke()}
     }else{
       for(let z=0;z<4;z++){const x=a*(.09+.218*z);c.strokeRect(x,.52*b,a*.156,b*.20);
         if(z!==3){c.beginPath();c.moveTo(x+a*.156,b*.62);c.lineTo(x+a*.218,b*.62);c.stroke()}
         print(c,['01','02','03','04'][z],x+a*.078,b*.62,b*.1,col)}
     }
   }else{
     fill(k==='strip'||k==='arrow'?'#1e4b49':k==='entry'?'#6e392c':'#223c50');
     fill('#daa762',0,0,a*.02,b);
     if(k==='arrow'){
       const dir=w.u[0]*p.nz-w.u[1]*p.nx;
       t=dir===0?'↑   楼 梯':dir<0?'←   楼 梯':'楼 梯   →';
     }
     if(k==='strip'&&p.w<1.9)t=(i+1)+'F    /    '+t;
     if(k==='entry')t=w.name+'    '+(i+1)+'F';
     label(t,b*.52,b*.63);
   }
 });
}
export function levels12(sites,dark){
 const pieces=new Map();
 for(const site of Object.values(sites))for(const o of site.children){
   const id=o.userData.pid;if(!id?.includes('_up12_'))continue;
   if(!pieces.has(id))pieces.set(id,[]);pieces.get(id).push(o);
 }
 const floors=wings.map(w=>w.details.map(d=>({parts:pieces.get(d.pid)||[],signs:null})));
 const drawGlass=facadeGlass(sites,floors,dark);
 let current=null;
 function update(p,site){
   current=null;
   wings.forEach((w,j)=>{
     const [u,v]=p&&w.site===site?uv(w,p):[-200,-200];
     const dist=Math.max(-2.38-u,u-w.span,-v,v-w.depth);
     floors[j].forEach((f,i)=>{
       const h=p?p.y-w.levels[i]:0,top=w.levels[i+1]-w.levels[i];
       const visible=dist<(w.portal?36:52)&&h> -4.4&&h<top+4.35;
       for(const o of f.parts)o.visible=visible;
       if(visible&&dist<13&&h> -2.8&&h<top+1.45&&!f.signs){
         f.signs=hang(w,i);f.ao=contact12(w.details[i].shades,w,i);
         sites[site].add(f.signs,f.ao);
       }
       if(f.signs){
         f.signs.visible=f.ao.visible=visible;
         if(dist>16||h< -3.4||h>top+2.2){releasePanels(f.ao);releasePanels(f.signs);f.signs=f.ao=null}
       }
       if(dist<0&&h>=-.09&&h<top-.09)current={key:w.key,floor:i+1,parts:f.parts.length,signs:!!f.signs};
     });
   });
   drawGlass();
 }
 update.state=()=>current;
 update.budget=()=>floors.flat().reduce((a,f)=>{
   if(f.signs){a.textures++;const image=f.signs.material.map.image;a.bytes+=image.width*image.height*4}
   a.visible+=Number(f.parts.some(m=>m.visible));return a;
 },{visible:0,textures:0,bytes:0});
 return update;
}

// Soft contact under long benches, bookcases and skirting. Vertex opacity
// falls off over two rings. This batch needs no shadow map, texture or light.
export function contact12(rects,w,i){
 const pos=[],rgba=[],index=[];
 const o=w.origin,U=w.u,V=w.v,base=w.levels[i]+.009;
 const items=rects.slice();
 if(w.key){
   items.push([(w.span-2.3)/2,.19,w.span+2.3,.2],[(w.span-2.3)/2,w.depth-.17,w.span+2.3,.19]);
   if(!['one','two'].includes(w.key)){
     items.push([(w.span+2.3)/2,3.12,w.span-2.3,.21],[w.span-.11,w.depth/2,.18,w.depth]);
   }
 }
 for(const [u,v,a,b] of items){
   const start=pos.length/3;
   for(const [r,opacity] of [[-.045,.31],[.045,.2],[.16,.071],[.43,0]]){
     for(const [x,z] of [[1,1],[1,-1],[-1,-1],[-1,1]]){
       const X=u+(a/2+r)*x,Z=v+(b/2+r)*z;
       pos.push(o[0]+U[0]*X+V[0]*Z,base,o[1]+U[1]*X+V[1]*Z);
       rgba.push(.049,.033,.021,opacity);
     }
   }
   index.push(start,start+1,start+2,start,start+2,start+3);
   for(let ring=0;ring<3;ring++)for(let j=0;j<4;j++){
     const t=start+ring*4+j,q=t+(j===3?-3:1);
     index.push(t,t+4,q,q,t+4,q+4);
   }
 }
 const g=new T.BufferGeometry();g.setIndex(index);g.setAttribute('position',new T.Float32BufferAttribute(pos,3));
 g.setAttribute('color',new T.Float32BufferAttribute(rgba,4));
 const m=new T.MeshBasicMaterial({vertexColors:true,transparent:true,depthWrite:false,side:T.DoubleSide});
 m.forceSinglePass=true;
 const sh=new T.Mesh(g,m);sh.userData.visualOnly=true;sh.renderOrder=-2;return sh;
}


// Passport links always drop players in front of a real entrance. Use the
// ordinary travel path for dismount, relay, timed route and floor checks.
export const entryCount=wings.length;
const approach={
 sz:[-16,-13.7,'进圆厅后向西，沿横廊到楼梯','3F 天象厅、矿物标本室与 5F 五彩社团坊'],
 sx:[-16,-13.7,'进圆厅后向西，沿横廊到楼梯','3F 352 会议室与创客中心'],
 sd:[-17,-10,'从东侧进门，穿过前厅向左转','2F 209 教室与 3F 304 教室'],
 ta:[22.5,-6,'进西座门厅，沿工坊前横廊向左','2F 影像实践与 5F 成果展览'],
 tb:[22.5,-6,'进东座门厅，沿陶瓷工坊前横廊向左','3F 工程制图与人机工学'],
 art:[5,-7,'从南面进入，沿横廊向右','1F 陶瓷实验室与 3F 摄影、师生作品展厅'],
 one:[27,-6,'进门右转，沿前排走到东侧','1F 绿植环灯、2F 蓝天灯箱和 3F 共享用餐区'],
 two:[27.5,-6,'进门右转，沿前排走到东侧','2F 面点小吃与 3F 共享用餐区'],
 main:[13.68,-7,'进入门厅后右转，楼梯在西侧','2F 报告厅与 4F 421 教室'],
 lib:[-13.05,-9.2,'北门进入，沿服务台前通道向左','2F 社科与 5F 自然科学书库']
};
export function entrances12(el,go){
 for(const w of wings){
   const [u,v,,target]=w.portal||approach[w.key],b=document.createElement('button');
   b.dataset.wing=w.key;
   b.innerHTML='<b>'+w.title.length+'F</b><span>'+w.name+'<small>'+target+'</small></span><i>前往门口</i>';
   b.onclick=()=>go(w.key,w.origin[0]+w.u[0]*u+w.v[0]*v,w.origin[1]+w.u[1]*u+w.v[1]*v,Math.atan2(w.v[0],-w.v[1]));
   el.appendChild(b);
 }
}
export function wayfinding12(p,goal){
 for(const w of wings){
   const [u,v]=uv(w,p);
   if(u< -24||u>w.span+8||v< -20||v>w.depth+4)continue;
   const i=w.levels.findLastIndex(h=>h<=p.y+.09);
   if(i>=0&&i<w.title.length&&u> -2.39&&u<w.span&&v>0&&v<w.depth){
     if(w.title.length===1)return w.name+' · '+w.title[0];
     if(u<2.32&&v>2.75)return w.name+' · '+(i+1)+'F　'+(i===w.title.length-1?'已到顶层':'到半层平台转身，继续上楼');
     if(i>0||v>3.1){
       const rooms=w.details[i].rooms;
       let title=w.title[i];
       if(rooms.length&&u>2.31){
         const j=Math.min(rooms.length-1,Math.floor((u-2.31)*rooms.length/(w.span-2.31)));
         title=rooms[j][2];
       }
       return w.name+' · '+(i+1)+'F　'+title;
     }
     if(u<2.32)return w.name+' · 1F　沿楼层索引旁的台阶上楼';
   }
   if(w.key===goal&&p.y<2.2)return w.name+' · '+(w.portal||approach[goal])[2];
 }
 return '';
}

// Far views still need the punched ribbons of glazing. Approximate each
// aperture from the actual pane bounds, in a single instanced pass per site.
function facadeGlass(sites,floors,dark){
 const mat=new T.MeshLambertMaterial({color:0x486977,side:T.DoubleSide});
 mat.customProgramCacheKey=()=>'/up12/glazing';
 mat.onBeforeCompile=s=>{
   s.uniforms.dusk12=dark;
   s.vertexShader='varying vec3 win12;\n'+s.vertexShader.replace('#include <project_vertex>',
     'win12=(modelMatrix*instanceMatrix*vec4(transformed,1.)).xyz;\n#include <project_vertex>');
   const shade=[
    'float x12=win12.x+win12.z;',
    'float a12=abs(fract(x12/1.54)-.5);',
    'float bars12=1.-smoothstep(.016,.02+fwidth(x12)/1.54,a12);',
    'float lit12=step(.54,fract(sin(floor(x12/4.62)+floor(win12.y/3.9)*7.7)*392.37));',
    'diffuseColor.rgb=mix(diffuseColor.rgb*(.85+.14*sin(x12*.5)),vec3(.39,.41,.38),bars12*.76);',
    'totalEmissiveRadiance+=mix(vec3(.03,.052,.067),vec3(.49,.31,.135)*lit12,dusk12)*(1.-bars12);'
   ].join('\n');
   s.fragmentShader='uniform float dusk12;varying vec3 win12;\n'+s.fragmentShader.replace('#include <emissivemap_fragment>','#include <emissivemap_fragment>\n'+shade);
 };
 const geom=new T.BoxGeometry(1,1,1);
 const batches=Object.entries(sites).map(([id,site])=>{
   const panes=[];
   wings.forEach((w,j)=>{
     if(w.site!==id)return;
     for(const f of floors[j])for(const o of f.parts){
       if(o.material.name!=='SJ_upWindow12')continue;
       if(!o.geometry.boundingBox)o.geometry.computeBoundingBox();
       const b=o.geometry.boundingBox.clone().applyMatrix4(o.matrix);
       const size=b.getSize(new T.Vector3()),center=b.getCenter(new T.Vector3());
       panes.push({o,m:new T.Matrix4().makeScale(size.x,size.y,size.z).setPosition(center)});
     }
   });
   const mesh=new T.InstancedMesh(geom,mat,panes.length);
   mesh.userData.visualOnly=true;mesh.frustumCulled=false;site.add(mesh);
   return {mesh,panes};
 });
 return ()=>{
   for(const {mesh,panes} of batches){
     let n=0,dirty=false;
     for(const pane of panes){
       const visible=!pane.o.visible;
       if(visible!==pane.was){dirty=true;pane.was=visible}
       if(visible){if(dirty)mesh.setMatrixAt(n,pane.m);n++}
     }
     if(dirty){mesh.count=n;mesh.instanceMatrix.needsUpdate=true}
   }
 };
}
