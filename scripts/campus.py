from base import *
from detail import pennant, library_entry, portal
from landmarks import library_front

def gates(a):
 b=a.box;t=a.tube
 a.group('s_gate','东门校名石',656,377,4,'入口','从珠峰大街进入校园，三根旗杆与刻有校名的浅色景石立在广场东端。沿中轴线向西，可望见图书馆。',[694,383,6,646,377,4.3])
 b(656,377,.15,4,20,.24,'slate');b(656,377,.39,3.1,19,.18,'stone')
 a.poly([(654.85,368.25),(656.34,367.95),(657.18,368.4),(657.18,385.8),(656.52,386.05),(654.9,385.7)],.57,2.92,'marble')
 a.text('石 家 庄 学 院',657.212,377,2.02,2.38,'red','E')
 for j in range(3):
  y=377+(j-1)*4;h=[17.4,18.9,17.4][j]
  b(650,y,.145,1.32,1.32,.615,'ivory');t((650,y,.76),(650,y,h),.082,'metal')
  t((650,y,h),(650,y,h+.22),.12,'gold')
  pennant(a,650,y,h,('#b92e28','#e6362d','#3995b6')[j],.72*j)
 for y in (343,411):
  b(662,y,0,13,5,3.04,'glass');b(662,y,3.03,16,7,.42,'ivory')
  b(662,y,0,13.21,5.24,.59,'stone')
  b(662,y,2.46,13.14,5.14,.105,'metal')
  for xx in range(656,670,3):b(xx,y,.04,.19,5.19,3,'metal')
  def kiosk(u,v,z,w,d,h,mat):b(668.5+v,y+u,z,d,w,h,mat)
  portal(kiosk,2.34,2.607,False)
def library(a):
 a.group('s_lib','南校区图书馆',245,381,47,'阅读','南校区新馆于 2017 年启用。沿东门广场向西，浅色框架与蓝色横向窗带构成中轴线的终景。',[384,420,37,251,382,19])
 b=a.box;t=a.tube
 b(243.61,383,0,87.92,103,.16,'walk')
 library_entry(a)
 a.block(224,383,24,91,9,'ivory',fh=4.15,z=.16)
 b(242,383,.16,20,78,35.6,'glass')
 for j in [-1,1]:
  y=383+j*30
  a.block(247,y,25,21,9,'ivory',fh=4.15,z=.16)
  b(274,383+40*j,.16,29,13,10.8,'ivory')
  b(288.64,383+40*j,1,.4,11.2,8.5,'glass')
  for i in [0,1,2]:b(289,383+40*j,.72+i*4.38,.64,12.5,.42,'ivory')
  for i in range(6):b(262+4.3*i,383+j*33,.153,1,1,10.847,'ivory')
  b(273,383+j*40,10.96,32,15,.72,'pearl')
  b(263,383+j*30,0,12,22.5,39.6,'ivory')
  if j<0:
   b(269.16,383-21.43,10.36,.4,8.8,28.71,'glass')
   for i in range(6):b(269.49,383-25.68+1.69*i,10.36,.4,.31,28.71,'pearl')
  else:
   b(269.17,383+26,10.36,.44,7.12,28.72,'glass')
   b(269.15,383+33.7,10.36,.41,5.46,28.63,'dark')
   for k in range(6):b(269.54,383+33.7,11.2+k*4.49,.46,5.86,1.46,'ivory')
   b(269.41,383+21.3,10.3,.32,.85,28.78,'dark')
  b(269.31,383+j*40,0,.8,3,39,'ivory')
  b(271.5,383+j*32,.15,5,2,10.05,'rim')
  b(267,383+j*17.2,0,4.86,2,39.21,'pearl')
 b(268,383,39.1,5.35,84,1.45,'ivory');b(250,383,38.6,2,81,1,'pearl')
 for i in range(6):b(258,383+(i-2.5)*6.12,37.8,17.8,.29,.43,'metal')
 library_front(a)
 for i in range(-7,8):b(252.28,383+i*2.02,6,.28,.12,29,'metal')
 # Louvres on the two side galleries of the library.
 for j in (-1,1):
  for k in range(-3,4):b(288.853,383+j*40+k*1.58,.93,.177,.083,8.695,'metal')
 for j in [-1,1]:
  b(240,383+j*41,36.86,50,1.3,2.6,'rim')
  for i in range(9):b(256,383+j*41.48,2+i*4,.77,.65,1.5,'dark')
 b(248,405,36,5,5.3,10,'ivory');b(248,405,46,5.6,5.7,.44,'pearl')
 t((250.482,405,43.5),(250.74,405,43.5),1.93,'slate',48);t((250.74,405,43.5),(250.8,405,43.5),1.75,'pearl',32)
 t((250.86,405,43.5),(250.86,405.75,44.15),.085,'dark');t((250.87,405,43.5),(250.87,404.33,44.61),.06,'dark')
 t((250.785,405,43.5),(251.01,405,43.5),.151,'gold',16)
 for i in range(12):
  angle=pi*i/6
  def hand(r):return (250.822,405+r*sin(angle),43.5+r*cos(angle))
  t(hand(1.28 if i%3==0 else 1.42),hand(1.63),.056 if i%3==0 else .043,'slate',8)
 b(269.454,344.6,19.6,.653,3.292,11.1,'ivory')
 a.text('图\n书\n馆',269.812,344.6,25.3,2.3,'gold','E')
def teaching(a,sgn):
 y0=451 if sgn==1 else 304
 def y(d):return y0+sgn*d
 name='尚学楼' if sgn==1 else '尚知楼'
 a.group('s_study' if sgn==1 else 's_learn',name,485,y(7),29,'教学',name+'与广场另一侧的教学楼相望。红砖端墙、弧形玻璃门厅和圆形采光口，是这一组建筑最醒目的特征。',[572,y(-85),32,488,y(12),12])
 b=a.box;t=a.tube
 b(478,y(43),0,164,106,.13,'walk')
 a.block(478,y(74),149,17.7,5,'brick',fh=3.92,z=.13)
 for x in (414,542,473):a.block(x,y(42),15.5,46,5,'ivory',fh=3.92,z=.13)
 for sx in (443,509):
  b(sx,y(43),.13,36,32,.1,'lawn')
  for i in range(6):a.tree(sx+R.uniform(-13,13),y(R.uniform(31,55)),R.uniform(5,9))
  a.stripe((sx-18,y(42)),(sx+18,y(42)),2,.23,.03,'walk')
 a.block(474,y(17),131,16,5,'#c1b5a7',fh=3.85,z=.13)
 for x in (416,540):
  b(x,y(9),.13,16.2,17,20.5,'brick');b(x,y(9),20.63,16.55,17.3,.31,'pearl')
  for dx in (-5.74,3.65):b(x+dx,y(.38),1.42,1.9,.38,18.41,'glass')
  for dz in [0,4,8,12,16]:b(x+3.65,y(.12),1.48+dz,1.95,.24,.095,'metal')
 b(473,y(5),.13,11,13,16,'#76889c')
 for dx in range(-3,4,2):b(473+dx,y(-1.62),9,.58,.38,4,'dark')
 a.text('\n'.join(name),540,y(.36),13,1.61,'gold','N' if sgn==1 else 'S')
 x=512
 t((x,y(7),.13),(x,y(7),14.05),10.25,'glass',48)
 for k in (0,4.4,8.8,12.77):t((x,y(7),.16+k),(x,y(7),.51+k),10.42,'metal',48)
 t((x,y(7),13.4),(x,y(7),14.5),10.76,'ivory',48)
 for i in range(-9,10):
  ang=i*pi/18;xx=x+10.29*sin(ang);yy=y(7-10.29*cos(ang))
  t((xx,yy,.18),(xx,yy,13.47),.091,'metal')
 # Tie the tangent doorway into the curved glazed atrium.
 b(512,y(-2.93),.13,3.42,1.02,3.247,'pane')
 def atrium(u,v,z,w,d,h,mat):b(512+u,y(-3.44-v),.13+z,w,d,h,mat)
 portal(atrium,3.172,3.042)
 for x in (411,426,442,460,480,497,529,543):
  t((x,y(-5),.13),(x,y(-5),24),.29,'metal')
  t((x,y(-5),23.42),(x,y(-5),24),.72,'ivory')
 # Loggia roof: ruled skylight and perforated circular opening.
 def lo(x):return -9+4.5*sin((x-402)*pi/149)
 for j in range(74):
  x=402+2*j;u=x+2
  ranges=[(lo(x),21,lo(u),21)]
  if 426<=x<464:ranges=[(lo(x),1,lo(u),1),(15,21,15,21)]
  if 504<=x<524:
   h=lambda p:math.sqrt(max(0,100-(p-514)**2))
   ranges=[(lo(x),6-h(x),lo(u),6-h(u)),(6+h(x),21,6+h(u),21)]
  for a1,b1,a2,b2 in ranges:
   a.poly([(x,y(a1)),(u,y(a2)),(u,y(b2)),(x,y(b1))],24,.49,'rim')
  if 426<=x<464 or 504<=x<524:b(x,y(7),24.05,.25,22,.29,'metal')
 for k in [0,1]:b(476,y(19+k*1.4),24.5,148,.31,.37,'pearl')
 for idx in range(10):
  x=408+idx*15
  if x<495 or x>530:a.tree(x,y(-16),R.uniform(5,7),'plane')
