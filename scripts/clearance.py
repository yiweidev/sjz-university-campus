"""Sample central trajectory, wing vertices and faces against static campus."""
import bpy,json
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from pathlib import Path
root=Path(__file__).resolve().parents[1]
trace=json.loads((root/'qa/film/trajectory.json').read_text())
scene=bpy.context.scene
glider=bpy.data.objects['主角 · 暖橙纸飞机']
# Keep only geometry inside the swept flight corridor, without modifying the scene.
bounds=[]
for row in trace:
 if min(row[4],row[7])<62:
  for j in [2,5]:
   x,y,z=row[j:j+3];bounds.append((x,y,z))
vertices=[];polys=[];owners=[];boxes=set()
for x,y,z in bounds:
 for i in range(-1,2):
  for j in range(-1,2):boxes.add((int(x//25)+i,int(y//25)+j))
for o in bpy.data.collections['01 南校区'].all_objects:
 if o.type!='MESH':continue
 if o.name.startswith('Flora') and (int(o.location.x//25),int(o.location.y//25)) not in boxes:continue
 start=len(vertices)
 M=o.matrix_world;vertices.extend(tuple(M@v.co) for v in o.data.vertices)
 polys.extend(tuple(v+start for v in f.vertices) for f in o.data.polygons)
 owners.extend([o.name]*len(o.data.polygons))
tree=BVHTree.FromPolygons(vertices,polys)
out=[];last=None;lastpos=[];hits=[]
actions=glider.animation_data.action.layers[0].strips[0].channelbags[0]
rot=sorted([f for f in actions.fcurves if f.data_path=='rotation_quaternion'],key=lambda f:f.array_index)
from mathutils import Quaternion
corners={tuple(v.co) for v in glider.data.vertices}
for row in trace:
 fr,k=row[:2];eye=Vector(row[2:5]);pos=Vector(row[5:8]);near=row[8]
 ori=Quaternion(tuple(f.evaluate(fr) for f in rot))
 pts=[eye,pos]+[pos+ori@Vector(v) for v in corners]
 ds=[tree.find_nearest(v) for v in pts]
 oc=tree.ray_cast(eye,(pos-eye).normalized(),(pos-eye).length)
 if oc[2]!=None:hits.append((fr,'occluded',owners[oc[2]]))
 if last==k:
  for j,(a,b) in enumerate(zip(lastpos,pts)):
   d=b-a
   hit=tree.ray_cast(a,d.normalized(),d.length)
   if hit[2]!=None:hits.append((fr,'crossing',owners[hit[2]]))
 last=k;lastpos=pts
 nearest=min(ds[1:],key=lambda t:t[3])
 out.append([fr,k,round(ds[0][3]-near,3),round(nearest[3],3),owners[nearest[2]]])
d=dict(checked_frames=len(out),camera_min_by_shot=[min((x[2],x[0]) for x in out if x[1]==i) for i in range(1,7)],paper_min_by_shot=[min((x[3],x[0],x[4]) for x in out if x[1]==i) for i in range(1,7)],hits=hits)
print('CLEARANCE',str(d)[:900],flush=True)
(root/'qa/film/clearance.json').write_text(json.dumps(d,ensure_ascii=False,indent=2),encoding='utf8')
