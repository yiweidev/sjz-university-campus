from base import *
from detail import pennant, portal, rock_monument
from library import build_library
from teaching07 import lecture_pair

def gates(a):
 b=a.box;t=a.tube
 from axis11 import gateway
 gateway(a)
 for y in (343,411):
  b(662,y,0,13,5,3.04,'glass');b(662,y,3.03,16,7,.42,'ivory')
  b(662,y,0,13.21,5.24,.59,'stone')
  b(662,y,2.46,13.14,5.14,.105,'metal')
  for xx in range(656,670,3):b(xx,y,.04,.19,5.19,3,'metal')
  def kiosk(u,v,z,w,d,h,mat):b(668.5+v,y+u,z,d,w,h,mat)
  portal(kiosk,2.34,2.607,False)
def library(a):
 a.group('s_lib','南校区图书馆',245,381,47,'阅读','东门前有四段宽台阶，登上平台从中央玻璃门进入二层。三至七层设有阅览区，八层北侧是石院文库，南侧为壁画馆。室内按馆方照片与楼层资料近似复原。',[360,383,21,265,383,17])
 b=a.box;t=a.tube
 build_library(a)
 from facades11 import library_details, library_clock
 library_details(a)
 library_clock(a)

def plaza_screen(a,sgn,y):
 # Campus east-gate photograph (2022-03-22). The blue screen stands away
 # from the classroom windows. Its openings are separate from the skylights.
 b=a.box
 blue,shade='#48699c','#2d4b76'
 cx,cz=463.05,11.45
 hw,hh=6.1,7.15
 front,back=-2.56,-2.06
 left,joint,right=cx-hw,cx+hw,480.3
 low,high=cz-hh,cz+hh
 # Connect two concentric contours with real returns at the aperture.
 # Rectangle corners and diamond tips fall exactly on the sample directions.
 count=48 if sgn<0 else 8
 verts=[];panels=[];reveals=[]
 for k in range(count):
  angle=2*pi*k/count
  u,v=cos(angle),sin(angle)
  scale=1/max(abs(u),abs(v))
  outer=(cx+hw*u*scale,cz+hh*v*scale)
  radius=4.83 if sgn<0 else 5.12/(abs(u)+abs(v))
  inner=(cx+radius*u,cz+radius*v)
  for d in (front,back):
   verts.extend(a.point(x,y(d),z) for x,z in (outer,inner))
 for i in range(0,count*4,4):
  j=(i+4)%(count*4)
  panels.extend([(i,j,j+1,i+1),(i+2,i+3,j+3,j+2)])
  reveals.extend([(i+1,j+1,j+3,i+3),(i,i+2,j+2,j)])
 def orient(faces):
  return [face[::-1] if sgn>0 else face for face in faces]
 a.put(verts,orient(panels),blue)
 a.put(verts,orient(reveals),shade)
 b(cx,y(-2.09),low+.1,.46,1.02,high-low-.2,blue)
 # Two pairs of rows, three openings per row, with deep shadowed sills.
 def panel(x0,x1,z0,z1):
  b((x0+x1)/2,y((front+back)/2),z0,x1-x0,back-front,z1-z0,blue)
 below=low
 for z in (6.1,8.52,12.49,14.91):
  panel(joint,right,below,z)
  edge=joint
  for x in (471.83,473.94,476.05):
   panel(edge,x-.66,z,z+1.53)
   b(x,y(-2.23),z,1.32,.69,.07,'slate')
   edge=x+.66
  panel(edge,right,z,z+1.53)
  below=z+1.53
 panel(joint,right,below,high)
 mid=(left+right)/2
 b(mid,y(3.1),.13,right-left,11.32,low-.13,blue)
 for x in (left+.24,right-.24):
  b(x,y(3.37),low,.48,10.86,high-low,shade)
 b(mid,y(3.16),high,right-left+.12,11.56,.23,blue)
 for z in (low,high-.26):
  b(mid,y(3.35),z,right-left-.96,10.8,.26,'slate')

def teaching(a,sgn):
 y0=451 if sgn==1 else 304
 def y(d):return y0+sgn*d
 name='尚学楼' if sgn==1 else '尚知楼'
 opening='菱形' if sgn==1 else '圆形'
 a.group('s_study' if sgn==1 else 's_learn',name,485,y(7),29,'教学',name+'与广场另一侧的教学楼相望。面向广场的蓝色挑墙开有'+opening+'透洞，东侧有三列四排小窗。穿过一层玻璃门厅，在西侧教室前向西转，可沿楼梯到二至五层。上层房间参考校方公开资料，布置为推定。',[572,y(-85),32,488,y(12),12])
 b=a.box;t=a.tube
 b(478,y(43),0,164,106,.13,'walk')
 from hall10 import teaching_court
 teaching_court(a,y0,sgn)
 for sx in (443,509):
  b(sx,y(43),.13,36,32,.1,'lawn')
  for i in range(6):a.tree(sx+R.uniform(-13,13),y(R.uniform(31,55)),R.uniform(5,9))
  a.stripe((sx-18,y(42)),(sx+18,y(42)),2,.23,.03,'walk')
 lecture_pair(a,sgn,y0,name)
 # West end brick pavilion & East iconic red-brick corner pavilion (refs 01 & 14)
 b(416,y(9),.13,16.2,17,20.5,'brick');b(416,y(9),20.63,16.55,17.3,.31,'pearl')
 for dx in (-5.74,3.65):b(416+dx,y(.38),1.42,1.9,.38,18.41,'blueglass')
 # East red-brick end wall with twin white belt courses, projecting corner blue bay & gold name
 b(540.4,y(8.8),.13,17.2,17.6,20.8,'brick');b(540.4,y(8.8),20.93,17.6,18.0,.36,'tile')
 for zb in (4.15,7.95):b(540.4,y(8.8),zb,17.44,17.84,.28,'tile')
 # Projecting corner blue-glass bay tower + inner vertical blue window strip on plaza face
 b(535.5,y(-.2),.65,3.2,2.6,19.3,'blueglass');b(535.5,y(-.2),19.95,3.45,2.85,.28,'tile')
 for zf in (4.15,7.95,11.75,15.55):
  b(535.5,y(-1.52),zf,3.3,.18,.16,'tile')
  b(537.12,y(-.2),zf,.18,2.7,.16,'tile')
 b(545.5,y(-.05),4.2,2.3,.42,15.4,'blueglass')
 for zf in (7.95,11.75,15.55):b(545.5,y(-.25),zf,2.36,.16,.14,'tile')
 # East side blue window strip
 b(549.02,y(5.4),4.2,.38,2.6,15.4,'blueglass')
 a.text('\n'.join(name),540.2,y(-.12),13.6,1.62,'gold','N' if sgn==1 else 'S')
 plaza_screen(a,sgn,y)
 # Curved glazed rotunda atrium with red-brick side wrap & perforated clerestory cornice (refs 01, 14)
 x=512
 t((x,y(7),3.96),(x,y(7),13.2),10.25,'blueglass',48)
 for k in (3.80,8.4,12.4):t((x,y(7),.16+k),(x,y(7),.46+k),10.42,'metal',48)
 t((x,y(7),13.15),(x,y(7),14.85),10.78,'tile',48)
 t((x,y(7),14.85),(x,y(7),15.12),10.95,'slate',48)
 for i in range(-10,11):
  ang=i*pi/19
  xx=x+10.82*sin(ang);yy=y(7-10.82*cos(ang))
  if i%2==0:b(xx,yy,13.65,.85,.42,.72,'dark',-ang*sgn)
 # Curved red-brick wrap wall hugging the east side of the rotunda
 for i in range(5,13):
  a1,a2=i*pi/16,(i+1)*pi/16
  p1=(x+10.45*sin(a1),y(7-10.45*cos(a1)));p2=(x+10.45*sin(a2),y(7-10.45*cos(a2)))
  p3=(x+11.15*sin(a2),y(7-11.15*cos(a2)));p4=(x+11.15*sin(a1),y(7-11.15*cos(a1)))
  a.poly([p1,p2,p3,p4],.13,13.6,'brick')
  a.poly([p1,p2,p3,p4],13.73,.28,'tile')
 for i in range(-9,10):
  ang=i*pi/18;xx=x+10.29*sin(ang);yy=y(7-10.29*cos(ang))
  t((xx,yy,3.96),(xx,yy,13.15),.091,'metal')
 # The central pair of leaves is open below the glazing.
 for zz in (5.66,9.84):
  for i in range(-8,8):
   a1=i*pi/18;a2=(i+1)*pi/18
   a.stripe((x+10.331*sin(a1),y(7-10.331*cos(a1))),(x+10.331*sin(a2),y(7-10.331*cos(a2))),.082,zz,.069,'metal')
 # Diagonal wedge cantilevered great roof (widest at East red-brick end, tapering West: aerial + refs 01, 14)
 def lo(px):return -3.2 - 12.6*((px-400)/154.0)**1.12
 for xc in (410,430,450,470,493,531,549):
  yc=y(lo(xc)+1.45)
  t((xc,yc,.13),(xc,yc,24.0),.32,'metal',12)
  t((xc,yc,23.35),(xc,yc,24.0),.74,'tile',12)
 # Tall corner column rising from the East red-brick terrace step to the deep roof tip
 t((546.5,y(-3.2),.13),(546.5,y(-3.2),24.0),.42,'metal',14)
 for j in range(77):
  px=400+2*j;u=px+2
  ranges=[(lo(px),21.5,lo(u),21.5)]
  if 426<=px<464:ranges=[(lo(px),1.2,lo(u),1.2),(14.8,21.5,14.8,21.5)]
  if 505<=px<527:
   h=lambda p:math.sqrt(max(0,118-(p-516)**2))
   ranges=[(lo(px),3.8-h(px),lo(u),3.8-h(u)),(3.8+h(px),21.5,3.8+h(u),21.5)]
  for a1,b1,a2,b2 in ranges:
   a.poly([(px,y(a1)),(u,y(a2)),(u,y(b2)),(px,y(b1))],24.0,.52,'tile')
   a.poly([(px,y(a1)),(u,y(a2)),(u,y(b2)),(px,y(b1))],23.82,.18,'ivory')
  if 426<=px<464:
   b(px+1,y(8.0),24.08,.24,13.8,.32,'pearl')
  if 505<=px<527:
   span_h=math.sqrt(max(0,118-(px+1-516)**2))
   if span_h>1.2:b(px+1,y(3.8),24.08,.26,2*span_h,.34,'pearl')
 # Crisp tapered fascia along the diagonal front edge of the great overhang
 a.stripe((400,y(lo(400))),(554,y(lo(554))),.65,23.95,.68,'pearl')
 for k in [0,1]:b(477,y(20.2+k*1.3),24.56,154,.31,.37,'pearl')
 for idx in range(10):
  x=408+idx*15
  if x<495 or x>530:a.tree(x,y(-17.5),R.uniform(5.5,8),'pine' if idx%3==0 else 'plane')
