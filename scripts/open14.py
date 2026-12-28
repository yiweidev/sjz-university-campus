"""1.4 walkable wings. Survey frame is east/south in metres. The shell and the
door portal are cut before the furnishing pass so all three exports agree.
Room assignments are illustrative unless documented in docs/real-14.md.
"""
from dataclasses import dataclass
from math import cos, sin, pi, radians
from random import Random
from levels12 import (Wing, Floor, tile, cream, band, oak, steel, glass, light,
                      pane, green, blue, red, white, riser, gold, screen, walnut,
                      ceiling, cloth, ROOMS, subtract)

@dataclass(frozen=True)
class Open(Wing):
    door: float
    swap: bool=False
    rotation: float=0
    approach: float=5.4
    def grid(self,u,v):
        e,n=(v*self.dy,u*self.dx) if self.swap else (u*self.dx,v*self.dy)
        return self.x+e,self.y+n
    def pos(self,u,v):
        x,y=self.grid(u,v)
        if not self.rotation:return x,y
        return rotate(x,y,self,self.rotation)
    def cut(self,u,v,U,V,z,h):
        x,y=self.grid(u,v);X,Y=self.grid(U,V)
        return min(x,X),max(x,X),min(y,Y),max(y,Y),z,h

def rotate(x,y,w,ang):
    cx,cy=w.x+w.door,w.y-8.32
    a,b=x-cx,y-cy
    return cx+a*cos(ang)-b*sin(ang),cy+a*sin(ang)+b*cos(ang)

# Wings follow the pre-existing roof envelopes, retaining the oblique residences.
EXTRA=(
 Open('admin','行政楼','s_admin',621.4,295.6,1,-1,27.8,12.91,
      (.63,4.31,8.05,11.87,15.77),('接待大厅 · 第一会议室','行政办公回廊','校务会议室','校务办公与交流'),'从三柱门架后的正门进入，楼梯在西侧',14.5,False,0,9),
 Open('union','大学生活动中心','s_activity11',593.68,488,1,1,52.22,32.3,
      (.19,3.68,7.09,10.37),('招聘展览厅 · 青年之家','文艺排练厅','多功能舞台'),'从西面广场进入，沿门厅向北',26,True,0,7),
 Open('market','校园超市','s_service10',324.84,1016,1,-1,18.74,16,
      (.18,4.31),('日用百货 · 冷藏与收银',),'东侧步道北段，绿色门楣',9,True),
 Open('clinic','校医务室','s_service10',324.84,1038,1,-1,8.92,11,
      (.18,4.31),('健康服务 · 候诊门厅',),'沿生活区东侧步道，在超市和驿站之间',4.4,True),
 Open('parcel','快递驿站','s_service10',324.84,1049.9,1,-1,18.24,15,
      (.18,4.31),('包裹架 · 取件台',),'沿生活区东侧步道向南，蓝色招牌下',7.1,True),
 Open('tea','蜜雪冰城 · 南校区店','s_mixue10',602.3,1100.64,1,-1,11.61,9.91,
      (.201,3.91),('点单 · 制茶 · 取茶',),'从学苑路红白门头进入，左侧点单，右侧取茶',4.7),
 Open('eastgym','体育馆东翼','s_sportwing13',664.21,599,1,-1,82.72,16.13,
      (.204,8.14),('乒乓球 · 健美操 · 体测',),'沿东侧铺装步道，进南端入口',69.2,True),
 Open('teacher','教师职业技能实训中心','n_side',270.55,277.91,1,-1,35.66,11.63,
      (.182,3.99,7.88,11.77,15.66,19.56,23.46),('实训接待 · 手工教室','三笔字与书画','微格教学','普通话口语','心理与观察','信息技术实训'),'南翼正门上楼，行知讲堂保留在北翼',16.45),
 Open('chem','化工制药实验中心','n_chem11',119,281.91,1,-1,40.68,11.55,
      (.183,4.01,7.94,11.87,15.69),('实验门厅 · 安全教育','基础化学','制药工程教学','仪器分析'),'从南翼靠庭院一侧的入口进入，沿走廊向西',29),
 Open('refectory','北校区学生食堂','n_life',364.35,430.68,1,1,45.73,24.47,
      (.183,3.79,7.41),('学生餐厅','教工餐厅 · 就餐区'),'经北面小广场进入，西侧上楼',21.65,False,0,6.2),
 *(Open(key,'北区学生公寓 · '+name,'n_life',cx-24.14,cy+8.32,1,-1,51.18,16.61,
       (.18,3.41,6.68,9.95,13.22,16.49,19.57),('值班门厅 · 寝室',)+tuple('寝室与学习区' for _ in range(5)),
       '从南面单元门厅进入，沿走廊向西',24.14,False,-.024,5.1)
   for cx,cy,key,name in [(255.7,424,'dormW','西排'),(313.1,422.5,'dormE','东排')]),
 Open('ngym','北区运动场 · 西侧内翼','n_sportwing13',384.26,278.15,1,-1,51.57,25.5,
      (.205,7.39),('风雨操场 · 室内球类',),'田径场西侧，东面雨棚入口',38,True),
 Open('arena','北区综合场馆','n_east',401.79,341.3,1,-1,29.9,51.36,
      (.2,13.84),('室内篮球 · 羽毛球',),'从场地西侧南馆的东门进入',13.7,True),
 Open('gymN','北区体育训练馆','n_east',382.83,249.79,1,-1,22.91,41.5,
      (.2,11.85),('训练球场 · 体能',),'从场地西侧北馆的东门进入',10.21,True),
)
BY_KEY={w.key:w for w in EXTRA}
DORMS=tuple(w for w in EXTRA if w.rotation)
def cuts(result):
    for w in EXTRA:
        q=w.door
        aisle=1.02 if w.key=='tea' else 1.53
        holes=[w.cut(-2.37,0,w.span,w.depth,w.levels[0]-.018,w.levels[-1]),
               w.cut(q-aisle,-3.1,q+aisle,.3,w.levels[0]-.015,w.levels[0]+2.61)]
        if w.key=='admin':holes.append(w.cut(q-1.53,-2.35,q+1.53,.15,.627,3.27))
        if w.key=='eastgym':
            holes.append(w.cut(w.span-.27,6.5,w.span+2.35,9.72,.197,3.26))
        result.setdefault(w.shell,[]).extend(holes)
        if w.key=='tea':result.setdefault('s_frontage',[]).extend(holes)

def cut_rotated(a,x,y,z,w,d,h,m,angle):
    # Old north blocks use a half-turn even for axis-aligned facades.
    if abs(sin(2*angle))<1e-6:
        if abs(sin(angle))>.5:w,d=d,w
        return subtract(a,x,y,z,w,d,h,m,a.cuts)
    if a.id!='n_life' or abs(angle+.024)>1e-6:return False
    wing=min(DORMS,key=lambda q:abs(x-q.x-q.door))
    class Local:
        def rawbox(self,X,Y,Z,W,D,H,M):
            a.rawbox(*rotate(X,Y,wing,angle),Z,W,D,H,M,angle)
    return subtract(Local(),*rotate(x,y,wing,-angle),z,w,d,h,m,a.cuts)

def prepare():
    # Retain the numbered teaching spaces. Only reassign unnumbered rooms,
    # with the gallery sharing the media wing in the school exhibition report.
    ROOMS.update({
      ('sz',3):[('地质矿物标本室','mineral'),('天文地质馆 · 天象厅','planet'),('地理与环境','geo')],
      ('art',3):[('328 · 摄影','studio'),('330 / 332 · 数字媒体','lab'),('师生作品展厅','painting')],
      ('admin',1):[('接待大厅','reception'),('第一会议室','meeting')],
      ('admin',2):[('中庭回廊','balcony'),('综合办公室','computer')],
      ('admin',3):[('校务会议室','meeting'),('校务办公室','computer')],
      ('admin',4):[('交流研讨室','meeting'),('行政办公','computer')],
      ('union',1):[('青年之家','club'),('招聘展览厅','jobs'),('社团活动室','club')],
      ('teacher',1):[('教师技能展示','club'),('手工教室','calligraphy')],
      ('chem',1):[('实验安全','safety'),('化学教学','chemistry'),('制药教学','chemistry')],
    })
    for k,kinds in [('teacher',('calligraphy','micro','speech','mind','computer')),
                    ('chem',('chemistry','chemistry','chemistry')),('union',('theatre','theatre'))]:
        for i,kind in enumerate(kinds,2):
            text=BY_KEY[k].rooms[i-1]
            ROOMS[k,i]=[(text,kind),('舞台排演','theatre'),('舞蹈排练','dance')] if k=='union' else [(text,kind),('课程研习','class') if k=='teacher' else ('实验教学','chemistry')]
    for key in ('dormW','dormE'):
        for i in range(1,7):ROOMS[key,i]=[('值班室','duty') if j==1 and i==1 else (f'示范寝室 {i}0{j+1}','dorm') for j in range(5)]

class Suite(Floor):
    def b(self,u,v,h,du,dv,dh,m):
        w=self.w
        if min(du,dv,dh)<.0009:return
        # The first bay is a double-height lobby. A gallery runs past the
        # opening on 2F. Never cut a slab across the folded stair.
        if w.key=='admin' and self.i==1 and h<-.1 and du>18 and v>3:
            self.b(3.01,v,h,1.66,dv,dh,m)
            self.b((13.93+w.span)/2,v,h,w.span-13.93,dv,dh,m)
            self.b(8.885,4.22,h,10.09,2.14,dh,m)
            self.b(8.885,12.03,h,10.09,1.76,dh,m)
            return
        if getattr(w,"swap",False):du,dv=dv,du
        self.a.box(*self.pt(u,v,h),du,dv,dh,m,getattr(w,"rotation",0))
    def sign(self,u,v,h,text,size,mat=white,normal='-v'):
        if not getattr(self.w,'swap',False):return super().sign(u,v,h,text,size,mat,normal)
        nx,ny=self.w.dy,self.w.dx
        face={'-v':'E' if nx<0 else 'W','+v':'W' if nx<0 else 'E','-u':'N' if ny>0 else 'S','+u':'S' if ny>0 else 'N'}[normal]
        self.a.text(text,*self.pt(u,v,h),size,mat,face)
        cr=self.a.col.objects[-1].data;cr.extrude=0;cr.resolution_u=1;cr.fill_mode='FRONT'
    def opening(self):
        w,b,h=self.w,self.b,self.height
        q=w.door;r=.998 if w.key=='tea' else 1.48
        for L,R in ((-2.36,q-r),(q+r,w.span)):
            b((L+R)/2,.076,0,R-L,.149,h-.13,cream)
            b((L+R)/2,.185,0,R-L,.087,.162,steel)
        b(q,.076,2.56,2*r,.15,h-2.68,cream)
        for s in (-1,1):
            b(q+s*r,.04,0,.076,.31,2.64,steel)
            b(q+s*(r-.1),.677,.06,.06,1.31,2.38,pane)
            b(q+s*(r-.16),1.17,.84,.076,.084,.58,gold)
        b(q,.04,2.49,2*r,.31,.09,steel)
        if w.key!='admin':b(q,-.74,-.077,r*2+.08,1.55,.075,tile)
        b(q,.17,2.62,2*r,.13,.33,green)
        self.board(q,.245,2.79,r*1.76,'出 口  /  EXIT','strip','+v')
    def outfit(self):
        w=self.w
        if len(w.rooms)>1 and w.key!='refectory':
            super().outfit()
            return
        self.deck()
        if len(w.rooms)>1:self.stairs()
        else:
            # Single-storey halls have no dead stairs or blind shaft.
            self.board(.6,.19,1.67,3.66,w.name,'entry','+v')
        shared(self)
    def furniture(self,c,l,r,kind,width):
        if not furnish(self,c,l,r,kind,width):
            super().furniture(c,l,r,kind,width)


def lighting(f,c,mid,width,length):
    b=f.b
    for k in (-1,0,1):
        x=c+k*width*.296
        b(x,mid,f.height-.24,.067,length*.87,.068,steel)
        for j in (-1,0,1):b(x,mid+j*length*.29,f.height-.291,.274,1.42,.053,light)

def seat(f,x,y,col=cloth):
    b=f.b
    b(x,y,.034,.12,.28,.397,steel)
    b(x,y,.423,.54,.461,.102,col)
    b(x,y-.227,.472,.536,.082,.496,col)

def dome(f,c,v):
    # Inward facing midnight shell with a low horizon, star clusters and
    # meridians in actual 3D. No bitmap sky and no per-frame point uploads.
    r=2.87;bottom=.739
    def pt(a,b,d=0):
        radius=r-d
        return c+radius*cos(a)*cos(b),v+radius*sin(a)*cos(b),bottom+radius*sin(b)
    def vertex(p):return f.a.point(*f.pt(*p))
    a=f.a;steps=36;rng=Random(144)
    for j in range(10):
        h=pi/20
        for k in range(steps):
            p,q=2*pi*k/steps,2*pi*(k+1)/steps
            # Cut a walk-through portal on the aisle side of the drum.
            if 24<=k<30 and j<4:continue
            poly=[pt(p,j*h),pt(q,j*h),pt(q,(j+1)*h),pt(p,(j+1)*h)]
            if j==9:poly.pop()
            vs=[vertex(x) for x in poly]
            if f.w.dx*f.w.dy<0:vs.reverse()
            a.put(vs,[tuple(range(len(vs)))],'skyVault14')
            if k%6==0 and j<9:f.rail(pt(p,j*h,.015),pt(p,(j+1)*h,.015),.006,'#476081')
    for j in range(248):
        ang=rng.random()*2*pi;alt=rng.uniform(.12,1.53);sz=rng.uniform(.004,.016)
        if 4.18<ang<5.24 and alt<.65:continue
        pts=[vertex(pt(ang+u*sz/max(.18,cos(alt)),alt+t*sz,.073)) for u,t in ((-1,0),(0,1),(1,0),(0,-1))]
        a.put(pts,[(0,1,2,3),(3,2,1,0)],'star14')
    for i in range(3):
        last=None
        for k in range(7):
            p=pt(.3+2*i+k*.162,.57+.2*i+.119*sin(k*1.62),.05)
            if last:f.rail(last,p,.009,'#81b4ed')
            last=p
    for ring,n in [(1.56,9),(2.48,14)]:
        for i in range(n):
            angle=i*2*pi/n
            if abs(angle-1.5*pi)<.49:continue
            x,y=c+cos(angle)*ring,v+sin(angle)*ring
            f.b(x,y,.06,.421,.426,.385,'#294567')
            f.rail((x,y,.415),(x+.235*cos(angle),y+.235*sin(angle),.913),.209,'#446493')
    f.b(c,v,0,.57,.54,.64,steel)
    a.tube(f.pt(c,v,.64),f.pt(c,v,.79),.246,light,12)

def exhibit(f,c,l,r,w,kind):
    b=f.b;mid=(l+r)/2
    if kind=='planet':
        dome(f,c,mid)
        b(c,mid,.008,7.48,7.61,.017,'#1a3352')
        for s in (-1,1):
            b(c+s*.71,mid-3.29,.031,.067,1.297,.021,light)
        for s in (-1,1):
            b(c+4.66*s,mid,0,.119,8.17,f.height-.13,'#182d4c')
            b(c+4.561*s,mid,.24,.054,8.1,.042,light)
        b(c,r-.13,.02,w-.2,.22,3.37,screen)
        f.board(c,r-.256,2.18,5.39,'天 象 厅   ·   星 空 剧 场','strip')
        return
    lighting(f,c,mid,w,r-l)
    for i in (-1,0,1):
        x=c+i*w*.284
        if kind=='mineral':
            for side in (-1,1):
                y=mid+side*2.22
                b(x,y,.012,2.81,1.16,.786,'#873539')
                b(x,y,.798,2.91,1.21,.061,white)
                b(x,y,1.86,2.91,1.21,.082,steel)
                b(x,y,1.835,2.48,.41,.026,light)
                for s in (-1,1):
                    b(x,y+s*.54,.86,2.79,.026,.99,'displayGlass14')
                    for j in (-1,1):b(x+1.38*j,y+s*.55,.86,.035,.039,1.01,gold)
                color=('#685492','#4b9082','#a76b42','#e2ba76','#48799c','#8a655b')[i+1+(side+1)//2*3]
                for k in (-1,0,1):
                    xx=x+k*.831
                    for j in range(3):
                        p=xx+j*.144-.144
                        f.rail((p,y,.88),(p+(j-1)*.113,y+.057*k,1.349+.21*(j==1)+k*.075),.139,color)
                f.board(x,y-.596,.566,2.46,('石英晶簇','孔雀石','沉积岩')[i+1] if side<0 else ('方解石','蓝铜矿','变质岩')[i+1],'plate')
                f.shade(x,y,2.85,1.14)
        else:
            y=r-.57 if i==0 else mid+1.81
            b(x,y,0,3.49,.189,2.996,white)
            b(x,y-.118,.685,2.96,.091,1.997,walnut)
            b(x,y-.179,.74,2.839,.041,1.876,cream)
            f.board(x,y-.209,1.668,2.635,['山色','石院','风帆'][i+1],'print14')
            b(x,y-.76,3.12,2.88,.094,.105,steel)
            for k in (-1,1):
                f.rail((x+k*.88,y-.79,3.13),(x+k*.88,y-.61,2.933),.093,steel)
                b(x+k*.88,y-.609,2.883,.141,.113,.054,light)
            b(x,mid-1.19,0,1.11,.94,.786,cream)
            b(x,mid-1.19,.786,1.17,1.004,.075,oak)
            for j in range(3):f.rail((x-.37+j*.2,mid-1.18,.862),(x+.25-j*.11,mid-1.32,1.54-.11*j),.108,[red,gold,blue][i+1])
            f.shade(x,mid-1.19,1.15,.96)

def furnish(f,c,l,r,kind,w):
    b=f.b;mid=(l+r)/2;length=r-l
    if kind in ('mineral','planet','painting'):
        exhibit(f,c,l,r,w,kind);return True
    if kind not in ('reception','balcony','jobs','club','theatre','dance','chemistry','safety','calligraphy','micro','speech','mind','dorm','duty'):
        return False
    if kind not in ('reception','balcony','theatre','dance'):lighting(f,c,mid,w,length)
    if kind=='balcony':
        for y in (5.23,11.24):
            b(8.89,y,.013,10.29,.087,1.087,pane)
            b(8.89,y,1.105,10.33,.093,.073,walnut)
        for x in (3.78,14.012):
            b(x,8.23,.012,.107,6.112,1.095,pane)
            b(x,8.23,1.1,.141,6.189,.079,walnut)
        for x in (4.5,8.89,13.23):
            b(x,8.02,3.175,.299,6.14,.118,light)
        return True
    if kind=='reception':
        b(c,r-.22,.01,w-.27,.31,6.85,walnut)
        for j in range(20):b(c+(j-9.5)*.579,r-.397,.09,.055,.076,6.61,gold)
        b(c,r-.46,.27,9.95,.22,5.78,'#824032')
        f.board(c,r-.593,2.736,8.53,'厚德博学　崇实求新','motto14')
        b(c,r-1.98,.013,5.641,.81,1.038,oak)
        b(c,r-1.98,1.051,5.75,.91,.076,white)
        f.board(c,r-2.412,.541,3.53,'校务服务  /  RECEPTION','plate')
        for s in (-1,1):
            b(c+5.11*s,mid-.92,.015,.133,6.72,3.493,walnut)
            for j in range(3):
                b(c+5.0*s,mid-2.71+j*2.12,.09,.09,.163,3.33,gold)
        b(c,mid-.431,.016,5.33,2.61,.692,walnut)
        b(c,mid-.431,.719,5.42,2.63,.078,'#71977c')
        for i in range(2):
            x=c+(i-.5)*2.68
            b(x,mid-.4,.797,2.52,.137,.013,white)
            for k in range(10):
                b(x+(k%5-2)*.46,mid-.413+(.519 if k<5 else -.51),.797,.31,.519-(k%2)*.181,.109+.057*((k+2*i)%3),cream)
            f.board(x,mid-1.75,.431,2.23,['南校区','北校区'][i],'strip')
        f.shade(c,mid-.43,5.41,2.62)
        for i in range(3):
            p=c+(i-1)*2.71
            for j in range(16):
                a=j*pi/8
                f.rail((p+.98*cos(a),mid+.98*sin(a),5.38),(p+.98*cos(a+pi/8),mid+.98*sin(a+pi/8),5.38),.051,light)
            for s in (-1,1):b(p+s*.926,mid,5.38,.028,.028,1.42,steel)
        return True
    if kind=='dorm':
        # Three bunks, six desks and independent storage. Keep a 1.8 m aisle.
        for j in range(3):
            x=c+(-1 if j!=1 else 1)*3.31;y=l+3.11+3.21*j
            for h in (.369,1.782):
                b(x,y,h,1.12,2.08,.106,oak)
                b(x,y,h+.11,1.077,2.012,.107,('#8faebe','#87b3aa','#c19484')[j])
                b(x,y+.732,h+.217,.831,.37,.106,white)
            for s in (-1,1):
                for t in (-1,1):b(x+.538*s,y+1.009*t,.028,.052,.055,2.376,steel)
                b(x+.538*s,y,2.28,.039,1.453,.056,cream)
            for k in range(5):b(x,y-.984,.398+k*.316,.943,.058,.037,steel)
            b(2*c-x,y,.014,.769,2.32,.719,band)
            b(2*c-x,y,.733,.82,2.42,.067,oak)
            for s in (-1,1):
                b(2*c-x,y+s*.547,.811,.283,.54,.192,cloth if j%2 else red)
                seat(f,c+(c-x)*.729,y+s*.55,oak)
            f.shade(x,y,1.18,2.12)
        for s in (-1,1):
            b(c+s*4.55,mid,0,.087,length-.08,1.033,band)
            b(c+s*4.55,mid,1.03,.126,length-.08,.073,white)
        for j in range(3):
            y=l+3.11+3.21*j
            x=c+(-1 if j!=1 else 1)*3.31
            b(x,y-.35,.609,1.082,1.168,.088,('#7195af','#b6cdc3','#ce9781')[j])
            b(x,y-.35,2.011,1.082,1.168,.088,('#7195af','#b6cdc3','#ce9781')[j])
        b(c,r-.56,.015,3.7,.81,2.271,oak)
        for j in range(6):
            x=c+(j-2.5)*.601
            b(x,r-.985,.067,.569,.061,2.173,cream)
            b(x+.17,r-1.021,1.107,.04,.029,.19,steel)
        return True
    if kind in ('chemistry','safety'):
        for j in (-1,1):
            x=c+j*w*.22
            b(x,mid,.015,1.42,length*.48,.819,band)
            b(x,mid,.84,1.53,length*.49,.078,screen)
            for k in (-1,1):
                b(x,mid+k*1.28,.914,.063,.108,.789,steel)
                b(x,mid+k*.84,.926,.57,.54,.079,cream)
            b(x,mid,1.42,.413,2.971,.059,steel)
            for k in range(6):
                v=mid+(k-2.5)*.421
                b(x,v,1.479,.144,.171,.215,(green,white,walnut)[k%3])
                b(x,v,1.694,.093,.088,.056,blue)
            b(x,r-.71,.022,3.24,1.195,2.67,cream)
            b(x,r-1.317,.857,2.97,.064,1.533,screen)
            b(x,r-1.347,1.53,2.86,.045,.772,pane)
            b(x,r-1.367,.819,3.09,.479,.091,steel)
            b(x,r-.74,2.69,.536,.618,f.height-2.84,riser)
            f.board(x,r-1.348,2.495,2.167,'通 风 橱','strip')
            f.shade(x,mid,1.56,length*.505)
        x=c+w*.43;y=l+2.51
        f.rail((x,y,.019),(x,y,2.219),.055,green)
        f.rail((x,y,2.187),(x-.411,y,2.187),.052,green)
        f.a.tube(f.pt(x-.411,y,2.004),f.pt(x-.411,y,2.186),.209,green,10)
        f.a.tube(f.pt(x-.138,y,.922),f.pt(x-.138,y,1.054),.25,green,12)
        for j in (-1,1):b(x-.133+j*.108,y,1.04,.061,.071,.118,gold)
        f.board(c,r-.297,1.78,2.047,'安全防护','notice')
        f.board(x-.18,y+.16,1.625,1.35,'洗眼器','strip')
        return True
    if kind in ('theatre','dance'):
        b(c,mid,.002,w-.31,length-.18,.021,oak)
        b(c,r-3.29,.024,w-.78,5.96,.377,walnut)
        b(c,r-3.29,.401,w-.76,5.96,.055,oak)
        for j in (0,1):b(c,r-7+j*.41,.026,4.42,.41,.149*(j+1),oak)
        for k in range(17):
            x=c+(k-8)*w*.055
            b(x,r-.66+(k%2)*.141,.43,w*.056,.31,2.72,red if k%2 else '#742937')
            if k%2==0:f.rail((x,r-5.91,3.098),(x,r-5.55,2.829),.142,steel)
        for j in (2.92,3.145):b(c,r-5.91,j,w-.55,.057,.057,steel)
        for j in range(10):
            x=c+(j-4.5)*(w-.85)/10
            b(x,r-5.55,2.774,.186,.14,.076,light)
            f.rail((x-.52,r-5.91,2.92),(x+.52,r-5.91,3.14),.033,steel)
        f.board(c,r-1.039,1.97,7.83,'青 春 石 院   /   舞 台','motto14')
        for j in range(5):
            y=l+2.34+j*3.73
            b(c,y,3.059,w*.838,.163,.072,light)
            if kind=='dance':
                for s in (-1,1):
                    x=c+s*(w*.5-.29)
                    b(x,y,.42,.143,3.665,2.47,pane)
                    b(x-.251*s,y,.936,.09,3.73,.086,oak)
            elif j<4:
                for k in (-4,-3,-2,-1,1,2,3,4):seat(f,c+k*1.079,y+2.62,red if f.i==2 else cloth)
        return True
    if kind=='jobs':
        for side in (-1,1):
            for j in range(5):
                x=c+side*4.43;y=l+4.06+j*4.61
                b(x,y,.017,4.21,.13,2.867,white)
                b(x,y-.21,2.35,4.42,.599,.51,blue)
                b(x,y-1.53,0,3.37,.67,.778,band)
                b(x,y-1.53,.78,3.46,.759,.056,oak)
                f.board(x,y-.528,2.591,4.17,f'{j*2+(2 if side>0 else 1):02d}  校 园 招 聘','strip')
                f.board(x,y-.099,1.471,2.96,'岗位信息','notice')
                f.shade(x,y-1.53,3.44,.81)
        return True
    title={'speech':'教师口语 · 普通话','mind':'心理观察','micro':'微格教学','calligraphy':'三笔字 · 临帖','club':'青年之家','duty':'公寓服务'}[kind]
    b(c,r-.27,1.037,w*.667,.187,1.856,green)
    f.board(c,r-.376,1.968,min(w*.59,5.36),title,'art' if kind=='calligraphy' else 'notice')
    for row in range(3):
        y=l+2.36+(length-4.46)*row/2
        for s in (-1,1):
            x=c+s*w*.221
            f.desk(x,y,min(w*.31,3.36),False,'computer' if kind in ('speech','micro') else 'class')
            if kind=='calligraphy':
                b(x,y,.793,1.62,.443,.009,white)
                for j in range(4):b(x+(j-1.5)*.35,y,.805,.164,.225,.013,screen)
                b(x+.84,y,.805,.029,.429,.024,walnut)
            if kind in ('speech','mind'):b(x,y,.801,.092,.58,.517,pane)
    if kind=='micro':
        for s in (-1,1):
            b(c+s*4.33,l+1.69,1.82,.268,.306,.201,steel)
            b(c+s*4.33,l+1.69,2.02,.084,.084,f.height-2.17,steel)
        b(c,r-1.595,.02,2.7,.876,.913,walnut)
    return True


def shared(f):
    b=f.b;w=f.w;k=w.key;c=w.door
    L=w.span;D=w.depth
    def counter(x,y,width,title,color=green):
        b(x,y,.022,width,.796,.873,color)
        b(x,y,.893,width+.119,.914,.085,white)
        b(x-.46,y,.987,.369,.174,.405,steel)
        b(x-.46,y-.098,1.104,.341,.038,.251,pane)
        f.board(x,y-.417,.498,min(3.061,width-.14),title,'plate')
        f.shade(x,y,width,.86)
    def rack(x,y,size,packages=False):
        b(x,y,.036,size,.831,1.948,band if packages else steel)
        for i in range(4):
            b(x,y-.12,.129+i*.468,size+.08,1.116,.071,white)
            for j in range(5):
                color=(oak,walnut,oak,gold,cream) if packages else (red,blue,green,white,gold)
                xx=x+(j-2)*size*.19
                z=.205+i*.468
                b(xx,y-.51,z,size*.17,.271,.224+.041*((i+j)%3),color[(i*2+j)%5])
                if packages:
                    b(xx,y-.659,z+.126,.211,.016,.12,white)
                    b(xx+.043,y-.67,z+.126,.074,.018,.089,steel)
                else:
                    for sign in (-1,1):
                        b(xx+sign*.181,y-.654,z+.119,.261,.02,.129,cream)
                        b(xx+sign*.181,y-.668,z+.135,.128,.014,.062,(green,red)[i%2])
                    b(xx,y-.673,z+.153,.019,.016,.261,steel)
        f.shade(x,y,size,1.19)
    if k=='tea':
        lighting(f,4.6,4.86,12.6,9.21)
        # Wrapped red fascia, cabinet fronts, illuminated order kiosks.
        for i in range(17):
            b(-1.69+i*.79,9.253,.21,.756,.089,1.561,white if i%2 else cream)
        b(4.64,6.81,3.28,13.44,2.72,.169,'#b62233')
        for i in range(3):
            b(.6+i*4,5.497,3.235,3.821,.053,.058,light)
        for x in (-1.56,10.98):
            b(x,4.21,.016,.811,.415,1.721,white)
            b(x,3.986,.503,.747,.073,1.15,red)
            b(x,3.938,.66,.68,.075,.92,screen)
            for j in range(3):b(x,3.891,.857+.191*j,.481,.017,.073,white)
        b(4.65,9.51,0,13.57,.32,3.544,'#e8e2d7')
        b(4.65,9.33,1.825,13.51,.06,1.343,'#b91828')
        for i,title in enumerate(('鲜 柠 檬 水','冰 茶','鲜 奶 茶')):
            x=.6+4*i
            b(x,9.25,1.98,3.562,.119,1.03,cream)
            f.board(x,9.168,2.497,3.378,title,'menu14')
            b(x,8.76,0,3.66,.915,.946,steel)
            for j in (-1,0,1):
                f.a.tube(f.pt(x+j*.738,8.65,.947),f.pt(x+j*.738,8.65,1.59),.244,white if j else riser,12)
                b(x+j*.738,8.381,1.05,.12,.157,.103,steel)
        counter(2.12,5.76,5.00,'01　点单',red)
        counter(7.28,5.76,4.88,'02　取茶',red)
        for x in [2,7.3]:
            b(x,5.77,2.418,2.62,.103,.45,red)
            f.board(x,5.708,2.64,2.47,'点 单  /  ORDER' if x==2 else '取 茶  /  PICK UP','counter')
            for j in range(4):
                a=x+.41+j*.163
                f.a.tube(f.pt(a,5.52,.991),f.pt(a,5.52,1.232),.069,white,8)
                b(a,5.52,1.232,.144,.144,.023,red)
        for j in range(4):seat(f,10.57,1.66+j*.891,red)
    elif k in ('market','parcel'):
        p=k=='parcel'
        lighting(f,8,D*.51,L,D)
        counter(2.31,3.74,5.54,'出库 · 取件台' if p else '收 银  /  CHECKOUT',blue if p else green)
        for i in range(3):
            for j in range(3):
                x=1.326+i*6.426;y=6.47+j*3.02
                rack(x,y,4.39,p)
                f.board(x,y-.438,1.88,3.857,f'{chr(65+i)} – {j+1:02d}   包 裹' if p else ['休闲零食','日用文具','方便食品'][i],'strip')
        if not p:
            for i in range(6):
                x=1.49+i*2.62
                b(x,D-.86,.023,2.44,1.18,2.216,steel)
                b(x,D-1.468,.216,2.26,.079,1.89,pane)
                for z in (.694,1.221,1.765):b(x,D-1.512,z,2.26,.045,.03,light)
                b(x,D-1.56,1.067,.048,.104,.71,cream)
                f.board(x,D-1.531,2.132,2.28,'冷藏饮品','strip')
    elif k=='clinic':
        lighting(f,3,5.4,10,9)
        counter(3.4,7.29,6.03,'咨询与分诊',green)
        for side in (-1,1):
            for j in range(3):seat(f,3.61+side*3.81,3+j*1.07,band)
        for du,dh in [(1.54,.446),(.446,1.54)]:b(3.4,10.66,2.15-dh*.5,du,.12,dh,green)
        f.board(3.4,10.523,1.16,4.11,'校园健康服务','strip')
    elif k=='refectory':
        for j in range(7):
            x=2.4+j*6.422
            b(x,21.6,0,6.32,.71,2.96,band if not f.i else walnut)
            b(x,21.09,.858,5.29,.587,1.544,screen)
            b(x,20.87,.86,5.813,1.04,.107,oak)
            b(x,20.699,2.21,5.991,.19,.794,cream)
            f.board(x,20.591,2.59,5.799,['面点','家常菜','热炒','风味','杂粮','汤品','水果'][j],'food')
            for t in range(4):b(x+(t-1.5)*1.024,20.685,.972,.803,.431,.112,riser)
        for j in range(6):
            x=4.95+j*6.98
            b(x,11.71,f.height-.31,.38,17.31,.091,light)
            for i in range(4):
                y=4.76+i*4.281
                if not f.i:f.desk(x,y,3.18,True,'canteen')
                else:
                    f.shade(x,y,3.29,1.79)
                    b(x,y,.749,3.26,1.046,.069,'#e6cea7')
                    for s in (-1,1):
                        b(x+s*1.22,y,.012,.123,.67,.748,cream)
                        for t in (-1,1):
                            b(x+s*.79,y+t*.87,.02,.091,.31,.41,steel)
                            b(x+s*.79,y+t*.87,.43,.536,.477,.087,cream)
                            b(x+s*.79,y+t*1.063,.51,.518,.056,.469,cream)
                            b(x+s*.79,y+t*1.063,.879,.137,.071,.046,walnut)
                b(x,y,.792,.197,.217,.186,green)
        for x in (8,19,30,41):
            b(x,10.05,0,.505,.54,f.height-.146,cream)
            b(x,10.05,0,.538,.573,1.028,oak)
        if f.i:
            for x in (3.51,9.12,15.31,31.4,37.4):
                f.board(x,24.26,1.95,4.62,'节约粮食','notice')
            f.board(21.6,24.26,1.91,4.01,'树影','print14')
        f.board(22.6,20.59,3.24,5.81,'教工餐厅' if f.i else '学生餐厅','strip')
    else:
        # Long steel trusses and separated table / testing or court bays.
        b((L-2.3)/2,D*.5,.007,L+1.92,D-.6,.028,oak)
        for i in range(1,int(L/5)+1):
            u=i*5-3
            for z in (f.height-.41,f.height-1.16):b(u,D/2,z,.127,D-.38,.161,steel)
            for j in range(8):
                f.rail((u,.26+(D-.52)*j/8,f.height-.4-.67*(j%2)),(u,.26+(D-.52)*(j+1)/8,f.height-.4-.67*((j+1)%2)),.064,steel)
            for s in (-1,1):b(u,D*(.5+.213*s),f.height-1.326,.35,2.711,.099,light)
        # Acoustic wall panels, timber dado, windows and the players' benches.
        for s in (-1,1):
            y=.22 if s<0 else D-.21
            for j in range(1,int(L/4)+1):
                u=j*4-2.61
                if s<0 and abs(u-c)<4.1:continue
                b(u,y,.118,3.865,.13,1.195,cloth)
                b(u,y,1.31,3.87,.14,.106,oak)
                b(u,y,f.height*.46,3.86,.103,1.61,band)
                for m in (-1,0,1):
                    b(u+1.256*m,y-s*.064,f.height*.46+.074,1.179,.073,1.45,'#8fafbd')
                    b(u+1.256*m,y-s*.101,f.height*.46+.962,1.172,.088,.059,steel)
        if k=='eastgym':
            for x in (4,11,18,25,32):
                for y in (5.4,11.7):
                    b(x,y,.777,2.74,1.525,.071,blue)
                    b(x,y,.851,2.69,.027,.009,white)
                    b(x,y,.853,.035,1.78,.16,pane)
                    for s in (-1,1):
                        b(x+s*.912,y,.026,.1,1.05,.75,steel)
                    f.shade(x,y,2.8,1.59)
            for i in range(6):
                b(38+i*3.18,D-.31,.561,3.096,.12,2.509,pane)
                b(38+i*3.18,D-.586,.98,3.18,.093,.096,oak)
            for x in (39,44,49,54):
                for y in (5.1,10.6):b(x,y,.042,2.21,.895,.036,cloth)
            for j in range(4):
                x=62+5*j
                b(x,9,.051,2.32,6.12,.073,green)
                for i in range(9):b(x,6.34+i*.668,.128,1.91,.036,.012,white)
                b(x,12,.116,.122,.119,2.215,steel)
                b(x,12,2.272,.573,.15,.35,screen)
            for x,t in [(17,'乒乓球'),(45,'健美操'),(68,'体质测试')]:f.board(x,D-.264,4.16,5.06,t,'entry14')
        else:
            along=D>L
            def mark(u,v,z,w,d,h,m):
                if along:b(L*.5+v,D*.5+u,z,d,w,h,m)
                else:b((L-2)*.5+u,D*.5+v,z,w,d,h,m)
            mark(0,0,.041,28.1,15.1,.013,'#c6945b')
            for s in (-1,1):
                mark(0,s*7.5,.054,28.06,.069,.009,white)
                mark(14*s,0,.054,.07,15,.009,white)
                mark(11.06*s,0,.056,5.79,4.89,.014,red)
                mark(14.75*s,0,.061,.287,.341,3.17,steel)
                mark(13.65*s,0,3.21,2.41,.147,.116,steel)
                mark(12.53*s,0,2.892,.102,1.87,1.156,white)
                for j in range(12):
                    theta=j*pi/6
                    mark(12.16*s+.243*cos(theta),.243*sin(theta),3.036,.122,.119,.053,red)
                    mark(12.16*s+.205*cos(theta),.205*sin(theta),2.798,.018,.021,.236,white)
                for y in (-3.05,3.05):mark(6.51*s,y,.078,13.41,.041,.007,white)
            mark(0,0,.058,.084,15,.011,white)
            for i in range(24):
                t=i*pi/12
                x,z=(L*(.5 if along else .5)-(0 if along else 1)),D*.5
                f.rail((x+1.83*cos(t),z+1.83*sin(t),.071),(x+1.83*cos(t+pi/12),z+1.83*sin(t+pi/12),.071),.033,white)
            for j in range(14):
                if along:seat(f,1.01,5.42+j*2.04,blue if j%3 else gold)
                else:seat(f,5.11+j*2.47,D-1.36,blue if j%3 else gold)
