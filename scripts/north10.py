"""North campus, 1.0. Metres in the north.py east/south survey grid.

Geometry of the reading lobby and auditorium is an illustration. The library's
green curtain wall and hall's tiled concave front follow references 04 and 02.
Sunken mullions and window panes use front-only quads on opaque backing.
"""
from math import sin, cos, pi

oak='#bb8153'
walnut='#754432'
trim='#ebe8dd'
frame='#294447'
green='#1e5851'
bronze='#a25638'
floor='#d9cfba'
white='#f6f2e5'
chalk='#214840'
honey='#dea667'
cool='#879da1'


def label(a,body,x,y,z,size,mat,face='N'):
    # Flat inlaid signs. Limit the spline subdivision of these small glyphs.
    a.text(body,x,y,z,size,mat,face)
    obj=a.col.objects[-1]
    obj.data.extrude=0
    obj.data.resolution_u=2


def entrance(a,x,y,z,span,clear,h):
    """Sidelights and two glass leaves hinged inward, free passage down centre."""
    b=a.box
    for s in (-1,1):
        u=x+s*(span+clear)/4
        b(u,y,z,(span-clear)/2,.14,h,'jadeglass')
        for k in range(1,4):
            b(x+s*(clear/2+k*(span-clear)/8),y,z,.085,.21,h,frame)
        b(x+s*clear/2,y,z,.16,.235,h,frame)
        b(x+s*(clear/2-.09),y+.74,z,.068,1.49,h-.27,'glass')
        b(x+s*(clear/2-.09),y+1.46,z,.106,.07,h-.22,frame)
        b(x+s*(clear/2-.15),y+1.16,z+.82,.06,.065,.62,honey)
        for v in (.12,1.1,h-.33):
            b(u,y,z+v,(span-clear)/2,.215,.072,trim if v==1.1 else frame)
    b(x,y,z+h-.27,span,.24,.28,frame)


def pot(a,x,y,z):
    a.tube((x,y,z),(x,y,z+.43),.235,white,8)
    a.tube((x,y,z+.4),(x,y,z+.48),.253,green,8)
    for i in range(6):
        u=x+.24*cos(i*pi/3)
        v=y+.24*sin(i*pi/3)
        a.tube((x,y,z+.46),(u,v,z+1.15-.065*(i%3)),.085,
               ('#427657','#75935c')[i%2],5)


def hall_inside(a):
    """Through route from the northern steps, via lobby, to the central aisle."""
    a.group('n_hallinside','北区综合楼 · 门厅与阶梯教室')
    b=a.box
    x=214
    z=.837
    # First two floors in the centre of the arc are hollow. Envelope follows
    # the width of each chord. Keep both outer corners flush with the wings.
    b(x,326.88,.012,36.17,30.705,z-.012,floor)
    b(x,326.88,6.48,36.1,30.703,.25,trim)
    b(x,315.58,4.51,36.15,8.2,.22,trim)
    b(x,341.95,z,44.16,.46,6.53-z,trim)
    entrance(a,x,311.65,z,16.57,3.8,3.17)
    b(x,311.65,3.99,36.24,.40,2.64,'tile')
    for s in (-1,1):
        b(x+s*13.21,311.65,z,9.92,.40,3.23,trim)
        b(x+s*13.25,311.33,1.46,8.17,.23,1.99,'glass')
        for k in range(-2,3):
            b(x+s*(13.25+k*1.4),311.18,1.46,.067,.16,2,frame)
        b(x+s*13.25,311.18,2.93,8.21,.15,.055,'tile')
        # Enclose the outside wedge and form the lobby's gallery wings.
        a.poly([(x+s*18.0,311.51),(x+s*18.16,311.51),
                (x+s*22.99,342.19),(x+s*18.0,342.19)],0,6.72,trim)
        b(x+s*11,315.73,z,.39,8.16,3.68,white)
        b(x+s*10.09,319.41,z,15.96,.28,5.77,cream_wall)
        b(x+s*6.22,319.18,z,8.06,.23,3.63,oak)
        for i in range(6):
            b(x+s*(2.61+i*.16),319.039,z,.049,.12,3.65,walnut)
        b(x+s*2.12,319.36,1.98,.24,.5,2.69,walnut)
        b(x+s*2.23,320.4,2.08,.14,1.81,2.53,oak)
        b(x+s*2.23,320.7,3.1,.17,.36,1.01,'glass')
        b(x+s*1.61,314.87,z,.053,6.13,.012,bronze)
        for u in (2.23,6.6,9.1):
            b(x+s*u,315.53,4.437,.24,6.23,.075,'lamp')
        b(x+s*5.75,318.99,1.69,3.67,.11,1.94,walnut)
        b(x+s*5.75,318.92,1.82,3.45,.064,1.68,trim)
        for i in range(3):
            b(x+s*(4.72+i*1.03),318.87,1.96,.91,.037,1.34,
              (green,'#965442','#405e81')[i])
            for j in range(4):
                b(x+s*(4.72+i*1.03),318.845,2.24+j*.151,.64-j*.071,.022,.043,white)
        b(x+s*6.9,316.72,z,2.39,.61,.41,oak)
        b(x+s*6.9,316.72,z+.4,2.5,.68,.083,walnut)
        pot(a,x+s*4.18,316.46,z)
    # Eight 15.5 cm uphill steps to the last row. The central aisle slopes
    # back down by the same amount. No teleport or invisible walk surface.
    for i in range(8):
        b(x,315.76+.375*i,z,4.12,.375,(i+1)*.155,floor)
        b(x,315.60+.375*i,z+(i+1)*.155,4.11,.041,.007,bronze)
    upper=z+8*.155
    b(x,320.71,z,4.19,4.31,upper-z,floor)
    b(x,319.4,4.64,4.49,.37,1.93,oak)
    b(x,319.06,4.03,4.31,.28,.46,green)
    b(x,319.08,4.46,4.4,.27,.31,trim)
    label(a,'阶 梯 教 室',x,318.9,4.24,.429,white)
    # Acoustic panels and strips on the two long walls.
    for s in (-1,1):
        b(x+s*10.32,330.63,z,.32,22.45,5.68,walnut)
        b(x+s*10.108,330.67,z,.19,22.28,1.17,oak)
        for j in range(12):
            b(x+s*10.12,320.62+1.79*j,2.39,.146,1.655,3.63,
              ('#d9b287','#cc9867')[j%2])
            b(x+s*10,320.57+1.79*j,4.03,.184,.14,1.11,'lamp')
        b(x+s*6.1,321.08,z,8.19,3.47,upper-z,floor)
        for k in range(9):
            b(x+s*(2.43+k*.87),340.78,z,.13,.19,5.1,oak)
        b(x+s*6.1,340.6,1.24,1.51,.36,4.72,'#893c35')
        b(x+s*7.78,340.21,3.15,.76,.96,1.81,frame)
    for j in range(8):
        y=323.59+1.472*j
        h=z+.155*(7-j)
        if j<7:
            b(x,y,z,20.15,1.472,h-z,'#ac8561')
        b(x,y,h,20.15,1.47,.026,'#8b4240')
        for s in (-1,1):
            cx=x+s*5.1
            # Shared timber writing ledge, modesty panel and chair beam.
            b(cx,y+.44,h+.76,7.48,.32,.062,oak)
            b(cx,y+.5,h+.25,7.38,.066,.49,walnut)
            b(cx,y-.12,h+.10,7.26,.19,.33,frame)
            for i in range(11):
                u=cx+(i-5)*.669
                b(u,y-.12,h+.42,.593,.46,.117,'#b34640')
                b(u,y-.375,h+.45,.606,.14,.554,'#a33734')
                b(u,y-.457,h+.471,.522,.04,.436,oak)
    b(x,339.28,z,17.2,4.53,.39,walnut)
    b(x,339.27,z+.39,17.42,4.55,.103,oak)
    for i in range(2):
        b(x,336.26+i*.37,z,4.28,.37,(i+1)*.163,oak)
    b(x,340.96,1.345,10.88,.45,4.52,frame)
    b(x,340.69,1.69,10.41,.124,3.91,'#f6eedb')
    b(x,340.58,4.64,10.39,.105,.962,'#963e37')
    label(a,'阶梯教室',x,340.504,5.135,.636,white)
    label(a,'知行合一',x,340.575,3.29,1.14,green)
    b(x,340.571,2.19,3.38,.044,.057,bronze)
    b(x-4.67,338.31,1.327,1.39,.69,1.12,walnut)
    b(x-4.67,338.31,2.446,1.56,.82,.094,oak)
    b(x-4.66,337.93,1.65,.854,.08,.527,bronze)
    for j in range(6):
        y=321.97+3.28*j
        b(x,y,6.232,20.62,.65,.27,trim)
        b(x,y,6.192,18.83,.16,.063,'lamp')
    b(x,327.4,5.68,.53,.77,.64,frame)
    b(x,327.8,5.73,.35,.13,.34,'lamp')


cream_wall='#f0e8d7'


def library_inside(a):
    a.group('n_libinside','北区图书馆 · 共享阅读门厅')
    b=a.box
    x=211
    z=.76
    b(x,190.875,.08,19.39,16.943,.68,floor)
    entrance(a,x,183.03,z,18.92,3.69,3.27)
    b(x,191.05,4.016,19.45,16.42,.243,trim)
    b(x,199.13,z,19.34,.41,3.3,green)
    b(x,198.863,1.06,8.16,.177,2.75,oak)
    b(x,198.736,1.42,7.38,.122,2.16,green)
    label(a,'共享阅读空间',x,198.656,2.66,.624,white)
    b(x,198.641,2.031,2.79,.036,.048,honey)
    for u in (-8.9,-5.6,-2.4,2.4,5.6,8.9):
        b(x+u,191.27,3.899,.173,13.98,.122,'lamp')
    for s in (-1,1):
        b(x+s*9.31,191.01,z,.23,16.48,3.31,trim)
        b(x+s*9.145,191.22,z,.126,16.12,.36,walnut)
        b(x+s*3.288,190.83,z,4.45,.083,.014,bronze)
        b(x+s*1.51,190.093,z,.071,13.373,.014,bronze)
        b(x+s*1.045,185.83,z,.19,.89,1.17,green)
        b(x+s*1.045,185.83,z+1.17,.223,.921,.084,'metal')
        b(x+s*1.045,185.37,z+1.026,.16,.051,.08,'lamp')
        b(x+s*2.64,185.83,z,.092,.66,1.356,'glass')
        b(x+s*3.668,185.83,z,1.998,.141,.941,'glass')
        pot(a,x+s*4.81,185.915,z)
        pot(a,x+s*3.14,197.01,z)
        for i in range(2):
            u=x+s*(5.51+2.16*i)
            b(u,198.35,z,2.14,.82,2.22,walnut)
            for j in range(5):
                h=z+.23+j*.389
                b(u,197.896,h,2.066,.23,.067,oak)
                for k in range(11):
                    tint=('#b95736','#d0bf8f','#527480','#436359',white,'#7e453e')
                    b(u+(k-5)*.172,197.917,h+.066,.146,.153,.203+.026*((k+i+j)%4),
                      tint[(k*5+j+i*2)%len(tint)])
        for i in range(2):
            u=x+s*5.43
            v=192.31+2.71*i
            b(u,v,z+.714,4.53,1.045,.095,oak)
            b(u,v,z+.81,4.43,.079,.28,green)
            for k in (-1,1):
                b(u+k*1.95,v,z,.095,.88,.74,walnut)
                for j in (-1,0,1):
                    p=u+j*1.302
                    b(p,v+k*.848,z,.412,.315,.422,frame)
                    b(p,v+k*.848,z+.412,.522,.469,.098,oak)
                    b(p,v+k*1.06,z+.464,.518,.068,.404,green)
                    b(p+.1,v+k*.289,z+.806,.332,.217,.045,trim if j else bronze)
            b(u,v,z+1.14,3.89,.132,.059,'lamp')
            for k in (-1,1):
                b(u+k*1.52,v,z+.83,.041,.067,.33,frame)
        # Alternating book returns and an assisted circulation desk.
        u=x+s*5.744
        b(u,188.55,z,4.26,1.09,.984,oak)
        b(u,188.55,z+.95,4.42,1.22,.12,trim)
        b(u,187.98,z+.15,4.02,.098,.652,green)
        label(a,'自助借还' if s<0 else '服务台',u,187.888,z+.487,.356,white)
        for j in (-1,1):
            v=u+j*1.028
            b(v,188.58,1.79,.076,.14,.35,frame)
            b(v,188.51,2,.692,.081,.446,frame)
            b(v,188.45,2.037,.597,.051,.377,'glass')
            b(v,188.19,1.832,.554,.185,.043,frame)
        for y in (186,190.08,194.12,198):
            b(x+s*8.94,y,z,.43,.44,3.285,stone_light)
    for i in range(5):
        b(x,184.85+2.738*i,3.937,18.71,.108,.093,stone_light)


stone_light='#d9c6a3'


def xingzhi(a):
    """A teaching auditorium in the north wing of the eastern courtyard.

    Centre, roof and orientation follow IMG-N. The college identifies the
    centre hosting the hall, but no floor plan was available for this room.
    The classroom and real steps sit fully within the 39 x 12 m wing.
    """
    a.group('n_xingzhi_in','实训中心 · 行知讲堂')
    x=287
    b=a.box
    # Connect the five-step entrance to the eastern loop, with a clear aisle.
    b(287,230.67,.003,8.47,9.72,.076,'walk')
    b(303.5,227.48,.003,33,3.51,.074,'walk')
    for side in (-1,1):
        b(287+side*4.06,231.93,.08,.23,7.05,.012,bronze)
        b(287+side*6.14,232.72,.003,3.11,4.87,.37,stone_light)
        b(287+side*6.14,232.72,.373,2.8,4.57,.47,'hedge')
    # North-facing approach. Five 156 mm steps and a level rear landing.
    for i in range(5):
        h=.156*(i+1)
        b(x,235.63+.345*i,0,8.61-.27*i,.345,h,stone_light)
        b(x,235.488+.345*i,h,8.55-.27*i,.04,.005,bronze)
    b(x,237.56,0,7.54,.776,.78,stone_light)
    b(x,236.76,4.28,11.16,2.76,.38,bronze)
    b(x,236.76,4.66,11.39,2.85,.09,trim)
    label(a,'教师职业技能实训中心',x,235.363,4.464,.472,white)
    for s in (-1,1):
        b(x+4.97*s,235.89,.015,.31,.33,4.29,bronze)
        b(x+4.97*s,235.89,.01,.52,.52,.54,stone_light)
        b(x+6.97*s,238.05,0,4.51,.3,7.86,trim)
        b(x+6.94*s,237.86,.42,3.96,.13,3.56,oak)
        for k in range(-5,6):
            b(x+s*6.94+k*.325,237.765,.43,.071,.089,3.54,walnut)
        b(x+s*5.68,237.69,1.13,.64,.11,2.24,green)
        label(a,'行\n知\n讲\n堂',x+s*5.68,237.62,2.26,.497,white)
        b(x+s*7.35,237.83,4.82,2.2,.19,2.49,'glass')
        b(x+s*7.35,237.69,4.82,.074,.09,2.49,'tile')
    entrance(a,x,238.05,.78,9.54,2.98,3.36)
    b(x,238.05,4.14,9.61,.3,3.72,trim)
    for j in range(-2,3):
        b(x+1.655*j,237.86,5.02,1.53,.13,2.18,'glass')
    # Rear landing, stepped central aisle, five pairs of seating banks.
    b(x,243.9,0,18.4,12,.18,floor)
    b(x,238.9,.18,18.4,2,.60,oak)
    for row in range(5):
        cy=240.44+row*1.08
        top=.78-.12*(row+1)
        if row<4:
            b(x,cy,.18,18.4,1.08,top-.18,oak)
        b(x,cy+.494,top,2.39,.045,.006,honey)
        for s in (-1,1):
            cx=x+s*4.71
            b(cx,cy,top,6.43,1.063,.018,'#3d575e')
            b(cx,cy+.257,top+.735,6.28,.34,.079,oak)
            b(cx,cy+.24,top+.265,6.23,.075,.474,walnut)
            b(cx,cy-.112,top+.105,6.13,.178,.297,frame)
            for j in range(9):
                u=cx+(j-4)*.682
                b(u,cy-.131,top+.40,.61,.462,.097,'#296662')
                b(u,cy-.389,top+.385,.617,.083,.518,'#20514e')
                b(u,cy-.438,top+.478,.527,.025,.357,oak)
    # Clear front aisle, raised dais and integrated projection wall.
    b(x,249.69,.18,18.42,.42,7.68,walnut)
    b(x,248.55,.18,15,1.89,.218,oak)
    b(x,249.4,.98,11.043,.15,4.09,frame)
    b(x,249.283,1.09,10.86,.101,3.84,'#f9edda')
    label(a,'学 为 人 师   行 为 世 范',x,249.21,3.04,.848,green)
    b(x,249.195,2.18,5.24,.04,.04,bronze)
    b(x,249.29,5.18,14.92,.18,1.12,'#8b3533')
    label(a,'行 知 讲 堂',x,249.183,5.729,.8,white)
    b(x-4.7,248.14,.39,1.26,.74,.973,walnut)
    b(x-4.7,248.14,1.36,1.41,.823,.097,oak)
    b(x-4.7,247.74,.64,.59,.067,.58,bronze)
    for s in (-1,1):
        for k in range(6):
            b(x+s*(5.78+.49*k),249.364,.431,.12,.253,4.69,oak)
        b(x+s*7.13,248.96,3.14,.66,.65,1.29,frame)
        for j in range(7):
            b(x+s*9.111,239.134+1.538*j,.18,.188,1.505,6.124,stone_light if j%2 else '#e2c098')
            b(x+s*8.976,239.134+1.538*j,3.17,.128,.18,1.92,'lamp')
    b(x,243.95,6.29,18.42,11.87,.2,trim)
    for i in range(5):
        y=239.25+2.06*i
        b(x,y,6.17,18.415,.397,.146,oak)
        for s in (-1,1):
            b(x+4.71*s,y,6.105,6.35,.146,.069,'lamp')
    b(x,241.55,5.75,.62,.75,.54,frame)
    b(x,241.925,5.84,.348,.137,.261,'glass')


def shell(a,x,y,w,d,n,wall=trim,angle=0,fh=3.72,kind='class',sides=(0,1,2,3)):
    """Keep the envelope, stairwells and porch collidable. Queue fine trim separately."""
    h=n*fh
    co,si=cos(angle),sin(angle)
    def box(u,v,z,width,depth,t,mat):
        a.box(x+u*co-v*si,y+v*co+u*si,z,width,depth,t,mat,angle)
    if kind=='lecture':
        # Only cut the bottom two floors. No proxy wall crosses the doorway.
        assert w==39 and d==12 and angle==pi
        box(0,0,2*fh,w,d,h-2*fh,wall)
        for sign in (-1,1):
            extent=(w-18.4)/2
            u=sign*(9.2+extent/2)
            box(u,0,0,extent,d,2*fh,wall)
            box(u,0,0,extent+.25,d+.25,.511,'slate')
    else:
        box(0,0,.01,w,d,h,wall)
        box(0,0,0,w+.25,d+.25,.511,'slate')
    box(0,0,h,w+.62,d+.62,.37,'tile')
    box(0,0,h+.37,w-.661,d-.661,.081,'roof')
    for sign in (-1,1):
        box(0,sign*(d/2-.14),h+.39,w,.293,.41,trim)
        box(sign*(w/2-.14),0,h+.39,.294,d,.41,trim)
    if n>1:
        box(w*.23,0,h+.43,min(5.88,w*.28),min(5.22,d*.41),2.01,stone_light)
        box(w*.23,0,h+2.44,min(6.15,w*.28+.27),min(5.55,d*.41+.33),.138,trim)
    if 0 in sides and kind!='lecture':
        scale=1.44 if kind=='food' else 1
        box(0,d/2+1.28,.045,6.41*scale,2.81,.105,floor)
        box(0,d/2+1.2,2.81,6.18*scale,2.54,.377,bronze if kind=='food' else green)
        box(0,d/2+1.2,3.18,6.49*scale,2.72,.104,white)
        for s in (-1,1):
            box(s*2.77*scale,d/2+2,.154,.284,.284,2.71,trim)
        box(0,d/2+.132,.15,4.44*scale,.24,2.67,frame)
        for j in (-1,1):
            box(j*1.08*scale,d/2+.285,.248,2.032*scale,.073,2.322,'glass')
            box(j*.139,d/2+.351,1.01,.062,.13,.726,silver)
    if not hasattr(a,'_north_fronts'):
        a._north_fronts=[]
    a._north_fronts.append((a.id,x,y,w,d,n,wall,angle,fh,kind,sides))


silver='#c7c8bc'


def glazing(a):
    """Draw the detailed reveals in three geographic batches, outside the BVH."""
    last=None
    for pid,x,y,w,d,n,wall,angle,fh,kind,sides in a._north_fronts:
        batch='life' if pid=='n_life' else ('sport' if pid=='n_east' else 'court')
        if batch!=last:
            a.group('n_orn10_'+batch,'北区细部 · '+batch)
            last=batch
        for face in sides:
            yaw=angle+face*pi/2
            c,s=cos(yaw),sin(yaw)
            span,depth=(w,d) if face%2==0 else (d,w)
            def pt(u,v,z):
                return a.point(x+u*c-(v+depth/2)*s,y+u*s+(v+depth/2)*c,z)
            def panel(u,v,z,width,height,mat):
                l,r=u-width/2,u+width/2
                a.put([pt(l,v,z),pt(r,v,z),pt(r,v,z+height),pt(l,v,z+height)],
                      [(0,1,2,3)],mat)
            def box(u,v,z,width,t,height,mat):
                a.box(x+u*c-(v+depth/2)*s,y+u*s+(v+depth/2)*c,
                      z,width,t,height,mat,yaw)
            bays=max(2,round((span-1.04)/(4.32 if kind=='res' else 3.73)))
            pitch=(span-1.02)/bays
            for row in range(n):
                z=fh*row
                if row:
                    box(0,.045,z-.18,span-.09,.198,.159,white)
                for i in range(bays):
                    u=(i-(bays-1)/2)*pitch
                    if pid=='n_chem11' and face==0 and not row and abs(u-10)<3.31:continue
                    if kind=='lecture' and face==0 and row<2 and abs(u)<10:
                        continue
                    if not row and not face and abs(u)<(4.15 if kind=='food' else 3.0):
                        continue
                    balcony=kind=='res' and face==0 and row>0 and i%3!=1
                    wnd=pitch*(.82 if face%2==0 else .66)
                    lo=z+(.34 if balcony else .251*fh)
                    wh=fh*(.704 if balcony else .555)
                    panel(u,.022,lo-.062,wnd+.155,wh+.15,frame)
                    panel(u,.045,lo,wnd,wh,'glass' if (i+row*3)%5 else 'pane')
                    panel(u,.069,lo,.074,wh,silver)
                    panel(u,.076,lo+wh*.752,wnd,.068,trim)
                    panel(u,.086,lo-.085,wnd+.24,.108,white)
                    if balcony:
                        box(u,.419,z-.12,pitch-.14,.911,.163,'tile')
                        box(u,.766,z+.04,pitch-.21,.17,.418,stone_light)
                        box(u,.801,z+.9,pitch-.15,.107,.092,frame)
                        for j in range(7):
                            panel(u+pitch*(j-3)/7,.852,z+.387,.065,.54,frame)
                    if row and face==2 and i%3==0:
                        box(u+.44,.225,lo-.577,.927,.432,.488,'tile')
                        panel(u+.55,.451,lo-.513,.465,.361,cool)
                        for j in range(3):
                            panel(u+.55,.471,lo-.46+j*.096,.435,.026,trim)
                if row and face!=0 and span>22:
                    panel(0,.16,z-.284,span-.32,.073,bronze)
            if face==0 and n>1:
                for sign in (-1,1):
                    if span<27 and sign>0:continue
                    u=sign*span*.29
                    box(u,.386,.145,3.69,.867,n*fh+.21,white)
                    box(u,.839,.871,2.81,.19,n*fh-1.43,'glass')
                    for k in range(1,n):
                        box(u,.946,k*fh-.088,2.884,.138,.178,white)
                    for k in (-1,1):
                        panel(u+k*.437,1,.881,.084,n*fh-1.51,silver)
            if span>22:
                for sign in (-1,1):
                    box(sign*(span/2-.265),.124,.071,.12,.146,n*fh-.03,trim)
