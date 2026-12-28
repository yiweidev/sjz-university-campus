"""Photo-informed facade and entrance geometry, in the campus metre grid."""
from math import pi, cos, sin, atan2, hypot
from random import Random
from base import palette, R
from axis11 import crown

palette.update(facadeAsh='bcbab2',facadePale='dbdad5',facadeJamb='6b7275',
               facadeCool='75797b',white11='efede1',frame11='d8dbda',
               louvre11='616969',ledge11='a5a49d',roof11='a1a8a9',
               ac11='d9dacf',acFan11='515c60',acCase11='dad9d1',
               handrail11='989a97',winShadow11='414f57',deepTeal='28404d',
               windowLit11='e8d8aa',accentRed11='9e382f',tile11='c4c0b8',
               steel11='565954',rose11='af4251',jet11='7e8c90')


def condenser(a,x,y,z,side='S',detail=True):
    """Air conditioner on a bracket. x/y are the wall face, z its seat."""
    nx,ny={'S':(0,1),'N':(0,-1),'E':(1,0),'W':(-1,0)}[side]
    def pos(u,d,h):
        return x+ny*u+nx*d,y-nx*u+ny*d,z+h
    def box(u,d,h,w,t,H,m):
        a.box(*pos(u,d,h),*( (w,t) if ny else (t,w) ),H,m)
    box(0,.292,.04,.881,.391,.582,'ac11')
    box(0,.307,.618,.934,.42,.039,'facadePale')
    box(.262,.49,.172,.211,.019,.336,'ledge11')
    for i in (-1,1):
        box(i*.288,.281,-.024,.054,.564,.075,'facadeJamb')
    a.tube(pos(-.123,.489,.344),pos(-.123,.505,.344),.243,'acFan11',12)
    if detail:
        for j in range(-2,3):
            box(-.123,.517,.334+j*.071,.452,.018,.018,'acCase11')
        a.tube(pos(-.123,.502,.344),pos(-.123,.523,.344),.071,'ac11',10)
        a.tube(pos(.412,.332,.192),pos(.594,.065,.072),.031,'ac11',5)


def admin(a):
    """Giant stone frame opens south. Red ribbon wing runs along the west."""
    b,t=a.box,a.tube
    a.group('s_admin','行政楼',630,283,24,'公共',
            '东门北侧，朝向广场的灰白门架连接红砖办公翼。三根高柱、蓝玻璃转角和横向窗带可从西南侧一起看到。入口尺度按照片推定。',
            [575,351,10,632,307,9])
    pale='facadePale'
    b(630,285,.006,70,72,.116,'walk')
    b(630,320,.005,72,5.5,.105,'axisPave')
    # Long western face. Five stacked horizontal red and glass bands.
    b(607.2,280.3,.126,17.2,58.8,19.85,'brick')
    b(607.2,280.3,.123,17.55,59.1,.61,'slate')
    for i in range(5):
        z=.126+i*3.947
        for sign in (-1,1):
            x=607.2+sign*8.609
            b(x,280.1,z+.967,.108,55.84,2.37,'dark')
            b(x+.102*sign,280.1,z+.821,.393,56.61,.158,pale)
            b(x+.105*sign,280.1,z+3.123,.208,56.4,.149,'ledge11')
            b(x+.101*sign,280.1,z+2.448,.142,55.97,.067,'facadeJamb')
            for j in range(16):
                v=254.04+3.474*j
                b(x+sign*.082,v,z+.975,.219,.208,2.174,pale if j%4==0 else 'facadeJamb')
                b(x+sign*.087,v+1.741,z+.975,.122,.059,2.174,'facadeJamb')
            if sign<0 and i in (1,2,3):
                for j in (1,5,9,12):condenser(a,x-.04,254.11+j*3.474,z+.136,'W',i<3)
    for y in (251.5,307.88):
        b(598.43,y,.131,.419,.763,20.233,pale)
    b(607.2,280.3,19.973,18.06,59.39,.518,'frame11')
    b(607,280.3,20.48,17.26,58.3,.16,'roof11')
    # The rear mass is a three-sided court with a shallow entrance lobby.
    a.block(638.2,259.1,46.3,16.3,5,pale,fh=3.94,z=.127)
    a.block(656.12,282.54,12.02,31.18,5,'brick',fh=3.94,z=.126)
    a.block(634.3,289.05,33.63,13.45,4,'brick',fh=3.94,z=.125)
    b(621.1,275.671,3.983,10.687,15.898,4.121,'glass')
    for z in (3.72,8.1):b(621.1,275.66,z,10.97,16.45,.28,pale)
    for j in range(3):b(626.488,270.5+5*j,3.975,.176,.273,4.121,'frame11')
    # Recessed lobby, stepped apron and glass doors below the colossal frame.
    for j in range(3):
        b(635.9,299.64+j*.58,.12,21.54+j*.53,.588,.168*(3-j),'axisGranite')
    b(635.9,297.56,.127,21.58,3.57,.497,'axisGranite')
    b(635.9,296.32,.628,21.34,1.26,6.023,'blueglass')
    for j in range(-6,7):b(635.9+j*1.721,296.99,.628,.096,.113,6.029,'steel11')
    for z in (1.326,3.31,4.15,6.541):b(635.9,297,z,21.415,.139,.11,pale)
    b(635.9,297.98,4.1,22.39,4.61,.396,pale)
    b(635.9,300.35,4.093,22.37,.2,.074,'winShadow11')
    for i in (-1,1):
        b(635.9+i*9.92,299.48,.624,.398,.398,3.52,'facadeAsh')
        for j in (-1,1):
            xx=635.9+3.44*i+j*.162
            b(xx,297.147,1.38,.039,.214,.87,'bronze11')
    for z in (1.26,1.61,1.96,2.31,2.66):
        b(635.9,297.087,z,15.21,.017,.034,'facadeJamb')
    # West name pier with glass return. The school picture shows the
    # vertical lettering at the end nearest the centre of campus.
    b(607.12,311.3,.123,17.33,4.17,21.62,pale)
    b(608.88,313.43,1.39,2.146,.245,17.04,'dark')
    for j in range(5):b(608.88,313.601,1.31+3.574*j,2.29,.338,.53,'facadeAsh')
    b(614.302,313.454,.37,2.847,.244,20.19,'blueglass')
    b(609.694,313.444,19.06,11.952,.287,1.49,'blueglass')
    for j in range(6):
        b(614.31,313.617,1.71+3.148*j,2.84,.077,.058,'facadeJamb')
    b(614.29,313.61,1.62,.068,.075,17.463,'facadeJamb')
    a.text('行\n政\n楼',601.89,313.59,13.6,1.382,'gold','S')
    for j in range(5):b(598.395,311.39,1.06+j*3.91,.136,2.386,2.614,'glass')
    for x in (620.19,640.16,660.47):
        b(x,311.38,.122,3.54,4.307,20.63,pale)
        b(x,309.184,.126,3.58,.188,20.54,'facadeAsh')
        b(x,311.397,.117,3.833,4.56,.603,'ledge11')
        for u in (-1,1):
            b(x+u*1.58,313.574,.713,.033,.058,19.71,'ledge11')
    b(630.283,311.242,20.571,63.925,4.83,1.49,pale)
    b(630.283,311.242,22.061,64.153,4.904,.136,'frame11')
    b(639.93,312.42,20.48,44.845,1.96,.086,'ledge11')
    # Parallel planting beds and stone benches, with a gap for the lobby.
    for x,w in ((606.89,17.58),(655.25,12.4)):
        b(x,316.546,.119,w,2.745,.27,'axisGranite')
        b(x,316.546,.388,w-.38,2.336,.114,'axisTurf')
        for j in range(int(w/1.62)):
            crown(a,x-w/2+1.43+j*1.62,316.533,.833,.98,.98,.464,1549+j)
    for x in (603,611,652,658):
        for u in (-1,1):b(x+u*.83,318.76,.115,.259,.597,.379,'facadeAsh')
        b(x,318.76,.489,2.571,.661,.142,'axisGranite')
    b(635.9,307.74,.098,12.16,13.02,.034,'axisPave')
    for x in (628,644):
        for j in range(3):
            b(x,303+j*3.4,.121,.176,.176,.762,'steel11')
            b(x,303+j*3.4,.872,.178,.178,.122,'stepLight')
    for x in (600.3,611.5,620,642,654,659):
        for k in (0,1):
            b(x,254+5*k,20.68,2.86,2.27,1.76,'ledge11')
            for u in range(4):b(x,255.17+5*k,20.88+u*.31,2.72,.096,.108,'facadeJamb')
            b(x,254+5*k,22.44,3,2.41,.119,'facadePale')


def shangde_yard(a):
    """Western wing, outdoor paths and a planted foreground for the lecture theatre."""
    a.group('s_sdwing11','尚德楼 · 西翼与前庭')
    b=a.box
    a.block(235.55,481.55,13.87,64.03,5,'brick',fh=3.87,z=.13)
    a.block(247,454.58,10.16,11.31,5,'facadePale',fh=3.87,z=.13)
    a.block(247,505.93,10.36,13.91,5,'facadePale',fh=3.87,z=.13)
    # South crossbar closes the U in plan. The two courtyards stay open.
    a.block(262.11,518.17,66.21,10.03,5,'brick',fh=3.87,z=.13)
    for x in (238.27,268.12,291.63):
        b(x,523.19,.174,4.471,.344,19.52,'facadePale')
        b(x,523.39,.9,3.049,.162,17.64,'glass')
        for z in range(4,18,4):b(x,523.51,z,3.31,.235,.271,'tile')
        b(x,524.233,3.22,5.83,2.266,.215,'libJoint11')
    for j in (1,2,3,4):
        for y in (461.18,469.63,490.53,497.43):
            condenser(a,228.47,y,.177+3.87*j,'W',j<3)
    for y in (451.84,475.6,497.6,510.8):
        b(228.37,y,.141,.12,.12,19.51,'frame11')
    # Interlocking path from the east-facing entrance to the tree avenue.
    b(325.14,480.5,.015,39.79,6.16,.075,'walk')
    for y in (477.33,483.67):b(325.45,y,.047,39.37,.19,.099,'axisGranite')
    for y in (457,502.2):
        b(321.62,y,.017,6.236,23.35,.086,'walk')
    # Rose beds face the tower. Keep the branch to the entrance unobstructed.
    for w in (-1,1):
        for j in range(4):
            y=480.5+w*(8.3+j*4.9)
            for i in range(2):
                x=327.65+i*4.18
                crown(a,x,y,.407,1.88,1.625,.408,431+j*7+i,('leafShade','leafOlive','leafFresh'))
                for m in range(4):
                    angle=m*pi*.5+j*.91
                    a.tube((x+.96*cos(angle),y+.94*sin(angle),.64),
                           (x+1.23*cos(angle),y+1.22*sin(angle),1.08),.019,'leafShade',4)
                    crown(a,x+1.23*cos(angle),y+1.22*sin(angle),1.086,.147,.121,.096,82+m,
                          ('#782837','rose11','#d97673'),6)
    for y in (470,491):b(222.83,y,.017,10.07,2.85,.105,'walk')
    a.road([(222,433),(222,543)],3.6,True)
    a.road([(194,481.32),(229,481.32)],4.8,True)
    a.road([(321.6,433),(321.6,536)],3.2,True)

def library_clock(a):
    """East face of the squared clock case, as seen from the gate."""
    b,t=a.box,a.tube
    palette.update(clockStone11='b6b7b6',clockFace11='b2ccc6',clockRim11='394654',
                   clockMinute11='132e38',clockHour11='263143',libJoint11='738184',
                   libLip11='adaba5')
    x,y,z=266.8,400.2,44.1
    b(x,y,40.5,5.2,5.65,6.45,'clockStone11')
    b(x,y,46.95,5.49,5.93,.245,'tile')
    b(x,y,47.195,5.63,6.07,.107,'libJoint11')
    b(x,y,40.51,5.6,6.1,.37,'libwall')
    b(x+2.606,y,z-2.216,.075,4.432,4.432,'libJoint11')
    b(x+2.657,y,z-2.08,.057,4.16,4.16,'clockRim11')
    for q in (-1,1):
        b(x+2.66,y+q*2.285,z-2.33,.16,.12,4.677,'libwall')
        b(x+2.66,y,z+q*2.27-.06,.16,4.49,.12,'libwall')
    for offset,r,mat in ((2.685,2.015,'libJoint11'),(2.728,1.895,'clockRim11'),
                         (2.775,1.794,'clockFace11')):
        t((x+offset,y,z),(x+offset+.047,y,z),r,mat,60)
    for k in range(60):
        ang=k*pi/30
        # Seen looking west from the promenade, screen-right is north.
        def mark(r,s=.873):
            return (x+2+s,y-r*sin(ang),z+r*cos(ang))
        large=k%5==0
        t(mark(1.207 if k%15==0 else 1.33 if large else 1.56),
          mark(1.705),.07 if large else .024,'clockRim11',6)
    # Separate hands remain at 10:10 in the static Blender, GLB and UE exports.
    for phi,r,dx,m,w in ((-11*pi/36,1.14,2.918,'clockHour11',.085),
                          (pi/3,1.48,2.953,'clockMinute11',.055)):
        ang=phi
        t(mark(-.24,dx-2),mark(r,dx-2),w,m,8)
    t((x+2.824,y,z),(x+3.015,y,z),.139,'bronze11',14)
    # Raised brass letters attached to the wall. No tall projecting signboard.
    for i,c in enumerate('图书馆'):
        a.text(c,269.183,349.08,31.35-3.18*i,2.30,'gold','E')


def library_details(a):
    b,t=a.box,a.tube
    palette.update(libJoint11='738184',libLip11='adaba5',libCove11='595f5d',
                   libRecess11='293e4b',libSign11='174558',libAsh11='d6dad8',
                   libSlit11='46484a')
    # Four flights. Line up thin flutes with the real end of each tread.
    for flight in range(4):
        origin=292.6-4.76*flight
        for step in range(8):
            x=origin-.109-.4*step
            z=.18+(flight*8+step+1)*.16
            for side in (-1,1):
                b(x,383+side*17.39,z+.001,.142,.428,.006,'libJoint11')
        if flight==3:continue
        # Resting landings have slotted end drains and joints below the coping.
        for side in (-1,1):
            y=383+side*17.419
            z=1.46+1.28*flight
            b(origin-3.916,y,z+.001,1.264,.261,.006,'libSlit11')
            for j in range(15):
                b(origin-3.36-j*.08,y,z+.007,.021,.264,.004,'libJoint11')
            b(origin-3.96,383+side*17.677,z,.04,.057,1.01,'libLip11')
    # Entrance transoms, weather seals and glazing strips on the closed leaves.
    for side in (-1,1):
        for step in range(3):
            b(272.048,383+side*(1.98+step*1.94),8.51,.089,.066,1.04,'libJoint11')
        b(272.077,383+side*11.96,6.49,.026,11.91,.144,'libAsh11')
        for off in (3.8,):
            for j in (-1,1):
                y=383+side*off+j*.632
                b(272.104,y,6.501,.03,1.13,.099,'libSign11')
                b(272.102,y,7.632,.084,.273,.116,'libJoint11')
                b(272.119,y,6.85,.021,.206,.246,'libSign11')
                a.text('推',272.14,y,6.974,.124,'pearl','E')
        b(272.152,383+side*5.03,6.62,.073,.715,.91,'libSign11')
        for j in range(6):b(272.195,383+side*5.03,6.759+.082*j,.008,.481-.041*(j%2),.016,'libAsh11')
        a.text('入馆须知',272.192,383+side*5.03,7.338,.114,'pearl','E')
        # Galleries have upper and lower ribbons of recessed panes.
        y=383+side*33.65
        for u in (-1,1):b(288.05,y+u*4.89,.192,.18,.32,10.66,'libAsh11')
        for z in (.184,5.43):
            b(288.05,y,z,.25,10.86,.695,'libJoint11')
            b(288.1,y,z+.69,.29,10.86,.128,'libAsh11')
            b(288.013,y,z+3.956,.11,10.92,.092,'libRecess11')
            b(288.11,y,z+4.563,.305,10.98,.16,'libJoint11')
            for k in range(13):
                b(260.27+2.195*k,y-side*6.376,z+.687,.081,.137,3.91,'libJoint11')
        b(288.743,y,11.704,1.241,13.45,.138,'libAsh11')
        b(274.14,y-side*6.998,10.264,30.04,.142,.134,'libJoint11')
    b(272.341,383,8.161,.088,11.84,.351,'libSign11')
    a.text('石 家 庄 学 院 图 书 馆',272.405,383,8.355,.28,'pearl','E')
    # The aperture between the main roof beam and the glazed reading rooms
    # must remain open. Its depth is visible against the sky from the axis.
    for i in range(6):
        z=10.84+i*4.46
        b(259.362,383,z,.38,33.838,.653,'libRecess11')
        b(259.684,383,z+.69,1.15,33.622,.095,'libLip11')
        b(259.272,383,z+3.738,.081,33.748,.069,'libJoint11')
        for y in (367.22,373.11,381,388.88,394.75):
            b(259.437,y,z+.81,.342,.069,2.834,'libJoint11')
    for y in (365.38,400.67):
        b(269.284,y,10.42,.204,.152,28.64,'libAsh11')
        for z in (13.1,17.6,22.1,26.6,31.1,35.6):
            b(264.48,y, z,9.31,.084,.094,'libLip11')
    for y in (343.29,422.71):
        b(269.176,y,11.79,.151,.172,27.24,'libLip11')
    b(269.467,383,38.912,.427,79.958,.143,'libJoint11')
    b(269.77,383,40.355,.241,80.65,.098,'libJoint11')
    b(272.312,383,9.4,.365,53.987,.147,'libJoint11')
    for y in (358.839,407.161):
        for j in (-1,1):
            b(272.19,y+j*1.74,5.32,.259,.123,4.156,'libJoint11')
    # Rooftop equipment beyond the western skylight, as low silhouettes.
    for y in (349.5,357,408.5,416.5):
        b(223,y,37.28,7.24,3.69,.241,'libJoint11')
        for x in (220.82,223,225.18):
            b(x,y,37.531,1.95,2.64,1.27,'libLip11')
            for j in range(4):
                b(x,y+1.335,37.78+j*.22,1.639,.072,.09,'libCove11')
            b(x,y,38.811,2.04,2.74,.078,'libAsh11')
