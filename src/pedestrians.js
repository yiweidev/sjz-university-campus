import * as T from 'three';
import {createAvatar} from './avatar.js';
import {hasSelected} from './selected.js';

// Walkable strips sampled against the gameplay capsule, in world metres.
// [x,z,dx,dz,metres/second,student,phase]. Keep thresholds clear for players.
const paths=[
 [274,-239,0,32,1.28,0,.43],[270,-240,0,34,1.53,1,1.47],
 [164,-244,0,40,1.35,1,.28],[154,-242,0,39,1.24,0,1.64],
 [94,-267,36,0,1.45,0,.39],[95,-259,34,0,1.28,1,1.13],
 [93,-179,38,0,1.33,1,1.4],[92,-189,37,0,1.56,0,.7],
 [26,-224,40,0,1.2,0,.65],[25,-228,39,0,1.56,1,1.25],
 [-99,-236,0,38,1.46,0,.56],[-103,-236,0,38,1.26,1,1.26],
 [13,523,35,0,1.35,0,.64],[9,497,0,20,1.45,1,1.39],
 [8,350,0,40,1.3,0,.3],[-97,201,0,38,2.98,1,1.12],
 [212,-266,36,0,1.44,0,.66],[103,-399,36,0,1.22,1,.25],
 [0,-19,0,38,1.26,0,.42],[0,175,0,40,1.6,1,1.61],
 [391,-2044,32,0,1.33,1,.28],[388,-2040,36,0,1.47,0,1.56],
 [392,-1966,36,0,1.23,0,.5],[396,-1854,36,0,1.46,1,1.27],
 [396,-1846,36,0,1.33,0,.75],[397,-1684,36,0,1.29,1,.39],
 [618,-1829,0,38,2.8,0,1.75]
];
const ease=(n,a,b)=>T.MathUtils.smoothstep(n,a,b);
const angle=d=>Math.atan2(Math.sin(d),Math.cos(d));
const V=T.Vector3;
const up=new V(0,1,0);
const waveAxis=new V(),from=new V(),to=new V(),basis=new T.Quaternion(),turn=new T.Quaternion();
function aim(bone,child,target,weight){
  bone.getWorldPosition(from);child.getWorldPosition(to);
  from.subVectors(to,from).normalize();
  bone.parent.getWorldQuaternion(basis);
  turn.setFromUnitVectors(from,target.normalize()).multiply(basis).multiply(bone.quaternion);
  turn.premultiply(basis.invert());
  bone.quaternion.slerp(turn,weight);
}
function wave(actor,n){
  const {upperarmr,forearmr,handr}=actor.bones;
  if(!upperarmr||!forearmr||!handr)return;
  const weight=ease(n,0,.26)*(1-ease(n,.7,1)),yaw=actor.root.rotation.y;
  aim(upperarmr,forearmr,waveAxis.set(.83,-.32,-.53).applyAxisAngle(up,yaw),weight);
  aim(forearmr,handr,waveAxis.set(.32*Math.sin(n*5*Math.PI),1,-.22).applyAxisAngle(up,yaw),weight);
}
function createWalker(parent){
  const obj=createAvatar(),root=obj.root;
  root.name='课间同学';
  root.visible=false;
  parent.add(root);
  return {root,obj,route:null,bones:{},yaw:0};
}
function bind(actor,r){
  actor.route=r;
  actor.obj.select(r.kind);
  actor.root.scale.setScalar(r.scale);
  actor.bones={};
  actor.root.visible=true;
  actor.root.traverseVisible(o=>{
    if(o.isBone)actor.bones[o.name.replace(/[. _-]/g,'').toLowerCase()]=o;
  });
  actor.yaw=r.yaw;
}

export function pedestrians({scene,cam,physics,nearPeer}){
  const low=matchMedia('(pointer:coarse)').matches;
  const group=new T.Group();
  group.name='校园日常';scene.add(group);
  const routes=paths.map(([x,z,dx,dz,v,kind,phase],id)=>{
    const length=Math.hypot(dx,dz);
    return {x,z,dx,dz,v,kind,id,length,site:z<-1000?'n':'s',scale:.96+.014*(id*7%6),
      phase,base:Math.atan2(-dx,-dz),p:new V(),look:0,side:0,clock:0,wait:0,cool:0,visible:false};
  });
  const pool=[],candidates=[],ahead=new V(),probe=new V(),zero=new V();
  const face=point=>probe.distanceToSquared(point)<1.45;
  const peer=point=>probe.distanceToSquared(point)<6.25;
  let previous=0;
  function update(pos,site,t,quality,enabled){
    const dt=T.MathUtils.clamp(t-previous,0,.14);
    previous=t;
    group.visible=!!enabled&&pos.y<4&&hasSelected();
    if(!group.visible)return;
    const fast=quality==='流畅',cap=low?(fast?1:2):fast?2:quality==='超清'?5:4;
    const radius=fast?28:low?35:51;
    cam.getWorldDirection(ahead);
    candidates.length=0;
    for(const r of routes){
      if(r.site!==site||Math.abs(pos.x-r.x)>radius+40||Math.abs(pos.z-r.z)>radius+40)continue;
      // Accelerate from rest, cruise, slow at the end, turn during a brief stop.
      const duration=r.length/r.v+.5,period=duration+1.6;
      const time=(r.clock+r.phase*period)%(2*period),back=time>=period;
      const u=time%period,rem=Math.max(0,duration-u);
      const dist=u<.5?u*u:rem<.5?duration-.5-rem*rem:u-.25;
      const f=(back?1:0)+(back?-1:1)*dist*r.v/r.length;
      const x=r.x+f*r.dx,z=r.z+f*r.dz;
      const d=Math.hypot(pos.x-x,pos.z-z);
      const heading=r.base+(back?Math.PI:0)+Math.PI*ease(u,duration+.15,period-.15);
      if(d<4.4&&d>1.5&&r.cool<=0&&r.v<2&&Math.abs(angle(Math.atan2(x-pos.x,z-pos.z)-heading))<1.08){
        r.wait=2.35;r.cool=22;
      }
      r.wait=Math.max(0,r.wait-dt);r.cool=Math.max(0,r.cool-dt);
      r.look=T.MathUtils.damp(r.look,r.wait>0?1:0,7,dt);
      if(r.look<.001)r.look=0;
      r.clock+=dt*(1-r.look);
      r.speed=r.v*Math.min(1,2*u,2*rem)*(1-r.look);
      r.yaw=heading+r.look*angle(Math.atan2(x-pos.x,z-pos.z)-heading);
      if(d>radius||((x-cam.position.x)*ahead.x+(z-cam.position.z)*ahead.z < -.4*d-2))continue;
      probe.set(x,0,z);
      // Yield to real players, including the back seat, without taking steering control.
      const away=(x-pos.x)*r.dz/r.length-(z-pos.z)*r.dx/r.length;
      const shift=d<3.4?Math.sign(Math.abs(r.side)>.15?r.side:away||1)*(1-ease(d,1.55,3.4)):(nearPeer?.(peer) ? .92 : 0);
      r.side=T.MathUtils.damp(r.side,shift,9,dt);
      probe.x+=r.side*r.dz/r.length;probe.z-=r.side*r.dx/r.length;
      probe.y=physics.ground(probe.x,probe.z,1.9);
      if(probe.y===null||probe.y>.29||probe.distanceToSquared(pos)<.56||nearPeer?.(face))continue;
      if(cam.position.y<2.15&&Math.hypot(probe.x-cam.position.x,probe.z-cam.position.z)<.57)continue;
      r.p.copy(probe);physics.step(probe,zero);
      if(probe.distanceToSquared(r.p)>.0001)continue;
      r.distance=d;candidates.push(r);
    }
    candidates.sort((a,b)=>(a.distance-(a.visible?3:0))-(b.distance-(b.visible?3:0)));
    candidates.length=Math.min(cap,candidates.length);
    // Reuse the existing textured rigs and mocap. Only one new rig per frame.
    if(pool.length<candidates.length)pool.push(createWalker(group));
    for(const a of pool)if(a.route&&!candidates.includes(a.route)){
      a.route.visible=false;a.root.visible=false;a.route=null;
    }
    for(const r of candidates){
      let a=pool.find(p=>p.route===r);
      if(!a){
        a=pool.find(p=>!p.route);if(!a)continue;
        bind(a,r);r.visible=true;
      }
      a.yaw+=angle(r.yaw-a.yaw)*(1-Math.exp(-10*dt));
      a.root.position.copy(r.p);a.root.rotation.y=a.yaw;
      a.obj.update({dt,speed:r.speed/r.scale});
      if(r.wait>.06)wave(a,1-r.wait/2.35);
    }
  }
  function state(){
    return group.visible?pool.filter(a=>a.root.visible).map(a=>({
      id:a.route.id,student:a.route.kind,pos:a.root.position.toArray(),speed:a.route.speed,
      wave:a.route.wait>.06,angle:a.root.rotation.y
    })):[];
  }
  return {update,state};
}
