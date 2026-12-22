import * as T from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {clone} from 'three/addons/utils/SkeletonUtils.js';
import {gunzipSync} from 'fflate';

const V=(...a)=>new T.Vector3(...a), Q=()=>new T.Quaternion();
let models=null;
const cycleMeshes=new WeakMap();

// Bind-space hand axes measured on each model. Aim the knuckles across the
// grip, with the thumb on the inside and the palm facing the road.
function palm(s,long){
  const u=(long?V(.34*s,-.93,-.15):V(.55*s,-.84,.15)).normalize();
  const n=V().crossVectors(u,V(0,0,1)).normalize(),v=V().crossVectors(n,u);
  const frame=(a,b,c)=>Q().setFromRotationMatrix(new T.Matrix4().makeBasis(a,b,c));
  const q=frame(V(0,0,-1),V(s,0,0),V(0,-s,0)).multiply(frame(u,v,n).invert());
  const rail=frame(V(0,-1,0),V(0,0,1),V(-1,0,0)).multiply(frame(u,v,n).invert());
  return {q,u,v,n,rail};
}

// Shared, non-destructive riding pose. Shape the fingers around a cylinder
// and lift the back fold clear of the saddle before skeletal skinning.
function poseMeshes(o,limbs,long){
  const g=o.geometry;
  if(cycleMeshes.has(g))return cycleMeshes.get(g);
  const geo=new T.BufferGeometry();
  for(const [key,a] of Object.entries(g.attributes))geo.setAttribute(key,a);
  geo.setIndex(g.index);
  const pos=g.attributes.position.clone(), strollPos=g.attributes.position.clone(), p=V(),gap=V(),fingers=V();
  geo.setAttribute('position',pos);
  const weights=g.attributes.skinWeight.clone(),ids=g.attributes.skinIndex.clone();
  geo.setAttribute('skinWeight',weights);
  geo.setAttribute('skinIndex',ids);
  const handIDs=limbs.map(l=>[o.skeleton.bones.indexOf(l.c.o),o.skeleton.bones.indexOf(l.b.o)]);
  const inv=o.matrixWorld.clone().invert(), smooth=T.MathUtils.smoothstep;
  for(let i=0;i<pos.count;i++){
    p.fromBufferAttribute(pos,i).applyMatrix4(o.matrixWorld);
    const {c,s,grip:{u,v,n}}=limbs[p.x>0?1:0];
    const x=Math.abs(p.x);
    if(x>.253&&p.y<c.p.y+.012&&p.y>c.p.y-.145){
      gap.subVectors(p,c.p);
      const along=gap.dot(u), t=along-.056, h=s*gap.dot(n);
      // A relaxed hand has a shallow curl from knuckle to fingertip.
      // Leave the thumb separate, and avoid forcing the palm into a fist.
      if(along>.065){
        const radius=.088+.13*gap.dot(v);
        const a=(along-.065)/radius;
        fingers.copy(p).addScaledVector(u,(radius-h)*Math.sin(a)-(along-.065))
          .addScaledVector(n,s*(radius-h)*(1-Math.cos(a))).applyMatrix4(inv);
        strollPos.setXYZ(i,fingers.x,fingers.y,fingers.z);
      }
      const [hand,fore]=handIDs[s>0?1:0];
      const amount=smooth(along,-.033,.007);
      ids.setXYZW(i,hand,fore,0,0);
      weights.setXYZW(i,amount,1-amount,0,0);
      if(along>.012){
        const thumb=(1-smooth(gap.dot(v),-.04,-.022))*smooth(h,.007,.022);
        const a=Math.min(2.29,Math.max(0,t/.032)), radius=Math.max(.022,.032-h);
        const forward=radius*Math.sin(a)+Math.min(0,t), low=.032-radius*Math.cos(a);
        const blend=smooth(along,.012,.05);
        p.addScaledVector(u,(forward-t-thumb*(.03+forward))*blend)
         .addScaledVector(n,s*(low-h+thumb*(h-low))*blend);
      }
    }else if(!long&&x<.21&&p.y>.605&&p.y<.872){
      const fold=smooth(p.z,.038,.105)*smooth(p.y,.605,.639)*(1-smooth(p.y,.655,.868))*(1-smooth(x,.102,.21));
      p.y+=fold*.064;
      p.z+=fold*.058;
    }else continue;
    p.applyMatrix4(inv);pos.setXYZ(i,p.x,p.y,p.z);
  }
  geo.setAttribute('normal',g.attributes.normal.clone());
  geo.computeVertexNormals();
  const stroll=new T.BufferGeometry();
  for(const [key,a] of Object.entries(g.attributes))stroll.setAttribute(key,a);
  stroll.setIndex(g.index);
  stroll.setAttribute('position',strollPos);
  stroll.setAttribute('normal',g.attributes.normal.clone());
  stroll.computeVertexNormals();
  const result={stroll,seated:geo};
  cycleMeshes.set(g,result);
  return result;
}
export function hasSelected(){return !!models}
export async function prepareSelected(){
  const blocks=['girl','boy'].map(k=>document.getElementById('rig-'+k));
  if(!blocks.some(Boolean))return;
  if(!blocks.every(Boolean))throw Error('Both student rigs must be embedded');
  const loader=new GLTFLoader();
  models=await Promise.all(blocks.map(async block=>{
    const raw=atob(block.textContent.trim()),z=new Uint8Array(raw.length);
    for(let i=0;i<z.length;i++)z[i]=raw.charCodeAt(i);
    const {scene}=await loader.parseAsync(gunzipSync(z).buffer,'');
    scene.rotation.y=Math.PI;
    scene.traverse(o=>{
      if(!o.isMesh)return;
      o.frustumCulled=false;o.receiveShadow=true;
      for(const m of [].concat(o.material)){
        m.metalness=0;m.metalnessMap=null;m.roughness=.79;m.roughnessMap=null;
        m.normalScale?.set(.38,.38);
        m.emissiveIntensity=.14;
        if(m.map)m.map.anisotropy=8;
        m.onBeforeCompile=sh=>{
          sh.fragmentShader=sh.fragmentShader.replace('#include <map_fragment>',`#include <map_fragment>
            float grey=dot(diffuseColor.rgb,vec3(.2126,.7152,.0722));
            diffuseColor.rgb=max(vec3(0.),mix(vec3(grey),diffuseColor.rgb,1.085));`);
        };
        if(m.transparent){m.alphaTest=.34;m.depthWrite=true;m.transparent=false}
        m.side=T.DoubleSide;
      }
    });
    return scene;
  }));
}
function rig(model){
  // Measure the bind pose once in local avatar space. The enclosing traveller
  // may be kilometres from the map origin, so never solve IK in scene space.
  const actor=new T.Group(),scene=clone(model),bones={};
  actor.add(scene);actor.updateMatrixWorld(true);
  const name=o=>o.name.replace(/[. _-]/g,'').toLowerCase();
  scene.traverse(o=>{
    if(!o.isBone)return;
    const basis=o.getWorldQuaternion(Q()),p=o.getWorldPosition(V());
    bones[name(o)]={o,p,basis,rest:o.position.clone(),delta:Q(),parent:bones[name(o.parent)],
      parentInv:o.parent.getWorldQuaternion(Q()).invert(),parentScale:o.parent.getWorldScale(V())};
  });
  const {pelvis,spine,neck,head}=bones;
  if(!pelvis||!head||!spine||!neck)throw Error('Missing torso bones');
  const long=pelvis.p.y>.9;
  const limbs=['l','r'].map((side,i)=>{
    const joints=['upperarm','forearm','hand','thigh','shin','foot'].map(k=>bones[k+side]);
    if(joints.some(x=>!x))throw Error('Incomplete student armature');
    const [a,b,c,d,e,f]=joints, s=i?1:-1;
    return {a,b,c,d,e,f,s,grip:palm(s,long),arm:a.p.distanceTo(b.p)+b.p.distanceTo(c.p),leg:d.p.distanceTo(e.p)+e.p.distanceTo(f.p)};
  });
  const sleeves=[];
  // Keep the arms down to mid-sleeve in first person. The shoulders and
  // any hair weighted to them would otherwise obscure the handlebars.
  scene.traverse(o=>{
    if(!o.isSkinnedMesh)return;
    const g=o.geometry,ix=g.index;
    const id=g.attributes.skinIndex,w=g.attributes.skinWeight;
    const mask=o.skeleton.bones.map(b=>/^(upperarm|forearm|hand)[lr]$/.test(name(b)));
    const keep=new Uint8Array(id.count),visible=[];
    for(let i=0;i<id.count;i++){
      let sum=0;
      for(let j=0;j<4;j++)if(mask[id.getComponent(i,j)])sum+=w.getComponent(i,j);
      keep[i]=sum>.22&&g.attributes.position.getY(i)<(long?1.254:1.184);
    }
    for(let i=0;i<ix.count;i+=3){
      const a=ix.getX(i),b=ix.getX(i+1),c=ix.getX(i+2);
      if(keep[a]&&keep[b]&&keep[c])visible.push(a,b,c);
    }
    const {stroll,seated}=poseMeshes(o,limbs,long);
    const partial=new T.BufferGeometry();
    for(const [key,attr] of Object.entries(seated.attributes))partial.setAttribute(key,attr);
    partial.setIndex(visible);
    sleeves.push({o,g:stroll,seated,partial});
  });
  const tmp=Q(), tmp2=Q(),axis=V(),middle=V(),direction=V(),rest=V(),gap=V(),footTargets=[V(),V()],torso=Q(),hips=Q(),gaze=Q();
  function set(b,delta){
    b.delta.copy(delta);
    tmp.copy(b.delta);
    if(b.parent)tmp.premultiply(tmp2.copy(b.parent.delta).invert());
    b.o.quaternion.copy(b.parentInv).multiply(tmp).multiply(b.basis).normalize();
  }
  function aim(a,b,dir){
    rest.subVectors(b.p,a.p).normalize();
    set(a,tmp2.setFromUnitVectors(rest,dir.normalize()));
  }
  function solve(a,b,c,origin,end,pole){
    const u=a.p.distanceTo(b.p), l=b.p.distanceTo(c.p);
    const length=Math.max(.001,axis.subVectors(end,origin).length());
    axis.divideScalar(length);
    const stretch=Math.min(1.09,Math.max(1,length/(u+l)));
    b.o.position.copy(b.rest).multiplyScalar(stretch);
    c.o.position.copy(c.rest).multiplyScalar(stretch);
    const d=Math.min(length,(u+l)*stretch-.000001);
    const along=(d*d+(u*u-l*l)*stretch*stretch)/(2*d);
    const offset=Math.sqrt(Math.max(0,u*u*stretch*stretch-along*along));
    pole.addScaledVector(axis,-pole.dot(axis)).normalize();
    middle.copy(origin).addScaledVector(axis,along).addScaledVector(pole,offset);
    aim(a,b,direction.subVectors(middle,origin));
    aim(b,c,direction.copy(origin).addScaledVector(axis,d).sub(middle));
  }
  const P=V(),upper=V(),start=V(),target=V(),pole=V(),rot=new T.Euler();
  function pose({coat,head:drivenHead,legs,arms,riding,passenger,jump},first){
    const seated=riding||passenger;
    torso.copy(coat.quaternion);
    hips.setFromEuler(rot.set(seated?-.22:0,coat.rotation.y*(seated?-.33:-.98),coat.rotation.z*(seated?.48:2.28)));
    P.copy(pelvis.p);P.y+=coat.position.y-.893;P.x+=coat.position.x;
    if(seated)P.copy(coat.position);
    for(let i=0;i<2;i++){
      const {s,d,f,leg}=limbs[i], t=footTargets[i], shoe=legs[i].shoe;
      t.copy(shoe.position);
      t.y+=f.p.y-.094;
      if(!seated){
        t.x=f.p.x+s*(long?-.016:.007);t.z+=pelvis.p.z+.017;
        if(!jump){
          const h=gap.subVectors(d.p,pelvis.p).applyQuaternion(hips);
          const dy=Math.sqrt(Math.max(0,(leg*.99955)**2-(h.x+P.x-t.x)**2-(h.z+P.z-t.z)**2));
          // Blend the leg limit over the last few centimetres of extension
          // so the knee does not snap straight at the end of a long stride.
          const limit=t.y+dy-h.y, soft=Math.max(0,.022-Math.abs(P.y-limit));
          P.y=Math.min(P.y,limit)-soft*soft/.088;
        }
      }
    }
    pelvis.o.position.copy(pelvis.rest).add(gap.subVectors(P,pelvis.p).applyQuaternion(pelvis.parentInv).divide(pelvis.parentScale));
    set(pelvis,hips);set(spine,torso);
    gaze.multiplyQuaternions(torso,drivenHead.quaternion);
    gaze.multiply(tmp2.setFromAxisAngle(axis.set(1,0,0),head.p.y>1.45?.087:.022));
    set(neck,tmp2.copy(torso).slerp(gaze,.56));set(head,gaze);
    upper.subVectors(spine.p,pelvis.p).applyQuaternion(hips).add(P);
    for(let i=0;i<2;i++){
      const {s,a,b,c,d,e,f,arm}=limbs[i],drive=arms[i];
      start.subVectors(d.p,pelvis.p).applyQuaternion(hips).add(P);
      solve(d,e,f,start,footTargets[i],pole.set((passenger?.192:riding?.093:.055)*s,0,-1));
      set(f,legs[i].shoe.quaternion);
      start.subVectors(a.p,spine.p).applyQuaternion(torso).add(upper);
      if(passenger){
        target.copy(drive.hand.position).add(gap.set(s*.032,.056,0));
      }else if(riding){
        // Solve for the wrist behind the grip. The fingers extend beyond it.
        target.copy(drive.hand.position).add(gap.set(0,.032,.056).applyAxisAngle(axis.set(0,1,0),drive.hand.rotation.y));
      }
      else {
        gap.set(s*.186,.396,0).applyMatrix4(coat.matrix);
        target.subVectors(drive.hand.position,gap).multiplyScalar(arm/.609);
        target.x+=s*.016;target.add(start);
      }
      // In the handlebar view use a local view-model origin behind the wrist.
      // Both elbows stay below the view even at full steering lock. Restore
      // the true shoulder offset as soon as the full body is visible again.
      a.o.position.copy(a.rest);
      if(first){
        gap.copy(target).add(pole.set(.125*s,-.205,.384)).sub(start);
        start.add(gap);
        a.o.position.add(gap.applyQuaternion(tmp.copy(torso).invert()).applyQuaternion(a.parentInv).divide(a.parentScale));
      }
      solve(a,b,c,start,target,pole.set((first?.64:.34)*s,riding?-1:-.27,first?0:1));
      if(passenger)set(c,limbs[i].grip.rail);
      else if(riding){
        set(c,tmp2.setFromAxisAngle(axis.set(0,1,0),drive.hand.rotation.y).multiply(limbs[i].grip.q));
      }else set(c,b.delta);
    }
  }
  return {actor,pose,sleeves,face:head.p.y+.126};
}
export function attachSelected(root){
  if(!models)return null;
  const instances=models.map(rig);let active;
  for(const r of instances)root.add(r.actor);
  return {
    select(index){active=instances[index];for(const r of instances)r.actor.visible=r===active},
    update(first,frame){
      active.actor.visible=!first||!!frame?.riding;
      if(!active.actor.visible)return;
      for(const {o,g,seated,partial} of active.sleeves)o.geometry=first?partial:(frame.riding||frame.passenger)?seated:g;
      active.pose(frame,first);
    },
    get face(){return active.face}
  };
}
