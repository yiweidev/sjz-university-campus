import sys
from contextlib import contextmanager
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from base import *
for folder in ['dist','data','model','qa']:(ROOT/folder).mkdir(exist_ok=True)
from campus import gates,library,teaching
from teaching07 import shangde,training
from detail import bench, sail_lamp, banner_lamp, magnolia_lamp, road_sign
from landmarks import south_gate, avenues
from sport import build_sports
from streets10 import footprint, streets
from life10 import life
from hall10 import west,hall
from levels12 import build_wings
from grounds14 import landscape
def terrain(a):
 # Both the game and UE edge guards stop beyond the *far* sidewalk.
 a.poly(footprint(a.n),-.74,.74,'lawn')
def yard(a):
 b=a.box;t=a.tube
 # Register the gate approach before planting the row along Xueyuan Road.
 a.road([(411,1102),(410,1134)],10,False)
 # lanes, plaza, pedestrian links
 for line,w in [([(353,91),(678,83)],7),([(350,66),(350,531),(378,594),(416,672),(419,918),(411,1102)],10),([(190,209),(579,206),(587,904),(593.5,940),(593.5,1102)],8),([(190,206),(190,517),(251,621),(252,1107)],7),([(190,327),(693,327)],6),([(197,439),(315,439),(339,428),(690,428)],6),([(207,544),(583,544)],6),([(246,917),(704,917)],10),([(248,997),(419,997)],5),([(498,923),(501,1104)],5),([(686,69),(709,1102)],6)]:
  a.road(line,w,False,w>=10)
 for line in [[(72,287),(126,233),(187,205)],[(112,126),(194,143),(275,133),(351,201)],[(482,207),(479,217.68)],[(478,545),(478,640)],[(256,695),(421,695)],[(586,606),(464,607),(464,916)],[(461,859),(584,859)],[(399,899),(252,899)],[(245,593),(367,593)],[(365,1007),(365,1078.35)],[(188,285),(219,289),(253,289),(268,277),(320,277),(350,285)],[(570,353),(708,353)],[(569,400),(707,400)]]:a.road(line,3,True)
 from axis11 import paving,dry_deck,preserve_planting_stream
 a.group('s_plaza','中心广场',384,377,1,'景观','图书馆东侧的旱喷泉与主轴花坛。十处常青树花坛分成两组，中间留出贯穿教学区的南北步道。',[609,448,89,417,377,3])
 paving(a)
 dry_deck(a)
 for s in [-1,1]:
  y=377+s*29
  for x in (328,404,456,510,558,615):
   b(x,y,0,41,6.5,.45,'stone');b(x,y,.45,40.6,6,.43,'hedge')
   for i in range(-2,3):a.tree(x+i*8,y,R.uniform(5,8),'plane' if i else 'flower',.88)
   banner_lamp(a,x+21.8,y-s*3.7,4.9,True)
  for x in range(309,651,23):
   bench(a,x,y-s*4.3,s)
  for x in range(204,660,11):
   if 340<x<361 or 575<x<590:continue
   a.tree(x,377+s*42,R.uniform(7.5,11.5),'pine' if x%3==0 else ('flower' if x%5==0 else 'plane'))
 preserve_planting_stream()
 # Signature white twin-mast wind-sail plaza lights flanking the central square (refs 00, 08, 14)
 for x in (636,560,484,414,336):
  for y in (341,413):
   sail_lamp(a,x,y,11.4)
 for x in range(304,676,31):
  for y in [337,417]:
   if abs(x-350)>8 and abs(x-585)>8 and all(abs(x-sx)>7 for sx in (636,560,484,414,336)):
    banner_lamp(a,x,y,4.8,False)
 # Authentic blue stainless-steel campus street signs at main intersections (ref 12)
 road_sign(a,571,346,'博学路',True)
 road_sign(a,363,346,'博学路',True)
 road_sign(a,363,435,'崇实路',False)
 road_sign(a,425,910,'知行路',True)
 # Walkway details, trees, flower borders
 for p,q in [((371,98),(674,93)),((96,197),(331,197)),((193,217),(568,215)),((199,300),(199,511)),((338,87),(339,319)),((361,89),(361,318)),((338,440),(338,533)),((360,445),(360,535)),((573,221),(573,317)),((575,441),(575,532)),((602,209),(602,252)),((673,98),(677,319)),((685,461),(690,910)),((268,906),(683,906)),((266,930),(667,930)),((406,703),(407,891)),((431,684),(436,893)),((599,698),(602,900)),((267,1116),(707,1116)),((431,553),(431,651)),((246,550.5),(405,551)),((255,698),(404,698))]:
  a.row(p,q,8,R.uniform(7.2,10.2),R.choice(['plane','plane','pine','poplar']))
 for x,y,w,d,n in [(85,99,99,88,48),(204,91,122,100,49),(365,87,28,100,15),(600,102,62,127,54),(607,712,72,157,50),(361,243,27,70,21),(364,444,26,85,17),(444,556,118,38,20),(268,937,49,42,9),(439,689,17,206,23),(677,942,10,141,14),(604,336,49,10,6),(604,407,49,12,6)]:
  a.grove(x,y,w,d,n)
 for y in range(600,901,30):a.pole(424,y)
 for x in range(259,707,28):a.pole(x,924)
 for x,y in [(371,202),(480,199),(570,210),(350,545),(578,918),(469,917),(581,430)]:
  for k in range(7):b(x+1.2*k,y,.084,.54,6,.015,'#f5ead7')
 for x,y in [(97,265),(238,148),(277,139),(134,188),(621,144),(632,837),(621,597),(396,193),(513,571),(204,319),(290,447)]:
  a.grove(x,y,18,12,4,('flower','willow'),5.4)
@contextmanager
def orient_shangde(a):
 # Keep the lecture theatre in its authored coordinates, including all
 # solid meshes, writing and camera targets. Front faces the eastern path.
 old=a.pivot
 a.pivot=(629,307.8,300,480.5)
 try:
  yield
 finally:
  a.pivot=old

def other(a):
 b=a.box;t=a.tube;bl=a.block
 a.group('s_lab','实训楼',484,155,28,'教学','北侧 A、B 两座外廊环抱采光庭院。南面入口向西可上二至五层。B 座三楼有工程制图、人机工学和材料手工实训空间。室内布局根据课程资料推定。',[578,245,27,492,188,11])
 training(a)
 from facades11 import admin, shangde_yard
 state=R.getstate()
 admin(a)
 R.setstate(state)
 # Preserve the seeded variations of all subsequent buildings.
 R.choices(range(3),k=416)
 sail_lamp(a,322,452,11.2)
 west(a)
 with orient_shangde(a):
  # Historical key kept for old saves. The 2025 north-up exam plan
  # places Shangde SOUTH of the library, across from Shangxue.
  a.group('s_east','尚德楼 · 学术报告厅',635,292,26,'教学','图书馆南侧、尚学楼西侧的红砖建筑群。从东侧庭院进入，南段是带四道白纹的红砖塔楼，北段为弧形报告厅。从门厅向南可上楼至五层。入口与尺度按影像估计。',[618,358,26,633,298,11])
  # Rear north wing
  bl(634,268,68,16,5,'brick',fh=3.85)
  # Left (West) iconic 6-storey Shangde red-brick tower with 4 white top stripes & sky cutout (ref 06)
  b(607,298,0,15.5,21,23.6,'brick')
  b(599,296,0,8.2,17,19.8,'brick')
  b(602.5,296,.1,2.6,17.4,18.2,'tile')
  for f in range(4):
   for dx in (-2.2,2.2):
    b(594.86,296+dx,2.2+f*3.9,.25,1.8,2.2,'glass')
    b(614.83,296+dx,2.2+f*3.9,.25,1.8,2.2,'glass')
   for dx in (-2.35,2.35):
    b(598.96+dx,304.58,2.2+f*3.9,1.218,.229,2.262,'glass')
    b(598.96+dx,304.704,2.04+f*3.9,1.41,.261,.165,'tile')
   if f<2:
    for dx in (-1.9,-.961,.011,.973,1.921):
     b(598.875+dx,304.578,17.6+.474*(f%2),.289,.204,.29,'dark')
  # Four signature white horizontal relief bands at the crown of the red-brick tower
  for k in range(4):
   b(607,298,20.3+k*.78,15.75,21.25,.34,'tile')
  # Asymmetric rectangular sky-portal frame extending east from the tower top
  b(616.6,301,22.5,4.2,2.4,1.1,'brick')
  b(618.2,301,17.2,1.15,2.4,6.4,'brick')
  for k in range(4):b(616.6,301,20.3+k*.78,4.3,2.55,.28,'tile')
  # Lightning rod mast on tower peak & vertical gold 尚 德 楼 lettering
  t((605,305,23.6),(605,305,30.2),.065,'metal',6)
  a.text('尚\n德\n楼',607,308.62,13.8,1.48,'gold','S')
  b(613.5,304,.1,3.2,11.5,17.2,'dark')
  # Enter through the two-storey bridge into the round lecture hall.
  shangde(a)
  b(629,307.8,4.8,22,.3,3.1,'jadeglass')
  for k in range(-4,5):b(629+k*2.5,307.9,4.8,.38,.36,3.2,'tile')
  b(629,309.2,3.8,8.5,2.8,.28,'ivory')
  for k in range(-5,6):b(629+k*2.1,301,9.3,.24,11.5,.38,'metal')
  t((653,305,9.2),(653,305,12.2),13.9,'brick',32)
  t((653,305,12.2),(653,305,12.65),14.15,'tile',32)
  for i in range(11):
   ang=pi*.15+i*pi*.085
   cx,cy=653-13.65*cos(ang),305+13.65*sin(ang)
   t((cx,cy,0),(cx,cy,9.3),.28,'tile',10)
   b(cx,cy,12.3,.32,.65,1.15,'tile',ang)
 state=R.getstate()
 shangde_yard(a)
 R.setstate(state)
 a.group('s_paths11','行政楼南向入口铺装')
 a.road([(635.9,313.8),(635.9,345)],4.7,True)
 a.trees[:]=[p for p in a.trees if not (
  (224<a.cx+p[0]<333 and 438<a.cy-p[1]<519) or
  (316<a.cx+p[0]<351 and 465<a.cy-p[1]<497) or
  (589<a.cx+p[0]<674 and 248<a.cy-p[1]<327) or
  (632<a.cx+p[0]<640 and 320<a.cy-p[1]<358))]
 hall(a)
 a.group('s_life','学生生活区',558,1000,24,'生活','校园南端的学生公寓沿东西向成排分布。楼间小路连接运动区与生活服务设施。六栋公寓开放门厅、楼梯和六层示范寝室，室内按公开资料推定。',[772,1269,216,513,1018,0])
 from residence09 import residence
 from precincts11 import residence_threshold, residence_hardware, garden
 for y in [956,1002,1048]:
  for x in [547,639]:
   residence(a,x,y)
   residence_threshold(a,x,y)
   residence_hardware(a,x,y)
   a.group("s_paths11","学生公寓 · 宅间步道")
   for dy in (-14,14):a.row((x-35,y+dy),(x+35,y+dy),10,7.4,'plane')
   a.road([(x-43,y+21),(x+43,y+21)],3,True)
 a.trees[:]=[p for p in a.trees if not any(abs(a.cx+p[0]-x)<2.48 and 7.8<a.cy-p[1]-y<21 for x in (547,639) for y in (956,1002,1048))]
 life(a)
 # Keep the original random stream for parked vehicles, remove the old
 # ornamental grid and plant around the paths instead.
 count=len(a.trees)
 for i in range(4):a.row((336+i*19,1013),(336+i*19,1063),11,6.4,'pine')
 del a.trees[count:]
 garden(a)
 a.group('s_parking','生活区停车场',371,963,1.4,'生活','宿舍区西北侧的地面停车场。沿中央车道向南可到生活区横路。车位朝向参考俯视影像，车辆及停放数量为场景设计。',[415,1017,42,372,963,1])
 from parking08 import parking
 parking(a)
def southern():
 a=Model(False);terrain(a);yard(a);library(a);gates(a);teaching(a,-1);teaching(a,1);other(a)
 build_sports(a)
 a.box(521,865,0,69,16,.12,'walk')
 for i in range(6):a.box(496+10*i,866,.12,9,11,.16,'#679ab4')
 south_gate(a);avenues(a)
 from real13 import thin_crowns
 thin_crowns(a)
 streets(a)
 from real13 import track_wings
 track_wings(a,a.n)
 landscape(a)
 a.wings=build_wings(a)
 a.finish()
 return a


def northern():
 from north import build_north, north_paths
 a=Model(True);terrain(a)
 north_paths(a)
 build_north(a)
 a.group('n_sport','北区田径场',452,280,4,'运动','北校区运动设施集中在东侧，跑道与教学楼的朝向有明显夹角。',[638,454,167,454,269,3])
 build_sports(a,True)
 streets(a)
 from real13 import track_wings
 track_wings(a,a.n)
 landscape(a)
 a.wings=build_wings(a)
 a.finish()
 return a
def build():
 s=southern();n=northern()
 (ROOT/"data/levels12.json").write_text(json.dumps(s.wings+n.wings,ensure_ascii=False,separators=(",",":")),encoding="utf8")
 world=sc.world=bpy.data.worlds.new('日景 · 天光')
 world.use_nodes=True
 bg=world.node_tree.nodes.get('Background');bg.inputs[0].default_value=(.60,.76,1,1);bg.inputs[1].default_value=.48
 d=bpy.data.lights.new('晨曦','SUN');d.energy=3.8;d.color=(1,.881,.725);d.angle=.065
 sun=bpy.data.objects.new('晨曦',d);sc.collection.objects.link(sun);sun.rotation_euler=Vector((-.75,.67,-1.32)).to_track_quat('-Z','Y').to_euler()
 sc.camera=camera('南校区全景',s.point(1470,943,932),s.point(436,620,1),32)
 camera('北校区全景',n.point(975,671,558),n.point(304,306,4),46)
 camera('校门',s.point(601,377,2.2),s.point(571,377,4.1),29)
 camera('中轴线',s.point(702,452,165),s.point(404,379,8),31)
 camera('运动场',s.point(550,970,157),s.point(350,794,3),39)
 for screen in bpy.data.screens:
  for area in screen.areas:
   if area.type=='VIEW_3D':
    v=area.spaces.active;v.clip_end=6000;v.clip_start=2.5;v.shading.color_type='MATERIAL';v.shading.show_cavity=True;v.shading.cavity_type='WORLD';v.overlay.show_overlays=False
    v.region_3d.view_location=(34,20,0);v.region_3d.view_distance=1170;v.region_3d.view_rotation=sc.camera.rotation_euler.to_quaternion()
 # Convert typography to avoid external font links
 bpy.ops.object.select_all(action='DESELECT')
 for o in list(sc.objects):
  if o.type=='FONT':o.select_set(True);bpy.context.view_layer.objects.active=o
 bpy.ops.object.convert(target='MESH');bpy.ops.object.select_all(action='DESELECT')
 for curve in list(bpy.data.curves):
  if not curve.users:bpy.data.curves.remove(curve)
 for ff in list(bpy.data.fonts):
  if not any(o.type=='FONT' for o in sc.objects):bpy.data.fonts.remove(ff,do_unlink=True)
 (ROOT/'data/points.json').write_text(json.dumps(info,ensure_ascii=False,indent=1),encoding='utf8')
 stats=dict(points=len(info),trees=len(s.trees)+len(n.trees),objects=len(sc.objects),meshes=len(bpy.data.meshes),triangles=sum(sum(len(p.vertices)-2 for p in o.data.polygons) for o in sc.objects if o.type=='MESH'))
 print(stats,flush=True)
 (ROOT/'qa/model.json').write_text(json.dumps(stats),encoding='utf8')
 bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/'dist/石院漫游-1.4-双校区.blend'),compress=True)
 if '--noexport' not in sys.argv:
  bpy.ops.export_scene.gltf(filepath=str(ROOT/'model/campus.glb'),export_format='GLB',export_extras=True,export_apply=True,export_gpu_instances=True,export_animations=False,export_cameras=False,export_lights=False,export_copyright='SJZC Campus study | OSM contributors')
  from normal10 import pack
  pack(ROOT/'model/campus.glb')
build()
