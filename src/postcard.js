// Compose on-device from the user's current WebGL photograph. No personal data.
export function postcard(picture,{byId,pos,site,period,credit}){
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
 text(place,78,126,'bold 52px');
 text(credit.join('    ·    '),54,182,'17px','#5f7164',1120);
 g.save();g.translate(1265,97);g.rotate(-.18);
 g.strokeStyle='#a64a32';g.lineWidth=2.5;g.textAlign='center';
 for(const r of [76,69]){g.beginPath();g.arc(0,0,r,0,Math.PI*2);g.stroke()}
 g.beginPath();g.moveTo(-53,-18);g.lineTo(53,-18);g.moveTo(-53,19);g.lineTo(53,19);g.stroke();
 text('S J Z C',0,-32,'bold 16px','#a64a32');
 text(new Date().toLocaleDateString('sv-SE'),0,7,'bold 19px','#a64a32',112);
 text('石院留念',0,45,'bold 16px','#a64a32');
 g.restore();g.restore();return c;
}
