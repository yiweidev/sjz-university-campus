import * as T from 'three';

// The west skyline is part of s_city10 and follows its ground plane's LOD.
export function architecture(sites) {
 const cube=new T.BoxGeometry();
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
