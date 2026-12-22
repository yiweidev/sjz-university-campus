// Profile heights in mm. +X points to the character's own right.
const rows=[[-110,5,67,49],[-106,18,83,29],[-99,32,88,1],[-85,47,89,-38],[-65,61,93,-60],[-42,73,95,-81],[-23,80,96,-94],[0,81,93,-104],[18,82,96,-109],[42,83,96,-108],[71,79,87,-100],[92,69,70,-89],[107,54,49,-75],[118,34,28,-47],[124,5,0,-9]];
export const steps=176, slices=240;
export function facePoint(i,j,boy) {
 const y=-110+234*i/steps, a=(j/slices-.5)*Math.PI*2;
 const k=rows.findIndex((r,q)=>q&&r[0]>=y);
 const [y0,w0,f0,b0]=rows[k-1], [y1,w1,f1,b1]=rows[k];
 const u=(y-y0)/(y1-y0);
 function interp(q){
  const A=rows[Math.max(0,k-2)],B=rows[k-1],C=rows[k],D=rows[Math.min(rows.length-1,k+1)];
  const m0=(C[q]-A[q])*(y1-y0)/(C[0]-A[0]),m1=(D[q]-B[q])*(y1-y0)/(D[0]-B[0]);
  return B[q]*(1-3*u*u+2*u*u*u)+C[q]*u*u*(3-2*u)+m0*u*(1-u)**2-m1*u*u*(1-u)
 }
 const w=interp(1)*(boy?1.046:1),f=interp(2),b=interp(3);
 const x=w*Math.sin(a), xx=Math.abs(x),c=Math.cos(a);
 let front=(b+f)/2+(f-b)/2*Math.sign(c)*Math.pow(Math.abs(c),c>0?.72:1);
 const spot=(cx,cy,dx,dy)=>Math.exp(-(((xx-cx)/dx)**2+((y-cy)/dy)**2));
 if(c>0){
  front+= 11*spot(0,-21,9,28)+15*spot(0,-40,10,8)+6*spot(10,-43,6,5)
   -5.4*spot(33,0,20,10)+4.5*spot(46,-20,18,17)+3*spot(37,14,27,8)
   +4*spot(0,-63,23,7)+3*spot(0,-90,16,10);
 }
 return {x,y,z:-front,a};
}
