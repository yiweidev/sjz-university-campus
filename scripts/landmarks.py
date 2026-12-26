"""Exterior details from the school's public photographs. Plan units are metres,
+X points east, +Y points south. South entrance massing remains estimated."""
from math import pi, sin, cos

from south08 import south_gate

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
