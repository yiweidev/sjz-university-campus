"""A silent walkthrough, captured from the web build, without external footage."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import base64, subprocess as sp, imageio_ffmpeg,sys
root=Path(__file__).resolve().parents[1]
samples=root/'qa'/'campus-film07'
samples.mkdir(parents=True,exist_ok=True)
out=root/'dist'/'下课铃响了-石院漫游-0.7.mp4'
ff=imageio_ffmpeg.get_ffmpeg_exe()
source="""()=>{

 const chapters=[
   ['石家庄学院','下课铃响了','第一站，中心广场',[565,380,.18,-34,-9],[561,379,.18,-38,-8]],
   ['尚学楼','走进机房','从玻璃门厅穿过走廊',[505.35,463,.18,177,3],[504.65,464,.18,183,6]],
   ['实训楼','陶泥在手心转起来','B 座的拉坯体验',[517,181,.18,-148,5],[516.58,181.7,.18,-161,9]],
   ['图书馆   /   2F','下一趟，去八楼','E  呼梯，开门后进入轿厢'],
   ['图书馆   /   2F → 8F','在上升的几秒里','选择 8F · 留意门上的楼层数字'],
   ['图书馆   /   8F','八楼到了','松开方向键，等门完全打开'],
   ['特色馆藏','在书架之间','从八楼出发去学苑路',[242,358.3,32.3,-62,6],[239.7,358.3,32.3,-75,5]],
   ['学苑路','南门旁的红色招牌','转过街角，好想来就在眼前',[414,1133,.18,22,-5],[418,1132,.18,36,-5]],
   ['好想来','还差一瓶冰饮','按 E 拿取，别忘了去收银台',[430,1117.8,.18,-6,4],[430,1114.9,.18,5,2]],
   ['课间护照','七站之后，校门集合','qihangvip.cn',[410.4,1136,.18,0,-6],[410.4,1132,.18,0,-4]]
 ];
 const s=document.getElementById('scene'),c=document.createElement('canvas'),w=c.width=1600,h=c.height=900;
 const g=c.getContext('2d',{alpha:false}),grad=g.createLinearGradient(0,555,0,h);
 grad.addColorStop(0,'#08282800');grad.addColorStop(1,'#041d20e3');
 const rate=48;
 // Advance the actual car through entry, travel and exit over three shots.
 return n=>{
  const i=Math.floor(n/rate),t=n%rate/(rate-1),[loc,text,sub,start,end]=chapters[i];
  const u=t-.54*Math.sin(t*2*Math.PI)/(2*Math.PI);
  if(start){const [x,z,y,a,p]=start.map((v,j)=>v+(end[j]-v)*u);
  walk.pose(x-400,y,z-600,a*Math.PI/180,p*Math.PI/180);
  }else{
   if(i===3&&n%rate===0){
    walk.pose(-165.62,5.3,-210.67,Math.PI,.015);walk.tick(.1);document.getElementById('callCar').click()
   }
   if(i===3&&n%rate===22)document.getElementById('callCar').click();
   if(i===4&&n%rate===0)document.querySelectorAll('#liftLevels button')[7].click()
   walk.tick(i===3 ? .10 : i===4 ? .15 : .06);
   if(i===4&&n%rate===25&&walk.lift().phase!=='moving')throw Error('Lift stalled');
   if(i===5&&n%rate===47&&walk.lift().at!==7)throw Error('Arrival failed');
  }
  atlas.time(n/24);
  g.fillStyle='#99cbe5';g.fillRect(0,0,w,h);g.drawImage(s,0,0,w,h);
  g.fillStyle=grad;g.fillRect(0,555,w,h-555);
  g.textAlign='left';g.fillStyle='#ffcf8d';g.fillRect(74,708,4,106);
  g.font='600 19px Arial, Microsoft YaHei';g.fillText(loc+'    /    '+sub,100,731);
  g.fillStyle='#fffdf4';g.font='bold 54px Microsoft YaHei';g.fillText(text,98,806);
  g.textAlign='right';g.fillStyle='#fffdf4';g.font='600 18px Arial';g.fillText('SJZC    /    0.7     '+String(i+1).padStart(2,'0')+'  —  10',1524,782);
  g.font='15px Arial';g.fillText('© OpenStreetMap contributors    ·    校园实机画面   /   依据照片近似复原',1524,814);
  g.fillStyle='#ffffff50';g.fillRect(74,853,1450,3);g.fillStyle='#ffcb87';g.fillRect(74,853,1450*(n+1)/(rate*chapters.length),3);
  return c.toDataURL('image/jpeg',.945).split(',')[1]
 };
}"""
preview='--preview' in sys.argv
with sync_playwright() as pw:
 b=pw.chromium.launch(channel='chrome',headless=True,args=['--use-angle=d3d11','--enable-gpu','--ignore-gpu-blocklist','--enable-unsafe-swiftshader'])
 p=b.new_page(viewport=dict(width=1600,height=900));p.context.set_offline(True)
 errors=[];p.on('pageerror',lambda e:errors.append(str(e)))
 p.goto((root/'dist'/'石院漫游-双人设试玩.html').as_uri()+'?capture=1&view=first')
 p.wait_for_function('window.sjReady===true',timeout=90000)
 p.keyboard.press('5');p.evaluate('atlas.freeze()')
 p.evaluate('window.campusShot=('+source+')()')
 if not preview:
  enc=sp.Popen([ff,'-v','error','-y','-f','image2pipe','-framerate','24','-c:v','mjpeg','-i','-','-c:v','libx264','-preset','veryfast','-crf','16','-pix_fmt','yuv420p','-movflags','+faststart','-an',str(out)],stdin=sp.PIPE)
 for j in range(10):
  for i in range(48):
   frame=base64.b64decode(p.evaluate('n=>window.campusShot(n)',j*48+i))
   if i in (0,25,47): (samples/f'lib{j}-{i}.jpg').write_bytes(frame)
   if not preview:enc.stdin.write(frame)
  print('shot',j+1,flush=True)
 if not preview:enc.stdin.close();assert not enc.wait()
 b.close();assert not errors,errors
