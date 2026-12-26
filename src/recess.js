import * as T from 'three';

const $=id=>document.getElementById(id);
const pi=Math.PI;
const trips=[
 ['尚知楼','光影小测',112,-273,0,112,-305],
 ['尚学楼','诗词接龙',112,-172,pi,112,-140],
 ['尚德楼','数字推理',229,-273,0,229,-302],
 ['实训楼','拉坯体验',121,-394,0,121,-417],
 ['南门','散步到学苑路',10.4,515,0,10.4,491.3],
 ['好想来','零食采购',-11.3,506.2,0,-11.3,500.1],
 ['图书馆','乘梯体验',-93,-217,-pi/2,-165.62,-210.4]
];
const questions=[
 ['黄昏时想拍下同学的剪影，应该把夕阳放在哪里？',['摄影师身后','同学身后','同学脚边'],1,'逆光时，亮背景会把人物轮廓衬托出来。'],
 ['“纸上得来终觉浅”，下一句是？',['绝知此事要躬行','春风又绿江南岸','一寸光阴一寸金'],0,'陆游在《冬夜读书示子聿》中写下这两句，鼓励儿子亲自实践。'],
 ['观察这串数字，每次都比上次多加 2。下一个数是多少？　2，6，12，20，…',['26','28','30'],2,'每次依次加 4、6、8、10，所以 20 后面是 30。']
];
const snacks=[['薯片',-11.95,494.6],['饼干',-10.65,492.2],['饮料',-11.3,490.55],['收银台',-6.4,498.2]];
const distance=(p,x,z)=>Math.hypot(p.x-x,p.z-z);
const shop=p=>p.x>-19.5&&p.x<-3.1&&p.z>=488.8&&p.z<500.85;
export const studySpace=p=>shop(p)||trips.slice(0,4).some(([,,x,z,yaw,,end])=>
 Math.abs(x-p.x)<12&&Math.abs(p.z-end)<14&&(yaw?p.z>=-153:p.z<end+12));
export function recess(site,pos,{pause,travel,notify}){
 const scores=new Set(),basket=new Set();
 const key='sjzc-recess-07';
 let current=-1,spot=-1,stopGame=()=>{},last='',goal=-1;
 try{for(const n of JSON.parse(localStorage.getItem(key)||'[]'))if(trips[n])scores.add(n)}catch{}
 $('travelTools').insertAdjacentHTML('beforeend','<button id="passport" title="课间护照与快速前往">护照<kbd>Q</kbd></button>');
 $('walkUI').insertAdjacentHTML('beforeend',`
 <button id="activity" class="contextAction" hidden></button>
 <div id="clue07" hidden></div>
 <dialog id="recess" class="actionPanel" aria-label="课间护照">
  <div class="libHead"><div><small id="recessCount"></small><h2 id="recessTitle"></h2></div>
   <button id="closeRecess" aria-label="关闭">×</button></div>
  <div id="recessBody"></div>
 </dialog>`);
 const modal=$('recess'),body=$('recessBody'),trigger=$('activity'),tip=$('clue07');
 const pin=new T.Group();site.add(pin);
 const hoop=new T.Mesh(new T.TorusGeometry(.17,.027,8,28),new T.MeshBasicMaterial({color:0xf8c66c}));
 const stone=new T.Mesh(new T.OctahedronGeometry(.092),new T.MeshBasicMaterial({color:0xf67737}));
 pin.add(hoop,stone);pin.visible=false;
 function stamp(n){
  goal=-1;
  if(scores.has(n))return false;
  scores.add(n);try{localStorage.setItem(key,JSON.stringify([...scores]))}catch{}
  notify('获得印章 · '+trips[n][0]+'　'+scores.size+' / 7');return true;
 }
 function dialog(title,html){
  stopGame();stopGame=()=>{};pause();
  $('recessTitle').textContent=title;
  $('recessCount').textContent='石院课间护照　/　'+scores.size+' 枚印章';
  body.innerHTML=html;
  if(!modal.open)modal.showModal();
 }
 function book(){
  dialog('下课铃响了',`<p>${scores.size===7?'七枚印章已集齐！你已解锁「石院漫游家」纪念章。':'选择一站到门口，跟随金色标记完成挑战。印章保存在这台设备上。'}</p><section id="tripList"></section>`);
  trips.forEach(([name,task,x,z,yaw],n)=>{
   const el=document.createElement('button');el.dataset.trip=n;
   el.innerHTML='<b>'+(scores.has(n)?'✓':'0'+(n+1))+'</b><span>'+name+'<small>'+task+'</small></span>';
   el.classList.toggle('earned',scores.has(n));
   el.onclick=()=>{modal.close();goal=n;travel(x,z,yaw,n);};
   $('tripList').appendChild(el);
  });
  if(scores.size===7)$('tripList').insertAdjacentHTML('beforeend','<div class="medal07">✦ 石院漫游家 ✦</div>');
 }
 function finish(n,detail){
  stamp(n);dialog(trips[n][0]+' · 已盖章','<p>'+detail+'</p><button class="main07" id="again07">查看课间护照</button>');
  $('again07').onclick=book;
 }
 function quiz(n){
  const [text,options,answer,detail]=questions[n];
  dialog(trips[n][1],'<p>'+text+'</p><div id="answers07"></div><p id="try07" role="status"></p>');
  options.forEach((label,i)=>{
   const b=document.createElement('button');b.textContent='ABC'[i]+'　'+label;
   b.onclick=()=>{if(i===answer)finish(n,detail);else{b.disabled=true;$('try07').textContent='再想一想，换个答案试试。'}};
   $('answers07').appendChild(b);
  });
 }
 function craft(){
  dialog('陶艺实训 · 拉坯',`<p id="craftNote">指针进入绿色范围时按下「收形」。依次稳住底座、器身和瓶口。</p>
    <div id="potBox"><svg viewBox="0 0 160 104" width="160" height="104" aria-label="陶坯"><ellipse cx="80" cy="95" rx="65" ry="6" fill="#d5bf9f"/><path id="pot" fill="#be623b"/><ellipse id="rim07" cx="80" cy="13" rx="32" ry="6" fill="#773b23" stroke="#e49963" stroke-width="4"/></svg></div>
    <div id="band07"><i></i><b></b></div><button class="main07" id="shape07">收形 · 底座　1 / 3</button>`);
  let level=0,value=.01,raf;
  const hit=$('shape07'),needle=$('band07').lastChild,zone=$('band07').firstChild;
  const centres=[.35,.7,.48];
  const loop=now=>{
   value=.5+.48*Math.sin(now*.0026);
   needle.style.left=(value*100)+'%';
   const neck=level===2?14+value*24:38,body=level===1?28+value*36:level?54:38,foot=level?31:19+value*30;
   $('pot').setAttribute('d',`M${80-neck} 13 C${80-neck+6} 46 ${80-body-19} 48 ${80-foot} 93 Q80 101 ${80+foot} 93 C${80+body+19} 48 ${80+neck-6} 46 ${80+neck} 13 Z`);
   $('rim07').setAttribute('rx',neck);raf=requestAnimationFrame(loop);
  };
  function shiftTarget(){zone.style.left=((centres[level]-.14)*100)+'%'}
  shiftTarget();loop(performance.now());stopGame=()=>cancelAnimationFrame(raf);
  hit.onclick=()=>{
   if(Math.abs(value-centres[level])>.14){$('craftNote').textContent='力度差一点。等指针进入绿色区域，再试一次。';return}
   if(++level===3){finish(3,'底座、器身和瓶口都成形了。你的第一件校园陶器完成！');return}
   shiftTarget();
   $('craftNote').textContent='成形成功！下一步继续在绿色范围内按下。';
   hit.textContent='收形 · '+(level===1?'器身　2':'瓶口　3')+' / 3';
  };
 }
 function act(){
  if(trigger.hidden||modal.open)return false;
  if(current<3)quiz(current);
  else if(current===3)craft();
  else if(current===4){finish(4,'从校内走出南门向右转，在西侧红砖公寓楼下找好想来的红色转角招牌。')}
  else if(current===5){
    if(spot===3){
     if(basket.size<3)notify('还差 '+(3-basket.size)+' 件。先找到清单里的三种零食。');
     else{basket.clear();finish(5,'薯片、饼干、饮料都买齐了。虚拟购物完成，没有实际扣款。')}
    }else if(spot>=0){basket.add(spot);notify('已拿取'+snacks[spot][0]+'　'+basket.size+' / 3')}
  }
  return true;
 }
 $('passport').onclick=book;$('closeRecess').onclick=()=>modal.close();
 modal.onclose=()=>{stopGame();$('passport').blur()};
 function update(visible,t){
  current=spot=-1;pin.visible=false;let note='';
  if(visible&&pos.y<2){
   let tx,tz;
   for(let i=0;i<5;i++){
    const [,,,,,x,z]=trips[i],d=distance(pos,x,z);
    if(d<22){tx=x;tz=z}
    if(d<3.1)current=i;
   }
   if(shop(pos)){
     const remaining=snacks.findIndex((s,i)=>!basket.has(i));
     [,tx,tz]=snacks[remaining];
     note=snacks.slice(0,3).map(([s],i)=>(basket.has(i)?'✓ ':'○ ')+s).join('　');
     note+=remaining===3?'　去收银台':'　'+basket.size+'/3';
     let best=2.23;
     snacks.forEach(([,x,z],i)=>{
       const d=distance(pos,x,z);if(d<best&&!basket.has(i)){best=d;spot=i;current=5}
     });
   }else if(goal>=0&&goal<6){
    const [name,,,,,x,z]=trips[goal];const d=distance(pos,x,z);
    if(d<65)note=name+' · '+(goal===5?'走进店内':goal===4?'走到校门下':'走进楼内')+'　'+Math.round(d)+' m';
   }
   if(tx!=null){
    pin.visible=true;pin.position.set(tx,1.63+.10*Math.sin(t*2.8),tz);
    hoop.rotation.y=t*1.3;stone.rotation.y=t*2;
   }
  }
  if(visible&&goal===6&&distance(pos,-126,-217)<48){
   note='图书馆 · 穿过门厅，在中庭左侧按 E 呼梯';
   if(pos.x<-138&&pos.y>4)note='乘客电梯　'+Math.round(distance(pos,-165.62,-210.4))+' m　·　按 E 呼梯';
  }
  tip.hidden=!note;if(note&&tip.textContent!==note)tip.textContent=note;
  trigger.hidden=current<0||!visible;
  if(trigger.hidden)return;
  const label=current===5?(spot===3?'模拟结账':'拿取'+snacks[spot][0]):trips[current][1];
  if(last!==label){last=label;trigger.innerHTML=label+' <kbd>E</kbd>'}
 }
 return {update,act,book,ride(){stamp(6)},get open(){return modal.open},state:()=>({current,spot,basket:[...basket],scores:[...scores]})};
}
