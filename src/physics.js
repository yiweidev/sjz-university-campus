import * as T from 'three';
import { MeshBVH } from 'three-mesh-bvh';

// A position-only copy keeps BVH index reordering away from the rendered GLB.
// MatrixWorld applies even to whichever campus is currently hidden.
function collider(meshes) {
  let n=0,m=0;
  for(const {geometry:g} of meshes){
    n+=g.attributes.position.count;
    m+=g.index?.count ?? g.attributes.position.count;
  }
  if(!n) return null;
  const xyz=new Float32Array(3*n),idx=new Uint32Array(m),v=new T.Vector3();
  n=m=0;
  for(const o of meshes){
    o.updateWorldMatrix(true,false);
    const {index,attributes:{position}}=o.geometry;
    for(let i=0;i<position.count;i++){
      v.fromBufferAttribute(position,i).applyMatrix4(o.matrixWorld).toArray(xyz,3*(n+i));
    }
    const count=index?.count ?? position.count;
    for(let i=0;i<count;i++) idx[m++]=n+(index?index.getX(i):i);
    n+=position.count;
  }
  const geo=new T.BufferGeometry();
  geo.setAttribute('position',new T.BufferAttribute(xyz,3));
  geo.setIndex(new T.BufferAttribute(idx,1));
  return new MeshBVH(geo,{maxLeafTris:10});
}

export function buildPhysics(meshes,trunks=[]) {
  const bvh=collider(meshes), grid=new Map(), cell=4;
  const {floor,max,min,sqrt,abs,hypot}=Math, down=new T.Vector3(0,-1,0);
  const ray=new T.Ray(), box=new T.Box3(), body=new T.Line3();
  const wall=new T.Vector3(),axis=new T.Vector3(),dir=new T.Vector3(),side=new T.Vector3();
  const key=(x,z)=>x+65536*z;
  let treeMargin=0;
  for(const t of trunks){
    const k=key(floor(t.x/cell),floor(t.z/cell));
    if(!grid.has(k))grid.set(k,[]);
    grid.get(k).push(t);
    treeMargin=max(treeMargin,t.r);
  }
  function nearby(x0,z0,x1,z1,fn){
    const i0=floor((min(x0,x1)-treeMargin)/cell),i1=floor((max(x0,x1)+treeMargin)/cell);
    const j0=floor((min(z0,z1)-treeMargin)/cell),j1=floor((max(z0,z1)+treeMargin)/cell);
    for(let i=i0;i<=i1;i++) for(let j=j0;j<=j1;j++){
      const list=grid.get(key(i,j));
      if(list) for(const t of list)fn(t);
    }
  }
  function ground(x,z,y) {
    if(y<0||!bvh)return null;
    ray.origin.set(x,y+.0001,z);
    ray.direction.copy(down);
    // Front faces only. A ray inside a wall must not stand on its underside.
    const hit=bvh.raycastFirst(ray,T.FrontSide,0,y+.00011);
    return hit && hit.point.y>=-1e-6 ? max(0,hit.point.y) : null;
  }

  let radius,feet,crown,sill,deepest,pushX,pushZ;
  function resolve(dx,dz,r){
    const d=hypot(dx,dz),depth=r-d;
    if(depth<=deepest||d<1e-7)return;
    deepest=depth;
    pushX=(depth+.0005)*dx/d;
    pushZ=(depth+.0005)*dz/d;
  }
  const query={
    intersectsBounds:b=>b.intersectsBox(box),
    intersectsTriangle:t=>{
      const {a,b,c}=t;
      if(max(a.y,b.y,c.y)<=sill || min(a.y,b.y,c.y)>=crown) return false;
      if(t.closestPointToSegment(body,wall,axis)<radius) {
        const dy=wall.y-axis.y;
        resolve(axis.x-wall.x,axis.z-wall.z,sqrt(max(0,radius*radius-dy*dy)));
      }
      return false;
    }
  };
  function hitTree(t){
    if(t.y<crown && t.y+3.8>feet)
      resolve(body.start.x-t.x,body.start.z-t.z,radius+t.r);
  }
  // A short horizontal capsule move. A raised ankle cutoff lets the controller
  // mount a single riser, while a falling player keeps full side collisions.
  function step(pos,delta,riding=false,grounded=true){
    const oldX=pos.x,oldZ=pos.z;
    let x=oldX+delta.x,z=oldZ+delta.z;
    radius=riding ? .46 : .298;
    feet=pos.y;
    crown=feet+(riding?1.8:1.72);
    sill=feet+(grounded?.3001:.001);
    for(let iter=0;iter<5;iter++){
      body.start.set(x,feet+radius,z);
      body.end.set(x,crown-radius,z);
      box.min.set(x-radius,sill,z-radius);
      box.max.set(x+radius,crown,z+radius);
      deepest=0;
      bvh?.shapecast(query);
      nearby(box.min.x,box.min.z,box.max.x,box.max.z,hitTree);
      if(!deepest)break;
      x+=pushX;z+=pushZ;
    }
    const limit=grounded?sill:feet;
    let floorY=ground(x,z,limit);
    // No floor means an edge of the model. Try the tangential component.
    if(floorY===null){
      floorY=ground(oldX,z,limit);
      if(floorY!==null)x=oldX;
      else{
        floorY=ground(x,oldZ,limit);
        if(floorY===null)return;
        z=oldZ;
      }
    }
    pos.x=x;pos.z=z;
    if(grounded && floorY>=feet-.305)pos.y=floorY;
  }

  // Cast the camera's sightline and two shoulder rays. Side rays protect the
  // near-plane corners when the player turns beside a wall.
  function shorten(focus,desired){
    dir.subVectors(desired,focus);
    const len=dir.length();
    if(len<.001) return desired.clone();
    dir.multiplyScalar(1/len);
    side.set(-dir.z,0,dir.x).normalize();
    ray.direction.copy(dir);
    let distance=len;
    for(const offset of [0,-.1,.1]){
      ray.origin.copy(focus).addScaledVector(side,offset);
      const hit=bvh?.raycastFirst(ray,T.DoubleSide,.001,distance+.18);
      if(hit)distance=min(distance,max(0,hit.distance-.18));
    }
    const h2=dir.x*dir.x+dir.z*dir.z;
    if(h2>1e-7)nearby(focus.x,focus.z,desired.x,desired.z,t=>{
      const dx=t.x-focus.x,dz=t.z-focus.z,proj=dx*dir.x+dz*dir.z;
      const r=t.r+.1,disc=proj*proj-h2*(dx*dx+dz*dz-r*r);
      if(disc<=0)return;
      const d=(proj-sqrt(disc))/h2,y=focus.y+d*dir.y;
      if(d>=0&&d<distance&&y>=t.y&&y<t.y+3.8)distance=max(0,d-.07);
    });
    return focus.clone().addScaledVector(dir,distance);
  }
  return {ground,step,shorten};
}
