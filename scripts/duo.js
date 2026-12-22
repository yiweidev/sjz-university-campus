import * as T from 'three';
import {createAvatar} from '../src/avatar.js';
// Real-time GLB character showcase. Invoked only in local capture mode.
export function duo({scene,renderer,cam,sun,canvas,clock,fly}){
 const actors=[createAvatar(),createAvatar()];
 actors.forEach((a,i)=>{a.select(i);scene.add(a.root);a.root.traverse(o=>{if(o.isSkinnedMesh)o.castShadow=true})});
 const V=(...args)=>new T.Vector3(...args);
 const bounce=new T.DirectionalLight(0xfff6ee,.62);
 bounce.position.set(5,1,-3);scene.add(bounce);
 scene.fog=new T.FogExp2(0xe4ede5,.002);
 cam.near=.05;cam.far=1300;
 const out=document.createElement('canvas');out.width=canvas.width;out.height=canvas.height;
 const ctx=out.getContext('2d'),w=out.width,h=out.height,unit=w/1600;
 const sky=ctx.createLinearGradient(0,0,0,h*.55);
 sky.addColorStop(0,'#86c8df');sky.addColorStop(1,'#ffe9c6');
 const fade=ctx.createLinearGradient(0,h*.77,0,h);
 fade.addColorStop(0,'rgba(8,36,47,0)');fade.addColorStop(1,'rgba(7,30,41,.56)');
 sun.shadow.normalBias=.016;sun.shadow.bias=-.000035;
 Object.assign(sun.shadow.camera,{left:-12,right:12,top:12,bottom:-12,near:5,far:130});
 sun.shadow.camera.updateProjectionMatrix();
 const smooth=v=>v*v*(3-2*v);
 let last=-1;
 function render(frame,fps=24){
   const t=frame/fps,k=t<3?0:t<5?1:t<7?2:t<10?3:4;
   const start=[0,3,5,7,10][k],duration=[3,2,2,3,3][k],u=(t-start)/duration,q=smooth(u);
   const cycle=k===3,walking=k===0,solo=k===1||k===2;
   const dir=cycle?-1:1, x=walking?281+t*1.38:cycle?292-(t-start)*3.6:284;
   const mid=V(x,.181,-223);
   let a=walking?-.32+.45*q:k===1?.26-.41*q:k===2?-.24+.34*q:cycle?.57-.56*q:-.11+.16*q;
   const d=walking?4.68-.66*q:solo?1.14+.17*q:cycle?5.78+.62*q:3.99+.56*q;
   actors.forEach((p,i)=>{
     const s=i?-1:1;
     p.root.visible=!solo||i===k-1;
     p.root.position.copy(mid);p.root.position.z+=solo?0:s*(cycle?.84:walking?.56:.405);
     p.root.position.x+=solo?0:s*(cycle?.29:.038);
     p.root.rotation.y=-dir*Math.PI*.5+(walking||cycle?0:s*.05);
     p.update({dt:frame===last?0:1/fps,speed:walking?1.38:cycle?3.6:0,grounded:true,riding:cycle});
   });
   last=frame;
   const y=solo?actors[k-1].face-.063:walking?.925:cycle?.9:.915;
   cam.fov=solo?29:cycle?36:walking?34:34;cam.updateProjectionMatrix();
   cam.position.copy(mid).add(V(d*Math.cos(a),y+(solo?.022:cycle?.68:.27),d*Math.sin(a)));
   cam.lookAt(mid.clone().add(V(0,y,0)));
   sun.target.position.copy(mid);sun.position.copy(mid).add(V(33,55,24));renderer.shadowMap.needsUpdate=true;
   clock.value=t;fly(t);renderer.render(scene,cam);
   ctx.fillStyle=sky;ctx.fillRect(0,0,w,h);
   ctx.drawImage(canvas,0,0);ctx.fillStyle=fade;ctx.fillRect(0,0,w,h);
   ctx.save();ctx.scale(unit,unit);ctx.textBaseline='alphabetic';ctx.fillStyle='#ffaf67';
   ctx.fillRect(60,783,6,56);ctx.fillStyle='white';
   ctx.font='bold 38px "Microsoft YaHei",sans-serif';
   ctx.fillText(['同路上课','Girl 5','Boy 7','骑向东门','石院漫游'][k],82,815);
   ctx.font='bold 16px Arial';ctx.fillText(['01    /    CAMPUS WALK','02    /    PORTRAIT','03    /    PORTRAIT','04    /    BICYCLE','05    /    SHIJIAZHUANG UNIVERSITY'][k],84,843);
   ctx.textAlign='right';ctx.font='16px Arial';ctx.fillText('Girl 5 & Boy 7   /   Reddit Rabbit   /   CC BY 4.0   ·   Map © OpenStreetMap contributors',1540,844);
   ctx.restore();
   if(t>12.5){ctx.fillStyle='rgba(10,26,31,'+smooth(Math.min(1,(t-12.5)*2))+')';ctx.fillRect(0,0,w,h)}
   return out.toDataURL('image/jpeg',.946).split(',')[1];
 }
 return render;
}
