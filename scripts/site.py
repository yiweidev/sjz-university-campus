import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from base import *
for folder in ['dist','data','model','qa']:(ROOT/folder).mkdir(exist_ok=True)
from campus import gates,library,teaching
from detail import bench
from landmarks import south_gate, avenues
from sport import build_sports
def terrain(a):
 if a.n:
  outline=[(56,61),(476,61),(606,545),(56,561)]
 else:
  outline=[(56,62),(723,51),(748,1151),(224,1151),(224,642),(160,524),(158,338),(56,333)]
 for depth,h,mat in [(-20,11,'#516b6a'),(-9,2,'#dcc9a3'),(-7,7,'lawn')]:
  a.poly(outline,depth,h,mat)
 for i,p in enumerate(outline):a.stripe(outline[i-1],p,2.4,0,.1,'rim')
def yard(a):
 b=a.box;t=a.tube
 # Register the gate approach before planting the row along Xueyuan Road.
 a.road([(411,1102),(410,1134)],10,False)
 # lanes, plaza, pedestrian links
 for line,w in [([(68,75),(707,64)],17),([(709,61),(732,1143)],16),([(234,1135),(740,1135)],17),([(346,71),(350,531),(378,594),(416,672),(419,918),(411,1102)],10),([(190,209),(579,206),(587,904),(593.5,940),(593.5,1102)],8),([(190,206),(190,517),(251,621),(252,1107)],7),([(190,327),(693,327)],6),([(190,439),(315,439),(339,428),(690,428)],6),([(207,544),(583,544)],6),([(246,917),(704,917)],10),([(244,1102),(707,1102)],8),([(248,997),(419,997)],5),([(498,923),(501,1104)],5),([(686,69),(709,1102)],6)]:
  a.road(line,w,False,w>=10)
 for line in [[(72,287),(126,233),(187,205)],[(112,126),(194,143),(275,133),(351,201)],[(482,207),(479,217.68)],[(478,545),(478,640)],[(256,695),(421,695)],[(586,606),(464,607),(464,916)],[(461,859),(584,859)],[(399,899),(252,899)],[(245,593),(367,593)],[(365,1007),(365,1078.35)],[(188,285),(219,289),(253,289),(268,277),(320,277),(350,285)],[(570,353),(708,353)],[(569,400),(707,400)]]:a.road(line,3,True)
 a.group('s_plaza','中心广场',393,379,1,'景观','东门与图书馆之间的步行主轴贯穿教学区。两侧有林荫步道，广场深色石材铺成方格。',[625,484,125,399,379,3])
 b(490,377,.025,405,51,.13,'walk')
 for x in range(295,693,8):b(x,377,.15,.34,51,.02,'#b28a79')
 for y in range(353,403,8):b(490,y,.152,405,.34,.027,'#b28a79')
 for s in [-1,1]:
  y=377+s*29
  for x in (328,404,456,510,558,615):
   b(x,y,0,41,6.5,.45,'stone');b(x,y,.45,40.6,6,.43,'hedge')
   for i in range(-2,3):a.tree(x+i*8,y,R.uniform(5,8),'plane' if i else 'flower',.88)
   a.pole(x+21.8,y-s*3.7,5.7)
  for x in range(309,651,23):
   bench(a,x,y-s*4.3,s)
  for x in range(204,660,11):
   if 340<x<361 or 575<x<590:continue
   a.tree(x,377+s*42,R.uniform(7,11),'plane' if x%4 else 'pine')
 for x in (433,485,537):
  b(x,377,.137,44,6,.275,'stone')
  b(x,377,.412,44.12,6.12,.074,'ivory')
  b(x,377,.486,43.5,5.5,.534,'hedge')
  for i in range(-2,3):a.tree(x+8*i,377,3.2,'shrub',.94)
 for x in range(300,682,23):
  for y in [337,417]:
   if abs(x-350)>6 and abs(x-585)>6:a.pole(x,y,6)
 # Walkway details, trees, flower borders
 for p,q in [((91,90),(673,81)),((96,197),(331,197)),((193,217),(568,215)),((199,300),(199,511)),((338,87),(339,319)),((361,89),(361,318)),((338,440),(338,533)),((360,445),(360,535)),((573,221),(573,317)),((575,441),(575,532)),((602,209),(602,252)),((673,98),(677,319)),((685,461),(690,910)),((268,906),(683,906)),((266,930),(667,930)),((406,703),(407,891)),((431,684),(436,893)),((599,698),(602,900)),((267,1116),(707,1116)),((431,553),(431,651)),((246,550.5),(405,551)),((255,698),(404,698))]:
  a.row(p,q,8,R.uniform(7.2,10.2),R.choice(['plane','plane','pine','poplar']))
 for x,y,w,d,n in [(85,99,99,88,48),(204,91,122,100,49),(365,87,28,100,15),(600,102,62,127,54),(607,712,72,157,50),(361,243,27,70,21),(364,444,26,85,17),(444,556,118,38,20),(268,937,49,42,9),(439,689,17,206,23),(677,942,10,141,14),(604,336,49,10,6),(604,407,49,12,6)]:
  a.grove(x,y,w,d,n)
 for y in range(600,901,30):a.pole(424,y)
 for x in range(259,707,28):a.pole(x,924)
 for x,y in [(371,202),(480,199),(570,210),(350,545),(578,918),(469,917),(581,430)]:
  for k in range(7):b(x+1.2*k,y,.084,.54,6,.015,'#f5ead7')
 for x,y in [(97,265),(238,148),(277,139),(134,188),(621,144),(632,837),(621,597),(396,193),(513,571),(204,319),(290,447)]:
  a.grove(x,y,18,12,4,('flower','willow'),5.4)
def other(a):
 b=a.box;t=a.tube;bl=a.block
 a.group('s_lab','实验教学区',484,155,28,'教学','校园北侧的院落式楼群，内部有采光庭院和连廊。沙盘按屋顶关系还原主要体量。',[630,312,129,480,150,14])
 for x in [438,522]:
  for y in [132,186]:bl(x,y,77,15,6,'brick',fh=3.94)
  for j in [-1,1]:bl(x+j*29,159,16,39,6,'ivory',fh=3.94)
  b(x,159,0,40,39,.09,'walk');b(x,159,.09,28,23,.1,'lawn')
  for i in range(4):a.tree(x-12+i*8,159,6)
  for i in range(7):
   b(x-33+i*11,194,0,1,1.2,24.2,'ivory')
  b(x,195,21.3,71,2.2,1.1,'pearl')
 b(480,159,3.9,20,12,5.3,'glass');b(480,159,9.2,21,12.3,.38,'rim')
 a.group('s_admin','行政办公区',266,488,24,'公共','广场西南侧由砖红色横窗和浅色框架围合成院落。建筑位置根据园区影像推定。',[383,415,52,270,482,9])
 bl(266,515,86,15,5,'brick',fh=3.85);bl(248,467,52,16,5,'brick',fh=3.85);bl(299,480,14,55,5,'ivory',fh=3.85);bl(232,492,14,30,4,'ivory')
 b(264,490,0,51,30,.11,'walk')
 for y in [456,471,491,505]:b(308,y,0,3.4,3,21.5,'rim')
 b(308,481,20,3.4,54,1.55,'ivory');b(306,465,0,1.8,16,19.4,'glass')
 a.group('s_west','西侧教学组团',262,273,20,'教学','低层连廊与两座多边形体量围合成小庭院，东侧与校园主路相接。',[386,315,75,265,271,9])
 for y in [246,303]:bl(262,y,98,17,4,'brick')
 for x,y in [(239,274),(297,294)]:
  t((x,y,.1),(x,y,11),12,'glass',12);t((x,y,11),(x,y,11.71),12.5,'ivory',12)
  for i in range(12):b(x+11.8*cos(i*pi/6),y+11.8*sin(i*pi/6),0,.43,.43,11,'pearl')
 b(265,275,0,79,41,.07,'walk');b(265,275,.08,19,23,.39,'hedge')
 a.group('s_east','东侧教学区',635,279,24,'教学','靠近东门的教学组团，东边是珠峰大街。红砖墙面与玻璃门厅相互穿插。',[605,395,42,637,290,9])
 bl(632,273,66,18,5,'brick')
 for x in (608,655):bl(x,297,14,29,5,'brick')
 b(631,303,0,32,17,8,'ivory');t((634,309,.1),(634,309,10),10,'glass',32);t((634,309,10),(634,309,12.4),10.5,'brick',32)
 for i in range(3):b(609,311.6,15+i*.55,14,.42,.22,'pearl')
 a.group('s_hall','文体场馆',632,565,24,'公共','位于运动区东侧。长条形楼翼连接两处大跨度空间，向南可到训练场。',[497,698,98,630,558,9])
 bl(656,528,17,136,4,'#d5c1a6');bl(620,472,53,19,4,'ivory')
 for y in [514,631]:
  b(620,y,0,53,58,12,'#c8b9a6');b(620,y,8.1,54,59,3.85,'glass')
  for i in range(14):
   u=(i-6.5)*4.12;b(620+u,y,12,4.16,61,1.2+2.5*cos(u*pi/56),'pearl')
   b(620+u,y,13.2+2.5*cos(u*pi/56),.22,61,.16,'metal')
  for j in range(11):b(592.9,y-26+5.2*j,0,.95,.58,12.38,'ivory')
 a.group('s_life','学生生活区',558,1000,24,'生活','校园南端的学生公寓沿东西向成排分布。楼间小路连接运动区与生活服务设施。',[772,1269,216,513,1018,0])
 for y in [956,1002,1048]:
  for x in [547,639]:
   bl(x,y,78,17,6,'#daac8b',fh=3.23)
   for i in range(7):b(x-33+11*i,y+8.69,0,1.1,.55,19.4,'ivory')
   for dy in (-14,14):a.row((x-35,y+dy),(x+35,y+dy),10,7.4,'plane')
   a.road([(x-43,y+21),(x+43,y+21)],3,True)
 for x in [366,457,548,640]:bl(x,1088,73,15,5,'#d2b99a',fh=3.39)
 bl(456,1028,65,21,3,'brick');bl(461,964,64,32,3,'ivory')
 bl(305,1041,40,66,2,'#969b8c')
 for i in range(4):a.row((336+i*19,1013),(336+i*19,1063),11,6.4,'pine')
 b(368,961,.035,71,55,.085,'curb')
 for i in range(8):
  for j in range(4):
   x=343+i*6.45;y=941+j*12.3
   b(x,y,.12,2.34,4.9,.87,R.choice(['ivory','slate','metal','brick']));b(x,y,.99,2.08,3,.65,'dark');b(x,y,1.64,2.09,2.86,.1,'rim')
def southern():
 a=Model(False);terrain(a);yard(a);library(a);gates(a);teaching(a,-1);teaching(a,1);other(a)
 a.group('s_sport','田径场',347,794,3,'运动','西场环形跑道包围足球内场，蓝白拱形看台在西侧。向北是成排的球类场地，向东可到训练场。',[564,976,167,348,782,2])
 build_sports(a)
 a.box(521,865,0,69,16,.12,'walk')
 for i in range(6):a.box(496+10*i,866,.12,9,11,.16,'#679ab4')
 south_gate(a);avenues(a)
 a.finish()
 return a


def northern():
 from north import build_north
 a=Model(True);terrain(a)
 for pts,w in [([(69,72),(68,548)],14), ([(66,548),(593,537)],10), ([(88,96),(151,96),(172,83),(237,83),(263,93),(432,90)],7), ([(88,95),(87,531)],7), ([(87,165),(313,162),(324,290),(331,341),(349,396),(575,389)],7), ([(90,401),(345,396)],6), ([(217,398),(216,532)],6), ([(350,396),(349,457),(346.4,477),(346.4,510)],5), ([(88,325),(129,319)],4), ([(322,237),(381,233)],4), ([(437,95),(511,251),(565,389)],5)]:
  a.road(pts,w,False,w>9)
 for p,q in [((100,104),(175,104)),((255,105),(423,101)),((99,172),(99,313)),((98,304),(98,395)),((305,168),(312,301)),((183,373),(212,380)),((237,391),(307,389)),((101,407),(330,401)),((242,469),(376,467)),((110,444),(199,442)),((106,482),(197,485)),((444,456),(445,526)),((345,383),(529,382)),((360,130),(421,131)),((528,405),(572,483))]:a.row(p,q,7,8)
 for x,y in [(180,247),(188,235),(200,271),(230,269),(238,244),(248,260),(165,279),(174,279),(251,279),(260,279)]:a.tree(x,y,5.3,'flower')
 for x,y,w,d,n in [(136,258,21,33,7),(318,105,71,38,13),(455,465,49,49,24),(178,346,35,39,23),(407,113,38,27,9),(146,224,26,13,5),(359,481,19,17,6)]:a.grove(x,y,w,d,n)
 for y in range(110,520,25):a.pole(93,y)
 build_north(a)
 a.group('n_sport','北区田径场',452,280,4,'运动','北校区运动设施集中在东侧，跑道与教学楼的朝向有明显夹角。',[638,454,167,454,269,3])
 build_sports(a,True)
 a.finish()
 return a
def build():
 s=southern();n=northern()
 world=sc.world=bpy.data.worlds.new('日景 · 天光')
 world.use_nodes=True
 bg=world.node_tree.nodes.get('Background');bg.inputs[0].default_value=(.60,.76,1,1);bg.inputs[1].default_value=.48
 d=bpy.data.lights.new('晨曦','SUN');d.energy=3.8;d.color=(1,.881,.725);d.angle=.065
 sun=bpy.data.objects.new('晨曦',d);sc.collection.objects.link(sun);sun.rotation_euler=Vector((-.75,.67,-1.32)).to_track_quat('-Z','Y').to_euler()
 sc.camera=camera('南校区全景',s.point(1470,943,932),s.point(436,620,1),32)
 camera('北校区全景',n.point(975,671,558),n.point(304,306,4),46)
 camera('校门',s.point(692,383,6),s.point(655,377,4.4),29)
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
 bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/'dist/石院漫游-0.5-双校区.blend'),compress=True)
 if '--noexport' not in sys.argv:
  bpy.ops.export_scene.gltf(filepath=str(ROOT/'model/campus.glb'),export_format='GLB',export_extras=True,export_apply=True,export_gpu_instances=True,export_animations=False,export_cameras=False,export_lights=False,export_copyright='SJZC Campus study | OSM contributors')
build()
