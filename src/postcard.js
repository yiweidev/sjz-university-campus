// Compose on-device from the user's current WebGL photograph. No personal data.
export function postcard(picture,{byId,pos,site,period,credit,stamp='',cat=false}){
 const nearest=Object.values(byId).filter(p=>p.site===site)
  .map(p=>({name:p.name,d:Math.hypot(p.p[0]-pos.x,-p.p[1]-pos.z)})).sort((a,b)=>a.d-b.d)[0];
 const place=nearest?.d<85?nearest.name:(site==='n'?'北校区':'南校区');
 const c=document.createElement('canvas');
 const W=c.width=Math.min(2720,Math.max(1120,picture.width)),s=W/1400;
 const H=Math.round(1336*picture.height/picture.width);
 c.height=Math.round(s*(H+243));
 const g=c.getContext('2d');
 g.scale(s,s);g.fillStyle='#f8f4e9';g.fillRect(0,0,1400,c.height/s);
 g.drawImage(picture,32,32,1336,H);
 g.save();g.translate(0,H+32);
 g.fillStyle='#b95c3b';g.fillRect(53,46,5,80);
 const text=(t,x,y,font,ink='#183f35',max=910)=>{
  g.fillStyle=ink;g.font=font+' "Microsoft YaHei", sans-serif';g.fillText(t,x,y,max);
 };
 text('石 家 庄 学 院    /    '+period+'漫游',80,65,'bold 24px','#a55536');
 text(place,78,126,'bold 52px','#183f35',stamp&&cat?735:896);
 text(credit.join('    ·    '),54,182,'17px','#5f7164',1120);
 // Gold course seal and the cat friend's paw are composed locally, below the picture.
 if(stamp){
  g.save();g.translate(1076,88);g.rotate(.07);g.textAlign='center';
  const foil=g.createLinearGradient(-57,-51,44,46);
  foil.addColorStop(0,'#96611e');foil.addColorStop(.54,'#c49132');foil.addColorStop(1,'#815621');
  g.fillStyle=foil;g.fillRect(-65,-65,130,130);
  g.strokeStyle='#fff3c6';g.lineWidth=1.8;g.strokeRect(-58,-58,116,116);
  for(let i=0;i<4;i++)text(stamp[i],i%2?26:-26,i>1?43:-9,'bold 44px KaiTi,','#fff3c6',46);
  g.restore();
 }
 if(cat){
  g.save();g.translate(stamp?905:1083,89);g.rotate(-.14);
  g.textAlign='center';const red='#ae5534';
  g.strokeStyle=red;g.lineWidth=2.4;g.beginPath();g.arc(0,0,58,0,Math.PI*2);g.stroke();
  g.fillStyle=red;
  for(const [x,y,r,h] of [[-24,-15,6,9],[-9,-29,7,10],[9,-29,7,10],[24,-15,6,9],[0,-4,17,13]]){
   g.beginPath();g.ellipse(x,y,r,h,x*.022,0,Math.PI*2);g.fill();
  }
  text('猫友印章',0,33,'bold 19px',red,78);g.restore();
 }
 g.save();g.translate(1265,97);g.rotate(-.18);
 g.strokeStyle='#a64a32';g.lineWidth=2.5;g.textAlign='center';
 for(const r of [76,69]){g.beginPath();g.arc(0,0,r,0,Math.PI*2);g.stroke()}
 g.beginPath();g.moveTo(-53,-18);g.lineTo(53,-18);g.moveTo(-53,19);g.lineTo(53,19);g.stroke();
 text('S J Z C',0,-32,'bold 16px','#a64a32');
 text(new Date().toLocaleDateString('sv-SE'),0,7,'bold 19px','#a64a32',112);
 text('石院留念',0,45,'bold 16px','#a64a32');
 g.restore();g.restore();return c;
}
