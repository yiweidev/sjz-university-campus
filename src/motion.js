// ACCAD/The Ohio State University, Open Motion Project, CC BY 3.0.
// Curves were trimmed, mirrored and retargeted. See docs/motion.md.
import capture from './mocap.json' with {type:'json'};

const {sin,cos,PI,min,max,sqrt}=Math;
const mix=(a,b,f)=>a+(b-a)*f;
function smooth(x,a,b){
  x=min(1,max(0,(x-a)/(b-a)));
  return x*x*(3-2*x);
}

// Periodic cubic interpolation at each character's own stride phase. The
// source is in 1/10000 metres and radians. No new sample arrays per frame.
function sample(clip,t,out){
  const x=t*32,i=Math.floor(x),u=x-i;
  const a=clip[(i+31)%32],b=clip[i%32],c=clip[(i+1)%32],d=clip[(i+2)%32];
  for(let j=0;j<out.length;j++){
    out[j]=(b[j]+u*.5*(c[j]-a[j]+u*(2*a[j]-5*b[j]+4*c[j]-d[j]+u*(-a[j]+3*b[j]-3*c[j]+d[j]))))*.0001;
  }
}

export function gaitSampler(){
  const both=()=>[new Float32Array(15),new Float32Array(15)];
  const walk=both(),run=both(),body=new Float32Array(7);
  return {
    walk,run,body,
    sample(index,phase,blend){
      for(let j=0;j<2;j++){
        const t=(phase+(j===0?.5:0))%1;
        sample(capture.clips[index*2],t,walk[j]);
        sample(capture.clips[index*2+1],t,run[j]);
      }
      // Scale the two actors' different pelvis/shoulder ranges to fit the
      // shorter, simplified student rigs. Preserve the captured timing.
      const w=walk[1],r=run[1],boy=index===1;
      body[0]=mix(w[0]*(boy?1.44:.92),r[0]*(boy?.73:.24),blend);
      body[1]=mix(w[1]*(boy?1.33:.94)-.005,r[1]*(boy?.74:1.05)-.006,blend);
      body[2]=mix(w[2]*(boy?.85:1.2),r[2]*(boy?.78:.44),blend);
      body[3]=mix(w[3]*.48,r[3]*(boy?.27:.37),blend);
      body[4]=mix(-.068+(w[4]-(boy?.007:.07))*.82,-.222+(r[4]+.12)*.68,blend);
      body[5]=mix(w[5]*.66-w[2]*.35,r[5]*(boy?1:.21)-r[2]*.18,blend);
      body[6]=mix(w[6]*.65,r[6]*(boy?.47:.21),blend);
    }
  };
}

// Map the captured humerus angle and elbow flexion to a wrist target. Short
// arm reach and minimum side clearance keep cuffs clear of the jacket.
export function armTarget(hand,shoulder,s,w,r,boy,blend,effort){
  const arm=mix((w[7]+(boy?-.052:.103))*(boy?1.13:.84)+.095,
    (r[7]-(boy?.57:.15))*(boy?1.17:.44)+.41,blend);
  const bend=mix(max(.21,min(.52,w[8]*.62+.101)),
    max(1.04,min(1.67,r[8]*(boy?.68:.56)+(boy?.52:.39))),blend);
  const upper=mix(.068,arm,effort),lower=upper-mix(.256,bend,effort);
  const z=.3*sin(upper)+.3*sin(lower);
  const lateral=mix(.053,mix(.034+.30*w[9],.036+.32*r[9],blend),effort);
  const x=max(.034-.057*blend*smooth(-z,.10,.28),lateral);
  const length=.3*cos(upper)+.3*cos(lower);
  hand.position.set(shoulder.x+s*x,shoulder.y-sqrt(max(.012,length*length-x*x)),shoulder.z+z);
  hand.rotation.set(0,0,0);
}

// Velocity-matched stance, with the heel and forefoot used as separate
// pivots. Retarget the swing to each shoe length and the gameplay stride.
export function step(phase,stride,stance,blend,weight,shoe,ankle,s,boy,w,r){
  const span=stride*stance,front=-span*(.444-.075*blend);
  const heel=.24-.14*blend, toe=(boy?-.61:-.705)-(boy?.065:.275)*blend;
  const support=phase/stance;
  const swing=max(0,(phase-stance)/(1-stance));
  const flow=smooth(swing,0,.27)*(1-smooth(swing,.76,1));
  let distance=front+span*min(1,support),lift=0;
  const roll=toe*smooth(support,.63,1.265)+(1-blend)*(
    .045*sin(PI*smooth(support,.785,.966))-(boy?.041:.104)*sin(PI*smooth(support,.925,1.184)));
  let pitch=heel*(1-smooth(support,0,.235))+roll;
  if(phase>=stance){
    const t=swing;
    const tangent=(1-t)**(5.8-4.05*blend)+t**(8-5*blend);
    distance=front+span*(1-smooth(t,0,1))+stride*(1-stance)*t*(1-t)*(1-2*t)*tangent;
    // The source ankle travels round the knee, not along an ellipse.
    const path=mix(w[11]*(boy?1.03:1.09),r[11]*.99,blend);
    distance=mix(distance,path*stride/(1.49+1.35*blend),flow*.84);
    distance-=(boy?.019:.026)*(1-blend)*sin(PI*smooth(t,0,.29));
    const knee=mix(w[13],r[13],blend);
    distance+=flow*.035*knee;
    pitch=roll+(heel-toe)*smooth(t,.14,.835)+.02*sin(PI*smooth(t,.68,1));
    const captured=mix((w[10]+(boy?.55:.35))*(boy?.58:.69),(r[10]+.57)*.56,blend);
    pitch=mix(pitch,max(-1.04,min(.26,captured)),flow*.84);
    const arch=sin(PI*t)**2;
    const y=mix(w[12]*(boy?.90:1.06),r[12]*.79,blend);
    // A toe-down shoe already raises the ankle. Add only the residual lift.
    const rollHeight=max(0,-(boy?.228:.157)*sin(pitch)+.106*(cos(pitch)-1));
    lift=mix(arch*(.034+.18*blend),max(.018*arch,y-rollHeight),flow*.82);
  }
  pitch*=weight;
  const pivot=pitch<0?(boy?.228:.157):-(boy?.066:.04);
  const h=boy?.10919:.10309;
  const c=cos(pitch),sine=sin(pitch);
  // Project the measured convex sole profile onto the ground normal.
  const dy=(boy
    ?max(h*c,.1088*c+.0596*sine,.1089*c-.158*sine,.1073*c-.192*sine,.1058*c-.204*sine,.1005*c-.2325*sine,.0997*c-.2353*sine,.0984*c-.238*sine)
    :max(h*c,.1028*c+.0392*sine,.1022*c+.0428*sine,.10285*c-.107*sine,.1016*c-.123*sine,.09945*c-.1385*sine,.0959*c-.159*sine,.09465*c-.1635*sine,.0928*c-.1668*sine))-h;
  const dz=h*sine+pivot*(c-1);
  const lateral=max(-.006,min(.026,mix(w[14],r[14],blend)*.45-.011))*flow;
  ankle.set(s*(.097+lateral*weight),.094+dy+lift*weight,distance*weight+dz);
  shoe.rotation.set(pitch,s*(boy?.13:.014)*weight,0);
  return dz;
}
