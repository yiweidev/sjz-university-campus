import * as T from 'three';

const {PI, sin, cos, min, max} = Math;
const TAU=PI*2;
function random(seed) {
  return () => ((seed = (Math.imul(seed,1664525)+1013904223)>>>0)/4294967296);
}

// One local, repeatable texture for every tree. R encodes leaf lightness,
// G is the woody branch mask, B the warm tint of new growth.
function foliageAtlas(){
  const n=256, canvas=document.createElement('canvas');
  canvas.width=n*4;canvas.height=n*2;
  const ctx=canvas.getContext('2d'), rng=random(782);
  function line(x,y,u,v,w){
    ctx.strokeStyle='rgb(166,255,90)';ctx.lineWidth=w;
    ctx.beginPath();ctx.moveTo(x,y);ctx.lineTo(u,v);ctx.stroke();
  }
  function leaf(x,y,angle,r,b,lit){
    const c=Math.round(lit*173+65),tone=Math.round(rng()*150);
    ctx.setTransform(cos(angle),sin(angle),-sin(angle),cos(angle),x,y);
    ctx.fillStyle='rgb('+c+',0,'+tone+')';
    ctx.beginPath();ctx.moveTo(0,0);ctx.quadraticCurveTo(r*.36,b*1.83,r,b*.13);
    ctx.quadraticCurveTo(r*.41,-b*1.58,0,0);ctx.fill();
    if(b>3){
      ctx.fillStyle='rgba(255,0,130,.34)';
      ctx.beginPath();ctx.moveTo(0,0);ctx.quadraticCurveTo(r*.42,-b*1.54,r,b*.13);
      ctx.quadraticCurveTo(r*.41,b*.06,0,0);ctx.fill();
    }
    ctx.resetTransform();
  }
  for(let tile=0;tile<8;tile++){
    const x=n*(tile%4),y=n*(tile>>2);
    ctx.save();ctx.beginPath();ctx.rect(x+4,y+4,n-8,n-8);ctx.clip();
    if(tile===7){
      for(let j=0;j<100;j++){
        const a=rng()*2-1;
        leaf(x+128+a*82,y+251,-PI/2+a*.35+(rng()-.5)*.6,51+rng()*168,1+rng()*4,rng()*.79);
      }
    }else{
      const needle=tile===3, blossom=tile===4, drop=tile===5;
      const twigs=[];
      for(let k=0;k<(needle?23:19);k++){
        const a=(k+rng()*.5)*2.39996, r=Math.sqrt((k+1)/(needle?24:20))*(.72+rng()*.28);
        const u=x+128+102*cos(a)*r,v=y+126+100*sin(a)*r;
        const px=x+128+(rng()-.5)*34,py=y+157+rng()*43;
        line(x+126,y+205,px,py,3);line(px,py,u,v,1+rng()*1.6);
        twigs.push([u,v,px,py,a]);
      }
      for(const [u,v,px,py,a] of twigs){
        const amount=needle?27:18;
        for(let j=0;j<amount;j++){
          const t=.24+j/amount*.78;
          const xx=px*(1-t)+u*t, yy=py*(1-t)+v*t;
          const d=drop?PI*.46+(rng()-.5)*1.2:a+((j%2)*2-1)*(.46+rng()*1.16);
          leaf(xx,yy,d,(needle?16:drop?22:10)+rng()*11,
            needle?1.3:drop?3.2:blossom?7.5:4+rng()*4.6, min(1,rng()*.76+t*.26));
          if(blossom&&j>8&&j%2){
            for(let k=0;k<5;k++)leaf(xx,yy,k*TAU/5,7+rng()*5,4.8,.6+rng()*.4);
          }
        }
      }
    }
    ctx.restore();
  }
  const tex=new T.CanvasTexture(canvas);
  tex.anisotropy=2;
  return tex;
}

// The original Blender model contains closed branch tubes and many separate
// low-poly crowns. Connected components recover their exact local volume,
// species palette and growth direction without relying on GLB vertex ordering.
function components(g){
  const {position:p,color:c}=g.attributes;
  const idx=g.getIndex(), count=idx?.count??p.count;
  const root=Int32Array.from({length:p.count},(_,i)=>i);
  function find(i){while(root[i]!==i){root[i]=root[root[i]];i=root[i]}return i}
  for(let i=0;i<count;i+=3){
    const a=find(idx?idx.getX(i):i);
    root[find(idx?idx.getX(i+1):i+1)]=a;
    root[find(idx?idx.getX(i+2):i+2)]=a;
  }
  const parts=new Map();
  for(let i=0;i<p.count;i++){
    const k=find(i);
    if(!parts.has(k))parts.set(k,[]);
    parts.get(k).push(i);
  }
  const crowns=[], classify=new Float32Array(p.count);
  for(const indices of parts.values()){
    let red=0,green=0,blue=0;
    const bounds=new T.Box3(),point=new T.Vector3();
    for(const i of indices){
      bounds.expandByPoint(point.fromBufferAttribute(p,i));
      red+=c.getX(i);green+=c.getY(i);blue+=c.getZ(i);
    }
    const n=indices.length;
    red/=n;green/=n;blue/=n;
    if(red>green*1.18 && blue<green*.82 && red<.28)continue;
    const center=bounds.getCenter(new T.Vector3()), span=bounds.getSize(new T.Vector3());
    for(const i of indices)classify[i]=1;
    crowns.push({center,span,red,green,blue});
  }
  if(crowns.length<3)return null;
  g.setAttribute('canopy',new T.BufferAttribute(classify,1));
  return crowns;
}

function crownGeometry(parts,seed){
  const rng=random(seed),pos=[],uv=[],tints=[],indices=[];
  const shrub=parts.length<9;
  const pine=parts.length>=54;
  const willow=parts.filter(p=>p.span.y>.29&&p.span.y>p.span.x*1.8).length>=4;

  function panel(x,y,z,w,h,az,tilt,tile,r,g,b){
    const off=pos.length/3;
    const ax=cos(az)*w,azimuth=sin(az)*w;
    const bx=-sin(az)*sin(tilt)*h, bz=cos(az)*sin(tilt)*h, by=cos(tilt)*h;
    for(const [u,v] of [[0,0],[1,0],[1,1],[0,1]]){
      pos.push(x+ax*(u-.5)+bx*(v-.5),y+by*(v-.5),z+azimuth*(u-.5)+bz*(v-.5));
      uv.push((tile%4+u)*.25,(1-(tile>>2)+v)*.5);
      const exposure=(v ? .99 : .54)*(.92+rng()*.14);
      tints.push(r*exposure,g*exposure,b*exposure);
    }
    indices.push(off,off+1,off+2,off,off+2,off+3);
  }
  for(const {center:p,span,red:r,green:g,blue:b} of parts){
    const bloom=r>g*1.19;
    const hanging=willow&&span.y>.28;
    const offset=rng()*TAU;
    const width=max(span.x,span.z)*1.45,height=span.y*1.57;
    const size=shrub?12:pine?4:5;
    for(let j=0;j<size;j++){
      const az=offset+j*2.39996,horizontal=j===2&&!hanging;
      const tilt=horizontal?PI*(.36+rng()*.23):(rng()-.5)*(hanging ? .22 : 1.88);
      const w=width*(.67+rng()*.31),f=shrub ? .16 : .1;
      const h=horizontal?width:height*(.74+rng()*.33);
      const tile=bloom?4:hanging?5:pine?3:shrub?6:Math.floor(rng()*3);
      const light=(.32+.75*p.y)*(.65+rng()*.6)*(bloom?1.10:1.12);
      panel(p.x+sin(az)*width*f,p.y+height*(rng()-.5)*.16,p.z-cos(az)*width*f,
        w,h,az,tilt,tile,r*light*(bloom?1:.88),g*light,b*light*.9);
    }
  }
  if(!shrub){
    for(let j=0;j<8;j++){
      const a=j*2.39996,d=.043+rng()*.034,h=.016+rng()*.019;
      panel(cos(a)*d,h*.45,sin(a)*d,.049+rng()*.037,h,a+1.1,.09,7,.143,.226,.038);
    }
  }
  const geo=new T.BufferGeometry();
  geo.setAttribute('position',new T.Float32BufferAttribute(pos,3));
  geo.setAttribute('uv',new T.Float32BufferAttribute(uv,2));
  geo.setAttribute('color',new T.Float32BufferAttribute(tints,3));
  geo.setIndex(indices);
  return geo;
}

// The low mesh still casts the cached sun shadow. Only its hulls drop out in
// walking view, leaving the actual source trunks and all wooden forks intact.
function baseMaterial(range){
  const m=new T.MeshLambertMaterial({vertexColors:true});
  m.onBeforeCompile=sh=>{
    sh.uniforms.groveRange=range;
    sh.vertexShader='attribute float canopy; varying vec4 groveWood; uniform float groveRange;\n'+
      sh.vertexShader.replace('#include <project_vertex>',`
        #include <project_vertex>
        vec4 stem=modelMatrix*instanceMatrix[3];
        vec3 wp=(modelMatrix*instanceMatrix*vec4(transformed,1.)).xyz;
        float distanceToTree=distance(cameraPosition.xz,stem.xz);
        float visible=groveRange>0. && !isOrthographic ?
          smoothstep(groveRange*.825,groveRange*.97,distanceToTree) : 1.;
        groveWood=vec4(wp-stem.xyz,canopy*(1.+visible));
        if(canopy>.5 && visible<.001)gl_Position=vec4(2.,2.,2.,1.);
      `);
    sh.fragmentShader='varying vec4 groveWood;\n'+sh.fragmentShader.replace('#include <color_fragment>',`
      #include <color_fragment>
      vec3 bark=groveWood.xyz;
      if(groveWood.w<.5){
        float ridges=dot(bark.xz,vec2(223.,156.))+1.1*sin(dot(bark,vec3(21.,4.,-12.)));
        float sharp=1.-smoothstep(1.9,5.8,fwidth(ridges));
        float noise=sin(ridges)+.7*cos(1.86*ridges+.5*bark.y);
        float mottling = sin(bark.y*5.+cos(bark.x*28.)*2.)*sin(bark.z*33.+bark.x*22.);
        diffuseColor.rgb+=vec3(.034,.034,.025)*smoothstep(.24,.73,mottling);
        diffuseColor.rgb*=vec3(1.02,1.27,1.37)*(1.13+sharp*noise*.24);
        float roots=smoothstep(0.,.68,bark.y);
        diffuseColor.rgb*=.58+.42*roots;
      }else{
        // The two representations dissolve into one another in a short
        // overlap zone. Pin the transition to the model instead of the screen.
        vec3 n=fract(floor(bark*5.7)*vec3(.173,.391,.219));
        n+=dot(n,n.yxz+21.53);
        float seed=fract((n.x+n.y)*n.z);
        if(seed>groveWood.w-.99)discard;
        float pattern=dot(bark,vec3(8.1,18.3,16.1));
        float crown=sin(pattern)*cos(dot(bark,vec3(-22.,13.,6.)));
        diffuseColor.rgb*=vec3(.68,.79,.67)*(.85+.3*seed+.48*crown*(1.-smoothstep(.65,3.,fwidth(pattern))));
      }
    `);
  };
  return m;
}

// Pattern the existing shadow hulls instead of drawing hundreds of
// thousands of cutout leaves for each shadow refresh. A world-space noise
// field keeps sun flecks fixed as the camera moves.
function shadowMaterial(){
  const depth=new T.MeshDepthMaterial({depthPacking:T.RGBADepthPacking});
  depth.onBeforeCompile=sh=>{
    sh.vertexShader='attribute float canopy; varying vec4 groveShadow;\n'+
      sh.vertexShader.replace('#include <project_vertex>',`
        #include <project_vertex>
        groveShadow=vec4((modelMatrix*instanceMatrix*vec4(transformed,1.)).xyz,canopy);
      `);
    sh.fragmentShader='varying vec4 groveShadow;\n'+sh.fragmentShader.replace('#include <clipping_planes_fragment>',`
      #include <clipping_planes_fragment>
      if(groveShadow.w>.5){
        vec3 grain=fract(floor(groveShadow.xyz*8.9)*vec3(.1031,.1137,.0973));
        grain+=dot(grain,grain.yzx+33.33);
        if(fract((grain.x+grain.y)*grain.z)<.58)discard;
      }
    `);
  };
  return depth;
}

function leafMaterial(range,time,night){
  const mat=new T.MeshBasicMaterial({map:foliageAtlas(),side:T.DoubleSide,vertexColors:true});
  mat.onBeforeCompile=sh=>{
    Object.assign(sh.uniforms,{groveRange:range,groveTime:time,groveNight:night});
    sh.vertexShader='uniform float groveRange,groveTime; varying vec3 groveLod,groveView;\n'+
      sh.vertexShader.replace('#include <project_vertex>',`
      vec3 trunk=(modelMatrix*instanceMatrix[3]).xyz;
      vec3 wp=(modelMatrix*instanceMatrix*vec4(transformed,1.)).xyz;
      vec3 offset=wp-trunk;
      float phase=groveTime*1.17+wp.x*.41+wp.z*.31;
      float sway=(.023*sin(phase)+.009*cos(phase*2.3+wp.y))*clamp(position.y*2.,0.,1.);
      wp.x+=sway; wp.z+=sway*.58;
      vec4 mvPosition=viewMatrix*vec4(wp,1.);
      gl_Position=projectionMatrix*mvPosition;
      groveView=mvPosition.xyz;
      float backlight=dot(normalize(offset+vec3(.0,-2.9,.0)+vec3(.0001)),normalize(vec3(.51,.88,.43)));
      float sun=pow(max(0.,backlight),1.78);
      float light=.53+.94*sun+.12*sin(trunk.x+trunk.z);
      float top=smoothstep(.3,1.,position.y);
      vColor.rgb*=vec3(.96+.12*sun,1.,1.09-.27*sun)*(light+.31*top);
      float dist=distance(cameraPosition.xz,trunk.xz);
      groveLod=vec3(smoothstep(groveRange*.85,groveRange,dist),length(mvPosition.xyz),wp.y);
      `);
    sh.fragmentShader='varying vec3 groveLod,groveView;uniform float groveNight;\n'+
      sh.fragmentShader.replace('#include <map_fragment>',`
        vec4 spray=texture2D(map,vMapUv);
        float depth=groveLod.y;
        // Preserve the branch silhouette under minification while keeping
        // individual leaf tips crisp when the camera passes underneath.
        float clip=mix(.46,.245,smoothstep(6.,48.,depth));
        float center=1.-smoothstep(.14,.65,length(groveView.xy)/max(.001,-groveView.z));
        float above=smoothstep(1.15,1.62,groveLod.z);
        float edge=1.-smoothstep(.65+3.1*above,1.25+3.8*above+.35*center,length(groveView));
        clip+=max(edge,groveLod.x)*.81;
        if(spray.a<clip)discard;

      `).replace('#include <color_fragment>',`
        #include <color_fragment>
        float amount=clamp(spray.x*2.03-.12,.1,1.79);
        vec3 leaf=diffuseColor.rgb*amount;
        leaf*=vec3(.81+.33*spray.z,1.02,.83+.09*spray.z);
        leaf=mix(leaf,vec3(.084,.059,.034),spray.y*.85);
        diffuseColor.rgb=mix(leaf,leaf*vec3(.185,.26,.39),groveNight);
      `);
  };
  return mat;
}

// Clipped, knee-high borders on the existing raised rectangular planters.
// Only trees in the labelled planter rows receive this understory.
function borders(trees,leaf,detail){
  const list=[],m=new T.Matrix4(),rng=random(26987);
  for(const tree of trees){
    for(let i=0;i<tree.count;i++){
      tree.getMatrixAt(i,m);
      const e=m.elements,x=e[12],z=e[14],h=e[13],middle=Math.abs(h-.94)<.01;
      if(!middle&&Math.abs(h-.88)>.01)continue;
      for(const side of [-1,1]){
        for(let j=0;j<13;j++){
          const u=x+(j-6)*.605+rng()*.11;
          const v=z+side*((middle?2.22:2.54)+rng()*.075);
          const y=middle?1.02:h;
          for(let layer=0;layer<2;layer++){
            const az=rng()*.57-.285+layer*1.4;
            const height=.44+rng()*.22;
            const transform=new T.Matrix4().makeRotationY(az)
              .scale(new T.Vector3(1.33,height,.8))
              .setPosition(u,y-.09,v);
            list.push(transform);
          }
        }
      }
    }
  }
  if(!list.length)return null;
  const g=new T.PlaneGeometry(1,1).translate(0,.5,0);
  const rgb=[],attr=g.attributes.uv;
  for(let i=0;i<attr.count;i++){
    const top=attr.getY(i);
    rgb.push(...(top?[.23,.39,.039]:[.034,.075,.008]));
    attr.setXY(i,(attr.getX(i)+2)*.25,top*.5);
  }
  g.setAttribute('color',new T.Float32BufferAttribute(rgb,3));
  const mesh=new T.InstancedMesh(g,leaf,list.length);
  list.forEach((m,i)=>mesh.setMatrixAt(i,m));
  mesh.name='Raised planter hedgerows';
  detail.add(mesh);
  return mesh;
}

function contactShadows(site,trees){
  const count=trees.reduce((n,b)=>n+b.count,0);
  const plane=new T.PlaneGeometry(1,1).rotateX(-PI/2);
  const shade=new T.MeshBasicMaterial({
    color:0x132011,transparent:true,opacity:.72,depthWrite:false,
    polygonOffset:true,polygonOffsetFactor:-1,polygonOffsetUnits:-1
  });
  shade.onBeforeCompile=sh=>{
    sh.vertexShader='varying vec2 rootUv;\n'+sh.vertexShader.replace('#include <uv_vertex>','#include <uv_vertex>\nrootUv=uv-.5;');
    sh.fragmentShader='varying vec2 rootUv;\n'+sh.fragmentShader.replace('#include <color_fragment>',`
      #include <color_fragment>
      float d=length(rootUv);
      diffuseColor.a*=.38*exp(-23.*d*d)+.62*exp(-172.*d*d);
    `);
  };
  const mesh=new T.InstancedMesh(plane,shade,count);
  const m=new T.Matrix4();
  let n=0;
  for(const batch of trees)for(let i=0;i<batch.count;i++){
    batch.getMatrixAt(i,m);
    const e=m.elements, w=min(5.75,.72*e[5]), x=e[12], y=e[13], z=e[14];
    m.makeScale(w,1,w).setPosition(x,y+.012,z);
    mesh.setMatrixAt(n++,m);
  }
  mesh.name='Tree contact shadows';
  site.add(mesh);
  return mesh;
}

// Scatter leaf sprays over the *actual* hand-clipped shrub triangles. The
// original solids still provide the distant silhouette, shadows and collisions.
// Each cell contributes one contiguous block of matrices when the viewer moves.
function topiary(sites,leaf,detail){
 const rng=random(953481),a=new T.Vector3(),b=a.clone(),c=a.clone(),n=a.clone(),p=a.clone();
 const matrix=new T.Matrix4(),quat=new T.Quaternion(),angles=new T.Euler(),scale=a.clone();
 const batches=[];
 for(const [site,group] of Object.entries(sites)){
  for(const pine of [false,true]){
   const cells=new Map();
   let total=0;
   for(const ob of group.children){
    if(!ob.isMesh||!(pine?/^SJ_pine(Deep|Mid|Light)$/:/^SJ_leaf(Shade|Olive|Fresh|Tip)$/).test(ob.material?.name))continue;
    const g=ob.geometry,ps=g.attributes.position,ii=g.getIndex();
    const count=ii?ii.count:ps.count,col=ob.material.color;
    const get=(target,i)=>target.fromBufferAttribute(ps,ii?ii.getX(i):i).applyMatrix4(ob.matrix);
    for(let k=0;k<count;k+=3){
     get(a,k);get(b,k+1).sub(a);get(c,k+2).sub(a);
     n.crossVectors(b,c);
     const area=n.length()*.5;
     if(area<.00001)continue;
     n.normalize();
     if(n.y<-.42)continue;
     const samples=Math.min(28,Math.floor(area*(pine?7.2:5.1)+rng()));
     for(let j=0;j<samples;j++){
      let u=rng(),v=rng();
      if(u+v>1){u=1-u;v=1-v}
      p.copy(a).addScaledVector(b,u).addScaledVector(c,v).addScaledVector(n,.041+rng()*.037);
      const w=(pine?.63:.76)*(.67+rng()*.71);
      angles.set((rng()-.42)*1.99,TAU*rng(),rng()*.96-.48,'YXZ');
      matrix.compose(p,quat.setFromEuler(angles),scale.set(w,w*(.65+.49*rng()),w));
      const cx=Math.floor(p.x/14),cz=Math.floor(p.z/14),key=cx*1000+cz;
      if(!cells.has(key))cells.set(key,{x:cx*14+7,z:cz*14+7,m:[],color:[]});
      const cell=cells.get(key);
      cell.m.push(...matrix.elements);
      const light=(pine?2.14:1.91)*(.67+rng()*.56)*(.89+.19*n.y);
      cell.color.push(col.r*light,col.g*light,col.b*light);
      total++;
     }
    }
   }
   if(!total)continue;
   const geom=new T.PlaneGeometry(1,1),uv=geom.attributes.uv,colors=[];
   for(let i=0;i<uv.count;i++){
    const y=uv.getY(i),c=.76+.34*y;
    colors.push(c,c,c);
    uv.setXY(i,(uv.getX(i)+(pine?3:1))*.25,(y+1)*.5);
   }
   geom.setAttribute('color',new T.Float32BufferAttribute(colors,3));
   const ob=new T.InstancedMesh(geom,leaf,total);
   ob.name=pine?'Cloud pine needles':'Boxwood leaves';
   ob.instanceMatrix.setUsage(T.DynamicDrawUsage);
   ob.instanceColor=new T.InstancedBufferAttribute(new Float32Array(total*3),3).setUsage(T.DynamicDrawUsage);
   ob.frustumCulled=false;ob.userData.visualOnly=true;detail.add(ob);
   const blocks=[...cells.values()].map(d=>({x:d.x,z:d.z,m:new Float32Array(d.m),color:new Float32Array(d.color)}));
   batches.push({ob,blocks,site});
  }
 }
 let oldX=Infinity,oldZ,oldR,oldSite;
 return (pos,site,range)=>{
   if(oldR===range&&oldSite===site&&Math.abs(oldX-pos.x)<4&&Math.abs(oldZ-pos.z)<4)return;
   oldX=pos.x;oldZ=pos.z;oldR=range;oldSite=site;
   for(const b of batches){
    const ob=b.ob;ob.visible=b.site===site&&range>0;if(!ob.visible)continue;
    let count=0;
    for(const cell of b.blocks){
     if((pos.x-cell.x)**2+(pos.z-cell.z)**2>(range+16)**2)continue;
     ob.instanceMatrix.array.set(cell.m,16*count);ob.instanceColor.array.set(cell.color,3*count);
     count+=cell.color.length/3;
    }
    ob.count=count;ob.visible=count>0;
    if(count)for(const a of [ob.instanceMatrix,ob.instanceColor]){
     a.clearUpdateRanges();a.addUpdateRange(0,count*a.itemSize);a.needsUpdate=true;
    }
   }
 };
}

// A camera-stable far silhouette fitted to each tree's actual distribution of
// crown vertices. Keep trunks and species colours. Walk mode only, beyond the
// near shadow camera. The overview and collisions use the source instances.
function farCanopy(parts){
 const pos=[],rgb=[],idx=[],bounds=new T.Box3(),tmp=new T.Vector3(),tint=new T.Color(0,0,0);
 let area=0;
 for(const {center,span,red,green,blue} of parts){
  bounds.expandByPoint(tmp.copy(span).multiplyScalar(-.5).add(center));
  bounds.expandByPoint(tmp.copy(span).multiplyScalar(.5).add(center));
  const w=span.y*(span.z+span.x);
  area+=w;tint.r+=w*red;tint.g+=w*green;tint.b+=w*blue;
 }
 tint.multiplyScalar(1/Math.max(.000001,area));
 const size=bounds.getSize(new T.Vector3()),center=bounds.getCenter(new T.Vector3());
 const slender=size.y>1.54*Math.max(size.x,size.z);
 function ring(cx,y,cz,rx,rz,detail,colour,exposure,phase){
  const base=pos.length/3;
  for(let j=0;j<detail;j++){
   const t=TAU*(j+phase)/detail;
   const r=1+.057*cos(j*4.613+phase),tone=exposure*(1+.084*sin(1.757*j));
   pos.push(cx+rx*r*cos(t),y,cz+rz*r*sin(t));
   rgb.push(colour.r*tone,colour.g*tone,colour.b*tone);
  }
  return base;
 }
 function band(lo,hi,count){
  for(let j=0;j<count;j++){
   const k=(j+1)%count;idx.push(lo+j,hi+j,lo+k,lo+k,hi+j,hi+k);
  }
 }
 const bark=new T.Color(0x655242);
 band(ring(0,0,0,.022,.022,4,bark,.78,0),ring(center.x,center.y,center.z,.012,.012,4,bark,1.,0),4);
 const n=8;
 let last;
 for(const [y,r,l,i] of [[0,.29,.66,.0],[slender?.17:.29,.988,.84,.31],[slender?.56:.73,slender?.65:.91,1.13,0],[1,.22,1.2,.27]]){
  const row=ring(center.x,bounds.min.y+size.y*y,center.z,size.x*r*.503,size.z*r*.506,n,tint,l,i);
  if(last!==undefined)band(last,row,n);
  else for(let k=1;k<n-1;k++)idx.push(row,row+k,row+k+1);
  last=row;
 }
 for(let k=1;k<n-1;k++)idx.push(last,last+k+1,last+k);
 const g=new T.BufferGeometry();
 g.setAttribute('position',new T.Float32BufferAttribute(pos,3));
 g.setAttribute('color',new T.Float32BufferAttribute(rgb,3));
 g.setIndex(idx);g.computeVertexNormals();return g;
}

export function grove(sites,trees,scene){
  const range={value:0},time={value:0},dark={value:0};
  const hull=baseMaterial(range),leaf=leafMaterial(range,time,dark),shadow=shadowMaterial();
  const library=new Map(),batches=[];
  const matte=new T.MeshLambertMaterial({vertexColors:true});
  const detail=new T.Group();detail.name='Boughs and understory';scene.add(detail);
  for(const source of trees){
    const g=source.geometry;
    if(!g.attributes.color)continue;
    if(!library.has(g)){
      const parts=components(g);
      library.set(g,parts?{near:crownGeometry(parts,9773+library.size*503),far:farCanopy(parts)}:null);
    }
    const variant=library.get(g);if(!variant)continue;
    source.material=hull;
    source.customDepthMaterial=shadow;
    const leaves=new T.InstancedMesh(variant.near,leaf,source.count);
    const distant=new T.InstancedMesh(variant.far,matte,source.count);
    distant.frustumCulled=false;distant.name='Far canopy';
    distant.instanceMatrix.setUsage(T.DynamicDrawUsage);
    detail.add(distant);
    leaves.instanceMatrix.setUsage(T.DynamicDrawUsage);
    leaves.frustumCulled=false;
    leaves.name='Crown sprays';
    detail.add(leaves);
    // Keep authored transforms intact for trunk collision, minimap and overview.
    const all=source.instanceMatrix;
    const reduced=new T.InstancedBufferAttribute(new Float32Array(all.array.length),16);
    reduced.setUsage(T.DynamicDrawUsage);
    batches.push({source,leaves,all,reduced,distant});
  }
  const shrubs=topiary(sites,leaf,detail);
  const hedge=borders(trees.filter(t=>t.parent===sites.s),leaf,detail);
  const contacts=Object.fromEntries(Object.entries(sites).map(([name,site])=>{
    const list=trees.filter(t=>t.parent===site);
    return [name,contactShadows(site,list)];
  }));
  const frustum=new T.Frustum(), clip=new T.Matrix4(), ball=new T.Sphere();
  return (cam,site,active,quality,elapsed,night)=>{
    dark.value=night?1:0;time.value=elapsed;
    range.value=active?(quality==='超清'?124:quality==='流畅'?52:90):0;
    detail.visible=active;
    shrubs(cam.position,site,range.value);
    if(hedge)hedge.visible=site==='s';
    for(const [name,mesh] of Object.entries(contacts))mesh.visible=active&&name===site;
    if(!active){
      for(const {source,all} of batches){source.instanceMatrix=all;source.count=all.count}
      return;
    }
    cam.updateMatrixWorld();
    frustum.setFromProjectionMatrix(clip.multiplyMatrices(cam.projectionMatrix,cam.matrixWorldInverse));
    const r2=range.value*range.value;
    // Keep nearby trees behind the camera as shadow casters. Distant crowns
    // outside the view never reach the GPU in walk mode.
    const maxDist=quality==='流畅'?475:quality==='超清'?1030:770;
    const farStart=quality==='流畅'?102:quality==='超清'?218:147;
    for(const {source,leaves,all,reduced,distant} of batches){
      leaves.visible=false;distant.visible=false;
      if(source.parent!==sites[site]||!source.visible)continue;
      const a=all.array,b=leaves.instanceMatrix.array,c=reduced.array;
      const far=distant.instanceMatrix.array;
      let n=0, drawn=0,distantCount=0;
      for(let i=0;i<a.length;i+=16){
        const x=a[i+12],z=a[i+14],dx=x-cam.position.x,dz=z-cam.position.z;
        const d2=dx*dx+dz*dz;
        if(d2>maxDist*maxDist)continue;
        const h=a[i+5];
        ball.center.set(x,a[i+13]+h*.5,z);
        ball.radius=h*1.22;
        const seen=frustum.intersectsSphere(ball);
        if(!seen&&d2>52*52)continue;
        if(d2>farStart*farStart){
          for(let k=0;k<16;k++)far[distantCount++]=a[i+k];
          continue;
        }
        for(let k=0;k<16;k++)c[drawn++]=a[i+k];
        if(seen&&d2<=r2)for(let k=0;k<16;k++)b[n++]=a[i+k];
      }
      distant.count=distantCount/16;
      if(distantCount){
        distant.visible=true;
        distant.instanceMatrix.clearUpdateRanges();
        distant.instanceMatrix.addUpdateRange(0,distantCount);distant.instanceMatrix.needsUpdate=true;
      }
      source.instanceMatrix=reduced;source.count=drawn/16;
      if(drawn){
        reduced.clearUpdateRanges();reduced.addUpdateRange(0,drawn);reduced.needsUpdate=true;
      }
      leaves.count=n/16;
      if(n){
        leaves.visible=true;
        leaves.instanceMatrix.clearUpdateRanges();
        leaves.instanceMatrix.addUpdateRange(0,n);
        leaves.instanceMatrix.needsUpdate=true;
      }
    }
  };
}
