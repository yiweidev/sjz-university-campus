"""Photo studies for the two restaurant decors, approach and gym annex.

Model in plan metres. The distribution between storeys is interpretive.
All fittings are real geometry and share the existing per-level batches.
"""
import math
from random import Random
from base import palette

palette.update(hallInk13='283037',milk13='eeeeda',mint13='69aca3',pewter13='586776',
               citrus13='eac21b',teal13='285a65',hallLamp13='fffceb',skyGlass13='8bbddf',
               foliage13='44783b',shoot13='729d45',stoneware13='ddd8ca',office13='d6d7d2',
               cladding13='bbbcb5',soffit13='637380',towerGold13='ffcf75')
ink='hallInk13'
white='milk13'
glow='hallLamp13'


def ring(a,x,y,z,r,w,h,m,n=40):
    points=[a.point(x+radius*math.cos(k*math.tau/n),y+radius*math.sin(k*math.tau/n),H)
            for H,radius in ((z,r),(z,r-w),(z+h,r-w),(z+h,r)) for k in range(n)]
    faces=[]
    for k in range(n):
        j=(k+1)%n
        for i in range(4):
            p=i*n;q=(i+1)%4*n
            faces.append((p+k,p+j,q+j,q+k))
    a.put(points,faces,m)


def chair(a,x,y,z,s,color):
    # Six-sided bent plywood shell, open lumbar slot, splayed steel legs.
    b=a.box
    b(x,y,z+.423,.443,.426,.041,color)
    for e in (-1,1):
        for t in (-1,1):
            a.tube((x+e*.194,y+t*.194,z),(x+e*.152,y+t*.14,z+.425),.017,color,4)
        b(x+e*.154,y+s*.185,z+.451,.034,.042,.134,color)
    contour=[(-.208,.56),(-.229,.758),(-.183,.815),(.183,.815),(.229,.758),(.208,.56)]
    vs=[a.point(x+u,y+s*(.197+.134*(v-.56)+d),z+v)
        for d in (-.019,.019) for u,v in contour]
    sides=[(j,j+6,(j+1)%6+6,(j+1)%6) for j in range(6)]
    # x / z profile points clockwise viewed from the south.
    faces=[tuple(range(6)),tuple(reversed(range(6,12)))]+sides
    a.put(vs,[f[::-1] if s<0 else f for f in faces],color)


def table(a,x,y,z,color,wide=False):
    b=a.box
    w=2.38 if wide else 1.66
    b(x,y,z+.754,w,.801,.041,white)
    b(x,y,z+.681,w-.156,.648,.073,ink)
    for s in (-1,1):
        for e in (-1,1):b(x+e*(w*.5-.131),y+.286*s,z,.044,.041,.69,ink)
        for dx in ((-.76,0,.76) if wide else (-.396,.396)):
            chair(a,x+dx,y+.684*s,z,s,color)


def greenery(a,x,y,z,spread,rng):
    # Triangular leaf sprays. One solid underside instead of many tiny pots.
    for k in range(11):
        t=math.tau*k/11+rng.random()*.36
        u,v=math.cos(t)*spread,math.sin(t)*spread
        h=spread*rng.uniform(.41,1.48)
        vs=[a.point(x+i*u+j*v,y+i*v-j*u,z+e*h) for i,j,e in
            ((0,0,0),(.66,.24,.86),(1,0,.57),(.58,-.24,1),(.6,0,.79))]
        fs=[(i,(i+1)%4,4) for i in range(4)]
        a.put(vs,fs+[t[::-1] for t in fs],('foliage13','shoot13', 'jadeglass')[k%3])


def garden_room(a):
    b=a.box;rng=Random(1305)
    x,y=450.5,969.42
    # An uninterrupted entrance axis and two gaps for the stair flights.
    b(457.11,964,4.524,55.61,30.4,.117,ink)
    b(488.72,959.12,4.524,7.514,20.519,.115,ink)
    b(460.92,964,.515,62.57,30.78,.009,'stoneware13')
    for j in range(19):
        b(431.1+2.91*j,964,4.411,.114,30.4,.119,'#495058')
    for j in range(9):
        b(457.13,950.31+j*3.51,4.378,55.6,.081,.142,'#495058')
    for u in (439.34,444.64,456.36,461.66,468.3,475.26,481.09):
        for j in range(5):
            v=955.9+4.65*j
            if j%2:
                ring(a,u,v,4.283,1.01,.113,.104,glow,20)
            else:
                b(u,v,4.285,3.368,.091,.105,glow)
    for u,v,r in ((x,y,1.96),(x,955,1.08),(472.47,966.1,1.55),(472.47,974,1.15)):
        ring(a,u,v,3.979,r,r*.43,.337,'soffit13')
        ring(a,u,v,3.937,r*.948,r*.356,.048,glow)
        a.tube((u,v,4.062),(u,v,4.31),r*.588,'foliage13',24)
        for k in range(6):
            t=math.tau*k/6
            b(u+math.cos(t)*r*.82,v+math.sin(t)*r*.82,4.309,.034,.034,.219,'metal')
        for k in range(52 if u==x and v==y else 19):
            t=k*2.4;d=r*.512*math.sqrt(rng.random())
            greenery(a,u+d*math.cos(t),v+d*math.sin(t),4.072-rng.uniform(.164,.505),.206,rng)
    # Built-in media wall with backlit oak shelves.
    b(x,960.04,.527,10.71,.443,3.786,'office13')
    b(x,960.297,1.014,7.455,.122,3.058,ink)
    b(x,960.366,1.095,7.308,.033,2.89,'skyGlass13')
    b(x,960.575,4.12,11.947,1.82,.197,'soffit13')
    b(x,961.449,4.095,11.718,.052,.047,glow)
    for e in (-1,1):
        c=x+e*4.517
        for t in (-1,1):
            b(c+t*.719,960.436,.543,.091,.45,3.55,'cladding13')
            b(c+t*.655,960.659,.624,.034,.026,3.476,glow)
        for j in range(5):
            z=.89+.646*j
            b(c,960.482,z,1.44,.386,.047,'tile')
            for t in (-1,1):
                u=c+t*.308
                a.tube((u,960.532,z+.051),(u,960.532,z+.207),.102,white,7)
                greenery(a,u,960.532,z+.195,.156,rng)
    for e in (-1,1):
        u=x+e*6.52
        for j in range(6):
            v=962.88+j*1.99
            b(u,v,.525,.723,1.98,.345,ink)
            b(u,v,.869,.823,1.969,.132,'mint13')
            b(u+e*.333,v,1,.157,1.97,.655,'mint13')
            b(u+e*.335,v,1.651,.154,1.956,.05,'#8bc7b2')
            b(u-e*.84,v,1.252,.717,1.64,.049,white)
            b(u-e*.84,v,.527,.114,.188,.726,ink)
            for s in (-1,1):chair(a,u-e*1.49,v+s*.531,.525,s,'teal13')
    # Chair backs leave a clear sightline from the south aisle to the screen.
    for e in (-1,1):
        for col in (1.62,3.783):
            for j in range(5):
                table(a,x+e*col,963.63+j*3.052,.526,'teal13' if j<3 else 'mint13')


def sky_room(f):
    b=f.b;h=f.height
    # Omit a strip above the eastern stair. All meshes belong to floor 2.
    b(30.76,15.41,h-.278,54.66,30.06,.094,ink)
    for j in range(39):
        b(3.79+j*1.422,15.398,h-.351,.049,30.07,.091,'#464e56')
    for j in range(19):
        b(30.76,1.37+j*1.501,h-.362,54.65,.042,.096,'#464e56')
    u=32.436
    b(u,13.05,3.178,6.41,20.68,.269,'cladding13')
    b(u,13.05,3.144,6.047,20.23,.062,'skyGlass13')
    for s in (-1,1):
        b(u+3.156*s,13.05,3.131,.078,20.46,.087,glow)
        for j in range(5):
            for k in range(4):
                b(u+s*(5.526+k*4.824),4.24+j*4.407,3.377,2.736,.154,.135,glow)
        for k in range(12):
            c=u+s*(1.25+1.988*k)
            b(c,24.31,3.1,.021,.02,.328,'metal')
            f.a.tube(f.pt(c,24.31,2.905),f.pt(c,24.31,3.118),.166,
                     ('citrus13','upRed12','mint13','upBlue12')[k%4],10)
            b(c,24.31,2.896,.118,.148,.037,glow)
    for k in range(1,7):
        b(u,2.935+k*2.876,3.127,6.036,.019,.027,'#ced8ce')

def track_wings(a,north):
    # Low roofs visible at the edges of the two sports courts. The imagery
    # locates the roofs but does not identify what is inside the buildings.
    if north:
        x,y,w,d,h=371.48,302.87,25.91,54.91,7.54
        a.group('n_sportwing13','北区场馆 · 场地西侧内翼')
    else:
        x,y,w,d,h=656.11,639.12,16.53,86.05,8.28
        a.group('s_sportwing13','南区场馆 · 东侧长翼')
    b=a.box
    b(x,y,.013,w,d,h,'cladding13')
    b(x,y,.019,w+.17,d+.171,.523,'slate')
    b(x,y,h,w+.65,d+.65,.206,'office13')
    # Standing seam silver roof, half-round gutters and projecting end cap.
    for k in range(1,round(w/.855)):
        b(x-w/2+k*.855,y,h+.206,.061,d+.587,.093,'#a6afb5')
    for e in (-1,1):
        b(x+w*.5*e,y,h+.176,.149,d+.72,.149,'soffit13')
        b(x,y+d*.5*e,h-.45,w+.346,.29,.461,'office13')
        b(x,y+d*.5*e,h*.54,w-.98,.14,h*.317,'pane')
        for j in range(1,int(w/1.47)+1):
            b(x-w/2+j*1.41,y+e*(d/2+.087),h*.54,.087,.139,h*.317,'metal')
        for dx in (-w*.5+.44,w*.5-.44):
            b(x+dx,y+e*(d/2+.123),.087,.162,.194,h-.281,'#838e94')
        c=x+e*w/2
        for z in (1.14,h*.5+1.03):
            b(c,y,z,.163,d-1.24,1.963,'glass')
            b(c+e*.1,y,z+1.371,.082,d-1.22,.072,'metal')
            b(c+e*.07,y,z-.126,.392,d-1.1,.175,'office13')
        n=round(d/4.57)
        for k in range(n+1):
            v=y-d*.5+.578+k*(d-1.156)/n
            b(c+e*.09,v,.52,.315,.267,h-.535,'office13')
            if k<n:
                for j in (1,2):
                    b(c+e*.091,v+j*(d-1.156)/n/3,1.02,.118,.092,h-1.81,'metal')
            if k in (3,n-3):
                b(c+e*.16,v,.062,.479,3.887,3.616,'soffit13')
                b(c+e*.41,v,.197,.113,3.401,2.894,'dark')
                for dy in (-1.7,0,1.7):b(c+e*.495,v+dy,.189,.114,.079,2.936,'office13')
                b(c+e*.957,v,3.229,2.33,4.53,.194,'metal')
                b(c+e*.86,v,.05,1.97,4.08,.121,'stone')
    end=y+d/2
    # Recessed double doors, divided lower windows and ventilation slots.
    for i in (-1,1):
        centre=x+i*w*.306
        b(centre,end+.112,1.132,w*.269,.152,1.926,'dark')
        for k in range(-2,3):b(centre+k*w*.065,end+.214,1.104,.071,.075,2.087,'office13')
        b(centre,end+.212,2.409,w*.269,.127,.085,'office13')
        b(centre,end+.189,1.024,w*.28,.271,.127,'office13')
        for k in range(5):b(centre,end+.187,3.458+k*.119,w*.18,.153,.077,'soffit13')
    b(x,end+.086,.121,3.88,.518,3.411,'soffit13')
    b(x,end+.377,.209,3.475,.096,2.982,'glass')
    for k in (-1,0,1):b(x+1.72*k,end+.485,.21,.072,.108,3.145,'office13')
    b(x,end+.498,2.412,3.48,.111,.089,'office13')
    b(x,end+.707,3.296,5.017,1.989,.225,'soffit13')
    b(x,end+.869,.018,4.769,1.879,.173,'stone')
    if north:
        b(x,y+9.53,h+.281,w+.36,36.64,.219,'soffit13')
        for j in range(16):b(x,y-7.73+j*2.26,h+.495,w+.28,.097,.12,'metal')
    a.trees[:]=[q for q in a.trees if not
                (abs(a.cx+q[0]-x)<w*.5+.52 and abs(a.cy-q[1]-y)<d*.5+.48)]


def gate_detail(a):
    b=a.box;rng=Random(128)
    # Reveal joints on the kiosk, soffit lights and metal drip edge.
    for k in range(6):
        u=399.8+k*1.075
        b(u,1093.833,.278,.013,.021,.831,'cladding13')
        b(u,1093.833,2.808,.013,.021,.405,'cladding13')
        if k<3:b(u,1093.833,1.1,.013,.021,1.714,'cladding13')
    for h in (.706,1.119,2.817,3.124):
        b(402.69,1093.833,h,6.075,.024,.014,'cladding13')
    for u in (400.313,402.61,405.426):
        b(u,1094.166,3.169,.382,.21,.065,glow)
    for h in (3.244,3.694):b(402.68,1094.342,h,7.18,.046,.046,'cladding13')
    for x in (416.59,419.01):
        b(x,1091.272,.187,.044,.049,5.751,'#bdbbb2')
        b(x,1091.374,5.932,.203,.256,.076,glow)
    # Wheel guides, reflective tabs and a telescoping steel rail. Keep the
    # automatic sliding leaves and the centre bike route completely clear.
    for x in (406.018,414.81,416.064):
        b(x,1091.656,.82,.232,.051,.27,ink)
        b(x,1091.689,.883,.147,.023,.148,'#72c1d9')
        for i in range(3):b(x,1091.676,.259+.077*i,.153,.011,.029,'metal')
    for x in (406.977,407.65,413.339,414.297):
        b(x,1091.37,.249,.196,.015,.066,'#dfd3c4')
    for x in (405.783,415.062):
        for j in range(19):
            u=1088.711+j*1.023
            b(x,u,.127,.176,.996,.087,'#a5a59b')
    for x in (406.44,414.489):
        for y in (1094.923,1102.176):
            b(x,y,.115,.425,.789,.012,'#464c4c')
            for k in range(9):b(x,y-.352+k*.088,.127,.359,.029,.013,'metal')
    # A small tree and pots beside the hut, not in the through lane.
    for j in range(5):
        x=398.823+j*.552;y=1094.46+(j%2)*.171
        a.tube((x,y,.137),(x,y,.41),.191,'cladding13',8)
        greenery(a,x,y,.404,.332,rng)
    a.tube((400.08,1094.31,.398),(400.024,1094.335,1.749),.047,'stem',6)
    for k in range(12):
        t=k*2.4;v=(400.03+.54*math.cos(t),1094.33+.39*math.sin(t),1.294+rng.random()*.906)
        a.tube((400.03,1094.33,1.021),v,.019,'stem',4)
        greenery(a,*v,.392,rng)
    for x in (416.184,417.113,418.08):
        b(x,1096.224,.152,.831,.409,.253,'#907762')
        for k in (-1,1):greenery(a,x+k*.172,1096.224,.395,.305,rng)


def north_entry(a):
    # Continue mullions, sills and lintels on upper storeys of the approach.
    b=a.box
    for x,y,w,d,n,h in ((133,133,34,15,3,3.6),(275,128,48,15.4,5,3.75),(247,128,11,15.8,5,3.75)):
        bays=round((w-1.8)/3.5);pitch=(w-1.6)/bays
        for s in (-1,1):
            for k in range(2,n):
                z=h*k+.255*h
                for j in range(bays):
                    v=x+(j-(bays-1)*.5)*pitch
                    b(v,y+s*(d/2+.117),z+1.427,pitch*.74,.065,.072,'metal')
                    b(v,y+s*(d/2+.126),z-.083,pitch*.74+.158,.29,.111,'office13')
                    for u in (-1,1):
                        b(v+u*.37*pitch,y+s*(d/2+.081),z,.091,.137,h*.56,'soffit13')
            for j in range(1,bays,3):
                b(x+pitch*(j-bays*.5),y+s*(d/2+.183),.57,.233,.229,n*h-.48,'office13')
            b(x,y+s*(d/2+.066),n*h+.44,w+.23,.317,.54,'cladding13')
        for s in (-1,1):
            b(x+s*(w/2-.189),y,n*h+.44,.284,d,.54,'cladding13')
    for k in range(20):
        u=k*math.tau/20
        b(161+8.271*math.cos(u),131+8.271*math.sin(u),.16,.133,.127,7.52,'office13',u)
    for z in (1.18,3.89,6.61):
        ring(a,161,131,z,8.377,.297,.121,'metal',20)

def red_tower(a,sign,y):
    b=a.box
    # Real east end has grouped glazing, jointed spandrels and narrow reveals.
    for x,span,v in ((535.5,3.22,-1.58),(545.5,2.33,-.29)):
        for j in (-1,0,1):
            b(x+span*.25*j,y(v),4.26,.069,.125,15.31,'#c1cdd0')
        for h in (6.8,10.6,14.4,18.2):
            b(x,y(v),h,span,.136,.076,'#b9c4ca')
    for i in range(5):
        z=1.02+3.818*i
        for j in range(3):
            v=8.48+j*3.25
            b(549.032,y(v),z,.129,2.31,2.29,'dormglass')
            b(549.095,y(v),z-.096,.32,2.54,.11,'office13')
            b(549.121,y(v),z+1.67,.099,2.349,.085,'office13')
            for t in (-1,0,1):
                b(549.121,y(v+t*1.151),z,.088,.065,2.337,'office13')
    for j in range(3):
        z=16.37-2.503*j
        a.text(('尚学楼' if sign==1 else '尚知楼')[j],540.768,y(-.162),z,1.905,'towerGold13','N' if sign==1 else 'S')
    # The dominant annular edge and thin radial shadows under the canopy.
    ring(a,516,y(3.8),23.664,11.06,.34,.22,'soffit13',52)
    for u in (531,549):
        z=y(-3.2-12.6*((u-400)/154)**1.12+1.45)
        for v in (-1,1):
            a.tube((u,z,22.31),(u+v*1.59,z,23.815),.083,'soffit13',6)


def counters(f,v,u,k):
    # Stainless pass, warm header, divided saucepans and a tiled splashback.
    b=f.b
    b(u,v-.288,1.07,5.729,.067,1.231,'#c2bca4')
    for j in range(3):
        b(u,v-.333,1.12+j*.382,5.689,.041,.021,'#958d79')
    b(u,v-.507,2.189,5.996,.508,.184,ink)
    b(u,v-.724,2.146,5.686,.062,.067,glow)
    b(u,v-.578,1.545,5.801,.442,.054,'metal')
    for s in (-1,1):
        b(u+s*2.81,v-.598,1.03,.078,.091,1.245,'metal')
    for j in range(6):
        c=u+(j-2.5)*.856
        b(c,v-.696,1.055,.69,.49,.16,'metal')
        b(c,v-.706,1.201,.606,.418,.059,('upRed12','citrus13','foliage13',white)[(k+j)%4])
        b(c,v-.485,1.61,.47,.249,.275,('#994b37',white,'#db9959')[(j+k)%3])
        b(c,v-.59,1.887,.488,.31,.039,'#8d8581')
    for s in (-1,1):
        f.board(u+s*1.734,v-.809,1.963,1.784,'热食供应' if s<0 else '按需取餐','counter')
    b(u,v-.458,.065,6.155,.49,.115,ink)

def thin_crowns(a):
    # The photo shows the letters above the tree line. Keep trunks and
    # random seeds fixed so this adjustment cannot move paths or collisions.
    for i,t in enumerate(a.trees):
        x,y=a.cx+t[0],a.cy-t[1]
        if 532<x<565 and 25<abs(y-377)<66:
            cap=4.98 if abs(y-377)<34 else 6.1
            a.trees[i]=(*t[:3],min(cap,t[3]),*t[4:])
