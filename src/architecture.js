import * as T from 'three';

// Only an exterior silhouette is inferred for the residential skyline behind
// the south library. These buildings sit beyond the walkable campus boundary.
export function architecture(sites) {
 const cube=new T.BoxGeometry(),stacks=new Map();
 function box(x,y,z,w,h,d,c) {
  if(!stacks.has(c))stacks.set(c,[]);
  stacks.get(c).push(new T.Matrix4().makeScale(w,h,d).setPosition(x,y,z));
 }
 for(let i=0;i<7;i++){
  const x=-444-i*37,z=-285-i*30,h=53+((i*47)%31);
  box(x,h/2,z,19,h,27,0xd4cec1);
  box(x-2,h+1.7,z,11,3.4,12,0xb8babc);
  for(let j=-2;j<=2;j++){
   box(x+9.6,h/2,z+j*4.9,1.05,h,2.85,0x647886);
   for(let k=1;k<h/3;k++)box(x+10.2,k*3,z+j*4.9,.47,1.12,3.5,0xddd8cb);
  }
 }
 const tower=new T.Group();tower.name='Distant west skyline';
 for(const [c,arr] of stacks){
   const batch=new T.InstancedMesh(cube,new T.MeshStandardMaterial({color:c,roughness:.88}),arr.length);
   arr.forEach((m,i)=>batch.setMatrixAt(i,m));tower.add(batch);
 }
 sites.s.add(tower);
 const entry=new T.Group();entry.name='North gate mast';
 const enamel=new T.MeshStandardMaterial({color:0xa83728,roughness:.48,metalness:.3});
 for(const x of [-.89,.89])for(const z of [-.65,.65]){
   const col=new T.Mesh(cube,enamel);col.scale.set(.19,13,.19);col.position.set(x,6.5,z);entry.add(col);
 }
 for(let i=0;i<8;i++){
   const brace=new T.Mesh(cube,enamel);brace.scale.set(2.05,.103,1.56);brace.position.y=i*1.82+.16;entry.add(brace);
 }
 const sign=document.createElement('canvas');sign.width=192;sign.height=1250;
 const ctx=sign.getContext('2d');ctx.fillStyle='#a33224';ctx.fillRect(0,0,192,1250);
 ctx.textAlign='center';ctx.font='bold 119px KaiTi,STKaiti,serif';ctx.fillStyle='#fae5b2';
 [...'石家庄学院北校区'].forEach((ch,i)=>ctx.fillText(ch,96,132+i*143));
 const tex=new T.CanvasTexture(sign);tex.colorSpace=T.SRGBColorSpace;tex.anisotropy=8;
 const panel=new T.Mesh(new T.PlaneGeometry(1.74,10.8),new T.MeshStandardMaterial({map:tex,side:T.DoubleSide}));
 panel.rotation.y=Math.PI;panel.position.set(0,7.25,-.84);entry.add(panel);
 entry.position.set(389.4,0,-2036);entry.traverse(o=>{o.castShadow=true;o.receiveShadow=true});
 sites.n.add(entry);
}
