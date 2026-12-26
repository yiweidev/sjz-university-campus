import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from base import *
for folder in ['dist','data','model','qa']:(ROOT/folder).mkdir(exist_ok=True)
from campus import gates,library,teaching
from detail import bench, sail_lamp, banner_lamp, magnolia_lamp, road_sign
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
   banner_lamp(a,x+21.8,y-s*3.7,4.9,True)
  for x in range(309,651,23):
   bench(a,x,y-s*4.3,s)
  for x in range(204,660,11):
   if 340<x<361 or 575<x<590:continue
   a.tree(x,377+s*42,R.uniform(7.5,11.5),'pine' if x%3==0 else ('flower' if x%5==0 else 'plane'))
 # Open central plaza axis (matching aerial logs/south.jpg and ref 00/10):
 # flush circular university emblem paving medallion at the main cross-axis (392, 377)
 for rad,mat,zz in [(11.4,'#b28a79',.142),(10.5,'ivory',.146),(7.6,'walk',.150),(7.1,'#b28a79',.153),(6.5,'tile',.156)]:
  a.poly([(392+rad*cos(i*2*pi/36),377+rad*sin(i*2*pi/36)) for i in range(36)],0,zz,mat)
 # Forecourt sculpted evergreen & clipped boxwood island in front of South Library (ref 10),
 # placed east of s_lib spawn (307, 383) so approach (307 -> 279) remains 100% clear.
 b(331,383,.135,14.5,11.6,.22,'stone');b(331,383,.355,13.6,10.7,.08,'lawn')
 for sx in (-4.4,4.4):
  for sy in (-3.1,3.1):
   b(331+sx,383+sy,.43,4.2,3.2,.44,'hedge')
 b(331,383,.43,5.4,4.4,.52,'hedge')
 a.tree(331,383,4.6,'pine',.52)
 for sx,sy in [(-5.5,0),(5.5,0)]:a.tree(331+sx,383+sy,2.4,'shrub',.46)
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
 a.group('s_admin','行政楼',274,486,24,'公共','广场西南侧的标志性行政办公楼群。东侧立面以巨型清水灰白三柱门架与红砖横窗带构成鲜明对比。',[382,438,36,288,484,11])
 # North wing: grey architectural frame wrapping 4 red-brick ribbon storeys + 5th-floor open pergola (ref 08)
 b(268,490,0,82,66,.12,'walk')
 b(282,461,.12,54,16.4,21.2,'tile')
 b(281,461,.75,48,16.7,15.4,'brick')
 for f in range(4):
  zf=1.45+f*3.85
  for side in (-1,1):
   b(281,461+side*8.42,zf,46.5,.24,2.15,'glass')
   b(281,461+side*8.52,zf-.18,47.2,.38,.22,'tile')
   for k in range(-5,6):b(281+k*4.2,461+side*8.48,zf,.36,.36,2.2,'tile')
 # 5th-floor recessed colonnade & roof frame on north wing
 b(281,461,16.4,47,13.6,3.8,'dark')
 for k in range(-5,6):
  for side in (-1,1):b(281+k*4.4,461+side*7.8,16.2,.55,.55,4.2,'tile')
 b(282,461,20.4,54.4,16.8,.85,'tile')
 # East end signature grey monolith face with blue glass slot and vertical gold 行 政 楼 signage
 b(305.5,465.5,.12,7.4,24.5,21.4,'tile')
 b(309.25,472.8,1.2,.28,5.2,19.2,'blueglass')
 for f in range(5):b(309.32,466.2,1.6+f*3.8,.28,2.1,2.5,'dark')
 a.text('行\n政\n楼',309.32,460.8,13.2,1.55,'gold','E')
 # Monumental 3-pier giant sky-portal colonnade spanning the East courtyard entrance (ref 08)
 for py in (483.5,499.5,515.5):
  b(307.2,py,.12,4.2,4.4,20.4,'tile')
  b(305.0,py,.12,1.2,4.0,20.4,'ivory')
 b(307.2,494.5,20.5,4.5,56.5,1.45,'tile')
 b(307.2,494.5,21.95,4.8,57.0,.28,'rim')
 # Courtyard inner & south/west wings visible through the giant portal frame
 bl(264,517,74,15,5,'brick',fh=3.85,z=.12)
 bl(238,488,15,48,5,'ivory',fh=3.85,z=.12)
 b(286,502,.12,16,14,11.5,'ivory')
 sail_lamp(a,322,452,11.2)
 a.group('s_west','西侧教学组团',262,273,20,'教学','低层连廊与两座多边形体量围合成小庭院，东侧与校园主路相接。',[386,315,75,265,271,9])
 for y in [246,303]:bl(262,y,98,17,4,'brick')
 for x,y in [(239,274),(297,294)]:
  t((x,y,.1),(x,y,11),12,'blueglass',16);t((x,y,11),(x,y,11.71),12.5,'ivory',16)
  for i in range(12):b(x+11.8*cos(i*pi/6),y+11.8*sin(i*pi/6),0,.43,.43,11,'pearl')
 b(265,275,0,79,41,.07,'walk');b(265,275,.08,19,23,.39,'hedge')
 a.group('s_east','尚德楼 · 东侧教学区',635,292,26,'教学','紧邻东门北侧的标志性红砖建筑群。高耸的红砖塔楼饰有四道白纹与镂空方框，经灰白连廊衔接弧形玻璃报告厅。',[618,358,26,633,298,11])
 # Rear north wing
 bl(634,268,68,16,5,'brick',fh=3.85)
 # Left (West) iconic 6-storey Shangde red-brick tower with 4 white top stripes & sky cutout (ref 06)
 b(607,298,0,15.5,21,23.6,'brick')
 b(599,296,0,8.2,17,19.8,'brick')
 b(602.5,296,.1,2.6,17.4,18.2,'tile')
 for f in range(4):
  for dx in (-2.2,2.2):b(598.8,296+dx,2.2+f*3.9,.25,1.8,2.2,'glass')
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
 # Central 2-storey grey-stone glazed bridge link with rooftop pergola (ref 06)
 b(629,301,0,26,13.5,9.2,'tile')
 b(629,307.8,.9,22,.3,3.2,'dark')
 b(629,307.8,4.8,22,.3,3.1,'blueglass')
 for k in range(-4,5):b(629+k*2.5,307.9,.8,.38,.36,7.4,'tile')
 b(629,309.2,3.8,8.5,2.8,.28,'ivory')
 for k in range(-5,6):b(629+k*2.1,301,9.3,.24,11.5,.38,'metal')
 # Right (East) sweeping curved red-brick & blue-glass lecture auditorium with colonnade (ref 06)
 t((653,305,.1),(653,305,9.4),13.4,'blueglass',32)
 t((653,305,9.2),(653,305,12.2),13.9,'brick',32)
 t((653,305,12.2),(653,305,12.65),14.15,'tile',32)
 for i in range(11):
  ang=pi*.15+i*pi*.085
  cx,cy=653-13.65*cos(ang),305+13.65*sin(ang)
  t((cx,cy,0),(cx,cy,9.3),.28,'tile',10)
  b(cx,cy,12.3,.32,.65,1.15,'tile',ang)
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
 for p,q in [((100,104),(175,104)),((252,105),(262,105)),((290,104),(348,103)),((376,102),(423,101)),((99,172),(99,313)),((98,304),(98,395)),((305,168),(312,301)),((183,373),(212,380)),((237,391),(307,389)),((101,407),(330,401)),((242,469),(376,467)),((110,444),(199,442)),((106,482),(197,485)),((444,456),(445,526)),((345,383),(529,382)),((360,130),(421,131)),((528,405),(572,483))]:a.row(p,q,7,8)
 for x,y in [(180,247),(188,235),(200,271),(230,269),(238,244),(248,260),(165,279),(174,279),(251,279),(260,279)]:a.tree(x,y,5.3,'flower')
 for x,y,w,d,n in [(136,258,21,33,7),(312,103,18,36,5),(455,465,49,49,24),(178,346,35,39,23),(410,113,28,27,7),(146,224,26,13,5),(359,481,19,17,6)]:a.grove(x,y,w,d,n)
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
 bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/'dist/石院漫游-0.6-双校区.blend'),compress=True)
 if '--noexport' not in sys.argv:
  bpy.ops.export_scene.gltf(filepath=str(ROOT/'model/campus.glb'),export_format='GLB',export_extras=True,export_apply=True,export_gpu_instances=True,export_animations=False,export_cameras=False,export_lights=False,export_copyright='SJZC Campus study | OSM contributors')
build()
