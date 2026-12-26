"""South campus. Plan coordinates in metres. For orientation see docs/campus-v5.md.
Entrance footprints follow the campus aerial and photographs P01/P06/P14.
The accessible rooms are interpreted public spaces, not a surveyed floor plan.
"""
from math import hypot, atan2, sin, cos, pi
from types import SimpleNamespace

OAK='#d8aa73'
WALNUT='#985f39'
GREEN='#165851'
INK='#253c4a'
BLUE='#17517b'
ICE='#bdd8dd'
PLASTER='#f5f2ea'
Z=.18


def opened_block(a,x,y,w,d,n,mat,fh,base,centre,half,clear):
    """Reuse the original facade, preserving all random window choices.
    Split every box crossed by the ground-floor opening at the two jambs and
    at the head. None of the old shell remains hidden across the passage.
    """
    def clip(px,py,z,bw,bd,bh,m,rot=0):
        assert not rot
        left,right=px-bw/2,px+bw/2
        x0,x1=centre-half,centre+half
        if right<=x0 or left>=x1 or z>=clear:
            a.box(px,py,z,bw,bd,bh,m)
            return
        if z+bh>clear:
            a.box(px,py,clear,bw,bd,z+bh-clear,m)
        for u,v in [(left,x0),(x1,right)]:
            if v-u>.002:
                a.box((u+v)/2,py,z,v-u,bd,min(bh,clear-z),m)
    receiver=SimpleNamespace(box=clip,count=0)
    type(a).block(receiver,x,y,w,d,n,mat,fh=fh,z=base)
    a.count+=receiver.count


class Bay:
    """Local depth grows into the building. All measurements start at floor level."""
    def __init__(self,a,c,y,s=-1,h=3.58):
        self.a,self.c,self.y,self.s,self.h=a,c,y,s,h
        self.front='N' if s==1 else 'S'
        self.back='S' if s==1 else 'N'

    def xyz(self,x,y,z):
        return (self.c+x,self.y+self.s*y,Z+z)

    def b(self,x,y,z,w,d,h,m,rot=0):
        self.a.box(*self.xyz(x,y,z),w,d,h,m,self.s*rot)

    def bar(self,x0,y0,x1,y1,z,d,h,m):
        self.b((x0+x1)/2,(y0+y1)/2,z,hypot(x1-x0,y1-y0)+.003,d,h,m,atan2(y1-y0,x1-x0))

    def label(self,txt,x,y,z,size,m='pearl',face=None):
        self.a.text(txt,*self.xyz(x,y,z),size,m,face or self.front)
        cr=self.a.col.objects[-1].data
        cr.fill_mode='FRONT'
        cr.extrude=0.
        cr.resolution_u=2

    def ceiling(self,x,y,w,d):
        self.b(x,y,self.h,w,d,.09,'libceiling')
        self.b(x,y,-.08,w,d,.08,'walk')

    def light(self,x,y,r=2.25):
        self.b(x,y,self.h-.062,r+.12,.482,.055,'metal')
        self.b(x,y,self.h-.074,r,.408,.015,'libstrip')

    def entry(self,y,caption):
        b=self.b
        for s in (-1,1):
            b(s*1.58,y,0,.134,.222,2.93,'slate')
            b(s*2.066,y,0,.84,.11,2.92,'pane')
            b(s*2.066,y-.064,.99,.84,.036,.094,'ivory')
            # A pair of open glass leaves and their pull bars
            b(s*1.52,y+.618,.045,.088,1.29,2.45,'pane')
            for z in (.06,.94,2.42):
                b(s*1.52,y+.618,z,.132,1.31,.075,'slate')
            b(s*1.52,y+1.24,.048,.132,.075,2.45,'slate')
            b(s*1.398,y+1.071,.821,.049,.082,.708,'gold')
            for z in (.873,1.473):b(s*1.43,y+1.071,z,.135,.082,.034,'gold')
        b(0,y,2.54,4.99,.182,.472,'dark')
        b(0,y,3.009,5.015,.35,self.h-3.0,'ivory')
        b(0,y-.151,2.502,5.087,.363,.082,'metal')
        b(0,y-.202,3.088,4.83,.091,.436,GREEN)
        self.label(caption,0,y-.26,3.31,.361)
        b(0,y+.812,0,2.94,1.41,.014,GREEN)
        for i in (-1,1):
            b(0,y+.812+.62*i,.014,2.88,.027,.003,'gold')

    def printer(self,x,y):
        # A self-service printer with display, touchscreen, scanner and output tray.
        b=self.b
        b(x,y,0,1.072,.86,.096,INK)
        b(x,y,.096,.952,.693,.944,PLASTER)
        b(x,y-.35,.451,.675,.046,.175,INK)
        b(x,y-.403,.466,.645,.14,.02,'metal')
        b(x,y-.439,.488,.36,.195,.009,'pearl')
        b(x,y+.171,1,.948,.339,.951,PLASTER)
        b(x,y-.01,1.094,.816,.038,.714,INK)
        b(x,y-.036,1.154,.743,.024,.578,BLUE)
        for i in range(3):b(x-.075+i*.03,y-.052,1.27+i*.149,.42+.045*i,.012,.029,ICE)
        b(x+.242,y-.183,1.048,.213,.252,.021,INK)
        b(x,y-.043,1.99,1.42,.126,.358,BLUE)
        self.label('自助打印',x,y-.119,2.176,.219)

    def window(self,x,y,w,wall='ivory'):
        b=self.b
        b(x,y,.826,w,.117,2.19,'glass')
        b(x,y,0,w,.207,.829,wall)
        b(x,y,3.,w,.218,self.h-2.99,wall)
        b(x,y,.799,w,.315,.069,'tile')
        b(x,y,2.463,w,.167,.058,'slate')
        n=max(2,round(w/1.24))
        for i in range(n+1):
            b(x-w/2+i*w/n,y,.81,.069,.198,2.223,'slate')

    def table(self,x,y,width=2.31):
        b=self.b
        b(x,y,.74,width,.636,.054,OAK)
        b(x,y+.222,.338,width-.22,.075,.403,WALNUT)
        for s in (-1,1):
            b(x+.433*s*width,y,0,.072,.049,.744,INK)
            b(x+.433*s*width,y,.009,.072,.56,.049,INK)

    def chair(self,x,y,hue=GREEN,z=0):
        b=self.b
        for s in (-1,1):
            b(x+s*.191,y,z,.04,.044,.442,INK)
            b(x+s*.191,y,z+.004,.04,.449,.05,INK)
        b(x,y,z+.437,.473,.429,.069,hue)
        b(x,y-.174,z+.493,.366,.049,.327,INK)
        b(x,y-.182,z+.661,.475,.062,.25,hue)

    def class_room(self,x,kind):
        # Depth 10 to 25. Tables face the blackboard along the back wall.
        b=self.b
        hue=BLUE if kind=='computer' else GREEN
        b(x,24.67,.91,7.685,.23,1.918,'slate')
        b(x,24.534,.96,7.567,.077,1.807,GREEN)
        b(x,24.387,.875,7.68,.281,.071,'metal')
        b(x,24.26,.91,3.89,.054,2.092,INK)
        b(x,24.217,1.012,3.75,.055,1.933,ICE)
        b(x,24.173,2.39,3.61,.042,.349,hue)
        self.label('信息技术' if kind=='computer' else '课堂 · 讨论',x,24.14,2.57,.271)
        for i in range(4):
            b(x+.61,24.177,1.263+i*.27,1.330+i*.09,.026,.047,'metal')
        for i in range(5):
            b(x-1.49+i*.241,24.16,1.285,.156,.036,.173+i*.153,hue if i%2==0 else WALNUT)
        # Wall clock, notice strip and an inner window to the corridor.
        clock_x=x+2.928
        self.a.tube(self.xyz(clock_x,24.791,3.141),self.xyz(clock_x,24.668,3.141),.286,INK,20)
        self.a.tube(self.xyz(clock_x,24.661,3.141),self.xyz(clock_x,24.652,3.141),.248,'pearl',20)
        for dx,dz in ((.158,.113),(-.11,.083)):
            self.a.tube(self.xyz(clock_x,24.62,3.141),self.xyz(clock_x+dx,24.62,3.141+dz),.014,INK,6)
        b(x,9.279,.01,10.37,.177,.872,OAK)
        b(x,9.275,.878,10.47,.201,.092,WALNUT)
        b(x,9.281,1.292,6.284,.175,1.611,'metal')
        b(x,9.385,1.348,6.178,.055,1.488,hue)
        for i in range(6):
            b(x-2.49+i,9.419,1.591,.8,.020,1.043,'ivory')
            for j in range(3):b(x-2.49+i,9.433,1.931+j*.19,.335+j*.087,.012,.041,'metal')
        # Continuous side trim and deep-set windows with half-drawn blinds.
        s=-1 if x<0 else 1
        b(s*12.909,17.048,.017,.153,15.49,.121,INK)
        for y in (11.09,14.291,17.49,20.691,23.376):
            b(s*12.892,y,.93,.161,2.532,1.991,'pane')
            b(s*12.755,y,.866,.362,2.65,.083,'ivory')
            b(s*12.824,y,2.94,.222,2.749,.157,INK)
            b(s*12.797,y,2.399,.187,2.57,.543,'stone')
            b(s*12.749,y,.944,.091,.073,1.553,'metal')
        b(x,23.239,0,8.32,2.86,.158,'stone')
        b(x-1.885,22.525,.158,1.47,.661,1.008,WALNUT)
        b(x-1.885,22.525,1.157,1.589,.799,.076,OAK)
        b(x-1.885,22.166,.43,1.204,.067,.562,OAK)
        b(x-1.885,22.144,1.245,.482,.078,.293,INK)
        b(x,19.5,self.h-.5,.075,.075,.527,'metal')
        b(x,19.5,self.h-.604,.524,.342,.156,'pearl')
        b(x+.13,19.698,self.h-.577,.146,.074,.105,'dark')
        for i in range(5 if kind!='computer' else 4):
            y=12.017+i*(1.74 if kind!='computer' else 2.26)
            for j in (-1,0,1):
                u=x+j*2.992
                self.table(u,y,2.046)
                for k in (-1,1):
                    v=u+.52*k
                    self.chair(v,y-.64,hue)
                    if kind=='computer':
                        b(v,y+.13,.795,.26,.165,.235,INK)
                        b(v,y+.164,1.004,.658,.058,.412,INK)
                        b(v,y+.126,1.039,.612,.023,.334,BLUE)
                        b(v,y-.141,.796,.423,.164,.025,INK)
                    elif (i+j+k)%3==0:
                        b(v,y,.795,.384,.27,.034,hue)
                        for d in (-1,1):b(v+.097*d,y,.831,.184,.247,.013,'pearl')
        for i in (-1,0,1):
            for j in (11.95,16.721,21.542):
                self.light(x+i*3.,j)

    def poster(self,x,y,caption,hue):
        b=self.b
        b(x,y,.396,2.98,.138,2.369,'metal')
        b(x,y-.082,.452,2.864,.051,2.259,PLASTER)
        b(x,y-.11,2.133,2.864,.056,.546,hue)
        self.label(caption,x,y-.147,2.409,.298)
        for i in range(5):
            b(x+.342,y-.118,.799+i*.259,1.23+.073*i,.019,.055,'metal')
        b(x-.95,y-.124,.776,.484,.023,1.192,hue)
        b(x-.95,y-.141,1.475,.412,.017,.043,OAK)


def lecture_pair(a,sgn,y0,name):
    """Existing pavilion centreline, either side of the campus plaza."""
    y=lambda v:y0+sgn*v
    opened_block(a,474,y(17),131,16,5,'#c8c2b8',3.85,.13,512,12.98,3.93)
    bay=Bay(a,512,y0,sgn,3.668)
    b=bay.b
    # Arc glazing is made of narrow chords. No invisible cylinder spans the doors.
    for i in range(-14,14):
        angle=i*pi/24
        if -2<=i<2:continue
        x1,d1=10.25*sin(angle),7-10.25*cos(angle)
        x2,d2=10.25*sin(angle+pi/24),7-10.25*cos(angle+pi/24)
        if min(d1,d2)>9:continue
        bay.bar(x1,d1,x2,d2,0,.186,3.729,'blueglass')
        bay.bar(x1,d1,x2,d2,.021,.227,.259,'slate')
        bay.bar(x1,d1,x2,d2,2.77,.227,.069,'metal')
        b(x1,d1,.02,.093,.14,3.734,'metal')
    b(0,-3.171,2.561,5.62,.628,1.183,'metal')
    for j in (-1,1):
        b(2.584*j,-3.177,0,.249,.72,2.61,'slate')
        bay.window(j*11.51,9.096,2.918)
    a.tube((512,y(7),3.835),(512,y(7),3.967),10.245,'libceiling',48)
    a.tube((512,y(7),.078),(512,y(7),.18),10.25,'walk',48)
    bay.entry(-3.44,name)
    b(0,16.94,-.115,25.963,16.021,.115,'walk')
    b(0,16.94,3.671,25.962,16.044,.091,'libceiling')
    # Central corridor between two open classrooms.
    b(0,24.917,0,25.99,.135,bay.h,PLASTER)
    for direction in (-1,1):
        x=direction*7.22
        c=direction*1.99
        for v,u in ((9.,10.8),(12.69,20.32),(22.17,25.0)):
            b(c,(v+u)/2,0,.136,u-v,bay.h,PLASTER)
            b(c,(v+u)/2,0,.201,u-v,.153,INK)
        for v in (11.746,21.248):
            b(c,v,2.542,.185,1.94,bay.h-2.53,PLASTER)
            for side in (-1,1):b(c,v+.914*side,0,.212,.096,2.551,WALNUT)
            b(c,v,2.483,.209,1.96,.097,WALNUT)
        b(7.469*direction,9.121,0,10.971,.212,bay.h,PLASTER)
        b(7.469*direction,8.979,0,10.971,.086,.213,INK)
        b(3.767*direction,8.94,2.211,3.211,.146,.706,GREEN)
        computer=sgn==1 and direction<0
        bay.label('机房' if computer else '多媒体教室',3.767*direction,8.845,2.566,.364)
        bay.class_room(x,'computer' if computer else 'standard')
        for u in (1.08,5.7):
            bay.light(direction*3.475,u)
        for v in (6,16.97):
            b(1.584*direction,v,0,.066,14.722,.009,'slate')
    for v in (10.5,15.545,20.59):
        bay.light(0,v,1.89)
    bay.printer(-6.66,8.32)
    bay.poster(6.872,8.931,'课程公告',BLUE if sgn==1 else GREEN)
    # Forecourt path from the road to the open rotunda.
    b(0,-11.37,-.17,6.6,16.15,.139,'walk')
    for s in (-1,1):
        b(s*3.24,-11.37,-.03,.122,15.94,.014,'slate')
        for u in (-12.91,-6.36):
            b(s*5.171,u,-.12,2.64,3.605,.31,'stone')
            b(s*5.171,u,.191,2.381,3.301,.45,'hedge')
        b(s*3.829,-18.332,-.18,.316,.316,.824,'slate')
        b(s*3.829,-18.332,.644,.261,.261,.286,'libstrip')
        b(s*3.829,-18.332,.93,.331,.331,.036,'metal')
    b(0,9.3,2.676,3.81,.14,.489,GREEN)
    bay.label('教学区',0,9.213,2.933,.303)
    bay.poster(0,24.751,'学术讲座',GREEN)


def shangde(a):
    """The entrance is in the lower bridge. A side hall connects to the auditorium."""
    hall=Bay(a,629,307.8,-1,3.714)
    b=hall.b
    hall.ceiling(0,6.557,26,13.504)
    b(0,6.8,3.8,26,13.5,5.204,'tile')
    for direction in (-1,1):
        hall.window(direction*7.75,.056,10.51,'tile')
        hall.window(direction*7.723,13.21,10.56,'tile')
        b(direction*12.46,.01,0,.985,.486,hall.h,'tile')
        b(direction*6.613,13.05,0,.672,.612,hall.h,'tile')
        for i in range(3):
            b(direction*(3.82+2.96*i),.015,0,.231,.413,3.583,'tile')
    hall.entry(0,'尚德楼')
    b(0,-8.093,-.17,6.418,16.321,.139,'walk')
    for side in (-1,1):
        b(3.13*side,-8.251,-.03,.109,16.035,.012,'slate')
        for i in range(3):
            x=side*(5.772+4.43*i)
            b(x,-13.536,-.18,4.344,3.51,.187,'stone')
            b(x,-13.536,.007,4.156,3.299,.39,'hedge')
            for j in range(6):
                b(x-1.622+j*.607,-13.574+.557*sin(i+3*j),.384,.321,.304,.128,'#ba4349',j*.456)
    b(0,6.713,0,2.756,.153,.004,'slate')
    b(0,13.21,0,5.066,.18,hall.h,PLASTER)
    hall.poster(0,13.041,'讲座预告',BLUE)
    b(-12.96,6.7,0,.222,13.4,hall.h,PLASTER)
    # The stock cylinder was solid. Cut a two-storey circular side chamber
    # out of it and leave a wide west entrance at the bridge junction.
    b(12.33,9.861,0,.22,6.576,hall.h,PLASTER)
    b(11.34,1.301,0,.219,2.4,hall.h,PLASTER)
    b(11.345,4.541,2.754,.218,4.184,.968,PLASTER)
    for y in (2.68,6.36):
        b(11.302,y,0,.23,.129,2.83,WALNUT)
    b(11.215,4.503,2.899,.128,3.641,.624,GREEN)
    hall.label('报告厅',11.128,4.52,3.214,.365,'pearl','W')
    for i in (-1,0,1):
        for j in (2.4,6.1,10.548):hall.light(i*6.772,j,3.23)
    hall.printer(-8.22,12.637)
    for v in (4.,7.,10.):
        b(-11.95,v,0,.748,2.812,.257,WALNUT)
        b(-11.839,v,.256,.725,2.804,.175,GREEN)
        b(-12.285,v,.429,.137,2.812,.451,GREEN)
    # Curved glass and brick parapet, supported on the columns in P06.
    room=Bay(a,653,305,-1,8.972)
    r=room.b
    a.tube((653,305,.095),(653,305,.179),13.364,'walk',48)
    a.tube((653,305,9.151),(653,305,9.261),13.39,'libceiling',48)
    for i in range(48):
        if i in (0,1,2):continue
        u=i*pi/24;v=(i+1)*pi/24
        x1,y1=-13.32*cos(u),13.32*sin(u)
        x2,y2=-13.32*cos(v),13.32*sin(v)
        room.bar(x1,y1,x2,y2,0,.17,9.12,'blueglass')
        r(x1,y1,.019,.113,.117,9.086,'metal')
        for z in (.24,4.1,7.94):
            room.bar(x1,y1,x2,y2,z,.25,.142,'metal')
        if 27<=i<=46:
            room.bar(x1*1.02,y1*1.02,x2*1.02,y2*1.02,10.907,.203,.85,'dark' if i%2 else 'brick')
    # Protect both ends of the connector and close the exterior seam above.
    for x1,y1,x2,y2 in [(10.69,2.8,11.4,2.32),(11.701,7.896,12.41,6.45)]:
        hall.bar(x1,y1,x2,y2,0,.225,8.973,'metal')
    hall.bar(10.69,2.8,11.701,7.896,3.65,.278,5.403,'metal')
    # Stage, screen, curtain returns, lectern and stepped timber audience floor.
    r(0,7.15,0,15.366,3.54,.381,WALNUT)
    r(0,7.15,.376,15.39,3.548,.036,OAK)
    r(0,5.111,.004,15.39,.539,.204,WALNUT)
    r(0,8.825,.393,15.51,.353,7.079,INK)
    r(0,8.552,1.672,9.53,.079,4.923,PLASTER)
    r(0,8.51,5.492,9.412,.082,.976,BLUE)
    room.label('石家庄学院',0,8.44,5.91,.627)
    room.label('学术报告',0,8.438,3.795,1.04,INK)
    r(0,8.383,3.01,3.993,.089,.065,WALNUT)
    for side in (-1,1):
        for i in range(9):
            r(side*(4.973+i*.291),8.47-i%2*.162,.386,.31,.19,6.939,'#8c383a' if i%2 else '#652838')
        for i in range(3):r(side*5.81,8.108,4.66+i*.631,.643,.336,.602,INK)
    r(-4.78,6.753,.404,1.588,.851,1.227,WALNUT)
    r(-4.78,6.753,1.624,1.64,.902,.08,OAK)
    for i in range(8):
        y=2.39-1.386*i
        z=.139*(i+1)
        r(0,y,0,15.554,1.385,z,'#694148')
        r(0,y+.601,z,.011+15.54,.051,.005,'gold')
        for s in (-1,1):
            for j in range(7):
                x=s*(1.473+.878*j)
                r(x,y,z,.499,.521,.449,INK)
                r(x,y,z+.439,.695,.644,.106,'#a33e41')
                r(x,y-.268,z+.53,.719,.131,.593,'#863343')
                r(x+s*.358,y,z+.507,.081,.52,.223,WALNUT)
    for j in (-1,0,1):
        for i in range(5):room.light(6*j,-8.2+i*3.69,3.51)


def pot(bay,x,y,z,scale,m):
    """Turn a foot, belly, shoulder, neck and rim from one radial profile."""
    rings=((.0,.136),(.042,.148),(.203,.232),(.302,.22),(.451,.11),(.532,.081),(.589,.117),(.601,.114),(.601,.082),(.548,.053))
    n=10
    points=[bay.a.point(*bay.xyz(x+scale*r*cos(i*2*pi/n),y+scale*r*sin(i*2*pi/n),z+scale*h))
            for h,r in rings for i in range(n)]
    faces=[]
    for layer in range(len(rings)-1):
        for i in range(n):
            p=n*layer+i;q=n*layer+(i+1)%n
            faces.append((p,q,q+n,p+n))
    faces.append(tuple(range(9*n,10*n)))
    if bay.s>0:faces=[tuple(reversed(f)) for f in faces]
    bay.a.put(points,faces,m)


def training(a):
    """Five storeys. The project schedule gives 4.5 m on 1F, then 4.2 m."""
    b=a.box
    for centre in (438,522):
        c=centre-1
        zone='A' if centre<480 else 'B'
        hue=GREEN if zone=='A' else BLUE
        # Opening over the original teaching courts, now with an axial rear exit.
        a.block(centre,132,77,15,5,'brick',fh=4.2,z=.3)
        b(centre,132,0,77,15,.309,'slate')
        opened_block(a,centre,186,77,15,5,'brick',4.2,.3,c,18.671,4.446)
        for j in (-1,1):
            a.block(centre+j*29,159,16,39,5,'ivory',fh=4.2,z=.3)
            b(centre+j*29,159,0,16,39,.316,'slate')
            w=centre+28.3*j
            b(w,193.69,.04,2.85,.64,20.873,'pane')
            for k in range(5):b(w,194.,4.12+k*4.2,2.91,.228,.203,'ivory')
        b(centre,159,0,40,39,.09,'walk');b(centre,159,.09,28,23,.1,'lawn')
        for i in range(4):a.tree(centre-12+i*8,159,6)
        for i in range(8):
            x=c+9.1*(i-3.5)
            b(x,194,0,.672,1.293,21.65,'ivory')
            b(x,194.692,.075,.688,.114,.828,'slate')
        b(centre,195,20.73,71,2.2,.888,'pearl')
        b(c,194.003,4.46,8,.82,16.194,'glass')
        for j in (-3,-2,-1,0,1,2,3):
            b(c+j*1.122,194.463,4.55,.096,.101,16.144,'metal')
        for k in range(4):b(c,194.255,8.61+4.2*k,8.57,.669,.175,'metal')
        b(c,196.06,3.835,11.36,5.57,.442,'tile')
        b(c,198.862,3.837,11.39,.212,.327,'slate')
        b(c,193.031,.071,11.002,13.042,.091,'granite')
        b(c,201.52,.02,7.756,5.76,.092,'walk')
        bay=Bay(a,c,193.5,-1,4.174)
        bay.ceiling(0,7.5,37.342,15.)
        bay.entry(0,'实训楼  '+zone+' 座')
        bay.entry(14.974,'内庭')
        bay.b(0,15.68,-.098,5.236,1.28,.069,'walk')
        bay.b(0,14.93,2.576,4.923,.179,1.64,PLASTER)
        for side in (-1,1):
            x=side*10.52
            for y in (.024,14.94):
                bay.window(x+side*.015,y,16.269,'brick')
                bay.b(side*3.304,y,0,1.688,.211,bay.h,PLASTER)
            bay.b(side*3.1,7.533,0,.133,6.352,bay.h,PLASTER)
            bay.b(side*3.1,7.503,0,.194,6.391,.213,INK)
            for y in (2.236,12.753):
                bay.b(side*3.1,y,2.775,.198,4.295,bay.h-2.774,PLASTER)
                for edge in (-1,1):
                    bay.b(side*3.1,y+edge*2.036,0,.167,.153,2.8,WALNUT)
            for px in (6,11,16):
                for y in (2.549,7.5,12.451):
                    bay.light(side*px,y,2.898)
        for y in (2.903,7.503,12.251):bay.light(0,y,3.45)
        for i,s in enumerate((-1,1)):
            title=(('井陉木雕','地域文化'),('陶瓷设计','作品展廊'))[zone=='B'][i]
            bay.b(2.988*s,7.55,.284,.146,3.92,2.97,hue)
            bay.b(2.904*s,7.55,1.647,.069,3.52,.032,'gold')
            face='E' if s<0 else 'W'
            bay.label(title,2.897*s,7.55,2.173,.496,'pearl',face)
            bay.label('B110' if s==-1 and zone=='B' else zone,2.897*s,7.55,1.139,.402,'gold',face)
        studio(bay,zone)
    b(480,159,4.5,20,12,4.2,'glass')
    b(480,159,8.7,21,12.3,.38,'rim')
    for j in range(10):
        for s in (-1,1):b(471+j*2,159+6.031*s,4.421,.106,.105,4.302,'metal')


def studio(bay,zone):
    b=bay.b
    # West workshop, carved reliefs and B110 throwing stations.
    material='#bd653f' if zone=='B' else WALNUT
    for i in range(3):
        for j in range(3):
            x=-6.012-i*4.687
            y=3.461+j*4.188
            bay.table(x,y,2.468)
            bay.chair(x-.571,y-.896,INK)
            bay.chair(x+.571,y-.896,INK)
            if zone=='B':
                bay.a.tube(bay.xyz(x,y,.796),bay.xyz(x,y,.918),.307,'metal',12)
                pot(bay,x,y,.918,.71+.106*i,material)
                b(x+.886,y,.796,.27,.413,.023,'pearl')
                for k in range(3):
                    b(x-.672,y-.12+.122*k,.795,.407,.051,.049,WALNUT,.13*k)
            else:
                b(x,y,.795,.663,.5,.266,WALNUT)
                for k in range(5):b(x-.269+k*.133,y,1.058,.065,.486,.073,OAK)
                for k in range(4):
                    b(x-.872+.101*k,y,.795,.057,.417,.044,'metal')
                    b(x-.872+.101*k,y-.159,.829,.057,.166,.046,OAK)
    for side in (-1,1):
        for j in range(3):
            b(18.165*side,2.832+4.611*j,.492,.282,3.313,2.547,WALNUT)
            b(17.994*side,2.832+4.611*j,.613,.082,3.051,2.309,OAK)
            for k in range(7):
                b(17.899*side,2.832+4.611*j-.944+k*.316,.866,.119,.132,1.125+.387*sin(j+k),WALNUT)
    for i in range(3):
        for j in range(3):
            x=6.487+4.399*i;y=3.59+3.92*j
            b(x,y,0,2.581,1.046,.111,INK)
            b(x,y,.111,2.494,.992,.883,WALNUT)
            b(x,y,.994,2.639,1.114,.057,'ivory')
            for s in (-1,1):
                for d in (-1,1):
                    b(x+1.29*s,y+.518*d,1.051,.039,.039,.924,'gold')
                b(x,y+.518*s,1.97,2.615,.029,.034,'gold')
                if zone=='B':
                    pot(bay,x+s*.612,y,1.051,.756+i*.204,(GREEN,ICE,BLUE)[j])
                else:
                    b(x+s*.612,y,1.051,.8,.728,.094,PLASTER)
                    for k in range(4):
                        b(x+s*.612,y,1.145+k*.121,.663-.105*k,.648-.093*k,.128,material,k*.11)
