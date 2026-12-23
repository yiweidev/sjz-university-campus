"""North site of Shijiazhuang University. X east, Y south, Z up, metres.

The two distinctive façades use references 02 and 04. Location of the north
library is inferred from the north-facing hall mentioned in SJZU's paper
(2024-05-06), the axis and the roofline, not a surveyed POI. The sculpture
on the small circular plinth is interpretive. Roof equipment, gate details,
floors and generic blocks are schematic. The housing strip beyond the sports
ground belongs outside the OSM university boundary and is omitted.
"""
from math import sin, cos, pi, radians, atan2, hypot

stone = '#e1d8c5'
paving = '#c8bead'
inlay = '#aa826e'
hedge = '#57773e'
cream = '#ece7d8'
slate = '#556173'
bronze = '#ae6847'
gold = '#daa553'
silver = '#c6cbc7'


def path(a, p, q, width, z, height, mat):
    x,y = p
    u,v = q
    a.box((x+u)/2,(y+v)/2,z,hypot(u-x,v-y),width,height,mat,atan2(v-y,u-x))


def disk(a,x,y,r,z,h,mat,n=44):
    a.poly([(x+r*cos(i*2*pi/n),y+r*sin(i*2*pi/n)) for i in range(n)],z,h,mat)


def ring(a,x,y,ri,ro,z,h,mat,start=0,end=360,n=40):
    def pt(t,r):
        return x+r*cos(t), y+r*sin(t)
    for j in range(n):
        t1=radians(start+(end-start)*j/n)
        t2=radians(start+(end-start)*(j+1)/n)
        a.poly([pt(t1,ri),pt(t1,ro),pt(t2,ro),pt(t2,ri)],z,h,mat)


def orb(a,x,y,z,r,mat):
    for i in range(12):
        angle=-pi/2+pi*(i+.5)/12
        lo,hi=(r*sin(angle+j*pi/24) for j in (-1,1))
        a.tube((x,y,z+lo),(x,y,z+hi),r*cos(angle),mat,16)


def _hall(a):
    a.group('n_hall','北区综合教学楼',214,324,34,'教学',
            '舒展的弧形楼群围合出一处庭院。从广场看向中央门厅，可以看到屋顶半圆拱架和悬球。',
            [192,231,35,214,316,14])
    b=a.box
    # Five angled wings. The front and back chords meet radially.
    cx,cy=214,197
    def p(t,r):
        return cx+r*sin(radians(t)),cy+r*cos(radians(t))
    ends=[-42,-30,-9,9,30,42]
    for i,(l,r) in enumerate(zip(ends,ends[1:])):
        mid=i==2
        h=(22.1,22.65,24.5,22.65,22.1)[i]
        ri=116
        ro=147 if mid else 139
        def wing(rad0,rad1,z,height,mat):
            a.poly([p(l,rad0),p(r,rad0),p(r,rad1),p(l,rad1)],z,height,mat)
        wing(ri,ro,0,h,cream if mid else '#d8d6ca')
        wing(ri-.24,ro+.22,h,.47,cream)
        wing(ri+.7,ro-.85,h+.47,.08,'roof')
        wing(ri+.05,ri+.62,h+.47,.48,stone)
        wing(ro-.6,ro-.05,h+.47,.48,stone)
        wing(ri-.12,ro+.12,0,.69,'metal')
        for side,rad in [(-1,ri),(1,ro)]:
            # Window ribbons are divided into large bays by stone piers.
            x,y=p(l,rad)
            x1,y1=p(r,rad)
            dist=hypot(x1-x,y1-y)
            angle=atan2(y1-y,x1-x)
            def bar(s,depth,z,width,d,h,mat):
                b(x+s*cos(angle)-depth*sin(angle),y+s*sin(angle)+depth*cos(angle),
                  z,width,d,h,mat,angle)
            count=max(3,round(dist/6.6))
            for f in range(6):
                z=1.05+(h-1.6)*f/6
                if f==0 and mid and side==-1: continue
                bar(dist/2,side*.06,z,dist-1.7,.16,1.88 if f==5 else 1.65,'glass')
                bar(dist/2,side*.17,z-.18,dist-1.45,.39,.16,'ivory')
                for j in range(1,count*3):
                    width=.46 if j%3==0 else .096
                    bar(.85+(dist-1.7)*j/(count*3),side*.145,z,width,.14,
                        1.93 if f==5 else 1.7,cream if width>.4 else 'metal')
            if side==1:
                for j in range(1,count):
                    bar((dist/count)*j,side*.19,.55,.27,.44,h-.53,cream)
        # Roof-mounted photovoltaic arrays, visible in the aerial reference.
        for depth in [120,125.5,131]:
            u,v=p(l,depth),p(r,depth)
            length=hypot(v[0]-u[0],v[1]-u[1])
            nx,ny=(v[0]-u[0])/length,(v[1]-u[1])/length
            for j in range(int((length-2)/3.65)):
                s=3+j*3.65
                b(u[0]+s*nx,u[1]+s*ny,h+.54,3.38,3.98,.24,slate,atan2(ny,nx))
    for angle in (-41,41):
        x,y=p(angle,126)
        a.tube((x,y,0),(x,y,22.9),4.92,'ivory',20)
        for k in range(5):
            a.tube((x,y,1.3+4*k),(x,y,3.25+4*k),5.03,'glass',20)
        a.tube((x,y,22.9),(x,y,23.4),5.25,silver,20)
    # Entrance stair and main doors at the centre of the concave face.
    for k in range(5):
        b(cx,309.4+k*.27,.137+.14*k,23-k*.8,5.2-.42*k,.14,stone)
    b(cx,311.29,.83,17,.54,3.2,'glass')
    b(cx,309.5,3.8,22,5.9,.54,bronze)
    for k in range(-4,5):
        b(cx+1.91*k,310.93,.82,.12,.18,2.98,'metal')
    for x in (cx-8,cx+8):
        a.tube((x,307.3,.14),(x,307.3,3.81),.235,silver)
        a.tube((x,310.48,.14),(x,310.48,24.9),.31,silver,12)
    a.text('综 合 教 学 楼',cx,311.28,18.3,1.4,gold,'N')
    def arch(t):
        return cx+8*cos(t),310.48,24.9+8*sin(t)
    for i in range(26):
        a.tube(arch(pi*i/26),arch(pi*(i+1)/26),.31,silver,10)
    a.tube((cx-6.77,310.48,29.13),(cx+6.77,310.48,29.13),.096,'metal')
    orb(a,cx,310.48,29.13,.91,'metal')


def _library(a):
    a.group('n_lib','北校区图书馆',211,191,28,'阅读',
            '北馆设有社会科学与自然科学借阅空间。玻璃中庭前的赭红色门廊参考馆舍实拍，楼址依影像推定。',
            [241,111,28,211,185,11])
    b,t=a.box,a.tube
    # Long rear reading wing, bridges and side galleries.
    a.block(211,213,69,12,5,'ivory',fh=3.88)
    for i in [-1,1]:
        a.block(211+55*i,211,39.4,13,4,'#d8d0bf',angle=-i*.052,fh=3.95)
        b(211+34.9*i,211,0,2.9,8.3,14.7,'pane')
        b(211+34.9*i,211,14.7,3.1,9.4,.36,'ivory')
        b(211+8.4*i,203,3.6,6,8,15,'glass')
        for z in (3.6,7.2,10.8,14.4,18.3):
            b(211+8.4*i,203,z,6.3,8.1,.37,'ivory')
        for x in (211+i*5.8,211+i*11):
            b(x,203,0,.68,1,3.6,'ivory')
        # Rounded ceramic columns at the front corners and at the atrium.
        x=211+24.8*i
        b(x,191,0,30.8,16.92,24.7,'#e1d4bc')
        b(x,191,24.7,31.2,17.48,.46,'ivory')
        b(x,191,25.16,30.4,16.3,.14,'roof')
        for j in range(6):
            z=1.26+3.96*j
            for y in (182.5,199.53):
                b(x,y,z,27.5,.28,2.15,'glass')
                for k in range(-8,9):
                    b(x+1.52*k,y,z,.103,.417,2.21,silver)
                b(x,y,z-.15,27.91,.48,.17,cream)
            b(x+i*15.45,191,z,.32,13.2,2.15,'glass')
        for k in (-9,-3,3,9):
            b(x+k,182.23,.2,.51,.61,24.5,cream)
        for u in (10,39):
            tx=211+u*i
            t((tx,182.2,0),(tx,182.2,25.7),1.52,'ivory',20)
            t((tx,182.2,25.7),(tx,182.2,25.91),1.64,silver,20)
        for k in range(4):
            b(x,187.2+2.7*k,25.29,22.4,2.18,.23,slate)
    b(211,191,.01,19,16,24.82,'glass')
    b(211,190.6,24.83,19.6,17.6,.64,'ivory')
    for i in range(-5,6):
        b(211+1.61*i,182.94,.54,.095,.24,24.14,'metal')
    for j in range(13):
        b(211,182.93,1.1+1.87*j,18.85,.23,.097,'metal')
    # Dark terracotta archway with a clear opening.
    b(211,174,0,40,18,.16,stone)
    for k in range(4):
        b(211,178.73+k*.41,.16+k*.15,27-k,8.23-.77*k,.15,stone)
    for i in (-1,1):
        b(211+9.47*i,177.4,.28,5.2,1.1,8.22,bronze)
        b(211+9.47*i,180.36,7.96,5.9,4.9,.48,bronze)
        t((211+5.6*i,178.86,.65),(211+5.6*i,178.86,6),.36,'ivory')
    for k in range(24):
        x=-6.87+13.74*(k+.5)/24
        z=7.42-2.62*(x/6.87)**2
        b(211+x,177.4,z,13.74/24,1.1,8.5-z,bronze)
    b(211,179.95,5.7,18.1,3.54,.35,bronze)
    a.text('图\n书\n馆',220.62,176.74,5.22,1.13,gold,'N')


def _north_gate(a):
    a.group('n_gate','北区入口',209,94,6,'入口',
            '从裕华东路一侧进入北校区，入口道路在三角形绿岛两边分开。门岗和铭牌按示意复原。',
            [190,35,23,210,101,3])
    b=a.box
    a.poly([(198,76),(220,76),(224,108),(190,108)],0,.105,paving)
    a.poly([(192,106),(222,106),(249,163),(166,163)],0,.101,'road')
    a.poly([(210,125),(228,154),(191,154)],.1,.16,stone)
    a.poly([(210,127),(226,153),(193,153)],.26,.04,'lawn')
    a.poly([(210,132),(223,151),(197,151)],.3,.52,hedge)
    b(207,90,.105,21.6,3.5,.13,inlay)
    for i in (-1,1):
        x=208+i*12.8
        b(x,94,0,4.8,7,3.76,'ivory')
        b(x,94,1.08,4.96,7.2,2.02,'glass')
        b(x,94,3.76,6.6,8.8,.43,cream)
        for dx in [-2.3,2.3]:
            b(x+dx,94,.04,.43,7.3,3.56,'metal')
        b(x-3.25*i,93,0,1.01,3.5,4.58,'ivory')
        b(x-3.25*i,93,4.58,1.08,3.58,.27,'lamp')
        # Gate rails extend away from the pedestrian route.
        x0=x+2.5*i
        for j in range(18):
            b(x0+(j+.5)*i,94,.09,.08,.11,1.49,'metal')
        for z in (.24,1.49): b(x0+9*i,94,z,18,.14,.093,'metal')
    b(184,91.5,.01,14,1.4,2.65,bronze)
    b(184,91.5,2.66,14.25,1.55,.22,stone)
    a.text('石 家 庄 学 院',184,90.71,1.47,1.43,gold,'N')
    # Buildings flanking the approach.
    a.block(133,133,34,15,3,'#d4c5b1')
    a.block(109,145,17,12,2,'ivory')
    a.block(152,126,18,13,2,'ivory')
    a.tube((161,131,0),(161,131,7.6),8.25,'glass',20)
    a.tube((161,131,7.6),(161,131,8.1),8.61,stone,20)
    a.block(275,128,46,15,3,'#d6cbbc')
    for x in (267,291):
        a.tube((x,121,0),(x,121,11.4),2.11,'ivory',16)


def _garden(a):
    a.group('n_court','中心庭院',213,251,10,'景观',
            '从北侧穿过连廊可到圆形小广场。沿环形步道向南走，扇形教学楼的两翼徐徐展开。中央雕塑为意象设计。',
            [245,283,30,213,251,3.5])
    b=a.box
    # Plaza paving and planted beds.
    a.poly([(164,223),(264,223),(264,263),(295,287),(281,306),(248,319),
            (180,319),(145,305),(134,286),(164,262)],0,.138,paving)
    b(213,225,0,15,17,.15,stone)
    for sign in (-1,1):
        def mir(pt):
            return 213+pt[0]*sign,pt[1]
        for pts in [[(8,225),(38,225),(38,259),(24,249)],
                    [(39.8,225),(47,225),(47,256),(40,258)],
                    [(22,256),(37,263),(30,274),(12,271)]]:
            a.poly([mir(p) for p in pts],.138,.17,cream)
            center=[sum(v)/len(pts) for v in zip(*pts)]
            a.poly([mir((.94*u+.06*center[0],.94*v+.06*center[1])) for u,v in pts],
                   .308,.06,'lawn')
        path(a,mir((9,226)),mir((22,247)),1.1,.366,.72,hedge)
        path(a,mir((36,226)),mir((36,253)),1.1,.366,.57,hedge)
        path(a,mir((30,273)),mir((15,271)),.88,.364,.7,hedge)
        for j in range(4):
            x,y=mir((27,229+j*4.5))
            disk(a,x,y,1.5,.36,.51,hedge,12)
        for j in range(5):
            x,y=mir((30+3*j,276-2*j))
            b(x,y,.14,.36,.36,3.32,'metal')
            b(x,y,3.46,.65,.65,.66,'lamp')
            b(x,y,4.12,.8,.8,.12,slate)
        for y in (236,244):
            x=213+40.3*sign
            b(x,y,.37,.79,3,.39,stone)
            b(x,y,.76,.85,3.2,.11,bronze)
    disk(a,213,251,20,.138,.026,stone)
    ring(a,213,251,14.6,15.35,.164,.035,inlay)
    disk(a,213,251,11.7,.164,.15,cream)
    disk(a,213,251,10.8,.314,.18,slate)
    disk(a,213,251,10.02,.494,.11,'#6ca69f')
    ring(a,213,251,8.8,9,.605,.045,'#b9ccc7')
    for j in range(12):
        ang=2*pi*j/12
        x=213+8.2*cos(ang)
        y=251+8.2*sin(ang)
        disk(a,x,y,.26,.605,.1,'lamp',8)
    disk(a,213,251,3.45,.605,.51,stone,24)
    disk(a,213,251,2.24,1.115,1.18,'metal',20)
    for j in range(3):
        def node(t):
            ang=2*pi*j/3+1.7*t
            r=.9+2.5*sin(2.75*t)
            return 213+r*cos(ang),251+r*sin(ang),2.28+6*t
        for k in range(12):
            a.tube(node(k/12),node((k+1)/12),.46-k*.021,bronze)
    orb(a,213,251,8.56,1.58,'gold')
    for j,r in enumerate((87,92,97,102,107,112)):
        ring(a,214,197,r,r+.22,.138,.034,inlay,48,132,24)


def _side_blocks(a):
    a.group('n_side','东西院楼群',289,259,23,'教学',
            '两座带小天井的方形楼体立在中央广场东西两侧。向上俯看，可以比较它们的院落尺度与屋顶轮廓。',
            [341,311,64,282,255,8])
    # Thick courtyard buildings either side of the central axis.
    for i,x,y,w in [(-1,138,262,44),(1,287,258,39)]:
        for j in (-1,1):
            a.block(x,y+14.1*j,w,12,5,'#e6ddcc',fh=3.93)
            a.block(x+(w/4+2.4)*j,y,w/2-5.1,16,5,'ivory',fh=3.88)
        a.box(x,y,0,9.7,15.5,.104,paving)
        a.box(x+7*i,y-13,19.92,9.4,10.2,2.72,cream)
        a.box(x+7*i,y-13,22.64,9.7,10.6,.35,slate)
        for j in range(5):
            a.box(x-7*i,y-20.2,1.1+j*3.9,4.2,.36,2.76,'glass')
        for j in (-1,1):
            xx=x+j*w*.36
            for k in range(5):
                a.box(xx,y+20.2,1.1+k*3.9,3,.39,2.6,'glass')
    a.group('n_wings','南侧折线楼群',286,363,24,'教学',
            '三段楼体在转角处相接，屋脊线随道路转折。西侧的几栋低楼与教学区隔路相望。',
            [211,438,63,261,361,8])
    a.block(275,362,57,16.5,5,'#d6cdbe',angle=-.16,fh=3.88)
    a.block(238,375,29,15.7,4,'ivory',angle=-1.03,fh=3.9)
    a.block(318,370,38,16.8,4,'ivory',angle=.61,fh=3.89)
    a.tube((304,356,0),(304,356,20.62),8.32,'ivory',18)
    for z in (1,4.86,8.72,12.58,16.44):
        a.tube((304,356,z),(304,356,z+2.21),8.46,'glass',18)
    a.block(113,345,14,27,3,cream)
    a.block(117,374,21,18,2,stone,angle=-.76)
    a.block(144,378,30,14,3,cream)
    a.group('n_east','运动场西侧楼群',367,306,19,'公共',
            '南北两座大跨度屋面夹着一组狭长楼体，东侧紧邻田径场。',
            [473,333,70,366,307,6])
    for x,y,w,d,h in ((362,260,42,26,12),(376,355,52,33,14)):
        a.box(x,y,0,w,d,h,stone)
        a.box(x,y,h,w+2.6,d+1.4,.56,silver)
        for j in range(9):
            a.box(x+w*(j-4)*.114,y,h+.56,.27,d+1.28,.16,cream)
        for j in (-1,1):
            a.box(x+j*(w/2+.01),y,h*.48,.32,d*.95,3.1,'glass')
            for k in range(9):
                a.box(x+j*(w/2+.13),y+d*(k-4)*.112,0,.57,.58,h,cream)
            a.box(x,y+j*(d/2+.01),h*.48,w*.93,.29,3.1,'glass')
            for k in range(10):
                a.box(x+w*(k-4.5)*.1,y+j*(d/2+.12),0,.54,.54,h,cream)
    a.block(345,309,15,52,4,cream)
    a.box(371,309,.01,25,50,.13,paving)
    a.box(371,309,.14,21,41,.07,'lawn')


def _residences(a):
    a.group('n_life','北区生活区',159,475,24,'生活',
            '成排的长条形楼体顺东西向排列，楼间的树带与步道把生活区连在一起。楼栋用途与高度按影像概括。',
            [276,612,119,209,466,8])
    b=a.box
    for j,y in enumerate((424,460,495,528)):
        for i,x in enumerate((126,183)):
            if j==0 and i==1:
                continue
            a.block(x,y,53,14.8,5,'#d2b294' if i else '#d3bdac',fh=3.26)
            for k in (-1,1):
                b(x+k*15,y+7.7,0,5.4,1,16.2,'ivory')
                b(x+k*15,y+8.22,.8,3.4,.22,14.2,'glass')
                for n in range(1,5):
                    b(x+k*15,y+8.3,3.26*n,4.2,.34,.24,'ivory')
    for k in (-1,1):
        a.block(285+k*29,425,55,17,6,'#d6c0a3',fh=3.27)
    a.block(314,457,54,13,5,'ivory',fh=3.31)
    a.block(386,443,49,25,3,'#ddd1bf',fh=3.68)
    a.block(399,410,31,17,2,'#cec2ad')
    a.block(298,521,97,12,4,'#d4c8b9',fh=3.34)
    a.block(403,517,52,15,3,cream)
    for x,y,w,d in ((258,500,35,14),(309,496,19,12),(362,488,23,16),(420,492,29,20),
                    (378,479,20,9),(411,461,22,8),(237,408,16,9),(334,409,17,9)):
        b(x,y,0,w,d,4.74,stone)
        b(x,y,4.74,w+.8,d+.8,.32,slate)
        b(x,y+d/2,1,w*.7,.21,2.1,'glass')


def build_north(api):
    _north_gate(api)
    _library(api)
    _garden(api)
    _hall(api)
    _side_blocks(api)
    _residences(api)
