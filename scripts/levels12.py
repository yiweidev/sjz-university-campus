"""Cut real stair shafts and connected rooms out of selected existing wings.

u follows the gallery; v runs inward from its window wall. Each specification
uses the old survey frame, in metres, at the stair centre. Positive u points
towards the rooms. Coordinates are modelling assumptions, not surveyed plans.
"""
import json
from math import ceil, hypot
from pathlib import Path
from dataclasses import dataclass
from functools import lru_cache

@dataclass(frozen=True)
class Wing:
    key: str
    name: str
    shell: str
    x: float
    y: float
    dx: int
    dy: int
    span: float
    depth: float
    levels: tuple
    rooms: tuple
    entry: str
    @property
    def site(self):
        return self.shell[0]
    @property
    def food(self):
        return self.key in ('one','two')
    def pos(self,u,v):
        return self.x+self.dx*u,self.y+self.dy*v
    def local(self,u,v):
        x,y=self.pos(u,v)
        if self.key=='sd':return 300+y-307.8,480.5-(x-629)
        return x,y
    def cut(self,u,v,U,V,z,h):
        x,y=self.pos(u,v);X,Y=self.pos(U,V)
        return min(x,X),max(x,X),min(y,Y),max(y,Y),z,h

# Last value in levels is the soffit, not an extra storey. Floor labels for
# named rooms are backed by the university references in docs/floors-12.md.
wings=(
    Wing('sz','尚知楼','s_learn',496,294.56,-1,-1,54.9,15.14,
         (.18,3.98,7.83,11.68,15.53,19.26),
         ('教学门厅','265 · 教学事务','天象厅与地质矿物标本室','地图阅览','519 · 五彩社团坊'),'进圆厅后向西，穿过教室前的横廊'),
    Wing('sx','尚学楼','s_study',496,460.44,-1,1,54.9,15.14,
         (.18,3.98,7.83,11.68,15.53,19.26),
         ('教学门厅','多媒体教室','电子信息实践基地','计算机教室','研讨教室'),'进圆厅后向西，穿过教室前的横廊'),
    Wing('sd','尚德楼','s_east',612,303.93,-1,-1,14.8,14.31,
         (.18,4.02,7.86,11.7,15.54,19.28),
         ('南侧教学门厅','209 · 教室','304 · 教室','小组研讨','多媒体教室'),'从报告厅对面的门进入南侧塔楼'),
    Wing('ta','实训楼 A 座','s_lab',414.5,193.09,1,-1,51.9,14.21,
         (.18,4.50,8.70,12.90,17.10,21.18),
         ('实训门厅','影像实践','模型实训','数字创作','成果展览'),'穿过西侧工坊前的横廊'),
    Wing('tb','实训楼 B 座','s_lab',498.5,193.09,1,-1,51.9,14.21,
         (.18,4.50,8.70,12.90,17.10,21.18),
         ('陶瓷与作品展廊','造型实训','B303 · 工程制图','设计研讨','作品展示'),'穿过陶瓷工坊前的横廊'),
    Wing('art','尚美楼','s_west',267,311.03,-1,-1,48.4,15.85,
         (.17,3.84,7.56,11.28,14.91),
         ('陶瓷与美术作品','227 · 三维图形','摄影实验室与师生作品展厅','作品研讨'),'进南翼正门后右转'),
    Wing('one','第一食堂','s_lifeservice',488,979.52,-1,-1,58.42,31.02,
         (.511,5.38,9.23,13.0),
         ('学生餐厅','风味餐厅','共享用餐区'),'进门向右，沿前排走到东侧'),
    Wing('two','第二食堂','s_dining2',483.5,1038.02,-1,-1,59.42,20.02,
         (.511,5.38,9.23,13.0),
         ('学生餐厅','面点与小吃','共享用餐区'),'进门向右，沿前排走到东侧'),
    Wing('main','北区主教学楼','n_hall',200.32,312.04,1,1,30.9,14.81,
         (.837,4.73,8.38,12.26,16.14,20.02,24.36),
         ('门厅与阶梯教室','二楼报告厅','303 · 教室','421 · 教室','研讨教室','阅读自习'),'从阶梯教室前的门厅右转，走到西侧'),
    Wing('lib','北校区图书馆','n_lib',224.05,183.58,1,1,26.6,15.34,
         (.76,4.43,8.39,12.35,16.31,20.27,24.54),
         ('阅读门厅','东南 · 社会科学书库','共享阅读','自习阅览','东北 · 自然科学书库','研读空间'),'北门进入，沿服务台前通道向左走'),
)
# One template for the cut-outs and the new construction. East/west instances
# never share an origin with the Web camera or the UE centimetre coordinate frame.
REAR={'sz','sx','lib','ta','tb','sd'}
W=2.18
D=3.15
RUN=4.12
TURN=D+RUN+1.88

def width(w,i):
    if not i:
        if w.key in ('ta','tb'):return 3.96
        if w.key=='main':return 2.76
    return w.span

def room_depth(w,i):
    return 6.82 if w.key=='main' and i==1 else w.depth

def lightside(w,i):
    return w.key in REAR and not (w.key=='lib' and i==4)

@lru_cache(maxsize=1)
def cutlist():
    result={}
    for w in wings:
        cuts=[]
        key=w.key
        lo,hi=w.levels[0],w.levels[-1]
        def hole(*a):cuts.append(w.cut(*a))
        if w.food:
            # Clear the shaft through the first floor's concrete ceiling and
            # its beams only. The entrance and existing meal service stay put.
            hole(-2.23,D-.005,2.23,TURN+.18,lo+.05,w.levels[1]+.02)
            hole(-4.43,0,w.span,w.depth,w.levels[1]-.03,hi)
        else:
            if key=='main':
                hole(-2.3,0,2.76,TURN+.34,lo+.008,hi)
                hole(-2.3,0,w.span,6.85,4.51,hi)
                hole(-2.3,0,w.span,w.depth,8.16,hi)
                hole(1.7,.42,5.75,2.49,lo+.003,lo+2.91)
            elif key in ('ta','tb'):
                hole(-2.38,0,3.96,w.depth,lo,hi)
                hole(-2.38,0,w.span,w.depth,4.32,hi)
            else:
                hole(-2.38,0,w.span,w.depth,lo,hi)
            if key in ('sx','sz'):
                hole(-15.6,.21,-2.23,1.75,lo,lo+2.74)
            if key in ('ta','tb'):
                hole(3.59,.28,21.67,1.76,lo,lo+2.83)
            if key=='sd':
                hole(-6.3,.18,-2.15,2.67,lo,lo+2.87)
            if key=='art':
                hole(3.51,-3.3,6.49,.32,lo-.023,lo+2.89)
            if key=='lib':
                hole(-5.1,.48,-2.17,2.97,lo,lo+2.82)
        for i,z in enumerate(w.levels[:-1]):
            if not i and key not in ('lib','art','sd','sz','sx'):continue
            start=7.39 if key=='art' else 3.57
            end=w.span-.67
            # Punch actual daylight apertures in the exterior, preserving the
            # old roof, corner masonry and structural returns.
            y=w.depth if lightside(w,i) else 0
            hole(start,y-(.17 if y else 1.61),end,y+(2.9 if y else .17),z+.91,z+2.89)
        for tag in [w.shell]+({'main':['n_hallinside'],'lib':['n_libinside']}.get(key,[])):
            result.setdefault(tag,[]).extend(cuts)
    from open14 import cuts
    cuts(result)
    return result

def subtract(a,x,y,z,w,d,h,mat,cuts):
    """Subtract AABBs as up to six closed hulls. Preserve the existing RNG,
    UV-free materials, original building identifiers and BVH behaviour."""
    if not cuts:return False
    original=(x-w*.5,x+w*.5,y-d*.5,y+d*.5,z,z+h)
    todo=None
    for q in cuts:
        if any(q[k]>=original[k+1]-.0001 or q[k+1]<=original[k]+.0001 for k in (0,2,4)):continue
        if todo is None:todo=[original]
        out=[]
        for part in todo:
            if any(q[k]>=part[k+1]-.0001 or q[k+1]<=part[k]+.0001 for k in (0,2,4)):
                out.append(part);continue
            r=list(part)
            for k in (0,2,4):
                if q[k]-r[k]>.0008:
                    u=r.copy();u[k+1]=q[k];out.append(u);r[k]=q[k]
                if r[k+1]-q[k+1]>.0008:
                    u=r.copy();u[k]=q[k+1];out.append(u);r[k+1]=q[k+1]
        todo=out
        if not todo:break
    if todo is None:return False
    for l,r,t,b,z0,z1 in todo:
        a.rawbox((l+r)/2,(t+b)/2,z0,r-l,b-t,z1-z0,mat)
    return True

# Palette shared with the runtime material finish.
def materials():
    from base import palette
    palette.update(upTile12='d8d6ca',upCream12='eeeae1',upBand12='a5b7b3',
                   upOak12='bf905f',upSteel12='394d55',upWindow12='a5cddd',
                   upLamp12='fff5db',upGlass12='658f97',upGreen12='195c53',
                   upBlue12='2d5680',upRed12='8e3e32',upIvory12='f5ede1',
                   upRiser12='aba8a1',upNosing12='d9b46d',upScreen12='193e4a',
                   upWalnut12='73432e',upCeil12='e8e7df',upCloth12='41666e')
tile,cream,band,oak,steel,glass,light,pane,green,blue,red,white,riser,gold,screen,walnut,ceiling,cloth=(
    'up'+v+'12' for v in 'Tile Cream Band Oak Steel Window Lamp Glass Green Blue Red Ivory Riser Nosing Screen Walnut Ceil Cloth'.split())

class Floor:
    def __init__(self,a,w,i):
        self.a,self.w,self.i=a,w,i
        self.z=w.levels[i]
        self.height=w.levels[i+1]-self.z
        self.color=red if w.key in ('sd','art','one') else green if w.key in ('sz','lib','ta','two') else blue
        self.end=width(w,i)
        self.dep=room_depth(w,i)
        self.tail=i==len(w.levels)-2
        self.boxes=[]
        self.info=[]
        self.shades=[]
    def shade(self,u,v,du,dv):
        self.shades.append([round(k,3) for k in (u,v,du,dv)])
    def b(self,u,v,h,du,dv,dh,m):
        if min(du,dv,dh)<.001:return
        x,y=self.w.pos(u,v)
        self.a.box(x,y,self.z+h,du,dv,dh,m)
    def pt(self,u,v,h):
        return (*self.w.pos(u,v),self.z+h)
    def rail(self,s,e,r,m):
        self.a.tube(self.pt(*s),self.pt(*e),r,m,6)
    def sign(self,u,v,h,text,size,mat=white,normal='-v'):
        face={'-v':'N' if self.w.dy>0 else 'S','+v':'S' if self.w.dy>0 else 'N',
              '-u':'W' if self.w.dx>0 else 'E','+u':'E' if self.w.dx>0 else 'W'}[normal]
        self.a.text(text,*self.pt(u,v,h),size,mat,face)
        cr=self.a.col.objects[-1].data
        cr.fill_mode='FRONT';cr.extrude=0;cr.resolution_u=1
    def board(self,u,v,h,size,text,kind='plate',normal='-v'):
        self.info.append([*(round(x,4) for x in (u,v,h,size)),text,kind,normal])
    def deck(self):
        w=self.w; b=self.b;h=self.height; end=self.end; dep=self.dep
        # One continuous entrance gallery, real holes at every landing.
        if self.i or not w.food:
            b((end-2.37)/2,1.575,-.148,end+2.37,3.15,.148,tile)
            b((end+W)/2,(dep+D)/2,-.148,end-W,dep-D,.148,tile)
            if dep>TURN:
                b(-.09,(dep+TURN)/2,-.148,W*2+.18,dep-TURN,.148,tile)
            b(-2.27,(D+TURN)/2,-.148,.18,TURN-D,.148,tile)
            if not self.i:b(0,(D+TURN)/2,-.148,W*2,TURN-D,.148,tile)
            if self.tail:b((end-2.36)/2,dep/2,h-.125,end+2.36,dep,.125,ceiling)
        if not self.i and w.food:return
        # Enclose the gallery ends; the entrance gaps align with the cut in
        # the old facade. Never cap the incoming flight at the top landing.
        for s,u in [(-1,-2.30),(1,end-.076)]:
            gate=not self.i and ((s<0 and w.key in ('sx','sz','sd','lib')) or
                                 (s>0 and w.key in ('ta','tb','main')))
            if w.key=='eastgym' and s>0:
                b(u,3.25,0,.146,6.50,h-.13,cream)
                b(u,8.11,3.02,.146,3.22,h-3.15,cream)
                b(u,(9.72+dep)/2,0,.146,dep-9.72,h-.13,cream)
                for side in (-1,1):
                    b(u-.56,8.11+side*1.49,.013,1.21,.071,2.97,pane)
                    b(u,8.11+side*1.57,0,.176,.109,3.151,steel)
                self.board(u-.102,8.11,3.37,3.1,'南广场  /  EXIT','strip','-u')
                continue
            begin=3.06 if gate else 0
            b(u,(begin+dep)/2,0,.146,dep-begin,h-.13,cream)
            if gate:b(u,1.53,2.76,.146,3.06,h-2.87,cream)
        for v in (.067,dep-.067):
            if hasattr(w,'door') and not self.i and v<.1:
                self.opening()
                continue
            window=(v>.1)==lightside(w,self.i) and (self.i or w.key in ('sz','sx','sd','lib','art'))
            start=7.39 if w.key=='art' else 3.57
            l=2.23 if w.key=='main' and self.i==1 and v>.1 else -2.36
            r=end
            if w.key=='art' and not self.i and v<.1:
                b(.574,v,0,5.868,.135,h-.134,cream)
                b(5,v,2.81,2.99,.135,h-2.94,cream)
                l=6.49
            if not window:
                b((l+r)/2,v,0,r-l,.133,h-.13,cream)
                b((l+r)/2,v+(.078 if v<.1 else -.078),0,r-l,.047,.165,steel)
                continue
            e=end-.67
            b((l+start)/2,v,0,start-l,.133,h-.13,cream)
            b(end-.335,v,0,.67,.133,h-.13,cream)
            b((start+e)/2,v,0,e-start,.134,.91,band)
            b((start+e)/2,v,2.89,e-start,.134,h-3.02,cream)
            b((start+e)/2,v,.91,e-start,.055,1.98,glass)
            b((start+e)/2,v,.835,e-start,.405,.086,white)
            b((start+e)/2,v,2.419,e-start,.158,.075,steel)
            n=max(3,round((e-start)/1.615))
            for j in range(n+1):
                x=start+j*(e-start)/n
                b(x,v,.9,.163 if j%3==0 else .059,.19,2.,steel)
                if j%6==0:b(x,v+(-.18 if v>.1 else .18),.72,.59,.136,2.42,cloth)
        if w.key=='art' and not self.i:self.art_gate()
        # Ceiling grid and a continuous warm direction line along the floor.
        b((end-2.26)/2,.24,.001,end+2.26,.063,.006,self.color)
        for j in range(max(1,int((end+1)/4.38))):
            b(.01+j*4.38,1.41,h-.23,2.55,.185,.078,light)
        if (self.i and w.key!='main') or self.i>1:
            b((end+2.35)/2,dep-.185,h-.396,end-2.35,.197,.21,white)
        if not self.i and w.key in ('ta','tb','main'):
            b((end-2.35)/2,1.58,h-.15,end+2.35,3.16,.071,ceiling)
    def art_gate(self):
        b=self.b
        b(5,-1.1,-.148,3.12,2.42,.144,tile)
        for s in (-1,1):
            b(5+1.449*s,-.534,0,.081,1.25,2.84,steel)
            b(5+1.389*s,-.435,.14,.05,1.12,2.45,glass)
            b(5+1.318*s,-.391,1.12,.063,.062,.58,gold)
        b(5,-1.199,2.51,3.05,.12,.38,green)
        self.sign(5,-1.272,2.706,'尚美楼',.289)

    def stairs(self):
        b,w,h=self.b,self.w,self.height
        # The treads are closed, thin prisms. A solid wedge would seal the
        # lower flight and block the return when the next storey is stacked.
        for s in (-1,1):
            b(s*2.245,(D+TURN)/2,0,.128,TURN-D+.05,h,cream)
            b(s*2.165,(D+TURN)/2,0,.048,TURN-D,.217,steel)
        b(0,TURN+.067,0,4.59,.13,h,cream)
        b(0,TURN-.061,.77,3.97,.114,2.49,band)
        for s in (-1,1):
            b(s*.95,TURN-.16,1.,1.72,.07,2.06,pane)
            b(s*.95,TURN-.2,2.5,1.72,.074,.06,white)
        b(0,D-.028,h-.657,4.55,.14,.461,self.color)
        self.sign(0,D-.115,h-.424,f'{self.i+1}F',.34)
        self.board(1.16,D-.117,h-.426,1.76,('上楼' if self.i==0 else '下楼' if self.tail else '楼梯'),'strip')
        if not self.tail:
            # Tread depth must exceed the walking capsule radius (298 mm).
            # The two tall dining lobbies therefore use 13 steps per flight.
            count=min(13,ceil(h/.366))
            step=h/(2*count)
            length=RUN/count
            for side in (-1,1):
                for k in range(count):
                    v=D+(k+.5)*length
                    top=step*(k+1) if side==-1 else h-k*step
                    b(side*1.117,v,top-step-.046,2.15,length+.004,step+.046,riser)
                    b(side*1.117,v,top-.021,2.147,length+.002,.021,tile)
                    b(side*1.117,v+side*(length/2-.037),top,2.13,.046,.004,steel)
                def ht(t):
                    return (h*t*.5 if side==-1 else h*(1.-t*.5))+step*.44
                for x in (side*.082,side*2.115):
                    self.rail((x,D+.035,ht(0)+.897),(x,D+RUN-.02,ht(1)+.897),.045,walnut)
                    for k in range(5):
                        t=k/4
                        b(x,D+.04+(RUN-.08)*t,ht(t)-.155,.047,.047,1.035,steel)
                self.rail((side*.082,D+.04,ht(0)+.44),(side*.082,D+RUN-.04,ht(1)+.44),.022,steel)
            b(0,D+RUN+.94,h*.5-.179,4.36,1.88,.179,tile)
            b(0,TURN-.262,h*.5-.08,4.25,.156,.074,light)
            b(0,D+RUN+.762,h*.5+1.83,1.81,.198,.063,light)
        else:
            # Close the unused rising lane at the top without sealing the exit.
            b(-1.082,D+.018,0,2.172,.112,1.012,band)
            b(-1.082,D+.018,1.012,2.202,.157,.063,walnut)
            b(.005,D+RUN/2,0,.107,RUN+.05,1.03,band)
            b(.005,D+RUN/2,1.03,.147,RUN+.05,.074,walnut)
        if not self.i:b(1.099,D+.023,0,2.147,.125,2.31,cream)
        if not self.i:self.board(1.099,D-.054,1.47,1.76,'楼层导览','directory')
        if not self.tail:
            b(-1.144,D-.51,.006,1.508,.278,.007,self.color)
        if self.i:b(1.144,D-.51,.006,1.508,.278,.007,band)
        # Open well behind the stair enclosure is inaccessible.
        dep=self.dep
        if dep>TURN+.22:b(2.243,(TURN+dep)/2,0,.132,dep-TURN,h-.135,cream)

    def furniture(self,center,v0,v1,kind,width):
        b=self.b;h=self.height
        # All room types leave longitudinal and transverse accessible aisles.
        mid=(v0+v1)/2; length=v1-v0
        if kind=='meeting':
            # Shangxue 352, timber centre panel, maroon polished panels,
            # long table, central runner and continuous rectangular luminaire.
            real352=self.w.key=='sx' and self.i==2
            self.shade(center,mid-.11,3.37,length*.653)
            if real352:
                # The photograph shows a narrower boardroom than the
                # teaching bay. Leave a passage to the door behind the dais.
                width=9.83
                for side in (-1,1):
                    u=center+side*4.969
                    b(u,mid+.908,0,.15,length-1.55,h-.118,cream)
                    b(u-side*.096,mid+1,.021,.07,length-1.74,.109,walnut)
                    b(u-side*.17,mid+1,h-.478,.405,length-1.77,.322,white)
                    for j in range(3):
                        v=mid-2.464+j*3.43
                        b(center+side*3.56,v,h-.369,.645,2.94,.207,cream)
                        for ds in (-1,0,1):
                            self.a.tube(self.pt(center+side*3.56,v+ds*.839,h-.388),self.pt(center+side*3.56,v+ds*.839,h-.34),.086,light,10)
                    for j in range(2):
                        b(center+side*(2.35+j*.191),mid,h-.337,.047,length-.965,.035,light)
                        b(center,mid+side*(length/2-.48-j*.16),h-.337,4.77,.064,.035,light)
                    b(center+side*3.683,mid+1.965,.02,.733,4.233,.375,'#654d3b')
                    b(center+side*3.683,mid+1.965,.394,.744,4.138,.113,'#c7ab89')
                    b(center+side*3.991,mid+1.965,.498,.149,4.16,.531,'#bba181')
                    self.shade(center+side*3.683,mid+1.965,.782,4.31)
                # Ivory floor-standing air-conditioner and folded curtains.
                b(center+4.181,v1-.82,.005,.741,.483,2.141,white)
                for j in range(6):
                    b(center+4.181,v1-1.07,1.684+j*.062,.633,.02,.033,steel)
                for j in range(5):
                    v=v0+2.91+j*2.014
                    b(center+4.842,v,1.09,.087,1.94,2.257,glass)
                    b(center+4.792,v,1.031,.167,1.99,.099,oak)
                    for k in range(8):
                        b(center+4.753-(k%2)*.062,v+.092*k-.885,1.142,.107,.106,2.086,'#737b84' if k%2 else '#9ca2a7')
                for j in range(32):
                    b(center+(j-15.5)*.113,v1-.277,.09,.025,.023,h-.38,'#b38351')
                self.board(center,v1-.305,3.083,3.23,'石 家 庄 学 院','name')
                b(center,mid-.11,.824,.87,length*.636,.011,'#bb8065')
            for s in (-1,1):
                b(center+s*width*.355,v1-.18,0,width*.283,.18,h-.17,'#5c282a')
                for z in (.64,1.55,2.5):b(center+s*width*.355,v1-.281,z,width*.28,.027,.025,white)
                b(center+s*width*.298,mid,h-.26,.109,length-.59,.048,light)
                b(center,mid+s*(length/2-.39),h-.26,width*.604,.113,.048,light)
            b(center,v1-.18,0,width*.438,.179,h-.16,oak)
            b(center,v1-.326,1.17 if real352 else 1.07,2.87 if real352 else 3.84,.157,1.51 if real352 else 1.77,screen)
            b(center,v1-.42,1.25 if real352 else 1.154,2.71 if real352 else 3.656,.045,1.346 if real352 else 1.579,red)
            self.board(center,v1-.449,1.925,2.68 if real352 else 3.626,'未来信息技术学院','meeting')
            b(center,mid-.11,.731,2.673,length*.653,.091,walnut)
            b(center,mid-.11,.823,.589,length*.618,.013,'#d2a899' if real352 else band)
            for j in range(6):
                v=mid-.11+length*.109*(j-2.5)
                for s in (-1,1):
                    u=center+s*1.779
                    b(u,v,.013,.133,.53,.441,steel)
                    b(u,v,.441,.587,.572,.115,'#af876e')
                    b(u+s*.264,v,.55,.092,.55,.468,'#af876e')
                    b(u-s*.792,v,.829,.293,.386,.023,white)
                    self.shade(u,v,.627,.61)
                    if real352:
                        for r in (-1,1):
                            b(u,v+r*.282,.639,.512,.047,.052,'#a38a6c')
                            b(u-s*.172,v+r*.282,.457,.037,.038,.196,steel)
                            b(u,v+r*.17,.011,.583,.049,.039,steel)
                        b(u+s*.252,v,.949,.111,.519,.174,'#b49a80')
                        x=u-s*1.194
                        self.a.tube(self.pt(x,v+.194,.826),self.pt(x,v+.194,1.047),.044,glass,8)
                        self.a.tube(self.pt(x,v+.194,.909),self.pt(x,v+.194,.974),.046,white,8)
                        self.a.tube(self.pt(x,v+.194,1.048),self.pt(x,v+.194,1.073),.028,red,8)
                        b(x,v-.059,.829,.091,.21,.104,'#d4807c')
                        b(u-s*.707,v+.026,.853,.02,.172,.009,blue)
            for s in (-1,1):b(center,mid+s*length*.249,0,2.26,.165,.762,walnut)
        elif kind in ('books','science','library'):
            # Keep the reading aisle on the open side. 2F south stacks and
            # 5F north stacks occupy opposite ends of the eastern wing.
            for j in range(3):
                v=mid+(j-1)*2.36
                u=center+width*.19
                L=width*.412
                b(u,v,0,L,.541,1.897,walnut)
                for k in range(5):
                    b(u,v,.12+k*.371,L+.081,.819,.052,oak)
                    for s in (-1,1):b(u,v+s*.312,.17+k*.371,L-.19,.119,.273,(blue,green,red,cloth,band)[(k+j)%5])
                for s in (-1,1):b(u+s*L*.5,v,0,.108,.868,1.978,oak)
                self.shade(u,v,L,.903)
                for side in (-1,1):
                    self.board(u,v+side*.421,.997,L-.135,'社会科学' if kind=='books' else '自然科学' if kind=='science' else '借阅','spines','-v' if side<0 else '+v')
            for j in (-1,1):
                x=center-width*.238
                v=mid+j*2
                self.desk(x,v,min(4.7,width*.311),True,'library')
        elif kind=='studio':
            b(center,v1-1.17,.03,6.9,.16,2.91,cloth)
            self.shade(center,mid+2.17,1.1,1.1)
            # Backdrop roll, collapsible tripod, camera body and lens.
            self.rail((center-3.61,v1-1.17,2.912),(center+3.61,v1-1.17,2.912),.112,steel)
            for delta in (-1,0,1):
                self.rail((center,mid-2.086,1.255),(center+.559*delta,mid-2.08+(.36 if delta else -.617),.005),.039,steel)
            b(center,mid-2.081,1.22,.316,.142,.209,steel)
            self.rail((center,mid-2.01,1.326),(center,mid-1.843,1.326),.089,screen)
            b(center,mid-2.156,1.249,.249,.019,.138,pane)
            for side in (-1,1):
                u=center+side*3.45
                self.rail((u,v1-1.17,0),(u,v1-1.17,3.06),.05,steel)
            for j in range(3):
                b(center+width*.5-.24,mid+(j-1)*2.01,1.18,.129,1.527,1.272,walnut)
                b(center+width*.5-.31,mid+(j-1)*2.01,1.277,.029,1.33,1.077,(cloth,pane,green)[j])
            b(center,v1-2.36,0,6.9,2.58,.04,band)
            for s in (-1,1):
                u=center+s*3.81
                self.rail((u,mid,0),(u,mid,2.23),.055,steel)
                for k in (-1,1):self.rail((u,mid,.45),(u+k*.365,mid+k*.39,.02),.037,steel)
                b(u,mid,1.88,1.032,.22,1.018,steel)
                b(u,mid+.126,1.91,.962,.052,.965,light)
            b(center,mid+2.17,.12,1.062,1.062,.746,white)
            self.a.tube(self.pt(center,mid+2.17,.868),self.pt(center,mid+2.17,1.388),.218,oak,14)
        elif kind in ('expo','pottery'):
            for j in range(3):
                for s in (-1,1):
                    u=center+s*width*.226;v=mid+2.361*(j-1)
                    self.shade(u,v,1.4,1.4)
                    b(u,v,0,1.26,1.26,.82,white)
                    b(u,v,.82,1.29,1.29,.05,oak)
                    for k,(z,r) in enumerate(((0,.241),(.146,.327),(.292,.236),(.438,.162))):
                        self.a.tube(self.pt(u,v,.87+z),self.pt(u,v,1.024+z),r,(pane,red,white)[j],10)
            self.board(center,v1-.285,2.062,4.561,'造型与工艺','art')
        else:
            b(center,v1-.216,1.015,min(7.6,width-.5),.149,1.85,steel)
            b(center,v1-.299,1.09,min(7.44,width-.65),.078,1.693,green)
            b(center,v1-.395,.971,min(7.513,width-.58),.239,.076,white)
            if kind in ('society','geo','computer','lab','draft','report'):
                self.board(center,v1-.357,1.934,min(width*.452,3.01),
                    {'society':'五彩社团坊','geo':'地理与环境','draft':'工程制图','computer':'计算机应用','lab':'电子信息','report':'学术报告'}[kind],kind)
            if length>6.5:
                b(center,mid+.52,h-.624,.44,.39,.166,white)
                b(center,mid+.52,h-.466,.043,.043,.319,steel)
                b(center+width*.188,v1-1.37,.033,1.43,.641,.873,walnut)
                b(center+width*.188,v1-1.37,.909,1.62,.778,.083,oak)
            cols=3 if width>12 else 2
            count=4 if length>10.28 and kind not in ('society','draft') else 3 if length>7.5 else 1
            for i in range(cols):
                u=center+(i-(cols-1)*.5)*(width-1.38)/cols
                for j in range(count):
                    v=v0+1.944+(length-4.58)*j/max(1,count-1)
                    if count==1:v=mid+.04
                    self.desk(u,v,min(2.88,(width-1.62)/cols-.88),False,kind)
            if kind in ('society','draft','lab','geo'):
                b(center+width*.5-.513,mid,0,.578,3.02,1.82,band)
                for i in range(4):
                    b(center+width*.5-.835,mid+(i-1.5)*.732,.109,.078,.692,1.636,white)
                    b(center+width*.5-.893,mid+(i-1.5)*.732+.221,.764,.048,.058,.213,steel)
        for u in (-1,0,1):
            for j in (1,2,3) if length>6 else (2,):
                b(center+u*width*.309,v0+j*length*.25,h-.208,1.306,.41,.053,light)

    def desk(self,u,v,width,both,kind):
        b=self.b
        color=self.color if kind not in ('computer','lab') else blue
        self.shade(u,v if both else v-.18,width,1.774 if both else 1.003)
        b(u,v,.719,width,1.01 if both else .591,.069,oak)
        for s in (-1,1):b(u+s*(width*.5-.107),v,0,.063,.544,.719,steel)
        if not both:b(u,v+.201,.389,width-.136,.075,.332,band)
        for s in ((-1,1) if both else (-1,)):
            for j in (-1,1):
                x=u+width*.244*j
                d=v+s*(.831 if both else .577)
                b(x,d,0,.11,.271,.437,steel)
                b(x,d,.431,.48,.425,.077,color)
                b(x,d+.176*s,.508,.465,.063,.344,color)
                if kind in ('lab','computer','society'):
                    b(x,v+.149,.789,.176,.126,.235,steel)
                    b(x,v+.152,.944,.592,.062,.37,steel)
                    b(x,v+.116,.976,.545,.017,.296,pane)
                    b(x,v-.111,.793,.389,.128,.028,steel)
                    if kind in ('lab','society') and j==-1:
                        self.board(x,v+.103,1.123,.541,'GIS' if kind=='society' else 'AI','monitor')
                elif kind in ('draft','library','geo'):
                    b(x,v+s*.124,.792,.425,.322,.011,white)
                    b(x,v+s*.124,.804,.298,.017,.006,blue)
        if both:b(u,v,.79,width-.18,.069,.241,green)

    def dining(self):
        # Inset kiosks along the rear, smaller islands and back-to-back seats.
        b=self.b;h=self.height;depth=self.dep
        b(self.end*.5,depth-1.92,0,self.end,3.6,h-.13,band)
        sky=self.w.key=='one' and self.i==1
        if sky:
            from real13 import sky_room,table,counters
            sky_room(self)
        kitchen=('特色面食','蒸点','家常菜','烤盘饭','牛肉面','轻食','现磨豆浆','馄饨')
        for k in range(8):
            u=5.8+k*6.58;v=depth-3.868
            hue=(green,red,blue,walnut)[(k+self.i+(self.w.key=='two'))%4]
            b(u,v,.89,6.187,.25,1.731,steel)
            b(u,v-.122,1.141,5.876,.173,1.371,pane)
            b(u,v-.232,2.382,6.078,.208,.721,hue)
            b(u,v-.598,0,6.012,.852,.946,hue)
            b(u,v-.579,.932,6.13,.975,.117,white)
            for s in (-1,1):
                b(u+s*1.347,v-.692,1.052,.35,.221,.247,steel)
                b(u+s*1.347,v-.818,1.099,.286,.04,.154,light)
            if sky:counters(self,v,u,k)
            self.board(u,v-.352,2.743,4.617,kitchen[(k+self.i)%8],'food')
        for j in range(3 if depth<22 else 5):
            v=4.93+4.092*j
            for k in range(9):
                u=6.156+k*5.84
                if sky:u+=.854 if k==4 else -.854 if k==5 else 0
                self.shade(u,v,2.66,2.029)
                if sky:
                    table(self.a,*self.w.pos(u,v),self.z,('citrus13','pewter13')[(k+j//2)%2],True)
                    continue
                b(u,v,.756,2.623,.878,.076,oak)
                b(u,v,.083,2.23,.182,.673,steel)
                for s in (-1,1):
                    b(u+s*.946,v,0,.14,1.93,.144,steel)
                    b(u,v+s*.823,.14,1.927,.118,.318,steel)
                    b(u,v+s*.824,.435,2.551,.414,.086,(self.color,oak,red)[(k+j)%3])
                    b(u,v+s*.978,.511,2.542,.085,.297,band)
                b(u,v,h-.336,2.286,.12,.107,light)
                for s in (-1,1):b(u+.81*s,v,h-.235,.035,.035,.11,steel)
        for k in range(5):
            for j in range(2):
                u=9.1+k*11.678;v=6.27+j*(depth-13.62)
                if sky and k==2:
                    for sign in (-1,1):
                        c=u+sign*6.02
                        b(c,v,0,.704,.704,h-.132,white)
                        b(c,v,.01,.858,.858,.18,steel)
                        b(c,v,2.79,.816,.816,.21,steel)
                        for t in (-1,1):b(c+t*.277,v-.358,.18,.028,.053,2.64,steel)
                        b(c,v-.384,.997,.521,.036,1.152,green)
                        self.board(c,v-.418,1.57,.48,'惜粮','food')
                    continue
                b(u,v,0,.574,.574,h-.132,white)
                b(u,v,.139,.62,.62,1.073,self.color)

    def outfit(self):
        i,w=self.i,self.w
        self.deck()
        self.stairs()
        b=self.b
        if w.food:
            if i:self.dining()
            return
        if not i and w.key in ('ta','tb','main'):return
        data=ROOMS.get((w.key,i+1))
        if data is None:
            data=[(w.rooms[i],'class'),('阅览与讨论','library'),('互动教室','class')]
        front=3.14; end=self.end
        # 2F of the main north hall overlooks the entrance, leaving the old
        # stepped hall's double-height space undisturbed.
        if w.key=='main' and i==1:
            self.report();return
        n=5 if w.key in ("dormE","dormW") else 1 if end<16 else 2 if end<38 else 3
        width=(end-2.54)/n
        for j in range(n):
            left=2.381+width*j
            center=left+width/2
            kind=data[j%len(data)][1]
            text=data[j%len(data)][0]
            door=left+1.572
            if j:b(left,(front+self.dep)/2,0,.141,self.dep-front,self.height-.128,cream)
            for l,r in ((left,door-.847),(door+.847,left+width)):
                b((l+r)/2,front,0,r-l,.135,self.height-.128,cream)
                b((l+r)/2,front-.079,0,r-l,.059,.174,steel)
                if r-l>4.8:
                    b((l+r)/2+.35,front,1.325,r-l-2.28,.249,1.341,steel)
                    b((l+r)/2+.35,front,1.423,r-l-2.438,.266,1.152,pane)
            for s in (-1,1):b(door+s*.836,front,0,.08,.229,2.432,walnut)
            b(door,front,2.397,1.748,.236,.139,walnut)
            b(door,front,2.532,1.699,.139,self.height-2.652,cream)
            b(door+.562,front-.105,2.616,2.799,.115,.468,self.color)
            self.board(door+.562,front-.168,2.85,2.747,text,'plate')
            # Corridor noticeboard, alternating frames and a continuous dado.
            if width>8 and not (not i and hasattr(w,'door') and abs(w.door-center-1.31)<3.68):
                b(center+1.31,.151,.967,3.902,.099,1.132,walnut)
                b(center+1.31,.212,1.015,3.79,.051,1.033,green)
                self.board(center+1.31,.249,1.529,3.76,text,'notice','+v')
                b(center+1.32,front-.111,.018,width*.741,.057,.714,band)
                b(center+1.32,front-.117,.732,width*.741,.071,.043,oak)
            # Door leaf on a wall return, outside both circulation lanes.
            b(door-.787,front+.49,.027,.084,1.008,2.345,walnut)
            b(door-.732,front+.486,1.405,.051,.456,.681,pane)
            b(door-.677,front+.867,.991,.122,.186,.057,gold)
            self.furniture(center,front+.06,self.dep-.25,kind,width)
            self.boxes.append([round(door,3),round(center,3),text,kind])
        if w.key in ('sz','sx','sd','lib','art') and not self.i:
            self.board(.083,.152,1.683,3.412,w.name,'entry','+v')

    def report(self):
        b=self.b
        for l,r in ((2.32,3.11),(5.06,self.end)):b((l+r)/2,2.71,0,r-l,.148,3.501,cream)
        b(4.083,2.71,2.46,2.01,.188,1.062,cream)
        self.board(4.083,2.606,2.873,2.66,'二楼报告厅','plate')
        for j in range(11):
            u=7+j*1.71
            self.shade(u,5.52,1.15,2.23)
            b(u,5.52,0,.321,1.887,.467,steel)
            b(u,5.52,.465,.651,2.13,.14,red)
            b(u-.267,5.52,.598,.135,2.119,.566,red)
            b(u+.687,5.52,.04,.122,2.21,.658,walnut)
            b(u+.716,5.52,.689,.4,2.31,.087,oak)
            b(u,5.52,3.268,.22,1.61,.09,light)
        b(28.58,4.719,0,4.31,3.736,.215,walnut)
        b(30.42,4.702,.84,.13,3.415,2.09,red)
        self.board(30.336,4.702,1.884,3.275,'石家庄学院','meeting','-u')
        self.boxes.append([4.083,18.1,'二楼报告厅','report'])

    def connecting(self):
        if self.i:return
        b=self.b; w=self.w;key=w.key
        # Actual walkable threshold strips bridge the old lobby and each new
        # landing. None of these connections warps the character.
        if key in ('sz','sx'):
            b(-9.023,.974,-.04,13.53,1.53,.048,tile)
            self.board(-13.679,1.774,2.591,2.26,'楼梯','arrow','-v')
            self.board(-15.47,1.023,2.1,1.51,'楼梯','arrow','-u')
        if key in ('ta','tb'):
            b(12.554,1.1,-.047,17.92,1.47,.055,tile)
            self.board(19.26,1.798,2.56,2.52,'楼梯','arrow')
        if key=='sd':
            b(-4.365,1.423,-.096,4.34,2.491,.096,tile)
            for v in (.152,2.742):b(-3.475,v,0,2.536,.119,3.075,cream)
            b(-3.46,1.427,2.86,2.56,2.53,.236,cream)
            b(-4.881,1.43,2.807,.19,2.89,.484,red)
            self.sign(-4.991,1.43,3.05,'教学区',.336,white,'-u')
        if key=='lib':
            b(-3.64,1.685,-.17,2.79,2.46,.179,tile)
            b(-3.621,1.691,2.807,2.695,2.52,.25,cream)
            self.board(-4.958,1.701,2.947,2.39,'东区书库','strip','-u')
            # Campus newspaper: a recruitment booth on the east side of
            # the north entrance. Furniture and screen are generic.
            b(-6.171,3.49,0,1.5,1.044,2.27,green)
            b(-6.171,2.928,.41,1.261,.09,1.66,cream)
            b(-6.171,2.86,1.18,.83,.096,.574,screen)
            b(-6.171,2.72,.952,1.075,.34,.088,oak)
            self.board(-6.171,2.861,1.941,1.23,'智慧招聘','strip')
        if key=='main':
            b(3.68,1.49,-.137,2.31,1.931,.141,tile)
            self.board(3.022,1.479,3.076,2.48,'上楼','strip','+u')

# The named examples use published rooms. Other labels describe model uses.
ROOMS={
 ('sz',2):[('265 · 教学事务','meeting'),('多媒体教室','class'),('自习室','class')],
 ('sz',3):[('地理与环境','geo'),('制图研习','draft'),('课堂讨论','class')],
 ('sz',4):[('地图阅览','geo'),('地理教学','class'),('研读区','library')],
 ('sz',5):[('519 · 五彩社团坊','society'),('社团实践','geo'),('成果交流','expo')],
 ('sx',3):[('352 · 会议室','meeting'),('AI 创客中心','lab'),('电子信息实践','lab')],
 ('sx',4):[('计算机教室','computer'),('课程实践','computer'),('作品交流','class')],
 ('sd',4):[('小组研讨','meeting')],
 ('art',1):[('132 · 陶瓷','pottery'),('134 · 三维打印与美术展','painting'),('128 · 木材加工','draft')],
 ('art',2):[('227 · 三维图形','computer'),('229 · 二维图形','computer'),('231 · 动作检测','studio')],
 ('art',3):[('328 · 摄影','studio'),('330 · 数字媒体','lab'),('332 · 媒体影音','studio')],
 ('ta',2):[('影像实践','studio'),('数字工作台','computer'),('作品交流','expo')],
 ('ta',3):[('模型实训','draft'),('材料研究','expo'),('空间绘制','computer')],
 ('ta',4):[('数字创作','lab'),('摄影练习','studio'),('研讨','meeting')],
 ('ta',5):[('成果展览','expo'),('影像展台','studio'),('学生创作','expo')],
 ('tb',2):[('造型实训','pottery'),('模型绘制','draft'),('作品展','expo')],
 ('tb',3):[('B303 · 工程制图','draft'),('B304A · 人机工学','lab'),('B304B · 材料手工','draft')],
 ('tb',4):[('设计研讨','meeting'),('制图工作台','draft'),('创作交流','expo')],
 ('tb',5):[('作品展示','expo'),('陶艺造型','pottery'),('读图','draft')],
 ('lib',1):[('阅读门厅','library'),('阅览','library')],
 ('lib',2):[('社会科学书库','books'),('社会科学阅览','books')],
 ('lib',3):[('共享阅读','library'),('阅读讨论','meeting')],
 ('lib',4):[('自习阅览','library'),('读者研讨','class')],
 ('lib',5):[('自然科学书库','science'),('科学期刊','science')],
 ('lib',6):[('研读空间','library'),('小组学习','meeting')],
 ('main',5):[('教学研讨','meeting'),('多媒体教室','computer')],
 ('main',6):[('自习室','class'),('阅览','library')]
}

def build_wings(a):
    from open14 import EXTRA, Suite, prepare
    prepare()
    materials()
    manifest=[]
    for w in wings+EXTRA:
        if a.code!=w.site:continue
        old=a.pivot
        if w.key=='sd':a.pivot=(629,307.8,300,480.5)
        def web(u,v):
            X,Y,_=a.point(*w.pos(u,v),0)
            return [round(X,4),round(-Y,4)]
        o=web(0,0)
        basis=lambda p:[round(x-y,4) for x,y in zip(p,o)]
        meta=dict(key=w.key,name=w.name,site=w.site,origin=o,u=basis(web(1,0)),
                  v=basis(web(0,1)),span=w.span,depth=w.depth,levels=w.levels,
                  title=w.rooms,entry=w.entry,details=[])
        for i,title in enumerate(w.rooms):
            pid=f'{a.code}_up12_{w.key}_F{i+1}'
            a.group(pid,f'{w.name} · {i+1} 层 · {title}')
            f=(Suite if w in EXTRA or w.key in ('art','sz') else Floor)(a,w,i)
            if w in EXTRA:
                meta['portal']=[w.door,-w.approach,w.entry,' / '.join(dict.fromkeys(w.rooms))]
            f.outfit()
            f.connecting()
            meta['details'].append(dict(pid=pid,boards=f.info,rooms=f.boxes,shades=f.shades))
        a.flush()
        a.pivot=old
        manifest.append(meta)
    return manifest
