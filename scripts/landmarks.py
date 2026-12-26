"""Exterior details from the school's public photographs. Plan units are metres,
+X points east, +Y points south. South entrance massing remains estimated."""
from math import pi, sin, cos

def south_gate(a):
 b,t=a.box,a.tube
 def label(*args):
  a.text(*args)
  glyph=a.col.objects[-1].data
  glyph.fill_mode='FRONT'
  glyph.resolution_u=2
  glyph.extrude=0.
 a.group('s_southgate','南门 · 学苑路',410,1103,5,'入口',
  '从学生公寓往南到达学苑路。出门左转沿街可到好想来。门岗、栏杆和周边商铺按街区资料示意复原。',[387,1139,8,413,1105,2.8])
 # The earlier tree row parallels Xueyuan Road. Preserve generator order
 # while removing trunks and crowns intersecting the new storefront.
 a.trees[:]=[tree for tree in a.trees if not
             (417.4<tree[0]+a.cx<440.85 and 1105.6<a.cy-tree[1]<1121.7)]
 # Paved forecourt over the ground plane, set lower than road paint.
 b(410,1116.41,.002,92.75,20.8,.043,'walk')
 b(410,1100,.026,19.77,13.06,.026,'walk')
 for d in [-1,1]:
  b(410+d*8.1,1114.14,.029,4.8,25.28,.083,'walk')
  b(410+d*9.1,1104,.112,4.5,5.4,3.22,'stone')
  b(410+d*9.1,1104,1.09,4.62,5.55,1.76,'glass')
  b(410+d*9.1,1104,3.33,5.64,6.3,.38,'rim')
  b(410+d*9.1,1104,3.71,5.86,6.52,.145,'slate')
  for dx in (-2.2,-1.1,0,1.1,2.2):
   for z in (-2.8,2.8):b(410+d*9.1+dx,1104+z,1.09,.079,.114,1.82,'metal')
  for z in (-1.9,-1,0,1,1.9):b(410+d*9.1+d*2.325,1104+z,1.09,.1,.071,1.82,'metal')
  # Stone reveals, spandrels, horizontal transoms, roof fascia, lamps
  # and street-side door recessed within the security-pavilion windows.
  gx=410+d*9.1
  for h,w,depth in ((.11,4.735,5.63),(.972,4.76,5.704),(2.824,4.793,5.672)):
   b(gx,1104,h,w,depth,.117,'granite')
  b(gx,1104,3.374,5.72,6.36,.181,'slate')
  for side in (-1,1):
   b(gx+2.203*side,1104,.21,.188,5.67,3.093,'ivory')
   b(gx,1104+2.814*side,2.418,4.536,.081,.06,'metal')
   b(gx,1104+2.879*side,2.937,3.33,.099,.353,'signblue')
   b(gx,1104+2.98*side,3.29,3.85,.21,.043,'lamp')
  label('南 门 值 班 室',gx,1106.954,3.11,.27,'pearl','S')
  label('南 门',gx,1101.046,3.11,.29,'pearl','N')
  b(gx+.55*d,1106.878,.119,1.131,.088,2.615,'slate')
  b(gx+.55*d,1106.929,.366,.961,.032,2.28,'glass')
  b(gx+.55*d,1106.954,.969,.98,.044,.095,'metal')
  t((gx+.889*d,1107.019,1.017),(gx+.889*d,1107.019,1.594),.027,'gold')
  b(gx+.55*d,1107.246,.127,1.454,.67,.098,'stone')
  x=410+6.1*d
  b(x,1105,0,1.07,1.52,4.53,'brick')
  b(x,1105.78,1.15,.68,.08,2.91,'slate')
  for i,ch in enumerate('石家庄学院' if d<0 else '南门'):
   label(ch,x,1105.84,3.67-i*.53 if d<0 else 3.08-i*.85,.57 if d<0 else .74,'gold','S')
  b(x,1105,4.53,1.33,1.8,.19,'pearl')
  b(x,1105,4.72,.73,.91,.32,'lamp')
  b(x,1105,5.04,.89,1,.1,'metal')
  b(x,1105,.09,1.242,1.675,.52,'granite')
  b(x,1105,.612,1.269,1.692,.181,'roofred')
  for side in (-1,1):
   b(x+side*.451,1105.758,.794,.061,.091,3.706,'ivory')
   b(x+side*.371,1105.42,4.709,.041,.044,.342,'slate')
  b(x-d*.84,1102,.09,.38,.55,1.16,'metal')
  t((x-d*.84,1102,.92),(x-d*.93,1102,4.48),.065,'red')
  for j in range(4):
   b(x-d*.89,1102,1.37+.74*j,.16,.16,.29,'pearl')
  for j in range(4):
   u=410+d*(13.5+j*5)
   b(u,1105,0,.61,.82,2.41,'brick')
   b(u,1105,2.41,.79,.91,.15,'ivory')
   b(u+d*2.5,1105,0,5,.47,.41,'stone')
   b(u+d*2.5,1105,1.99,5,.09,.085,'metal')
   for k in range(19):b(u+d*(.26+.25*k),1105,.4,.051,.059,1.75,'slate')
  for j in range(3):
   b(410+d*(3.15+.98*j),1110,.066,.14,.14,.81,'metal')
   b(410+d*(3.15+.98*j),1110,.66,.16,.16,.082,'gold')
  a.pole(410+d*7,1119,5.3)
  # Pedestrian side lanes, scanners, warning chevrons and queue guides.
  for k in (0,1):
   u=410+d*(2.896+k*1.779)
   b(u,1104,.056,.295,1.26,.141,'slate')
   b(u,1104,.197,.24,1.18,.824,'metal')
   b(u,1104,1.021,.285,1.278,.084,'dark')
   b(u,1104.512,1.105,.153,.147,.363,'slate')
   b(u,1104.592,1.22,.116,.031,.185,'jadeglass')
   b(u,1104.662,.758,.126,.037,.055,'lamp')
  # A freestanding, slate pedestrian canopy on either side of the central
  # drive. All signs and braces remain above the walker's head.
  u=410+d*3.789
  for k in (-1,1):
   b(u+.89*k,1104,1.084,.103,.157,1.993,'slate')
  b(u,1104,3.077,2.426,2.61,.127,'slate')
  b(u,1104,3.204,2.487,2.633,.068,'ivory')
  for k in (-1,1):
   b(u,1104+k*1.191,2.582,2.24,.126,.499,'signblue')
   b(u,1104+k*1.064,3.022,2.16,.142,.054,'lamp')
  label('南 门 入 口',u,1105.275,2.829,.324,'pearl','S')
  label('南 门 出 口',u,1102.725,2.829,.324,'pearl','N')
  for j in range(6):
   u=410+d*2.419
   b(u,1096+j*2.139,.084,.092,1.385,.013,'ivory')
   b(u,1110+j*2.824,.086,.121,1.435,.013,'ivory')
 # A compact two-sided enamel road sign at the pedestrian crossing.
 for side in (-1,1):
  x=410+side*5.64
  t((x,1124.296,.06),(x,1124.296,3.669),.061,'metal')
  b(x,1124.296,2.775,2.37,.133,.739,'pearl')
  b(x,1124.296,2.814,2.292,.148,.663,'signblue')
  label('学 苑 路',x,1124.399,3.208,.349,'pearl','S')
  label('XUEYUAN LU',x,1124.399,2.934,.136,'pearl','S')
  label('学 苑 路',x,1124.193,3.208,.349,'pearl','N')
 # A separate plaque leaves an unobstructed entrance for two bicycles.
 for x,d in ((391,1),(429,-1)):
  b(x,1106,.09,11.1,1.1,1.81,'marble')
  b(x,1106,0,11.44,1.42,.29,'slate')
  b(x,1106,1.9,11.34,1.27,.13,'ivory')
  label('石家庄学院' if d==1 else '南 门',x,1106.58,1.06,1.21,'red','S')
  label('南 门',x,1105.42,1.06,1.12,'gold','N')
 for i in range(13):b(410,1127.38+i*1.243,.094,5.18,.54,.013,'pearl')
 # Low shops on the opposite side of the roadway, no invented business names.
 for j in range(-4,5):
  x=410+11.85*j
  b(x,1148,.116,11.77,5,7.86,'brick' if j%2 else 'stone')
  b(x,1145.42,.16,10.76,.2,3.04,'dark')
  b(x,1145.07,3.2,11.41,.9,.95,'slate' if j%3 else 'brick')
  for u in [-4,-2,0,2,4]:
   b(x+u,1145.28,.15,.081,.15,3.05,'metal')
   b(x+u,1145.43,4.72,1.44,.19,2.09,'pane')
  b(x,1148,7.97,11.81,5.18,.31,'ivory')
 for x in (364,376,443,455,466):a.tree(x,1112,7.8,'plane')
 from shop07 import snack_shop
 snack_shop(a)

def avenues(a):
 b,t=a.box,a.tube
 # Low stone marker and seats beside the ball courts.
 a.group('s_think','自强石 · 球场林荫道',335,627,2,'景观',
  '林荫道上的自强石与座椅参考学校公开照片，具体位置为估计。',[360,616,6,335,627,1.65])
 b(335,627,.07,1.26,3.3,.34,'slate')
 b(335,627,.41,1.23,2.97,.76,'stone')
 a.text('自 强',335.64,627,.76,.43,'dark','E')
 a.poly([(334.55,625.95),(335.4,625.77),(335.52,627),(335.36,628.27),(334.5,628.4)],1.17,1.96,'marble')
 for off in (-5,5):
  for k in range(5):b(335+k*.11,627+off,.5,.097,2.6,.094,'#875936')
  for k in range(3):b(334.98,627+off,.69+k*.145,.093,2.6,.103,'#875936')
  for j in (-1,1):b(335.2,627+off+j,0,.51,.09,.53,'slate')
