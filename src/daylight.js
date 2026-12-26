import * as T from 'three';

// Four lighting studies, plus an optional shared twelve-minute cycle.
// Vectors use east, up, south. Only the cycle depends on device clock time.
const presets=[
 ['day','晴昼', [510,880,430],0,0, 0xffefd4,2.58,0xe4f3ff,0xb2c5b6,1.38,0xe4ede5,.00118],
 ['sunset','黄昏',[-950,197,230],1,.15,0xffab5e,3.16,0xf5e0f4,0xd69c80,1.10,0xffc7a2,.00162],
 ['night','星夜',[-420,630,-660],0,1,0xb0caff,.52,0x8eb5ef,0x536782,.82,0x152b4e,.00168],
 ['dawn','晨光',[900,303,-255],.67,.035,0xffcf9a,2.77,0xd5e6ff,0xe8c0a5,1.22,0xffe0c9,.00173]
].map(([id,label,dir,warm,dark,light,power,sky,ground,fill,fog,density])=>({
 id,label,dir:new T.Vector3(...dir).normalize(),warm,dark,
 light:new T.Color(light),power,sky:new T.Color(sky),ground:new T.Color(ground),fill,fog:new T.Color(fog),density
}));
const modes=[...presets,{id:'cycle',label:'流转'}];
const icons=[
 'M16 12a4 4 0 1 1-8 0 4 4 0 0 1 8 0M12 2v2m0 16v2M2 12h2m16 0h2M5 5l1.5 1.5M17.5 17.5L19 19M5 19l1.5-1.5M17.5 6.5L19 5',
 'M2 17h20M6 17a6 6 0 0 1 12 0M5 21h14M12 2v6m-3-3 3 3 3-3M3 9l2 2m14 0 2-2',
 'M20 14a8.6 8.6 0 0 1-10-10 9 9 0 1 0 10 10M18 3v6m-3-3h6',
 'M2 17h20M6 17a6 6 0 0 1 12 0M5 21h14M12 8V2M9 5l3-3 3 3M3 9l2 2m14 0 2-2',
 'M21 12a9 9 0 1 1-3-6.7M21 3v5h-5M12 7v5l4 2'
];
export function daylight({sun,hemi,sites,dark,direction,warm,onChange}){
 const fog=new T.FogExp2(0xe4ede5,.00118);
 const lightOffset=new T.Vector3(),lastDir=new T.Vector3();
 let index=0,slot=0,updated=-1,shadowTime=-1,night=false;
 function controls(){
  const next=modes[(index+1)%modes.length].label;
  for(const id of ['lightW','mode']){
   const button=document.getElementById(id);if(!button)continue;
   const label=modes[index].label;
   button.title='当前'+label+'，切换到'+next+'（H）';
   button.setAttribute('aria-label',button.title);
   button.innerHTML='<svg viewBox="0 0 24 24" aria-hidden="true"><path d="'+icons[index]+'"/></svg><span>'+label+'</span>';
  }
 }
 function update(force=false,now=Date.now()){
  if(!force&&(index!==4||Math.abs(now-updated)<120))return;
  updated=now;
  const phase=index===4?(now%720000)/180000:index;
  slot=Math.floor(phase);
  const f=T.MathUtils.smoothstep(phase-slot,.15,.95);
  const a=presets[slot],b=presets[(slot+1)%4];
  const mix=k=>T.MathUtils.lerp(a[k],b[k],f);
  dark.value=mix('dark');warm.value=mix('warm');
  direction.value.lerpVectors(a.dir,b.dir,f).normalize();
  lightOffset.copy(direction.value).multiplyScalar(1100);
  sun.color.lerpColors(a.light,b.light,f);sun.intensity=mix('power');
  hemi.color.lerpColors(a.sky,b.sky,f);
  hemi.groundColor.lerpColors(a.ground,b.ground,f);hemi.intensity=mix('fill');
  fog.color.lerpColors(a.fog,b.fog,f);fog.density=mix('density');
  for(const s of Object.values(sites)){
   const glow=s.getObjectByName('nightlights');
   if(glow){glow.visible=dark.value>.02;glow.material.opacity=dark.value}
  }
  night=dark.value>.54;
  document.body.classList.toggle('night',night);
  document.body.classList.toggle('evening',warm.value>.38&&!night);
  // Shadow maps are the most expensive part of a lighting change.
  const recast=force||(Math.abs(now-shadowTime)>1900&&lastDir.distanceTo(direction.value)>.005);
  if(recast){lastDir.copy(direction.value);shadowTime=now;sun.position.copy(sun.target.position).add(lightOffset)}
  onChange(night,recast);
 }
 function select(id){
  index=Math.max(0,modes.findIndex(m=>m.id===id));
  controls();update(true);return modes[index].label;
 }
 function cycle(){return select(modes[(index+1)%modes.length].id)}
 return {cycle,select,update,controls,fog,lightOffset,
  state:()=>({id:modes[index].id,label:modes[index].label,period:presets[slot].label,night,dark:dark.value,warm:warm.value})};
}
