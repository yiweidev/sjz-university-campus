// The fixture coordinates are the same as scripts/shop07.py. All packaging,
// headers and till screens are generated once on approach, in one draw call.
import {panels,print,releasePanels,contact12} from './levels12.js';
const wrappers=['#f3b131','#c51c23','#769d45','#e36422','#189090','#d8587a','#295794','#733929','#e3d4b6'];
const goods=['香脆','山楂','青梅','薯片','海苔','软糖','曲奇','可可','米饼'];
const offers=['好想来','品牌零食','分享装','人气精选','好想来','休闲零食','今日推荐'];
function paint(c,p,w,h){
 const {type,t}=p;
 const rect=(col,x=0,y=0,a=w,b=h)=>{c.fillStyle=col;c.fillRect(x,y,a,b)};
 const line=(label,y,size,color)=>print(c,label,w/2,y,size,color,'center',w*.94);
 if(type==='pack'){
   const k=+t,light=k===0||k===8;
   const g=c.createLinearGradient(0,0,w,0);
   g.addColorStop(0,'#0004');g.addColorStop(.18,'#fff1');g.addColorStop(.28,'#fff4');g.addColorStop(.7,'#fff0');g.addColorStop(1,'#0004');
   rect(wrappers[k]);
   c.fillStyle=light?'#9c2b1b':'#fff2ce';c.beginPath();
   c.moveTo(0,h*.2);c.lineTo(w,h*.14);c.lineTo(w,h*.43);c.lineTo(0,h*.51);c.fill();
   line(goods[k],h*.326,w*.209,light?'#fff5e0':'#78201d');
   for(let j=0;j<4;j++){
     c.beginPath();c.ellipse(w*(.25+j*.163),h*(.721-.072*(j%2)),w*.17,h*(.105+.015*(j%2)),j*1.27,0,Math.PI*2);
     c.fillStyle=['#d48632','#fcd987','#f1b950','#ffe39b'][j];c.fill();c.strokeStyle='#894519';c.lineWidth=1.8;c.stroke();
   }
   for(let i=0;i<w;i+=4){rect('#fff5',i,1,2,5);rect('#40251366',i,h-6,2,5)}
   rect(g);
 }else if(type==='flag'){
   rect('#d61c23');rect('#a80e15',0,h*.76,w,h*.24);
   line(t,h*.397,h*.41);line('来 来 来  ·  好 想 来',h*.87,h*.172,'#ffe5ab');
 }else if(type==='wall'){
   rect('#bd1e28');line('·   '+t+'   ·',h*.5,h*.63);
 }else if(type==='till'){
   rect('#e6ece7');rect('#b32224',0,0,w,h*.26);line('好想来  /  收银',h*.132,h*.172);
   for(let i=0;i<3;i++){
     print(c,['冰镇饮料','薯片','火腿肠'][i],8,h*(.394+.224*i),h*.119,'#33494a','left');
     rect('#96a6a4',w*.64,h*(.37+i*.224),w*.3,3);
   }
 }else{
   rect('#f5e8c8');line(t,h*.5,h*.56,'#832823');
 }
}
function fit(){
 const list=[];
 function add(type,t,x,y,z,nx,nz,w,h,res){
   list.push({type,t,key:type+t,x:x-441.3,y:z,z:y-619,nx,nz,w,h,res});
 }
 for(const s of [-1,1]){
   for(let j=0;j<3;j++){
     for(let i=0;i<7;i++)add('flag',offers[(i+j*2)%7],430+(i-3)*2.2,[1110.31,1113.51,1116.988][j]+s*.028,3.355-.055*((i+j)%2),0,s,.876,.376,224);
     add('wall',['休闲零食','好想来   品牌零食','糕点饼干'][j],430+7.958*s,1113.82+(j-1)*3.62,3.09,-s,0,3.57,.582,312);
   }
   for(const [i,x] of [425.12,428.2,431.8,434.88].entries()){
     for(let j=0;j<4;j++){
       for(let k=0;k<22;k++){
         const y=1113.53+(k-10.5)*5.49/22,f=Math.floor(k/3),h=.233+.017*((j*7+i*2+f)%4),g=(i*3+j*4+f)%9;
         add('pack',g,x+s*.369,y,.364+j*.36+h/2,s,0,.216,h-.004,112);
         if(k%3===1)add('label',goods[g],x+s*.473,y,.349+j*.36,s,0,.18,.058,92);
       }
       for(let k=0;k<5;k++)add('pack',(j+i*2+Math.floor(k/3))%9,x+(k-2)*.186,1113.53+s*3.005,.505+j*.349,0,s,.171,.248,112);
     }
   }
   for(let j=0;j<6;j++)for(let k=0;k<30;k++)
     add('pack',(Math.floor(k/3)+j+2)%9,430+s*7.031,1113.656+(k-14.5)*.30,.456+j*.356,-s,0,.272,.259,112);
 }
 for(const x of [433.99,435.73])add('till','',x,1118.181,1.532,0,-1,.517,.306,224);
 return panels(list,paint);
}
export function market12(site){
 const footprint=[[434.9,1118.4,3.54,1.023],[430,1108.45,14.85,.913],
    [422.49,1113.656,.94,9.1],[437.51,1113.656,.94,9.1],[425.151,1118.342,2.19,.99],
    ...[425.12,428.2,431.8,434.88].map(x=>[x,1113.53,.91,6.12])];
 let mesh,shadow;
 function update(pos){
   const d=pos?Math.hypot(pos.x+11.3,pos.z-494.8):Infinity;
   if(!mesh&&d<28){mesh=fit();shadow=contact12(footprint,{origin:[-441.3,-619],u:[1,0],v:[0,1],levels:[.18]},0);site.add(mesh,shadow)}
   if(mesh&&d>42){releasePanels(shadow);releasePanels(mesh);mesh=shadow=null}
 }
 update.state=()=>mesh?.geometry.index.count/6||0;
 return update;
}
