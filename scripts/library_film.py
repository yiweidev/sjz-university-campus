"""A silent walkthrough, captured from the web build, without external footage."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import base64, subprocess as sp, imageio_ffmpeg,sys
root=Path(__file__).resolve().parents[1]
samples=root/'qa'/'library-film'
samples.mkdir(parents=True,exist_ok=True)
out=root/'dist'/'拾级而上-石家庄学院图书馆-0.6.mp4'
ff=imageio_ffmpeg.get_ffmpeg_exe()
source="""()=>{
 const chapters=[
   ['东广场','拾级而上','石家庄学院图书馆',[324,387,.18,-86,-18],[318,382,.19,-91,-19]],
   ['室外','四段石阶','从广场走向二层',[302,400,.18,-55,-9],[299,394,.18,-64,-9]],
   ['2F','中央玻璃门','穿过入口与闸机',[275,383,5.3,-90,2],[266.5,383,5.3,-90,0]],
   ['2F','总服务台','咨询与自助借还',[260,381,5.3,-59,3],[258,377.8,5.3,-74,2]],
   ['1F','公共文化空间','展览与活动座席',[243.2,351.8,.18,-57,4],[240,350.1,.18,-53,3]],
   ['2F','回转楼梯','从中庭北侧上楼',[238.4,374.9,5.3,-85,-4],[236.1,373.4,5.3,-90,-14]],
   ['3F','社会科学阅览区','沿编号寻找书架',[242.5,364.16,9.8,-62,6],[240.9,364.16,9.8,-84,5]],
   ['4F','书架之间','书脊与索书标签',[238.94,358.3,14.3,-54,11],[235.1,358.3,14.3,-61,5]],
   ['5F','窗边的座位','自然科学阅览区',[254.6,351.3,18.8,-139,10],[253.6,352.5,18.8,-141,8]],
   ['6F','阅享空间','西侧独立阅读位',[225,383,23.3,-79,4],[221.1,383,23.3,-99,4]],
   ['7F','连廊一隅','从七层看中庭',[236.55,381,27.8,-117,17],[235.55,383.7,27.8,-102,29]],
   ['8F','特色馆藏','古籍与地方文献',[242,358.3,32.3,-62,6],[239.7,358.3,32.3,-75,5]],
   ['中庭','仰望天光','qihangvip.cn',[232.2,382.2,5.3,-103,-46],[230.4,384,5.3,-137,-72]]
 ];
 const s=document.getElementById('scene'),c=document.createElement('canvas'),w=c.width=1600,h=c.height=900;
 const g=c.getContext('2d',{alpha:false}),grad=g.createLinearGradient(0,555,0,h);
 grad.addColorStop(0,'#08282800');grad.addColorStop(1,'#041d20e3');
 const rate=48;
 return n=>{
  const i=Math.floor(n/rate),t=n%rate/(rate-1),[loc,text,sub,start,end]=chapters[i];
  const u=t-.54*Math.sin(t*2*Math.PI)/(2*Math.PI);
  const [x,z,y,a,p]=start.map((v,j)=>v+(end[j]-v)*u);
  walk.pose(x-400,y,z-600,a*Math.PI/180,p*Math.PI/180);
  atlas.time(n/24);
  g.fillStyle='#99cbe5';g.fillRect(0,0,w,h);g.drawImage(s,0,0,w,h);
  g.fillStyle=grad;g.fillRect(0,555,w,h-555);
  g.textAlign='left';g.fillStyle='#ffcf8d';g.fillRect(74,708,4,106);
  g.font='600 19px Arial, Microsoft YaHei';g.fillText(loc+'    /    '+sub,100,731);
  g.fillStyle='#fffdf4';g.font='bold 54px Microsoft YaHei';g.fillText(text,98,806);
  g.textAlign='right';g.fillStyle='#fffdf4';g.font='600 18px Arial';g.fillText('SJZC    /    LIBRARY     '+String(i+1).padStart(2,'0')+'  —  13',1524,782);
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
 p.wait_for_function('window.sjReady===true')
 p.keyboard.press('5');p.evaluate('atlas.freeze()')
 p.evaluate('window.libraryShot=('+source+')()')
 if not preview:
  enc=sp.Popen([ff,'-v','error','-y','-f','image2pipe','-framerate','24','-c:v','mjpeg','-i','-','-c:v','libx264','-preset','veryfast','-crf','16','-pix_fmt','yuv420p','-movflags','+faststart','-an',str(out)],stdin=sp.PIPE)
 for j in range(13):
  for i in ([0,25,47] if preview else range(48)):
   frame=base64.b64decode(p.evaluate('n=>window.libraryShot(n)',j*48+i))
   if i in (0,25,47): (samples/f'lib{j}-{i}.jpg').write_bytes(frame)
   if not preview:enc.stdin.write(frame)
  print('shot',j+1,flush=True)
 if not preview:enc.stdin.close();assert not enc.wait()
 b.close();assert not errors,errors
