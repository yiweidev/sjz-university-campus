"""A 45-second silent campus walk rendered in the actual 1.1 WebGL scene."""
from pathlib import Path
import sys
from campus_film07 import render

ROOT=Path(__file__).resolve().parents[1]
SHOTS=ROOT/'WalkV2/qa/film11'
MOVIE=ROOT/'dist'/'从校名石到晚灯-石院漫游-1.1.mp4'

PROGRAM="""()=>{
 const scenes=[
  ['s','晨','东门','从校名石到晚灯','dawn',[607,379,.17,571,377,5.1],[599,377,.17,571,377,3.7]],
  ['s','晨','中央步道','沿着花坛，向西','dawn',[465,383,.18,448,377,2.3],[460,385,.18,444,377,2.5]],
  ['s','昼','中心广场','水从石缝间升起','day',[365,371,.18,385,377,3.39],[366.8,376,.18,385,377,3.6]],
  ['s','昼','南校区图书馆','四段台阶，一道光','day',[325,383,.18,267,383,16.78],[316,383,.18,267,383,13.72]],
  ['s','昼','南图  ·  二楼','走过玻璃门','day',[275,383,5.3,262,383,7.68],[269.39,383,5.315,255,383,7.56]],
  ['s','昼','南图  ·  八楼北侧','书架间的石院文库','day',[228.96,356.9,32.3,224.38,358.33,33.98],[226.98,358.35,32.3,224.39,358.21,33.90]],
  ['s','昼','南图  ·  八楼南侧','壁画馆里的三幅山水','day',[247.27,404.16,32.3,254.45,408.14,34.2],[248.08,408.51,32.3,254.45,408.5,34.2]],
  ['s','昼','尚德楼','沿着弧形报告厅，找到红砖塔','day',[353,483,.18,294,474,11.1],[346,481,.18,293,484,10.42]],
  ['s','昼','学生公寓','回到宿舍楼下','day',[547,1018.4,.14,547,1008,4.37],[547,1012.12,.14,547,1006,2.82]],
  ['s','昼','林下庭院','绕过停车场，坐一会儿','day',[364,1027,.11,377,1031,2.4],[364,1032,.11,377,1031,2.51]],
  ['n','暮','北校区图书馆','赭色拱门与花树','sunset',[203.8,151.2,.15,211,184,7.76],[208,154.3,.15,211,184,7.4]],
  ['n','暮','北区综合教学楼','弧形楼前，天色渐晚','sunset',[217.45,267,.18,214,310,11.94],[214,273.06,.18,214,310,10.88]],
  ['n','暮','憩园','穿过长廊','sunset',[368,121,.26,388,121,2.74],[374.1,121,.26,388,121,2.28]],
  ['s','夜','学苑路','出南门右转，就到好想来','night',[403.7,1112.2,.16,391.74,1100,4.44],[399.05,1112.26,.16,391.4,1100.4,3.83]],
  ['s','夜','中心广场','晚灯亮了，明天见','night',[362.08,382,.16,383.69,377,4.03],[362.19,377.05,.16,383.69,377,4.46]]
 ];
 const s=document.getElementById('scene'),c=document.createElement('canvas'),w=c.width=1600,h=c.height=900;
 const g=c.getContext('2d',{alpha:false}),rate=72,pi=Math.PI;
 const serif='"STKaiti","KaiTi","Noto Serif SC",serif',sans='"Microsoft YaHei",sans-serif';
 const grad=g.createLinearGradient(0,533,0,h);
 grad.addColorStop(0,'rgba(7,23,27,0)');grad.addColorStop(1,'rgba(4,21,24,.89)');
 const band=g.createLinearGradient(0,0,0,160);
 band.addColorStop(0,'rgba(12,30,37,.43)');band.addColorStop(1,'rgba(8,21,22,0)');
 const ink='#fbf6e7',amber='#f6d099';
 function text(str,x,y,font,fill=ink,align='left'){
  g.fillStyle=fill;g.font=font;g.textAlign=align;g.fillText(str,x,y);
 }
 function frame(n){
  const i=Math.floor(n/rate),f=n%rate,t=f/(rate-1);
  const [site,period,siteLabel,title,light,start,end]=scenes[i],north=site==='n';
  if(!f){
   if(walk.state().site!==site)walk.gotoIndex(north?6:0);
   atlas.setLight(light);
  }
  const u=t-.62*Math.sin(t*2*pi)/(2*pi);
  const [x,z,y,tx,tz,ty]=start.map((v,j)=>v+(end[j]-v)*u);
  const yaw=Math.atan2(tx-x,z-tz),pitch=Math.atan2(y+1.53-ty,Math.hypot(tx-x,tz-z));
  walk.pose(x+(north?198.7:-400),y,z-(north?2130:600),yaw,pitch);
  walk.tick(1/60,n/24);
  atlas.time(n/24+6.12);
  g.drawImage(s,0,0,w,h);
  g.fillStyle=grad;g.fillRect(0,526,w,h-526);
  g.fillStyle=band;g.fillRect(0,0,w,160);
  g.fillStyle='#9d3931';g.fillRect(73,56,49,50);
  g.strokeStyle='#ffe7be';g.lineWidth=1.55;g.strokeRect(77,60,41,42);
  text(period,97,93,'bold 31px '+serif,ink,'center');
  text('石 院 漫 游',143,92,'bold 27px '+serif);
  text('1.1    /    双 校 区 实 机 影 像',1525,90,'500 18px '+sans,ink,'right');
  const fade=Math.min(1,.46+f/9,.5+(rate-1-f)/9);
  g.globalAlpha=fade;
  const slide=9*(1-Math.min(1,f/12))**2;
  text((north?'北校区':'南校区')+'     /     '+siteLabel,76,715+slide,'bold 25px '+sans,amber);
  text(title,72,807+slide,'bold 63px '+serif);
  g.globalAlpha=1;
  text(i===scenes.length-1?'qihangvip.cn':i===6?'展墙为原创山水示意':'校园非官方数字复原',1526,805,'21px '+sans,'#f8efdb','right');
  g.fillStyle='#e8e2cd53';g.fillRect(76,850,1450,2);
  g.fillStyle=amber;g.fillRect(76,849,1450*(n+1)/(rate*scenes.length),4);
  if(n<8||n>rate*scenes.length-11){
   const op=Math.max(0,1-Math.min(n,rate*scenes.length-1-n)/9);
   g.fillStyle='rgba(8,22,25,'+op+')';g.fillRect(0,0,w,h);
  }
  return c.toDataURL('image/jpeg',.956).split(',')[1];
 }
 return {frame,count:scenes.length,rate};
}"""

if __name__=='__main__':
    render('--preview' in sys.argv,samples=SHOTS,out=MOVIE,source=PROGRAM,keyframes=True)
