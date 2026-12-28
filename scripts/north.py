"""North site of Shijiazhuang University. X east, Y south, Z up, metres.

The two distinctive façades use references 02 and 04. Location of the north
library is inferred from the north-facing hall mentioned in SJZU's paper
(2024-05-06), the axis and the roofline, not a surveyed POI. The sculpture
on the small circular plinth is interpretive. Roof equipment, gate details,
floor layouts and furniture are schematic. The housing strip beyond the sports
ground belongs outside the OSM university boundary and is omitted.
"""
from math import sin, cos, pi, radians, atan2, hypot
from north10 import hall_inside, library_inside, shell, glazing, label, xingzhi
from detail import bench, rock_monument, magnolia_lamp, banner_lamp, road_sign

stone = '#e1d8c5'
paving = '#c8bead'
inlay = '#aa826e'
hedge = '#57773e'
cream = '#ece7d8'
slate = '#556173'
bronze = '#ae6847'
gold = '#daa553'
silver = '#c6cbc7'

# IMG-N is a north-up 620 m crop centred on (114.59935, 38.03450).
# Roof edges are image measurements, not surveyed wall or parcel corners.
# Tuples are (centre x, centre y, width, depth, angle in the east/south grid).
# In particular the NE cell of the western housing group is an open yard.
NORTH_HOUSING = (
    (125.5, 424.0, 52.0, 15.0, -.024),
    (125.5, 461.0, 51.0, 13.6, -.023), (182.8, 459.7, 54.4, 13.7, -.021),
    (126.4, 495.0, 51.0, 14.0, -.020), (183.7, 493.9, 54.1, 13.8, -.024),
    (127.2, 527.2, 51.8, 14.0, -.021), (184.2, 525.9, 54.4, 14.0, -.025),
)


def north_paths(a):
    """Interior lanes traced on IMG-N. Municipal roads belong to streets10.

    The perimeter bends west beneath the stadium. The smaller athletics
    ground SE of that turn is on the adjoining parcel (OSM way 158980214).
    Keep its alleys and tree rows separate from the campus circulation.
    """
    # The entrance forecourt divides around the original triangle. Leave
    # gaps beside the gatehouses and avoid the covered reading entrance.
    for pts,w in [
        ([(85,96),(147,96),(174,85),(193,85)],6.1),
        ([(223,85),(237,84),(263,92),(436,89)],6.1),
        ([(85,96),(87,165),(90,324),(91.8,401),(94.8,540)],5.1),
        ([(87,165),(313,162),(320,234),(324,290),(332,341),(349,396)],7),
        ([(91.8,401),(217,398.6),(349,396),(439,392)],6),
        # The southern entrance on Xiangjiang Road is marked on the
        # university's 2024 north-campus guide. Axis inferred from IMG-N.
        ([(217,398.6),(217.4,461),(217.5,545)],6.4),
        ([(349,396),(348.6,457),(346.4,477),(346.4,508)],5),
        ([(90,324),(129,319)],4),
        ([(320,234),(379.5,233)],4),
    ]:
        a.road(pts,w)

    # Footpaths between the housing rows and the stadium perimeter.
    # The upper east edge narrows to a path at the tangent of the track.
    for pts,w in [
        ([(436,89),(446,99),(468,154),(481.5,180),(486.3,197),
          (501.5,225),(541,380),(439,386),(439,392)],1.42),
        ([(439,392),(440.5,465),(441.5,533)],3.3),
        ([(94.8,540),(217.5,537.7),(345,534.6),(441.5,533)],2.7),
        ([(92.7,441),(217.2,438.5),(349,436)],3.2),
        ([(93.6,477),(217.4,474.6),(346.4,471),(440.5,469)],3.2),
        ([(94.2,511),(217.5,508.6),(233,509.6),(279,509.6),(288,507.4),(346.4,506)],2.7),
        ([(313,162),(318,135),(316,92)],3.2),
    ]:
        a.road(pts,w,True)

    # Plant only within the compound. The old continuous rows crossed the
    # SE boundary and ran through Qiyuan's covered walkway and pond.
    for p,q in [
        ((100,104),(175,104)),((252,105),(262,105)),((291,104),(307,104)),
        ((327,103),(348,103)),((376,102),(423,101)),((99,172),(99,313)),
        ((99,333),(99,390)),((305,168),(312,301)),((183,373),(212,380)),
        ((250,389),(304,388)),((101,407),(207,405)),((246,403),(320,401)),
        ((242,467),(334,465)),((110,446),(199,444)),((106,482),(197,484)),
        ((444,456),(445,526)),((352,382),(412,382)),((461,381),(529,378)),
    ]:
        a.row(p,q,7,8)
    for x,y in [(180,247),(188,235),(200,271),(230,269),(238,244),
                (248,260),(165,279),(174,279),(251,279),(260,279)]:
        a.tree(x,y,5.3,'flower')
    for x,y,w,d,n in [(111,285,19,23,7),(325,103,9,27,4),(178,346,35,39,23),
                       (407,107,24,20,7),(146,224,26,13,5),(354,467,12,10,4)]:
        a.grove(x,y,w,d,n)
    for y in range(110,520,25):
        a.pole(89.5+(y-96)*.022,y)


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
            '抬头看弧形屋架与悬球。由北侧台阶进入中央门厅，沿正中台阶可到阶梯教室。西侧楼梯通往二楼报告厅和三至六楼教学区。行知讲堂在东院教师职业技能实训中心。',
            [192,231,35,214,316,14])
    b=a.box
    # Five angled wings. The front and back chords meet radially.
    from base import palette
    palette['nPane11']='4a5b66'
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
        if mid:
            # Keep the concave exterior chords. Leave the central bay open
            # over the existing double-height auditorium and the west stair.
            wing(ri,ri+.31,6.7,h-6.7,'tile')
            wing(ro-.37,ro,6.7,h-6.7,'tile')
            for s in (-1,1):
                a.poly([(214+s*18.05,311.57),(214+s*18.19,311.57),
                        (214+s*23.06,342.19),(214+s*18.05,342.19)],6.7,h-6.7,'tile')
            b(214,334.46,6.7,36.1,15.31,h-6.7,'tile')
        else:wing(ri,ro,0,h,'#eae7de')
        wing(ri-.24,ro+.22,h,.47,'tile')
        wing(ri+.7,ro-.85,h+.47,.08,'roof')
        wing(ri+.05,ri+.62,h+.47,.48,stone)
        wing(ro-.6,ro-.05,h+.47,.48,stone)
        if not mid: wing(ri-.12,ro+.12,0,.69,'slate')
        for side,rad in [(-1,ri),(1,ro)]:
            # Window ribbons are divided into large bays by white ceramic piers (ref 02).
            x,y=p(l,rad)
            x1,y1=p(r,rad)
            dist=hypot(x1-x,y1-y)
            angle=atan2(y1-y,x1-x)
            def bar(s,depth,z,width,d,hh,mat):
                b(x+s*cos(angle)-depth*sin(angle),y+s*sin(angle)+depth*cos(angle),
                  z,width,d,hh,mat,angle)
            count=max(3,round(dist/6.6))
            for f in range(6):
                z=1.05+(h-1.6)*f/6
                if mid and (f==0 or (side==1 and f==1)): continue
                tall_top=(f==5 and mid and side==1)
                wh=2.55 if tall_top else (1.88 if f==5 else 1.65)
                wz=z-.35 if tall_top else z
                bar(dist/2,side*.06,wz,dist-1.7,.16,wh,'nPane11' if side<0 else 'glass')
                bar(dist/2,side*.17,wz-.18,dist-1.45,.39,.16,'tile')
                for j in range(1,count*3):
                    width=.48 if j%3==0 else .096
                    bar(.85+(dist-1.7)*j/(count*3),side*.145,wz,width,.14,
                        wh+.05,'tile' if width>.4 else 'metal')
                # Realistic white AC outdoor condenser units below window sills (ref 02)
                if (side==1 or mid) and 1<=f<=4:
                    for j in range(1,count):
                        if (j+f)%2==0:
                            bar((dist/count)*j+1.15,side*.34,z-.68,.86,.36,.56,'tile')
                            bar((dist/count)*j+1.32,side*.53,z-.66,.38,.04,.38,'slate')
            if side==1:
                for j in range(1,count):
                    bar((dist/count)*j,side*.19,.55,.32,.46,h-.53,'tile')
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
    b(cx,311.39,.715,17,1.12,.122,stone)
    b(cx,309.5,3.8,22,5.9,.54,bronze)
    for k in (-4,-3,-2,2,3,4):
        b(cx+1.91*k,310.93,.82,.12,.18,2.98,'metal')
    for x in (cx-8.4,cx+8.4):
        a.tube((x,307.3,.14),(x,307.3,3.81),.235,silver)
        for dy_r in (-.24,.24):
            a.tube((x,310.48+dy_r,.14),(x,310.48+dy_r,25.1),.22,'tile',12)
    def arch(t,dy_r=0.0):
        return cx+8.4*cos(t),310.48+dy_r,25.1+8.4*sin(t)
    for i in range(32):
        t0,t1=pi*i/32,pi*(i+1)/32
        for dy_r in (-.24,.24):
            a.tube(arch(t0,dy_r),arch(t1,dy_r),.22,'tile',10)
        if i%4==0:
            a.tube(arch(t0,-.24),arch(t0,.24),.09,silver,6)
    a.tube((cx-7.35,310.48,29.35),(cx+7.35,310.48,29.35),.11,silver)
    orb(a,cx,310.48,29.35,.98,silver)
    # Flowering peach/cherry grove and clipped boxwood hedge along the forecourt (ref 02)
    for s in (-1,1):
        b(cx+s*14.5,297.5,.14,15.5,2.2,.68,hedge)
        for k in range(3):
            a.tree(cx+s*(9.5+k*5.2),294.5+(k%2)*2.2,5.6+k*.4,'flower')


def _library(a):
    a.group('n_lib','北校区图书馆',211,191,28,'阅读',
            '穿过赭红拱券和翠绿玻璃幕墙，从正门进入首层。东侧楼梯通往二至六层，二楼东南侧为社会科学书库，五楼东北侧为自然科学书库。',
            [241,111,28,211,185,11])
    b,t=a.box,a.tube
    # Long rear reading wing, bridges and side galleries.
    a.block(211,213,69,12,5,'tile',fh=3.88)
    for i in [-1,1]:
        a.block(211+55*i,211,39.4,13,4,'#dfd6c7',angle=-i*.052,fh=3.95)
        b(211+34.9*i,211,0,2.9,8.3,14.7,'jadeglass')
        b(211+34.9*i,211,14.7,3.1,9.4,.36,'tile')
        b(211+8.4*i,203,3.6,6,8,15,'jadeglass')
        for z in (3.6,7.2,10.8,14.4,18.3):
            b(211+8.4*i,203,z,6.3,8.1,.37,'tile')
        for x in (211+i*5.8,211+i*11):
            b(x,203,0,.68,1,3.6,'tile')
        # Rounded white ceramic columns at the front corners and flanking the emerald atrium (ref 04).
        x=211+24.8*i
        b(x,191,0,30.8,16.92,24.7,'#e5d6be')
        b(x,191,24.7,31.2,17.48,.52,'tile')
        b(x,191,25.22,30.4,16.3,.14,'roof')
        for j in range(6):
            z=1.26+3.96*j
            for y in (182.5,199.53):
                b(x,y,z,27.5,.28,2.15,'glass')
                for k in range(-8,9):
                    b(x+1.52*k,y,z,.103,.417,2.21,silver)
                b(x,y,z-.15,27.91,.52,.22,'tile')
            b(x+i*15.45,191,z,.32,13.2,2.15,'glass')
        for k in (-9,-3,3,9):
            b(x+k,182.23,.2,.55,.65,24.5,'tile')
        for u in (10,39):
            tx=211+u*i
            t((tx,182.2,0),(tx,182.2,25.7),1.58,'tile',24)
            t((tx,182.2,25.7),(tx,182.2,25.95),1.70,silver,24)
        for k in range(4):
            b(x,187.2+2.7*k,25.35,22.4,2.18,.23,slate)
    # Signature emerald-green reflective glazed atrium (ref 04)
    b(211,191,4.016,19.2,16,20.814,'jadeglass')
    b(211,190.6,24.83,19.8,17.6,.68,'tile')
    for i in range(-5,6):
        b(211+1.61*i,182.94,4.01,.095,.24,20.67,'metal')
    for j in range(2,13):
        b(211,182.93,1.1+1.87*j,18.85,.23,.097,'metal')
    # Smooth curved terracotta archway portico (eliminating old blocky stair-step pixels, ref 04)
    b(211,174,0,40,18,.16,stone)
    for k in range(4):
        b(211,178.73+k*.41,.16+k*.15,27-k,8.23-.77*k,.15,stone)
    for i in (-1,1):
        b(211+9.65*i,177.4,.28,5.1,1.24,8.35,bronze)
        b(211+9.65*i,180.36,7.96,5.8,4.9,.52,bronze)
        t((211+4.8*i,179.1,.65),(211+4.8*i,179.1,6.4),.38,'tile',16)
    # Build a true continuous smooth arch spandrel mesh with gently peaked upper crown (ref 04)
    n_seg=36
    y_f,y_b=176.78,178.02
    av=[];af=[];cv=[];cf=[]
    for k in range(n_seg+1):
        u=-1.0+2.0*k/n_seg
        px=211+7.15*u
        z_bot=7.52-2.75*(u*u)
        z_top=9.12-.52*abs(u)
        for yy in (y_f,y_b):
            av.append(a.point(px,yy,z_bot))
            av.append(a.point(px,yy,z_top))
        for yy in (y_f-.08,y_b+.08):
            cv.append(a.point(px,yy,z_top))
            cv.append(a.point(px,yy,z_top+.15))
    for k in range(n_seg):
        o=k*4
        for arr in (af,cf):
            arr.append((o,o+1,o+5,o+4))
            arr.append((o+2,o+6,o+7,o+3))
            arr.append((o,o+4,o+6,o+2))
            arr.append((o+1,o+3,o+7,o+5))
    a.put(av,af,bronze)
    a.put(cv,cf,stone)
    for i in (-1,1):
        b(211+9.65*i,177.4,8.60,5.25,1.38,.15,stone)
    b(211,179.95,5.9,18.2,3.6,.36,bronze)
    a.text('图\n书\n馆',220.62,176.72,5.15,1.12,gold,'N')
    b(211,182.96,.607,18.71,.94,.153,stone)
    # Flanking hedges, magnolia globe lamps and cherry blossoms (clear of center spawn 211,157)
    for s in (-1,1):
        b(211+s*16.5,168.5,.08,11,1.6,.68,hedge)
        magnolia_lamp(a,211+s*14.2,171.2,4.2)
        a.tree(211+s*18.2,165.5,5.8,'flower')
        a.tree(211+s*22.5,172.0,8.2,'pine')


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
    # Buildings flanking the approach. The chemistry centre is now set
    # independently in the western courtyard, keyed to the guide map.
    a.group('n_approach11','北区门内 · 两侧楼群')
    a.block(133,133,34,15,3,'#d4c5b1')
    a.block(109,145,17,12,2,'ivory')
    a.block(152,126,18,13,2,'ivory')
    a.tube((161,131,0),(161,131,7.6),8.25,'glass',20)
    a.tube((161,131,7.6),(161,131,8.1),8.61,stone,20)
    a.block(275,128,48,15.4,5,'#dfc3b4',fh=3.75)
    a.block(247,128,11,15.8,5,'tile',fh=3.75)
    # Terracotta entrance canopy, magnolia globe lamp, stone benches & cherry trees of Chemistry Lab (ref 03)
    b(275,118.2,3.45,11.8,4.6,.96,bronze)
    b(275,118.2,4.41,12.1,4.8,.16,'tile')
    for sx in (-4.8,4.8):b(275+sx,117.2,0,.58,.58,3.45,bronze)
    # Skip a fixed department name pending identity of this entrance.
    b(275,111.5,0,22,11,.08,'pebble')
    magnolia_lamp(a,283.5,113.5,4.1)
    bench(a,286.5,111.2,-1)
    for cx_f,cy_f in [(264,112),(288,114)]:a.tree(cx_f,cy_f,5.6,'flower')
    from real13 import north_entry
    north_entry(a)
    road_sign(a,232,160,'知新路',True)
    road_sign(a,328,231,'博雅路',False)


def _pavilion_roof(a, cx, cy, z0, span, rise, mat='roofred'):
    """Pyramidal hipped Chinese glazed-tile roof with flared white corner ridge ribs."""
    half = span * .5
    p0 = a.point(cx - half, cy - half, z0)
    p1 = a.point(cx + half, cy - half, z0)
    p2 = a.point(cx + half, cy + half, z0)
    p3 = a.point(cx - half, cy + half, z0)
    pk = a.point(cx, cy, z0 + rise)
    bot_c = a.point(cx, cy, z0 - .06)
    a.put([p0, p1, p2, p3, pk, bot_c],
          [(1, 0, 4), (2, 1, 4), (3, 2, 4), (0, 3, 4),
           (0, 1, 5), (1, 2, 5), (2, 3, 5), (3, 0, 5)], mat)
    # White ridge ribs & upturned flying corner tips (飞檐翘角)
    for sx in (-1, 1):
        for sy in (-1, 1):
            a.tube((cx, cy, z0 + rise + .03), (cx + sx * half, cy + sy * half, z0 + .03), .055, 'tile', 6)
            a.tube((cx + sx * half, cy + sy * half, z0 + .03),
                   (cx + sx * (half + .34), cy + sy * (half + .34), z0 + .28), .05, 'tile', 6)


def _corridor_roof(a, x0, y0, x1, y1, width, z0, rise, mat='roofred'):
    """Pitched double-slope Chinese veranda roof along segment (x0,y0)->(x1,y1)."""
    ang = atan2(y1 - y0, x1 - x0)
    ca, sa = cos(ang), sin(ang)
    L = hypot(x1 - x0, y1 - y0)
    hw = width * .5
    cx, cy = (x0 + x1) * .5, (y0 + y1) * .5
    def pt(u, v, z):
        return a.point(cx + u * ca - v * sa, cy + u * sa + v * ca, z)
    v = [pt(-L*.5, -hw, z0), pt(L*.5, -hw, z0), pt(L*.5, hw, z0), pt(-L*.5, hw, z0),
         pt(-L*.5, 0, z0 + rise), pt(L*.5, 0, z0 + rise)]
    a.put(v, [(1, 0, 4, 5), (2, 1, 5), (3, 2, 5, 4), (0, 3, 4), (0, 1, 2, 3)], mat)
    a.tube(((x0 - 0 * sa), (y0 + 0 * ca), z0 + rise + .03),
           ((x1 - 0 * sa), (y1 + 0 * ca), z0 + rise + .03), .06, 'tile', 6)
    a.box(cx, cy, z0 - .16, L, width - .38, .16, '#633326', ang)


def _qiyuan(a):
    """Traditional Chinese double-eave pavilions, winding red-tiled corridor & carved boulder (refs 07, 09, 18)."""
    a.group('n_qiyuan','憩园',365,124,6,'景观',
            '北校区的传统园林景区。刻有红字的天然景石掩映在花木之间，双座重檐攒尖亭与曲折长廊以白瓷方柱、红棕琉璃瓦和挂落美人靠相连。',
            [331,152,9,363,124,3.2])
    b, t = a.box, a.tube
    wood = '#633224'
    # Cobblestone garden plaza & meandering pebble footpaths (refs 07, 09, 18)
    b(368, 125, 0, 62, 38, .06, 'lawn')
    b(366, 124, .06, 46, 22, .05, 'pebble')
    a.stripe((322, 136), (348, 130), 3.4, .06, .05, 'pebble')
    a.stripe((366, 134), (366, 148), 3.4, .06, .05, 'pebble')
    # Raised stone-curb planting beds & clipped spherical shrubs
    for bx, by, bw, bd in [(345, 113, 12, 7), (380, 136, 13, 7), (353, 137, 11, 6.5)]:
        b(bx, by, .06, bw, bd, .34, 'stone')
        b(bx, by, .40, bw - .5, bd - .5, .08, 'lawn')
        # Lobed evergreen shrubs are authored by precincts11.veranda11.
    # Foreground carved natural boulder with crimson 憩 园 calligraphy (ref 07):
    # wide along X (3.65 m) and slim along Y (1.32 m) so both characters sit proud on the South face.
    b(343.0, 138.5, .06, 4.4, 2.1, .12, hedge)
    rock_monument(a, 343.0, 138.5, .14, 3.65, 1.32, 1.66, 'granite', 'S')
    a.text('憩   园', 343.0, 139.20, .98, .68, 'red', 'S')
    # Twin square double-eave glazed-tile pavilions (双座四角重檐攒尖亭, refs 07 & 09)
    for px, py in [(355.0, 121.0), (363.2, 121.0)]:
        b(px, py, .11, 5.2, 5.2, .18, 'stone')
        for sx in (-1, 1):
            for sy in (-1, 1):
                cx, cy = px + sx * 2.05, py + sy * 2.05
                b(cx, cy, .29, .42, .42, 2.96, 'tile')
                b(cx, cy, .29, .50, .50, .28, 'stone')
        # Balustrade benches (美人靠) on North & South sides, leaving East-West walkway open
        for sy in (-1, 1):
            b(px, py + sy * 2.05, .29, 3.68, .36, .52, 'tile')
            b(px, py + sy * 2.05, .81, 3.74, .44, .08, wood)
            # Decorative wooden fretwork transom (挂落) under the eave beam
            b(px, py + sy * 2.05, 2.82, 3.72, .10, .42, wood)
        for sx in (-1, 1):
            b(px + sx * 2.05, py, 2.88, .10, 3.72, .36, wood)
        # Lower flared eave skirt + clerestory neck + upper pyramidal roof + finial
        _pavilion_roof(a, px, py, 3.25, 6.25, .95, 'roofred')
        b(px, py, 3.72, 3.15, 3.15, .88, wood)
        for sx in (-1, 1):
            b(px + sx * 1.60, py, 3.88, .08, 2.2, .52, 'dark')
            b(px, py + sx * 1.60, 3.88, 2.2, .08, .52, 'dark')
        _pavilion_roof(a, px, py, 4.58, 4.65, 1.25, 'roofred')
        t((px, py, 5.80), (px, py, 6.18), .11, 'tile', 8)
    # Winding covered Chinese veranda corridors (曲折红瓦长廊, refs 07, 09, 18)
    segments = [((346.0, 121.0), (352.4, 121.0)),
                ((365.8, 121.0), (390.0, 121.0)),
                ((388.4, 121.0), (388.4, 137.5))]
    for (x0, y0), (x1, y1) in segments:
        b((x0 + x1) * .5, (y0 + y1) * .5, .11,
          abs(x1 - x0) + 3.2, abs(y1 - y0) + 3.2, .14, 'stone')
        ang = atan2(y1 - y0, x1 - x0)
        ca, sa = cos(ang), sin(ang)
        L = hypot(x1 - x0, y1 - y0)
        steps = max(1, round(L / 3.6))
        for k in range(steps + 1):
            u = L * k / steps
            for side in (-1, 1):
                cx = x0 + u * ca - side * 1.28 * sa
                cy = y0 + u * sa + side * 1.28 * ca
                b(cx, cy, .25, .34, .34, 2.75, 'tile', ang)
                if k < steps:
                    du = L / steps
                    mx = x0 + (u + du * .5) * ca - side * 1.28 * sa
                    my = y0 + (u + du * .5) * sa + side * 1.28 * ca
                    # Open lattice bench railing & upper wood fretwork frieze
                    b(mx, my, .25, du - .34, .28, .46, 'tile', ang)
                    b(mx, my, .71, du - .30, .36, .07, wood, ang)
                    b(mx, my, 2.66, du - .34, .08, .32, wood, ang)
        _corridor_roof(a, x0, y0, x1, y1, 3.35, 3.02, .74, 'roofred')
    # Classic dark garden lamps, stone benches, Himalayan cedars & spring blossoms (refs 07, 09, 18)
    for lx, ly in [(359.1, 128.2), (376.5, 127.5)]:
        banner_lamp(a, lx, ly, 3.8, False)
    bench(a, 374, 134.5, -1)
    for tx, ty, th, tk in [(338, 114, 9.2, 'pine'), (395, 114, 9.5, 'pine'),
                           (337, 133, 5.8, 'flower'), (381, 113, 6.2, 'flower'),
                           (396, 132, 6.0, 'flower'), (334, 125, 8.4, 'pine')]:
        a.tree(tx, ty, th, tk)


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
    # The 2024 official north-campus diagram identifies the two courtyards.
    # The hall belongs to the teacher training centre. Its exact room, door
    # and seating arrangement are an interpretation within the visible shell.
    # Recesses face the court. Roof penthouses face away from the teaching axis.
    for i,x,y,w in [(-1,138,262,44),(1,287,258,39)]:
        if i<0:
            a.group('n_chem11','化工制药实验中心',138,262,20,'教学',
                    '北区中心庭院西侧，功能据校方示意图判读。楼体轮廓来自影像估计，从南面进入，楼梯通往二至四层。实验室内装为推定。',
                    [101,222,28,138,262,10])
        else:
            a.group('n_side','教师职业技能实训中心 · 行知讲堂',289,259,23,'教学',
                    '中心庭院东侧的教师职业技能实训中心。游戏从北侧进入行知讲堂，南翼另有六层实训空间，入口和室内尺寸为示意。',
                    [258,199,37,287,239,7])
        for j in (-1,1):
            shell(a,x,y+14.1*j,w,12,6 if i==1 and j==1 else 5,'#e6ddcc',0 if j==1 else pi,3.93,
                  kind='lecture' if i==1 and j==-1 else 'class')
            shell(a,x+(w/4+2.4)*j,y,16.25,w/2-4.9,5,'ivory',-j*pi/2,3.88,
                  sides=(0,2))
        a.box(x,y,0,9.7,16.2,.104,paving)
        a.box(x,y,.104,6.4,11.1,.22,stone)
        a.box(x,y,.324,5.66,10.35,.16,'hedge')
        label(a,'化工制药实验中心' if i<0 else '教师职业技能实训中心',
              x,y+22.6,3.01,.455,'tile','S')
    # The south-central doorstep abuts the arc of the main hall. Shift the
    # usable entrance towards the open court without moving the surveyed roof.
    a.group('n_chem11','化学实验楼 · 东门廊')
    a.box(148,283.24,2.91,6.11,3.23,.28,bronze)
    for sign in (-1,1):a.box(148+sign*2.62,284.13,.11,.247,.252,2.8,cream)
    label(a,'化学实验楼',148,284.873,3.06,.38,'tile','S')
    xingzhi(a)
    a.group('n_wings','南侧折线楼群',286,363,24,'教学',
            '三段楼体在转角处相接，屋脊线随道路转折。西侧的几栋低楼与教学区隔路相望。',
            [211,438,63,261,361,8])
    shell(a,275,362,57,16.5,5,'#d6cdbe',angle=-.16,fh=3.88)
    shell(a,238,375,29,15.7,4,'ivory',angle=-1.03,fh=3.9)
    shell(a,318,370,38,16.8,4,'ivory',angle=.61,fh=3.89)
    a.tube((304,356,0),(304,356,20.62),8.32,'ivory',18)
    for z in (1,4.86,8.72,12.58,16.44):
        a.tube((304,356,z),(304,356,z+2.21),8.46,'glass',18)
    for j in range(18):
        angle=(j+.5)*pi/9
        a.box(304+8.337*cos(angle),356+8.337*sin(angle),.62,.287,.256,19.59,cream,angle)
    a.tube((304,356,20.6),(304,356,21.08),8.74,'tile',36)
    a.tube((304,356,21.08),(304,356,21.24),8.19,'roof',36)
    shell(a,113,345,14,27,3,cream)
    shell(a,117,374,21,18,2,stone,angle=-.76)
    shell(a,144,378,30,14,3,cream)
    a.group('n_east','运动场西侧楼群',367,306,19,'公共',
            '南北两座大跨度屋面夹着一组狭长楼体，东侧紧邻田径场。',
            [473,333,70,366,307,6])
    for x,y,w,d,h in ((362,260,42,26,12),(376,355,52,33,14)):
        b=a.box
        b(x,y,0,w,d,h,stone)
        b(x,y,.03,w+.41,d+.41,.576,slate)
        b(x,y,h-.68,w+.83,d+.87,.342,bronze)
        # Glazed track-facing lobbies, projecting entrance roof and fascia.
        side=x+w/2
        b(side+1.64,y,.01,3.32,12.44,.177,paving)
        b(side+.45,y,.17,.91,11.42,4.38,'glass')
        for k in range(-4,5):
            b(side+.96,y+1.318*k,.19,.14,.133,4.34,cream)
        for k in (-1,1):
            b(side+2.61,y+k*4.92,.17,.28,.29,3.51,slate)
            b(side+.96,y+k*4.14,.18,.18,.29,4.42,slate)
            for i in range(5):
                b(x,y+k*(d/2+.2),1.03+i*.53,w-1.31,.223,.112,silver)
            for z in (h*.48+1.76,h*.48+3.04):
                b(x,y+k*(d/2+.224),z,w-.51,.134,.091,silver)
                b(x+k*(w/2+.21),y,z,.135,d-.32,.096,silver)
        b(side+1.87,y,3.46,3.32,13.34,.68,slate)
        b(side+1.88,y,4.14,3.44,13.56,.108,cream)
        label(a,'体育训练馆' if y==260 else '综合场馆',side+3.568,y,3.808,.467,cream,'E')
        a.box(x,y,h,w+2.6,d+1.4,.56,silver)
        for j in range(15):
            a.box(x+w*(j-7)*.069,y,h+.56,.133,d+1.28,.156,cream)
        for j in (-1,1):
            a.box(x,y+j*4.59,h+.669,w*.743,2.412,.493,'glass')
            a.box(x,y+j*4.59,h+1.163,w*.769,2.638,.176,slate)
            for k in range(-5,6):
                a.box(x+w*.071*k,y+j*4.59,h+.66,.097,2.567,.7,cream)
        for j in (-1,1):
            a.box(x+j*(w/2+.01),y,h*.48,.32,d*.95,3.1,'glass')
            for k in range(9):
                a.box(x+j*(w/2+.13),y+d*(k-4)*.112,0,.57,.58,h,cream)
            a.box(x,y+j*(d/2+.01),h*.48,w*.93,.29,3.1,'glass')
            for k in range(10):
                a.box(x+w*(k-4.5)*.1,y+j*(d/2+.12),0,.54,.54,h,cream)
    shell(a,345,309,52,15,4,cream,-pi/2)
    a.box(371,309,.01,25,50,.13,paving)
    # Inner roof and east gallery are generated in real13.track_wings.


def _residences(a):
    a.group('n_life','北区生活区',159,475,24,'生活',
            '阳台、采光梯间和门斗沿公寓外墙排列。沿生活区道路向东可到北校区学生餐厅，楼栋用途与高度按影像推定。',
            [276,612,119,209,466,8])
    b=a.box
    for i,(x,y,w,d,angle) in enumerate(NORTH_HOUSING):
        shell(a,x,y,w,d,5,'#cda994' if x>155 else '#d1b49b',angle,3.26,'res')
        if i in (0,3):
            offset=d/2+2.54
            label(a,'学生公寓',x-offset*sin(angle),y+offset*cos(angle),3.014,.426,'tile','S')
            a.col.objects[-1].rotation_euler.z=-angle
    # The two long parallel rooflines slope slightly north toward the east.
    for x,y in [(255.7,424.0),(313.1,422.5)]:
        shell(a,x,y,54.8,17,6,'#d7b99d',-.024,3.27,'res')
    shell(a,314,456,54,13,5,'ivory',-.021,3.31,'res')
    # The dining hall and its forecourt face the main sports-ground route.
    shell(a,386,443,49,25,3,'#ddd1bf',pi,3.68,'food')
    b(386,427.74,2.71,11.74,.41,1.23,bronze)
    b(386,427.71,3.94,11.86,.55,.092,cream)
    label(a,'北校区学生餐厅',386,427.48,3.317,.884,'tile')
    b(386,424.3,.025,23.26,12.11,.115,paving)
    for k in (-1,1):
        b(386+7.85*k,423.46,.14,2.64,6.26,.48,stone)
        b(386+7.85*k,423.46,.62,2.22,5.83,.405,hedge)
        b(386+5.12*k,428.47,.121,.497,1.648,2.58,cream)
        b(386+15.33*k,430.18,.59,14.55,.23,2.58,'glass')
        for m in range(-4,5):
            b(386+(15.33+m*1.66)*k,430.04,.54,.108,.18,2.645,'metal')
    shell(a,399,410,31,17,2,'#cdb8a9')
    shell(a,298,521,97,12,4,'#d4c8b9',fh=3.34,kind='res')
    shell(a,403,517,52,15,3,cream)
    for x,y,w,d in ((258,500,35,14),(309,496,19,12),(362,488,23,16),(420,492,29,20),
                    (378,479,20,9),(411,461,22,8),(237,408,16,9),(334,409,17,9)):
        shell(a,x,y,w,d,1,stone,fh=4.74)
        for sign in (-1,1):
            b(x+sign*w*.285,y+d/2+.293,2.73,w*.32,.712,.24,bronze)


def build_north(api):
    _north_gate(api)
    _qiyuan(api)
    _library(api)
    _garden(api)
    _hall(api)
    hall_inside(api)
    library_inside(api)
    _side_blocks(api)
    _residences(api)
    glazing(api)
    from precincts11 import north_facades, veranda11
    north_facades(api)
    veranda11(api)
