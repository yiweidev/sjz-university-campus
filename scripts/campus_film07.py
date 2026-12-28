"""0.9 silent campus film, rendered locally using the offline game, 24 fps."""
from pathlib import Path
import base64
import subprocess as sp
import sys
import imageio_ffmpeg
from playwright.sync_api import sync_playwright

root = Path(__file__).resolve().parents[1]
samples = root/'WalkV2'/'qa'/'film09'
out = root/'dist'/'下课铃响了-石院漫游-0.9.mp4'
source = """()=>{
 // [location, title, caption, light, [east, south, floor, yaw, pitch], end].
 // Drone shots specify the camera height in place of the walking surface.
 const chapters=[
   ['东门','下课铃响了','挥挥手，今天一起逛石院','dawn',[674.25,381.5,.18,-3,2],[674.18,380.66,.18,-4,5]],
   ['中心广场','从晨光里出发','抬头看，天光穿过圆形屋顶天窗','dawn',[565,380,.18,-34,-9],[561,379,.18,-38,-8]],
   ['尚学楼','走进机房','从玻璃门厅穿过走廊','day',[505.35,463,.18,177,3],[504.65,464,.18,183,6]],
   ['实训楼','陶泥在手心转起来','B 座的拉坯体验','day',[517,181,.18,-148,5],[516.58,181.7,.18,-161,9]],
   ['图书馆','拾级而上','穿过中央玻璃门，来到二楼','day',[315,383,.15,-89,-14],[310,383,.15,-91,-15]],
   ['图书馆   /   2F','下一趟，去八楼','按 E 呼梯，开门后进入轿厢','day',null,null,'enter'],
   ['图书馆   /   2F → 8F','在上升的几秒里','选择 8F · 留意门上的楼层数字','day',null,null,'ride'],
   ['图书馆   /   8F','八楼到了','等门完全打开，走进中庭','day',null,null,'exit'],
   ['特色馆藏','在书架之间','沿着书脊，找一本想读的书','day',[242,358.3,32.3,-62,6],[239.7,358.3,32.3,-75,5]],
   ['生活区','从空中看停车场','七列车位之间，留出四条通道','day',[343,990,19,46,34],[348,986,14,51,30],'aerial'],
   ['生活区','你住在哪一间？','推开宿舍楼的门，走进我们的六人间','day',[547,1017.4,.14,0,-27],[547,1013.2,.12,0,-16]],
   ['学生公寓','走廊尽头的风','六层楼梯相连，房型按公开资料推定','day',[547.9,1002,.18,-90,0],[544,1002,.18,-89,0]],
   ['六人间','窗边留了一个位置','书桌、上下铺和楼下的梧桐','day',[542.43,1003.55,.17,178,4],[542.4,1006.45,.17,193,8]],
   ['七人间','开灯，等室友回来','抬头看，能望见对面楼的窗','night',[551.57,1000.52,6.63,0,2],[551.57,997.3,6.63,14,7]],
   ['停车场','沿着地上的箭头','穿过停车场，去南门逛一逛','day',[350.8,954,1.53,48,9],[350.8,950.9,1.48,58,7],'aerial'],
   ['南门','两栋红楼之间','西侧是门岗，东侧是校名墙','sunset',[409.2,1106,.13,5,-8],[410.1,1098.6,.13,9,-8]],
   ['学苑路','车篮旁的晚风','沿西边的人行道慢慢走','sunset',[399.4,1107.2,.14,-49,8],[397.6,1107.4,.14,-43,6]],
   ['沿街公寓','转角的红色招牌','出南门右转，好想来就在一楼','sunset',[401,1112,.13,-44,-11],[396.4,1111.9,.13,-32,-10]],
   ['好想来','还差一瓶冰饮','按 E 拿取，别忘了去收银台','night',[388.7,1098.8,.18,-6,4],[388.7,1095.9,.18,5,2]],
   ['南门','夜色里，校门见','qihangvip.cn','night',[414,1113,5.3,-22,6],[411,1119,9.2,-14,9],'aerial']
 ];
 const s=document.getElementById('scene'),c=document.createElement('canvas'),w=c.width=1600,h=c.height=900;
 const g=c.getContext('2d',{alpha:false}),grad=g.createLinearGradient(0,555,0,h);
 grad.addColorStop(0,'#08282800');grad.addColorStop(1,'#041d20e3');
 const rate=48,rad=Math.PI/180;
 let clock=0;
 function tick(dt){
   walk.tick(dt,clock);
   clock+=Math.round(dt*60)/60;
 }
 function frame(n){
  const i=Math.floor(n/rate),f=n%rate,t=f/(rate-1);
  const [loc,text,sub,light,start,end,type]=chapters[i];
  if(!f&&atlas.light().id!==light)atlas.setLight(light);
  const u=t-.54*Math.sin(t*2*Math.PI)/(2*Math.PI);
  if(start){
   const [x,z,y,a,p]=start.map((v,j)=>v+(end[j]-v)*u);
   if(type==='aerial'){
    if(!f)walk.pose(x-400,.15,z-600,a*rad,p*rad);
    const v=20*Math.cos(p*rad);
    atlas.setPose([x-400,y,z-600],[x-400+v*Math.sin(a*rad),y-20*Math.sin(p*rad),z-600-v*Math.cos(a*rad)]);
   }else{
    walk.pose(x-400,y,z-600,a*rad,p*rad);
    // Let the student see us, then advance by one video frame after pose resets.
    if(n===0)walk.tick(1.4);
    else walk.tick(1/60,1/24);
    if(n===25&&!walk.people().some(p=>p.wave))throw Error('Missed greeting');
   }
  }else{
   // Advance the real elevator state machine, compressing the travel time.
   if(type==='enter'&&!f){
    walk.pose(-165.62,5.3,-210.67,Math.PI,.015);tick(.1);
    document.getElementById('callCar').click();
   }
   if(type==='enter'&&f===22)document.getElementById('callCar').click();
   if(type==='ride'&&!f)document.querySelectorAll('#liftLevels button')[7].click();
   tick(type==='enter' ? .10 : type==='ride' ? .15 : .06);
   if(type==='ride'&&f===25&&walk.lift().phase!=='moving')throw Error('Lift stalled');
   if(type==='exit'&&f===47&&walk.lift().at!==7)throw Error('Arrival failed');
  }
  atlas.time(n/24);
  if(text==='两栋红楼之间'&&f===47&&atlas.gate()<.5)throw Error('South gate did not open');
  g.fillStyle='#99cbe5';g.fillRect(0,0,w,h);g.drawImage(s,0,0,w,h);
  g.fillStyle=grad;g.fillRect(0,555,w,h-555);
  g.textAlign='left';g.fillStyle='#ffcf8d';g.fillRect(74,708,4,106);
  g.font='600 22px Arial, Microsoft YaHei';g.fillText(loc+'    /    '+sub,100,731);
  g.fillStyle='#fffdf4';g.font='bold 54px Microsoft YaHei';g.fillText(text,98,806);
  g.textAlign='right';g.fillStyle='#fffdf4';
  g.font='600 18px Arial, Microsoft YaHei';
  g.fillText(atlas.light().period+'    /    SJZC    /    0.9     '+String(i+1).padStart(2,'0')+'  —  '+chapters.length,1524,753);
  g.font='15px Arial, Microsoft YaHei';
  g.fillText('© OpenStreetMap contributors    ·    校园实机画面   /   依据照片近似复原',1524,783);
  g.fillText('角色改编   /   Girl 5 & Boy 7    ·    Reddit Rabbit    ·    CC BY 4.0',1524,813);
  g.fillStyle='#ffffff50';g.fillRect(74,853,1450,3);g.fillStyle='#ffcb87';g.fillRect(74,853,1450*(n+1)/(rate*chapters.length),3);
  return c.toDataURL('image/jpeg',.945).split(',')[1]
 }
 return {frame,count:chapters.length,rate};
}"""


def render(preview=False, *, samples=samples, out=out, source=source, keyframes=False):
    samples.mkdir(parents=True,exist_ok=True)
    source_page=root/'dist'/'石院漫游-双人设试玩.html'
    tmp=samples/'candidate.mp4'
    ff=imageio_ffmpeg.get_ffmpeg_exe()
    with sync_playwright() as pw:
        b=pw.chromium.launch(channel='chrome',headless=True,args=[
            '--use-angle=d3d11','--enable-gpu','--ignore-gpu-blocklist','--enable-unsafe-swiftshader'])
        p=b.new_page(viewport=dict(width=1600,height=900))
        p.context.set_offline(True)
        errors=[]
        p.on('pageerror',lambda e:errors.append(str(e)))
        p.on('console',lambda m:errors.append(m.text[:500]) if m.type=='error' else None)
        p.goto(source_page.as_uri()+'?capture=1&view=first',timeout=90000)
        p.wait_for_function('window.sjReady===true',timeout=90000)
        p.evaluate('atlas.freeze()')
        p.evaluate('window.campusFilm=('+source+')()')
        count,rate=p.evaluate('[campusFilm.count,campusFilm.rate]')
        enc=None
        if not preview:
            enc=sp.Popen([ff,'-v','error','-y','-f','image2pipe','-framerate','24',
                          '-c:v','mjpeg','-i','-','-c:v','libx264','-preset','veryfast',
                          '-crf','16','-pix_fmt','yuv420p','-movflags','+faststart','-an',
                          str(tmp)],stdin=sp.PIPE)
        try:
            for j in range(count):
                for i in ([0,25,rate-1] if preview and keyframes else range(rate)):
                    frame=base64.b64decode(p.evaluate('n=>campusFilm.frame(n)',j*rate+i))
                    if i in (0,25,rate-1):
                        (samples/f'shot{j:02d}-{i}.jpg').write_bytes(frame)
                    if enc:enc.stdin.write(frame)
                if errors:raise RuntimeError(errors[:2])
                print(f'shot {j+1}/{count}',flush=True)
        finally:
            b.close()
            if enc:
                enc.stdin.close()
                if enc.wait():raise RuntimeError('Video encoding failed')
    if not preview:
        frames,duration=imageio_ffmpeg.count_frames_and_secs(str(tmp))
        if frames!=rate*count or abs(duration-frames/24)>.04:
            raise RuntimeError(f'Unexpected duration or frames: {duration}, {frames}')
        tmp.replace(out)
        print(out,frames,duration,flush=True)


if __name__=='__main__':
    render('--preview' in sys.argv)
