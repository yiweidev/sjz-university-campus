import {stations} from './scooter09.js';
import {sound09} from './sound09.js';

const $=id=>document.getElementById(id);
const when=ms=>Math.floor(ms/60000)+':'+(ms%60000/1000).toFixed(1).padStart(4,'0');
const labels=['东门出发','已取到书','报告完成','冰饮冲线'];
const goals=['南图 · 搭梯取书','尚德楼 · 讲台开讲','出南门向右 · 买冰饮'];
export function play09(ctx){
 const sound=sound09(),places=stations(ctx);
 let racing=false,started=0,splits=[],best=null,relay=null,at=0,battery=100,electric=false,charging=false,left=0;
 let reading=0;
 $('toolsW').insertAdjacentHTML('afterbegin','<button id="play09" title="校园玩法（I）">玩法<kbd>I</kbd></button>');
 $('walkUI').insertAdjacentHTML('beforeend',`
 <div id="fleet09" hidden><button id="scan09"></button><button id="horn09" title="鸣笛或按车铃（Z）">鸣笛</button></div>
 <button id="timer09" hidden></button>
 <dialog id="playPanel" class="actionPanel">
   <header class="libHead"><strong>校园手册 <small>石院 · 1.3</small></strong><button id="playBack" aria-label="返回校园">×</button></header>
   <div class="pages09">
    <button id="pQuest"><strong>随身口袋 · 课间护照</strong><span>实景取景、楼层导览与课间任务　Q</span></button>
    <button id="pFold"><strong>折纸工坊　O</strong><span>按住 P 蓄力，J 跟拍，E 接力</span></button>
    <button id="pLens"><strong>摄影课　K</strong><span>查看取景课题，H 切换光线</span></button>
    <button id="pShot"><strong>即刻抓拍　X</strong><span>后座也能拍，作品留在南图</span></button>
    <button id="pScan"><strong>扫码骑小电驴　U</strong><span>店前、停车场 P 可借，B 归还</span></button>
    <button id="pMute"><strong></strong><span>踏步、车铃、风声与上下课铃</span></button>
   </div>
   <section id="run09"><h3>课间定向赛</h3>
     <p>东门领书单 → 南图取书 → 尚德楼讲台 → 出南门到好想来结账。途中可以骑车，传送会结束本轮。</p>
     <p id="splits09"></p><button class="main07" id="runToggle"></button>
   </section><p id="roomNote"></p>
 </dialog>
 <dialog id="scanPanel" class="actionPanel"><header class="libHead"><strong>校园骑行驿站</strong><button id="closeScan" aria-label="取消">×</button></header>
   <div class="scanMark"><i></i></div><p id="where09"></p>
   <button id="unlock09" class="main07">扫描站牌并解锁</button>
 </dialog>`);
 const panel=$('playPanel'),reader=$('scanPanel'),status=$('timer09'),fleet=$('fleet09');
 const tone=sound.tone;
 function refresh(){
   $('pMute').firstElementChild.textContent=sound.muted?'开启校园声音':'静音';
   $('runToggle').textContent=racing?'退出本轮计时':'回东门出发';
   $('splits09').textContent=splits.map((n,i)=>labels[i+1]+' '+when(n)).join('　');
   $('roomNote').textContent=[best?'房间最快　'+best[1]+' '+when(best[0]):'',relay?'最远接力　'+relay[2]+' '+relay[0]+' m · '+relay[1]+' 棒':''].filter(Boolean).join('　');
 }
 function menu(){
   if(panel.open){panel.close();return}
   ctx.pause();refresh();panel.showModal();
 }
 function scan(){
   if(ctx.passenger()){ctx.notify('请先从后座下车');return}
   if(!at){ctx.notify('前往好想来门前或按 T 点停车场 P，在站牌旁扫码');return}
   if(electric){ctx.notify('已在骑行中，按 B 归还');return}
   ctx.pause();
   $('where09').textContent=(at===2?'停车场 · 充电车棚':'好想来 · 沿街站')+'　电量 '+Math.ceil(battery)+'%';
   $('unlock09').disabled=battery<=0;
   reader.showModal();
 }
 function cancelRace(){
  if(!racing)return;
  racing=false;status.hidden=true;ctx.notify('已结束本轮计时');
 }
 function stage(step){
  const i=splits.length;
  if(!racing||step!==['book','talk','drink'][i])return;
  const ms=Math.round(performance.now()-started);
  splits.push(ms);ctx.send('split',[i+1]);
  ctx.notify(labels[i+1]+' · 本段 '+when(ms-(splits[i-1]||0))+'　总计 '+when(ms));
  if(i===2){racing=false;left=8;tone('break')}else tone('bell');
  refresh();
 }
 function horn(){tone(electric?'horn':'bell')}
 $('play09').onclick=status.onclick=menu;
 $('playBack').onclick=()=>panel.close();
 $('closeScan').onclick=()=>reader.close();
 $('unlock09').onclick=()=>{
  if(reading||!at)return;
  reader.classList.add('reading');$('unlock09').disabled=true;
  reading=setTimeout(()=>{
    reading=0;reader.close();
    if(at&&ctx.scan()){electric=true;tone('horn')}
  },480);
 };
 reader.onclose=()=>{clearTimeout(reading);reading=0;reader.classList.remove('reading')};
 $('scan09').onclick=()=>electric?horn():scan();$('horn09').onclick=horn;
 $('pMute').onclick=()=>{sound.toggle();refresh()};
 for(const [id,fn] of Object.entries({pFold:ctx.plan,pQuest:ctx.book,pLens:ctx.lesson,pShot:ctx.shoot,pScan:scan})){
   $(id).onclick=()=>{panel.close();fn()};
 }
 $('runToggle').onclick=()=>{
  panel.close();
  if(racing){cancelRace();return}
  if(ctx.start()===false)return;
  splits=[];started=performance.now();racing=true;left=0;ctx.send('split',[0]);tone('class');
  ctx.notify('计时开始 · 向西前往南图，按书单乘梯取书');
 };
 function event(type,data){
  if(type==='reset'){best=relay=null;cancelRace();return}
  if(type==='best'){best=data;ctx.notify('房间最快 · '+data[1]+'　'+when(data[0]))}
  if(type==='record'){relay=data;ctx.notify('接力纪录 · '+data[2]+'　'+data[1]+' 棒 / '+data[0]+' m')}
  if(panel.open)refresh();
 }
 let last='';
 function tick(dt,s){
  electric=s.electric;at=places.tick(s);
  if(electric&&s.speed>.15)battery=Math.max(0,battery-s.speed*dt/31);
  if(at===2&&s.speed<.65&&battery<100){
    battery=100;
    if(!charging){ctx.notify('停车场车棚 · 电量已充满');tone('bell')}
    charging=true;
  }else if(at!==2)charging=false;
  const info=electric?'电量 '+Math.ceil(battery)+'%'+(places.beam.intensity?' · 夜灯':''):at===2?'车棚扫码 U':'扫码骑行 U';
  fleet.hidden=!s.visible||!(at||s.riding);
  $('scan09').hidden=!electric&&!at;$('horn09').hidden=!s.riding;
  if(info!==last){$('scan09').textContent=info;last=info}
  const label=electric?'鸣笛 Z':'车铃 Z';
  if($('horn09').textContent!==label)$('horn09').textContent=label;
  sound.tick(dt,s,ctx.pos,ctx.light().period);
  left=Math.max(0,left-dt);status.hidden=!(racing||left);
  if(!status.hidden){
   const txt=racing?when(performance.now()-started)+'　'+goals[splits.length]:'完成　'+when(splits[2]);
   if(status.textContent!==txt)status.textContent=txt;
  }
 }
 return {stage,event,scan,tone,tick,horn,menu,cancelRace,hide(){places.beam.intensity=0;fleet.hidden=true},
   get empty(){return battery<=0},get open(){return panel.open||reader.open},
   state:()=>({racing,splits,best,relay,at,electric,battery,lamp:places.beam.intensity,muted:sound.muted})};
}
