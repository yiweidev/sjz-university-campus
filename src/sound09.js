import {insideShangde} from './places11.js';
// No decoding or network requests. All transients are scheduled on the audio clock.
export function sound09(){
 let ac,mix,noise,muted=false,steps=0,wheel=0,period='',last=0;
 try{muted=localStorage.getItem('sjz-silent')==='1'}catch{}
 function wake(){
  if(muted||!window.AudioContext)return;
  if(!ac){
   try{
    ac=new AudioContext();
    mix=ac.createGain();mix.gain.value=.33;mix.connect(ac.destination);
    noise=ac.createBuffer(1,ac.sampleRate,ac.sampleRate);
    const data=noise.getChannelData(0);
    for(let i=0;i<data.length;i++)data[i]=Math.random()*2-1;
   }catch{muted=true;return}
  }
  if(ac.state==='suspended')ac.resume().catch(()=>{});
 }
 window.addEventListener('pointerdown',wake,{passive:true});
 window.addEventListener('keydown',wake);
 function pulse(hz,amp,duration,at=0,type='sine',end=hz){
  if(muted||ac?.state!=='running'||document.hidden)return;
  const a=ac.currentTime+at,v=ac.createGain();
  const osc=type==='noise'?ac.createBufferSource():ac.createOscillator();
  const filter=type==='noise'?ac.createBiquadFilter():osc;
  if(type==='noise'){
   filter.type='bandpass';filter.Q.value=.76;osc.buffer=noise;osc.connect(filter);
  }else osc.type=type;
  filter.frequency.setValueAtTime(hz,a);filter.frequency.exponentialRampToValueAtTime(end,a+duration);
  v.gain.setValueAtTime(.0001,a);v.gain.exponentialRampToValueAtTime(amp,a+.006);
  v.gain.exponentialRampToValueAtTime(.0001,a+duration);
  filter.connect(v);v.connect(mix);osc.start(a);osc.stop(a+duration+.005);
  osc.onended=()=>{osc.disconnect();filter.disconnect();v.disconnect()};
 }
 function tone(key){
  if(key==='flight')pulse(2600,.19,.68,0,'noise',470);
  else if(key==='shutter'){pulse(2610,.38,.069,0,'noise');pulse(530,.29,.095,.087,'noise')}
  else if(key==='horn')for(const t of [0,.152]){pulse(466,.23,.194,t,'triangle');pulse(588,.151,.197,t,'triangle')}
  else if(key==='bell')for(const t of [0,.13]){pulse(1320,.14,.58,t);pulse(3132,.053,.41,t)}
  else if(key==='class'||key==='break'){
   (key==='class'?[659,523,587,392]:[392,587,659,523]).forEach((n,i)=>{pulse(n,.19,.94,i*.35);pulse(n*2.01,.043,.74,i*.35)});
  }else{pulse(587,.12,.23);pulse(880,.11,.32,.104)}
 }
 function tick(dt,s,pos,slot){
  if(!s.active)return;
  if(period&&slot!==period)tone(['晨光','晴昼'].includes(slot)?'class':'break');
  period=slot;
  if(muted||dt<=0||s.pilot||!s.grounded||s.speed<.21)return;
  if(s.riding){
   if(s.electric)return;
   wheel+=s.speed*dt;
   if(wheel>.96&&ac&&ac.currentTime-last>.064){
    wheel=0;last=ac.currentTime;pulse(3800,.075,.027,0,'noise');pulse(2750,.035,.021,.022,'noise');
   }
  }else{
   steps+=s.speed*dt;
   if(steps<(s.speed>2?.96:.73))return;
   steps=0;
   const tile=pos.y>1||insideShangde(pos)||pos.x< -106&&pos.x> -204&&pos.z< -141&&pos.z> -280;
   const grass=!tile&&pos.y<.052;
   pulse(grass?295:tile?980:690,.19,grass?.21:.14,0,'noise',142);
   pulse(tile?178:114,.088,.096,.021,'sine',65);
   if(tile)pulse(728,.045,.1,.093,'noise');
  }
 }
 return {tone,tick,get muted(){return muted},toggle(){
  muted=!muted;
  try{localStorage.setItem('sjz-silent',String(+muted))}catch{}
  if(!muted)wake();
  if(mix)mix.gain.setTargetAtTime(muted?0:.33,ac.currentTime,.01);
  if(!muted)tone('bell');
 }};
}
