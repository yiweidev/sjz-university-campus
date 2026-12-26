import {moped} from './scooter09.js';
import {createLook} from './looks.js';
import {attachSelected} from './selected.js';
import * as T from 'three';

import {gaitSampler,step,armTarget} from './motion.js';

// All dimensions in metres. Local forward is -Z. Batch the fixed details of
// each moving part into one vertex-coloured mesh, including the wheel spokes.
export function createAvatar() {
  const root = new T.Group();
  root.name = '校园旅人';
  const V = (x=0,y=0,z=0) => new T.Vector3(x,y,z), up = V(0,1,0);
  const {sin,cos,PI,abs,min,max} = Math, sides = [-1,1];
  const paint = new T.MeshStandardMaterial({ vertexColors:true, roughness:.76, flatShading:true });
  const pieces = new Map(), shades = new Map();
  const ball = new T.SphereGeometry(1,12,8), cube = new T.BoxGeometry(),
        hoop = new T.TorusGeometry(.307,.025,6,32);
  function part(parent,x=0,y=0,z=0) {
    const g = new T.Group();
    parent.add(g);
    g.position.set(x,y,z);
    return g;
  }
  function shape(g,geo,colour,xyz,scale,q=new T.Quaternion()){
    if(!pieces.has(g)) pieces.set(g,{P:[],C:[]});
    if(!shades.has(colour)) shades.set(colour,new T.Color(colour));
    const {P,C}=pieces.get(g), col=shades.get(colour);
    const m=new T.Matrix4().compose(V(...xyz),q,V(...scale)),p=V();
    const attr=geo.attributes.position, idx=geo.index;
    for(let i=0;i<(idx?idx.count:attr.count);i++){
      p.fromBufferAttribute(attr,idx?idx.getX(i):i).applyMatrix4(m);
      P.push(p.x,p.y,p.z); C.push(col.r,col.g,col.b);
    }
  }
  function bake(){
    for (const [parent,{P,C}] of pieces){
      const geo=new T.BufferGeometry();
      geo.setAttribute('position',new T.Float32BufferAttribute(P,3));
      geo.setAttribute('color',new T.Float32BufferAttribute(C,3));
      geo.computeVertexNormals();
      const mesh=new T.Mesh(geo,paint);
      // Static campus shadow maps are deliberately not invalidated by the player.
      mesh.receiveShadow=true;
      parent.add(mesh);
    }
    pieces.clear();
  }
  function pill(g,c,x,y,z,rx,ry,rz) {shape(g,ball,c,[x,y,z],[rx,ry,rz]);}
  function box(g,c,x,y,z,w,h,d,a=0) { shape(g,cube,c,[x,y,z],[w,h,d],new T.Quaternion().setFromAxisAngle(V(0,0,1),a)); }
  function rod(g,c,start,end,r,top=r,segments=9) {
    const a=V(...start),b=V(...end),dir=b.clone().sub(a);
    shape(g,new T.CylinderGeometry(top,r,1,segments),c,a.add(b).multiplyScalar(.5).toArray(),[1,dir.length(),1],
      new T.Quaternion().setFromUnitVectors(up,dir.normalize()));
  }
  const dark=0x142738, teal=0x167176, sea=0x0c484c, cream=0xfff4d9, orange=0xf96935,
        yellow=0xf3a63b, peach=0xf5b382, hair=0x342221, brown=0x863f24, ink=0x1c1a21,
        rim=0xc3d7dc, tyre=0x172128, denim=0x263e56, sock=0xf6f2dc;
  const body=part(root), coat=part(body), head=part(coat,0,.624,-.013), cycle=part(root);
  head.scale.setScalar(1.076);
  const gear=part(cycle,0,.303,-.045), front=part(cycle,0,0,-.55), bars=part(front);
  const hands=part(root), legs=[],arms=[], wheels=[];
  // Arms and legs are independently posed from joint endpoints.
  for (const s of sides){
    const thigh=part(body),shin=part(body),shoe=part(body);
    const sleeve=part(body),forearm=part(body),hand=part(hands);
    legs.push({s,thigh,shin,shoe});arms.push({s,sleeve,forearm,hand});
  }
  // Bicycle, wheel planes in YZ, separate rotating cranks and steering.
  const rear=[0,.333,.55],hub=[0,.303,-.045],seat=[0,.837,.142],stem=[0,.824,-.477];
  for (const s of sides) {
    let w=part(s>0?cycle:front,0,.333,s>0 ? .55:0);
    wheels.push(w);
    const axis=new T.Quaternion().setFromAxisAngle(up,PI/2);
    shape(w,hoop,tyre,[0,0,0],[1,1,1],axis);
    shape(w,new T.TorusGeometry(.284,.011,5,32),rim,[0,0,0],[1,1,1],axis);
    rod(w,dark,[-.065,0,0],[.065,0,0],.024);
    for(let i=0;i<16;i++){
      const t=i*PI/8;
      rod(w,rim,[(i%2?1:-1)*.032,0,0],[0,.285*cos(t),.285*sin(t)],.0021,.0021,4);
    }
    box(w,yellow,0,.218,0,.015,.047,.019);
    const stay=[s*.062,rear[1],rear[2]];
    rod(cycle,orange,stay,seat,.013);
    rod(cycle,orange,stay,hub,.012);
    rod(front,orange,[s*.058,.333,0],[s*.037,.82,.073],.016);
    rod(gear,dark,[.081*s,0,0],[.081*s,.157*s,0],.012);
    rod(gear,rim,[.081*s,.157*s,0],[.17*s,.157*s,0],.009);
  }
  rod(cycle,orange,hub,seat,.026);
  rod(cycle,orange,hub,stem,.033);
  // Dropped top tube and a chainstay-mounted reflector clear the hem.
  rod(cycle,orange,[0,.605,.061],[0,.717,-.397],.023);
  rod(cycle,cream,[0,.479,-.191],[0,.598,-.290],.034);
  rod(cycle,tyre,[.066,.392,-.045],[.066,.375,.55],.005);
  rod(cycle,tyre,[.066,.214,-.045],[.066,.291,.55],.005);
  rod(gear,dark,[.056,0,0],[.075,0,0],.09,.09,20);
  rod(gear,rim,[-.09,0,0],[.091,0,0],.027);
  rod(cycle,rim,seat,[0,.9,.17],.017);
  pill(cycle,dark,0,.895,.146,.064,.021,.076);
  // Frame-mounted rear rack, pillion saddle, grab rails and foot supports.
  // The rack and pegs stay clear of the spokes as the rear wheel rotates.
  const seatZ=.678, pad=.754, railY=.897;
  box(cycle,dark,0,pad-.031,seatZ,.185,.025,.322);
  box(cycle,brown,0,pad,seatZ,.187,.043,.271);
  for(const s of sides){
    const rack=[s*.079,pad-.046,seatZ+.1];
    rod(cycle,brown,[-.078,pad,seatZ+s*.133],[.078,pad,seatZ+s*.133],.021);
    rod(cycle,sea,[s*.052,.748,.186],rack,.009);
    rod(cycle,rim,[s*.074,.333,.55],rack,.011);
    rod(cycle,rim,[s*.074,.333,.55],[s*.079,pad-.046,seatZ-.115],.011);
    rod(cycle,rim,[s*.084,.332,.55],[s*.227,.332,.55],.011);
    box(cycle,tyre,.171*s,.339,.55,.112,.02,.076);
    box(cycle,yellow,.173*s,.339,.589,.071,.012,.004);
    rod(cycle,rim,[s*.084,pad-.025,.827],[s*.186,railY,.751],.009);
    rod(cycle,rim,[s*.081,pad-.025,.855],[s*.186,railY,.892],.009);
    rod(cycle,dark,[s*.186,railY,.749],[s*.186,railY,.895],.0217);
  }
  box(cycle,0xd73528,0,.703,.849,.11,.046,.023);
  rod(front,sea,[0,.712,.058],[0,.842,.074],.034);
  const swept=!!document.getElementById('rig-girl');
  // A swept-back city handlebar keeps the smaller rider's wrists on the grips.
  bars.position.z=swept?.192:0;
  rod(bars,rim,[0,.833,.074-bars.position.z],[0,1.12,-.066],.02);
  rod(bars,tyre,[-.342,1.12,-.066],[.342,1.12,-.066],.014);
  rod(bars,dark,[0,1.049,-.057],[0,1.049,-.148],.05);
  rod(bars,cream,[0,1.049,-.149],[0,1.049,-.16],.043);
  for (const s of sides){
    rod(bars,brown,[s*.216,1.12,-.066],[s*.345,1.12,-.066],.022);
    rod(bars,rim,[s*.185,1.12,-.066],[s*.22,1.106,-.136],.006);
    rod(bars,rim,[s*.22,1.106,-.136],[s*.302,1.106,-.138],.006);
    rod(bars,dark,[s*.186,1.114,-.066],[s*.04,.911,-.025],.004);
  }
  pill(bars,yellow,.153,1.154,-.066,.031,.028,.031);
  const pedals = sides.map(()=>{const pedal=part(cycle);box(pedal,dark,0,0,0,.104,.02,.089);box(pedal,yellow,0,0,.046,.073,.009,.005);return pedal;});
  bake();
  for(const arm of arms){
    arm.cuff=arm.forearm.clone();
    hands.add(arm.cuff);
  }

  const pair=attachSelected(root);
  const wardrobe=pair?null:[createLook(0),createLook(1)];
  const skirt=wardrobe?.[0].torso.getAttribute("position"), originalSkirt=skirt?.array.slice();
  const garment=new T.MeshStandardMaterial({vertexColors:true,roughness:.73,side:T.DoubleSide});
  let selected=0;
  const parts=[];
  function dress(node,name,length=1) {
    if(pair)return;
    const item=new T.Mesh(wardrobe[0][name],garment);
    item.name=name;item.receiveShadow=true;node.add(item);parts.push(item);
    if(length!==1) item.scale.y=1/length;
  }
  dress(head,'head');dress(coat,'torso');
  for(const a of arms){
    dress(a.sleeve,'sleeve',.304);dress(a.forearm,'forearm',.303);
    dress(a.cuff,'forearm',.303);dress(a.hand,'hand');
  }
  for (const l of legs){dress(l.thigh,'thigh',.411);dress(l.shin,'shin',.388);dress(l.shoe,'shoe')}
  function select(index){
    selected=index===1?1:0;
    pair?.select(selected);
    for (const item of parts)item.geometry=wardrobe[selected][item.name];
  }
  // Soft grounding for renderers with a static shadow map.
  const samples=new Uint8Array(32*32*4);
  for(let y=0;y<32;y++)for(let x=0;x<32;x++){
    const r=((x-15.5)**2+(y-15.5)**2)/256;
    samples.set([255,255,255,Math.round(255*max(0,1-r)**2)],4*(x+32*y));
  }
  const blot=new T.DataTexture(samples,32,32,T.RGBAFormat);
  blot.magFilter=T.LinearFilter;blot.needsUpdate=true;
  const contact=new T.Mesh(new T.PlaneGeometry(1,1),
    new T.MeshBasicMaterial({color:0x092826,map:blot,transparent:true,opacity:.41,
      polygonOffset:true,polygonOffsetFactor:-1,polygonOffsetUnits:-1,depthWrite:false}));
  root.add(contact);contact.position.y=.022;contact.rotation.x=-PI/2;
  // The large body shadow alone makes the feet look airborne. A separate
  // small shadow slides out from under each shoe and softens as it lifts.
  for(const leg of legs){
    const patch=contact.clone();
    patch.material=contact.material.clone();
    patch.material.opacity=0;
    patch.renderOrder=1;
    root.add(patch);
    leg.shadow=patch;
  }
  function segment(obj,a,b){
    const dir=b.clone().sub(a);
    obj.position.copy(a);
    obj.scale.y=dir.length();
    obj.quaternion.setFromUnitVectors(V(0,-1,0),dir.normalize());
  }
  // Solve a two-link chain with a preferred bending direction. A small amount
  // of stretch at extreme poses lets both hands stay on the grips while turning.
  function pose(a,b,pole,upper,lower,u,l){
    const axis=b.clone().sub(a), d=axis.length();
    axis.normalize();
    const along=(d*d+u*u-l*l)/(2*max(.001,d));
    const offset=Math.sqrt(max(0,u*u-along*along));
    pole.addScaledVector(axis,-pole.dot(axis)).normalize();
    const joint=a.clone().addScaledVector(axis,along).addScaledVector(pole,offset);
    segment(upper,a,joint);segment(lower,joint,b);
  }
  const motion=gaitSampler();
  const planted=[{},{}];
  // Preserve the point planted in the travel direction as the blend
  // changes stride length. Limit compensation to the available leg reach.
  function plant(phase,stance,shoe,roll,anchor,travel,dt){
    const support=phase<stance, raw=shoe.z-roll;
    const locked=support&&anchor.support&&Math.abs(anchor.phase-phase)<.29;
    const bound=.035*T.MathUtils.smoothstep(effort,.24,.98);
    const carry=locked ? anchor.at+travel-raw : (anchor.shift||0)*Math.exp(-dt*24);
    anchor.shift=T.MathUtils.clamp(carry,-bound,bound);
    shoe.z+=anchor.shift;
    anchor.at=raw+anchor.shift;
    anchor.support=support;
    anchor.phase=phase;
  }
  let scooter;
  let phase=.25,seconds=0,spin=0,roll=0,turn=0,effort=0,run=0;
  const axisX=V(1,0,0);
  function update({dt=0,speed=0,riding=false,electric=false,lit=false,passenger=false,first=false,grounded=true,steer=0}={}){
    dt=T.MathUtils.clamp(dt,0,.1);
    const pace=abs(speed);
    run=T.MathUtils.damp(run,!riding&&!passenger?T.MathUtils.smoothstep(pace,1.92,4.4):0,17,dt);
    const stride=.875+(.595+.041*selected)*T.MathUtils.smoothstep(pace,.17,1.65)+1.35*run;
    const stance=.518-.272*run;
    seconds+=dt;
    effort=T.MathUtils.damp(effort,!passenger&&!riding?min(1,pace/.91):0,15,dt);
    turn=T.MathUtils.damp(turn,T.MathUtils.clamp(steer,-1,1),10,dt);
    const jump=!grounded;
    cycle.visible=riding&&!electric;
    if(riding&&electric&&!scooter)scooter=moped(root);
    if(scooter)scooter.shell.visible=riding&&electric;
    body.visible=!first&&!pair;
    hands.visible=(!first||riding)&&!pair;
    if(first&&!riding)pair?.update(true);
    contact.visible=!jump&&!passenger;
    contact.scale.set(riding ? .82:1.02,riding?2.34:.78,1);
    if(!riding&&grounded&&!passenger)phase=(phase+1+speed*dt/stride)%1;
    const onFoot=grounded&&!first&&!riding&&!passenger;
    for(const leg of legs)leg.shadow.visible=onFoot;
    if(!onFoot)for(const anchor of planted){anchor.support=false;anchor.shift=0}
    if(first&&!riding) return;
    if(riding){
      if(grounded){
        roll=(roll-speed*dt/.332)%(2*PI);
        // Shift into a tall gear so the crank never exceeds ~98 rpm.
        const angularSpeed=pace<7?pace/.92:7/.92+2.6*Math.tanh((pace-7)/2.392);
        spin=electric?0:(spin-Math.sign(speed)*dt*angularSpeed)%(2*PI);
      }
      for(const w of wheels)w.rotation.x=roll;
      gear.rotation.x=spin;
      front.rotation.y=-turn*.212;
      bars.position.y=first&&!electric ? .078:0;
      if(electric)scooter.set(front.rotation.y,roll*1.333,lit);
    }
    const breath=.003*sin(seconds*2.5)*(1-.6*effort);
    motion.sample(selected,phase,run);
    const gait=motion.body;
    const sway=-cos(phase*PI*2)*effort;
    coat.position.set(riding?.006*sin(spin):gait[0]*effort,
      riding?(selected?1.009:.986)+.003*cos(spin*2):.893+breath+gait[1]*effort,riding?.146:0);
    coat.rotation.set(riding?-.49:jump?-.17:-.015+(gait[4]+.015)*effort,
      riding?.023*sin(spin)-turn*.055:gait[5]*effort,riding?-turn*.07:gait[6]*effort);
    if(passenger){
      coat.position.set(0,(selected?.924:.945)+breath*.52,seatZ);
      coat.rotation.set(-.098+.009*sin(seconds*2.6),-.035-.07*turn,-.045*turn);
    }
    if(!selected&&!pair){
      for(let i=160;i<160+672;i++){
        const j=i*3,x=originalSkirt[j],y=originalSkirt[j+1],z=originalSkirt[j+2];
        const t=T.MathUtils.clamp((-y+.015)/.225,0,1);
        const w=T.MathUtils.smoothstep(-z,-.09,.14);
        skirt.setXYZ(i,x,y+(riding?.24*t*w:0),z+t*(riding?-.16*w:sway*x*.45));
      }
      skirt.needsUpdate=true;
    }
    coat.updateMatrix();
    head.rotation.set(-coat.rotation.x*.93-.018+.01*sin(2.37*seconds),-turn*.26-coat.rotation.y*.76,-coat.rotation.z*.78);
    if(passenger)head.rotation.y=-turn*.36-.21+.085*sin(seconds*1.35);
    // Pose feet relative to the sole contact point, both on the ground and pedals.
    for(let i=0;i<2;i++){
      const {s,thigh,shin,shoe}=legs[i], hip=V(.09*s,0,0).applyMatrix4(coat.matrix);
      const ankle=V();
      if(passenger){
        ankle.set(.171*s,.349+.094,.55+(selected?.102:.081));
        shoe.rotation.set(0,selected?s*.186:0,0);
      }else if(riding){
        if(electric){
          ankle.set(.145*s,.45,-.126);
          shoe.rotation.set(0,s*.052,0);
        }else{
        const pedal=pedals[i];
        pedal.position.set(.144*s,.157*s,0).applyAxisAngle(axisX,spin).add(gear.position);
        const tilt=-.056+.112*s*sin(spin);
        pedal.rotation.x=tilt;
        ankle.set(0,(selected?.109:.103)+.00985,selected?.107:.081).applyAxisAngle(axisX,tilt).add(pedal.position);
        ankle.y+=.094-(selected?.109:.103);
        shoe.rotation.set(tilt,selected?s*.235:0,0);
        }
      }else{
        const progress=(phase+(s<0?.5:0))%1;
        const rollZ=step(progress,stride,stance,run,effort,shoe,ankle,s,selected,motion.walk[i],motion.run[i]);
        if(onFoot)plant(progress,stance,ankle,rollZ,planted[i],speed*dt,dt);
        if(jump){ ankle.y+=s>0 ? .219:.133;ankle.z=s>0?-.161:.27;shoe.rotation.x=-.23; }
      }
      if(onFoot){
        const patch=legs[i].shadow, tilt=shoe.rotation.x;
        const sinking=max(0,ankle.y-.094-.09*abs(tilt));
        patch.position.set(ankle.x,.017,ankle.z-(selected?.077:.058)-.113*sin(tilt));
        patch.scale.set(.245,.43,1);
        patch.material.opacity=.36*(1-T.MathUtils.smoothstep(sinking,0,.11));
      }
      shoe.position.copy(ankle);
      pose(hip,ankle,V(s*.113,0,-1),thigh,shin,.411,.402);

      const {sleeve,forearm,hand}=arms[i],shoulder=V(s*.186,.396,0).applyMatrix4(coat.matrix);
      arms[i].cuff.visible=riding&&first;
      if(passenger){
        hand.position.set(.186*s,railY,.822);
        hand.rotation.set(0,0,0);
      }else if(riding){
        hand.position.set(.279*s,1.121+bars.position.y,-.066+bars.position.z).applyQuaternion(front.quaternion).add(front.position);
        hand.rotation.set(-1.34,front.rotation.y,0);
        if(first) segment(arms[i].cuff,V(s*.306,.96,-.21),hand.position);
      }else{
        armTarget(hand,shoulder,s,motion.walk[i],motion.run[i],selected,run,effort);
        if(jump)hand.position.add(V(s*.19,.277,-s*.129));
      }
      pose(shoulder,hand.position,V(s*.38,riding?-1:-.27,1),sleeve,forearm,.304,.308);
    }
    pair?.update(first,{coat,head,legs,arms,riding,passenger,jump,gait,effort});
  }
  select(0);
  update();
  return {root,update,select,get face(){return pair?.face??1.55}};
}
