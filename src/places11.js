// Blender writes POIs in east/north/up. In the Web scene z points south.
// Keep the historical key so existing passports and room events still work.
export const pois=JSON.parse(document.getElementById('poi').textContent);
const [east,north]=pois.find(p=>p.id==='s_east').p;
export const shangde={x:east,z:-north};

// Metre offsets from the exported Shangde anchor. This is shared by the
// dismount trigger and the sound engine, including the round lecture hall.
export function insideShangde(p){
 const x=-(p.z+north),z=p.x-east;
 return Math.hypot(x-18,z-13)<13.4 || (x>-19&&x<6&&z>=2.5&&z<15.9);
}
