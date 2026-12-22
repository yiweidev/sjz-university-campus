// Play the real campus controls on a fixed simulation clock. All coordinates
// come from the public gameplay spawn list. No prerecorded camera paths.
() => {
 const chapters = [
  [0,'portrait','石家庄学院','今天，跟我走一趟南校区。',.39,.08,.46,.02],
  [0,'walk','东门','从这五个字出发。',-.17,.09,.03,-.03],
  [1,'ride','中心广场','听见车铃了吗？跟上我。',-.045,.31,.027,.16],
  [4,'walk','南校区图书馆','抬头看，楼顶把天空框住了。',-.12,.05,.19,-.44],
  [2,'walk','尚知楼','平时，我们在玻璃门前碰头。',.32,-.19,-.16,-.09],
  [5,'run','田径场','最后一圈，换你接棒！',-.075,.16,.08,-.015],
  [8,'portrait','石家庄学院','轮到我了。一起去北校区吧。',.29,.08,-.09,.02],
  [6,'ride','北校区入口','过了红色的校牌，就是图书馆。',.215,-.115,-.14,.195],
  [7,'walk','北校区图书馆','看，纸飞机停在红门廊下。',.29,-.19,-.13,-.055],
  [8,'walk','中心庭院','再拐个弯，就到庭院了。',-.46,-.075,.13,-.015],
  [9,'walk','综合教学楼','晚自习的灯已经亮了。',.185,.03,-.105,-.27,true],
  [11,'ride','生活区','明天，换条路回去。',.01,.28,-.055,.20,true]
 ];
 const q=s=>document.querySelector(s);
 const out=document.createElement('canvas'), scene=q('#scene');
 // Render the world at 2x on each axis, then draw type at native delivery size.
 const W=out.width=Math.min(scene.width,1920),H=out.height=Math.min(scene.height,1080);
 const g=out.getContext('2d',{alpha:false}),scale=W/1920;
 g.imageSmoothingQuality='high';
 const gradient=(from,to,colors)=>{
   const a=g.createLinearGradient(0,from*H,0,to*H);
   colors.forEach((c,i)=>a.addColorStop(i/(colors.length-1),c));
   return a;
 };
 const sky=[
   gradient(0,.6,['#76bbdc','#c3e2ea','#f9ecce']),
   gradient(0,.6,['#06172e','#153655','#c78377'])
 ];
 const edge=gradient(0,1,['rgba(8,22,33,.57)','rgba(8,22,33,.03)','rgba(8,22,33,0)','rgba(8,22,33,.02)','rgba(8,22,33,0)','rgba(7,22,28,.48)','rgba(7,22,28,.82)']);
 const key=(code,down)=>window.dispatchEvent(new KeyboardEvent(down?'keydown':'keyup',{code}));
 const tap=code=>{key('Key'+code,true);key('Key'+code,false)};
 const op=(type,x,y)=>scene.dispatchEvent(new PointerEvent(type,{clientX:x,clientY:y,pointerId:1,bubbles:true}));
 // The virtual pointer lives only in the isolated offline recording page.
 scene.setPointerCapture=()=>{};
 const smooth=v=>v*v*(3-2*v);
 const clamp=t=>Math.min(1,Math.max(0,t));
 let active=-1,last=-1,oldPitch,oldYaw,steps=2,zoom;
 function place(k) {
   const [id,mode,,,,,,,night]=chapters[k];
   key('KeyW',false);key('ShiftLeft',false);
   if(walk.state().photo)tap('F');
   walk.gotoIndex(id);atlas.freeze();atlas.setNight(!!night);
   walk.tick(.15);
   if(walk.state().player!==Number(k>=6))tap('C');
   if(walk.state().riding!==(mode==='ride'))tap('B');
   if(walk.state().first!==(mode!=='portrait'))tap('V');
   if(walk.state().wide!==[3,7,10].includes(k))tap('G');
   steps=2;
   if(mode==='portrait'){
     tap('F');zoom=2.72;oldYaw=0;oldPitch=.12;
   }else{
     oldYaw=0;oldPitch=walk.state().pitch;
     key('KeyW',true);
     if(mode==='run')key('ShiftLeft',true);
     walk.tick(mode==='ride'?.24:.48);
     if(mode==='walk'&&walk.state().speed>2.6)steps=1;
   }
   op('pointerdown',0,0);
   active=k;
 }
 const font=(px,bold=false)=>{g.font=(bold?'700 ':'500 ')+px+'px "Microsoft YaHei",sans-serif'};
 function caption(k,u,t){
   const [,mode,place,line]=chapters[k],half=k>=6,i=k%6;
   const accent=half?'#8ee2d6':'#ffb474';
   g.fillStyle=sky[Number(!!chapters[k][8])];g.fillRect(0,0,W,H);
   g.drawImage(scene,0,0,W,H);
   g.fillStyle=edge;g.fillRect(0,0,W,H);
   g.save();g.scale(scale,scale);
   g.fillStyle=accent;g.fillRect(77,57,5,29);
   font(23,true);g.fillStyle='white';g.fillText('石院漫游     /     '+(half?'北校区   ·   男生视角':'南校区   ·   女生视角'),100,81);
   g.strokeStyle='rgba(255,255,255,.48)';g.lineWidth=2;
   g.beginPath();g.moveTo(1560,69);g.lineTo(1840,69);g.stroke();
   for(let j=0;j<6;j++){
     const x=1560+56*j;
     g.fillStyle=j<=i?accent:'#fffc';
     g.beginPath();g.arc(x,69,i===j?7:4,0,Math.PI*2);g.fill();
     if(j===i){g.beginPath();g.arc(x,69,14,-Math.PI/2,Math.PI*(2*u-.5));g.strokeStyle=accent;g.stroke()}
   }
   g.save();
   g.globalAlpha=smooth(clamp(u*7));
   g.translate(0,14*(1-g.globalAlpha));
   g.fillStyle=accent;font(26,true);g.fillText(place+'    /    '+({portrait:'出发',walk:'步行',ride:'骑行',run:'跑步'})[mode]+(walk.state().wide?'   ·   广角':''),80,888);
   g.fillStyle='white';font(46,true);g.fillText(line,76,958);g.restore();
   g.textAlign='right';g.font='17px Arial';g.fillStyle='#e9f1f2';
   g.fillText('Girl 5 & Boy 7   /   Reddit Rabbit   /   CC BY 4.0    ·    Map © OpenStreetMap contributors',1840,1026);
   g.restore();
   const alpha=Math.max(1-smooth(clamp(t/.35)),smooth(clamp((t-29.3)/.65)));
   if(alpha>0){g.fillStyle='rgba(7,19,30,'+alpha+')';g.fillRect(0,0,W,H)}
 }
 return ({n,render})=>{
   if(n!==last+1)throw Error('Out of order');
   last=n;
   const k=Math.floor(n/75),t=n/30,u=(n%75)/74, q=smooth(u);
   const [,mode,,,a,b,c,d]=chapters[k];
   if(k!==active)place(k);
   const isPort=mode==='portrait';
   const yaw=a+(c-a)*q,pitch=b+(d-b)*q;
   // Rotate with the same sensitivity as the in-game drag controls.
   const dx=(yaw-oldYaw)/(isPort?.005:.0046),dy=(pitch-oldPitch)/.004;
   op('pointermove',dx,dy);op('lostpointercapture',0,0);op('pointerdown',0,0);
   oldYaw=yaw;oldPitch=pitch;
   if(isPort){
     const next=1.85-.81*q;
     scene.dispatchEvent(new WheelEvent('wheel',{deltaY:(next-zoom)/.0018}));
     zoom=next;
   }
   walk.tick(steps/60,t);
   if(!render)return;
   const state=walk.state();
   if(state.player!==Number(k>=6)||state.first!==!isPort||state.photo!==isPort||state.riding!==(mode==='ride'))throw Error('Inconsistent chapter '+k);
   atlas.time(t);
   caption(k,u,t);
   return {frame:out.toDataURL('image/jpeg',.949).split(',')[1],state};
 }
}
