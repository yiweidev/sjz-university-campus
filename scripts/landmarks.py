"""Exterior details from the school's public photographs. Plan units are metres,
+X points east, +Y points south. South entrance massing remains estimated."""
from math import pi, sin, cos

def south_gate(a):
 b,t=a.box,a.tube
 a.group('s_southgate','南门 · 学苑路',410,1103,5,'入口',
  '学生公寓之间的南北通道在这里接入学苑路。南门门岗、栏杆和临街建筑为示意复原。',[452,1154,22,409,1100,3])
 for d in [-1,1]:
  b(410+d*8.1,1115,.029,4.8,27,.083,'walk')
  b(410+d*9.1,1104,.112,4.5,5.4,3.22,'stone')
  b(410+d*9.1,1104,1.09,4.62,5.55,1.76,'glass')
  b(410+d*9.1,1104,3.33,5.64,6.3,.38,'rim')
  b(410+d*9.1,1104,3.71,5.86,6.52,.145,'slate')
  for dx in (-2.2,-1.1,0,1.1,2.2):
   for z in (-2.8,2.8):b(410+d*9.1+dx,1104+z,1.09,.079,.114,1.82,'metal')
  for z in (-1.9,-1,0,1,1.9):b(410+d*9.1+d*2.325,1104+z,1.09,.1,.071,1.82,'metal')
  x=410+6.1*d
  b(x,1105,0,1.07,1.52,4.53,'brick')
  b(x,1105.78,1.15,.68,.08,2.91,'slate')
  for i,ch in enumerate('石家庄学院' if d<0 else '南门'):
   a.text(ch,x,1105.84,3.67-i*.53 if d<0 else 3.08-i*.85,.57 if d<0 else .74,'gold','S')
  b(x,1105,4.53,1.33,1.8,.19,'pearl')
  b(x,1105,4.72,.73,.91,.32,'lamp')
  b(x,1105,5.04,.89,1,.1,'metal')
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
 # A separate plaque leaves an unobstructed entrance for two bicycles.
 for x,d in ((391,1),(429,-1)):
  b(x,1106,.09,11.1,1.1,1.81,'marble')
  b(x,1106,0,11.44,1.42,.29,'slate')
  b(x,1106,1.9,11.34,1.27,.13,'ivory')
  a.text('石家庄学院' if d==1 else '南 门',x,1106.58,1.06,1.21,'red','S')
  a.text('南 门',x,1105.42,1.06,1.12,'gold','N')
 for i in range(13):b(410,1127+i*1.16,.074,5.18,.54,.013,'pearl')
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
