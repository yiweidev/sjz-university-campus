import girl from './portraits/girl.jpg';
import boy from './portraits/boy.jpg';

const $=id=>document.getElementById(id);
export function welcome(api,settings){
 const hud=$('walkUI');
 const offline=location.protocol==='file:'||location.hostname.endsWith('.github.io');
 hud.insertAdjacentHTML('beforeend',`
 <div id="travelTools" class="dark">
  <button id="tele" title="地图传送（T）"><svg viewBox="0 0 24 24"><path d="M3 6l6-3 6 3 6-3v15l-6 3-6-3-6 3zm6-3v15m6-12v15"/></svg>传送<kbd>T</kbd></button>
  <button id="wide" title="广角与标准视角（G）">广角<kbd>G</kbd></button>
  <button id="quality" title="切换画质">清晰</button>
 </div>
 <button id="seatOffer" hidden></button>
 <dialog id="arrival" aria-label="出发前选择角色">
  <form id="signIn">
   <div class="airline"><span>SHIJIAZHUANG UNIVERSITY</span><span class="motto-tag">厚德博学 · 崇实求新</span></div>
   <div class="welcomeHead">
    <i class="emblem-badge arrival-emblem" role="img" aria-label="石家庄学院校徽"></i>
    <div class="welcomeCopy">
     <h1>你好，石院</h1>
     <p>${offline?'单人漫游 · 从南校区东门出发。':'在南校区东门集合。入校后点「大厅」创建或加入好友房。'}</p>
    </div>
   </div>
   <div id="landHint">横屏游玩 · 进入后请将手机横放</div>
   <div class="students">
     <button type="button" data-student="0"><img alt="" src="${girl}"><span>女生 <b>✓</b></span></button>
     <button type="button" data-student="1"><img alt="" src="${boy}"><span>男生 <b>✓</b></span></button>
   </div>
   <label for="nickname">你的名字 <small>${offline?'保存在此设备上':'公共校园中其他人可见'}</small></label>
   <input type="text" id="nickname" required maxlength="12" placeholder="请输入昵称，最多 12 个字" autocomplete="off" spellcheck="false">
   <div class="lens"><label><input id="eyes" type="checkbox"> 第一人称出发</label><span>途中按 V 随时切换</span></div>
   <button id="beginTrip" type="submit">进入校园 <span>↗</span></button>
  </form>
 </dialog>
 <dialog id="warp" aria-label="地图传送">
  <div class="whead"><strong>想去哪里？</strong><button id="cancelWarp">关闭 ×</button></div>
  <div class="campusTabs"><button id="wSouth">南校区</button><button id="wNorth">北校区</button><button id="goActivities">新地点</button><button id="goLibrary">图书馆</button><button id="goSouthGate">南门</button><button id="homeW">东门 R</button><button id="closeWarpMobile">关闭 ×</button></div>
  <div id="warpMap"><canvas id="birdMap" aria-label="点击地图任意空地"></canvas><div id="warpPins"></div></div>
  <p id="warpInfo">点击路面或草地传送，楼宇附近会寻找最近的空地。</p>
 </dialog>`);
 const intro=$('arrival'),travel=$('warp'),input=$('nickname'),map=$('birdMap'),g=map.getContext('2d');
 let index=settings.index,side='s',bounds,done=api.capture;
 function pick(i){index=i;for(const el of document.querySelectorAll('[data-student]'))el.setAttribute('aria-pressed',String(+el.dataset.student===i))}
 for(const el of document.querySelectorAll('[data-student]'))el.onclick=()=>pick(+el.dataset.student);
 pick(index);input.value=settings.name;$('eyes').checked=settings.first;
 intro.oncancel=e=>e.preventDefault();
 input.oninput=()=>input.setCustomValidity('');
 $('signIn').onsubmit=e=>{
  e.preventDefault();
  const name=input.value.trim();
  if(!/^[\p{L}\p{N} _·.\-]{1,12}$/u.test(name)){
    input.setCustomValidity('请使用汉字、字母、数字或常用连接符。');input.reportValidity();return;
  }
  if(matchMedia('(pointer:coarse)').matches){
   // These permissions must be requested synchronously from a user gesture.
   const el=document.documentElement;
   const request=el.requestFullscreen?.({navigationUI:'hide'});
   Promise.resolve(request).then(()=>screen.orientation?.lock?.('landscape')).catch(()=>{});
  }
  done=true;input.blur();intro.close();settings.start(name,index,$('eyes').checked);
 };
 function paint(s){
   side=s;
   const south=side==='s';
   const [x,z,w,h]=bounds=south?[-4,-12,782,1190]:[539,-1839,650,592];
   $('wSouth').classList.toggle('picked',south);$('wNorth').classList.toggle('picked',!south);
   const view=api.overhead(side,x,z,w,h);
   map.width=view.width;map.height=view.height;
   g.fillStyle='#dcece2';g.fillRect(0,0,map.width,map.height);g.drawImage(view,0,0);
   const px=a=>.5+(a-x)/w,pz=a=>.5+(a-z)/h;
   $('warpPins').replaceChildren();
   if(south){
     const el=document.createElement('button');el.textContent='南门';el.className='south-pin';
     el.style.left=100*px(10.4)+'%';el.style.top=100*pz(491.3)+'%';
     el.onclick=()=>{travel.close();settings.southGate()};$('warpPins').append(el);
     const park=document.createElement('button');
     park.textContent='P';park.className='south-pin';park.title=park.ariaLabel='生活区停车场';
     Object.assign(park.style,{left:100*px(-32.9)+'%',top:100*pz(363)+'%',background:'#205890',width:'23px',height:'19px'});
     park.onclick=()=>{travel.close();settings.parking()};$('warpPins').append(park);
   }
   settings.stops.filter(p=>p.site===side).forEach((p,i)=>{
     const b=document.createElement('button');b.textContent=String(i+1);b.title=p.name;b.ariaLabel=p.name;
     b.style.left=100*px(p.x)+'%';b.style.top=100*pz(p.z)+'%';
     b.onclick=()=>{travel.close();settings.jump(p)};$('warpPins').append(b);
   });
   if(api.site()===side){
    g.fillStyle='#ff7035';g.strokeStyle='#fff';g.lineWidth=5;
    g.beginPath();g.arc(px(settings.pos.x)*map.width,pz(settings.pos.z)*map.height,14,0,Math.PI*2);g.fill();g.stroke();
   }
   $('warpInfo').textContent='点选空地传送，也可以点击数字前往地标。';
 }
 map.onclick=e=>{
   const box=map.getBoundingClientRect(),[x,z,w,h]=bounds;
   const ok=settings.warp(side,x+((e.clientX-box.left)/box.width-.5)*w,z+((e.clientY-box.top)/box.height-.5)*h);
   if(ok)travel.close();else $('warpInfo').textContent='附近没有可落脚的地面，请选校园内的道路或草坪。';
 };
 $('wSouth').onclick=()=>paint('s');$('wNorth').onclick=()=>paint('n');
 $('goActivities').onclick=()=>{travel.close();settings.tasks()};
 $('goLibrary').onclick=()=>{travel.close();settings.jump(settings.stops.find(p=>p.id==='s_lib'))};
 $('goSouthGate').onclick=()=>{travel.close();settings.southGate()};
 $('closeWarpMobile').onclick=$('cancelWarp').onclick=()=>travel.close();
 $('homeW').onclick=()=>{travel.close();settings.home()};
 $('tele').onclick=()=>{settings.reset();travel.showModal();paint(api.site())};
 $('wide').onclick=()=>{$('wide').innerHTML=(settings.toggleWide()?'标准':'广角')+'<kbd>G</kbd>'};
 $('quality').onclick=()=>{$('quality').textContent=api.changeQuality()};
 $('seatOffer').onclick=()=>settings.interact();
 return {show(){if(!done&&!intro.open){intro.showModal();if(!matchMedia('(pointer:coarse)').matches)input.focus({preventScroll:true})}},
    get open(){return intro.open||travel.open},
    prompt(msg){const b=$('seatOffer');b.hidden=!msg;if(msg&&b.textContent!==msg+'  ·  F')b.textContent=msg+'  ·  F'}};
}
