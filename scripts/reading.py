"""South Library furniture, in the model's east / south plan coordinates.

The collection divisions and west reading alcoves follow the library guide.
Rows and capacities are illustrative. The support frame, doors, stairs, lights
and landings belong to the shell. Keep the x=241..245 cross aisle clear.
"""
from math import pi, sin, cos

OAK = '#d8aa73'
TEAK = '#985f39'
INK = '#263f47'
LINEN = '#e3dcc7'
TEAL = '#34655e'
LEAF = '#527650'
RED = '#a0342b'
SPINE = ('#845445', '#41615d', '#526587', '#a67e47')
ROOM = {
    3: ('社会科学阅览一区', 'A — F'),
    4: ('社会科学阅览二区', 'G — K'),
    5: ('自然科学阅览区', 'N — Z'),
    6: ('综合借阅一区', 'H — K'),
    7: ('综合借阅二区', 'A — G   N — Z'),
}


def furnish(a, level, floor):
    def box(x, y, z, w, d, h, mat, angle=0):
        a.box(x, y, floor+z, w, d, h, mat, angle)

    def sign(label, x, y, z, size, material='pearl', face='E'):
        # Flat silk-screened lettering. Raised stone letters are reserved for
        # the street facade. Keep both the polygon budget and projections low.
        a.text(label, x, y, floor+z, size, material, face)
        curve = a.col.objects[-1].data
        curve.fill_mode = 'FRONT'
        curve.resolution_u = 2
        curve.extrude = 0.

    def plant(x, y):
        box(x, y, 0, .47, .47, .56, 'tile')
        box(x, y, .56, .50, .50, .045, 'rim')
        box(x, y, .605, .43, .43, .018, 'stem')
        for k in range(9):
            d=k*2.4
            r=.21+.11*(k%3)
            x1=x+r*cos(d)
            y1=y+r*sin(d)
            h=.93+.23*(k%4)
            a.tube((x, y, floor+.61), (x1, y1, floor+h), .012, LEAF, 4)
            dx=.29*cos(d)
            dy=.29*sin(d)
            pts=[a.point(x1+i*dx-j*dy, y1+i*dy+j*dx, floor+h+dz)
                 for i,j,dz in [(-.45,0,-.1),(.17,.34,.035),(1,0,.062),(.17,-.34,.035),(.22,0,.1)]]
            faces=[(i,(i+1)%4,4) for i in range(4)]
            a.put(pts, faces+[tuple(reversed(f)) for f in faces], 'hedge' if k%2 else LEAF)

    def chair(x, y, direction, along_x=False, seat=TEAK):
        # Two sled sides supporting a wood seat and a broad backrest.
        def part(u, v, z, w, d, h, mat):
            if along_x:
                box(x+direction*v, y+u, z, d, w, h, mat)
            else:
                box(x+u, y+direction*v, z, w, d, h, mat)
        part(0,0,.426,.46,.46,.054,seat)
        for side in (-1,1):
            for leg in (-1,1):
                part(.184*side,.176*leg,0,.034,.038,.43 if leg<0 else .886,INK)
            part(.184*side,0,.072,.033,.353,.028,INK)
        part(0,.205,.571,.45,.040,.295,seat)
        part(0,.202,.866,.47,.055,.026,seat)

    def table(x,y,computers=False,folio=False):
        box(x,y,.707,3.96,1.25,.067,OAK)
        for side in (-1,1):
            box(x+1.75*side,y,0,.087,1.06,.707,TEAK)
        box(x,y,.31,3.41,.088,.232,TEAK)
        for dx in (-1.25,0,1.25):
            chair(x+dx,y+.97,1,seat=INK if computers else TEAK)
            if computers:
                screen(x+dx,y-.19)
            else:
                chair(x+dx,y-.97,-1)
        if not computers:
            # A data rail with an open spread and a small stack of reference works.
            box(x,y,.774,3.5,.14,.04,INK)
            for s in (-1,1):
                box(x+s*1.64,y,.814,.027,.034,.425,TEAK)
                box(x+s*.83,y,1.229,1.72,.11,.052,TEAL)
                box(x+s*.83,y,1.212,1.55,.099,.017,'libstrip')
            box(x+1.21,y+.32,.774,.48,.31,.017,TEAL)
            for dx in (-.119,.119):
                box(x+1.21+dx,y+.32,.791,.224,.29,.026,'pearl')
            if folio:
                for i,m in enumerate([TEAL,RED,'signblue']):
                    box(x-1.3,y-.35,.774+i*.068,.24,.34,.065,m,.105*i)

    def screen(x,y):
        box(x,y,.774,.27,.19,.022,INK)
        box(x,y,.796,.074,.07,.24,INK)
        box(x,y,1.026,.57,.054,.364,INK)
        box(x,y+.03,1.044,.536,.012,.328,TEAL)
        box(x,y+.42,.774,.45,.17,.027,INK)
        box(x+.325,y+.42,.774,.066,.108,.036,INK)

    def stack(x,y,number,archive=False):
        # Reference photo 馆舍5. Six deep shelves with oak end caps, cool
        # painted steel uprights, recessed runs of books and return pockets.
        oak = OAK
        span=10.8
        end=x+span/2
        box(x,y,0,span,.59,.092,oak)
        for side in (-1,1):
            box(x+side*5.37,y,.092,.075,.604,1.96,oak)
        box(x,y,2.052,span+.092,.685,.055,oak)
        for j in range(6):
            base=.12+j*.322
            box(x,y,base-.028,span-.14,.572,.028,'rim')
            for k in range(3):
                mat=SPINE[3] if archive else SPINE[(number+j+k+level)%3]
                box(x+(k-1)*3.54,y,base,3.525,.497+.011*((j+number+k)%3),
                    .253+.011*((number+2*j+k)%3),mat)
        for k in range(1,12):
            # Single thin upright shared by the front and back shelf faces.
            box(x-5.32+k*10.64/12,y,.092,.043,.598,1.96,'metal' if not archive else 'ivory')
        box(end+.023,y,1.513,.032,.49,.286,'pearl')
        sign('%02d'%number,end+.046,y,1.66,.20,INK)
        for side in (-1,1):
            box(end+.03,y+side*.268,.093,.044,.039,1.94,oak)
            box(end+.017,y+side*.229,1.23,.021,.012,.764,TEAK)
        box(end+.035,y,1.979,.035,.438,.024,TEAK)
        if number%2:
            box(end+.238,y,0,.46,.56,.071,oak)
            for s in (-1,1):
                box(end+.238,y+.263*s,.071,.46,.035,1.038,oak)
            for z in (.385,.73,1.09):
                box(end+.238,y,z,.46,.49,.037,oak)
        else:
            box(end+.404,y,0,.491,.484,.46,'stem')

    def banner(x,y,title,subtitle='',hue=TEAL):
        box(x,y,0,.47,3.47,.134,INK)
        box(x,y,.134,.14,3.29,2.245,hue)
        for s in (-1,1):
            box(x+.076,y+s*1.495,.236,.016,.024,2.039,'gold')
        box(x+.073,y,1.309,.015,2.31,.014,'gold')
        sign(title,x+.088,y,1.719,.31 if len(title)>7 else .38)
        if subtitle:
            sign(subtitle,x+.088,y,1.069,.21,'gold')

    def pods():
        # 阅享空间 spans the middle of the west side on floors 3 through 7.
        # Two banks facing the west window, separated by a broad central gap.
        for sy in (-1,1):
            y=383+sy*7.29
            for x in (215.35,219.5):
                box(x,y,.716,.88,7.56,.06,OAK)
                box(x-.432,y,.776,.04,7.59,.559,LINEN)
                for i in range(7):
                    box(x,y+(i-3)*1.26,0,.91,.043,1.391,LINEN)
                for i in range(6):
                    yy=y+(i-2.5)*1.26
                    chair(x+.796,yy,1,True,INK)
                    box(x-.373,yy-.34,.86,.078,.22,.114,'pearl')
                    box(x-.329,yy-.34,.893,.013,.133,.045,INK)
                    box(x-.348,yy+.32,.776,.039,.039,.461,INK)
                    box(x-.254,yy+.32,1.237,.236,.046,.029,INK)
                    box(x-.126,yy+.041,1.214,.061,.608,.042,'lamp')
        banner(214.63,383,'阅享空间','独立阅读')
        plant(215.25,380.5)
        plant(215.25,385.5)

    def reading_room():
        # x=241..245 is the through-route. A second cross aisle between rows
        # splits each stack into two runs. End shelves face the central aisle.
        for wing in (-1,1):
            yc=383+26*wing
            for i,dy in enumerate((-9.63,-6.85,-4.07,-1.29,3.3,6.08,8.86)):
                stack(233.13,yc+dy,i+1+(7 if wing>0 else 0),level==8)
            for row in range(4):
                y=yc+5.08*(row-1.5)
                table(218.17,y,folio=row==1)
                if level!=8 or wing<0:table(250.56,y,folio=row==2)
            for x in (215.4,254.8):
                plant(x,yc+wing*9.04)
            if level<8:
                title,section=ROOM[level]
                banner(224.46,yc+1.12,title,section)
            else:
                banner(224.46,yc+1.12,'石院文库' if wing<0 else '地方文献库',
                       '古籍与校藏文献' if wing<0 else '东侧 · 壁画馆',TEAK)
            for i in (-1,1):
                box(224.47,yc+i*6.49,0,1.35,2.25,.127,TEAK)
                box(224.47,yc+i*6.49,.127,1.38,2.32,.36,TEAL if level!=8 else TEAK)
        if level==8:
            murals11(a,floor,box,sign)
            banner(214.66,383,'特色馆藏','北 · 石院文库    南 · 壁画馆',TEAK)
            for y in (374,378,388,392):
                case(218.5,y)
            for y in (371.2,394.8):
                plant(216.5,y)
            box(219.79,391,0,.29,2.7,1.8,TEAK)
            sign('壁画馆',219.95,391,1.42,.36)
        else:
            pods()

    def case(x,y):
        box(x,y,0,3.51,1.04,.052,INK)
        box(x,y,.052,3.435,.944,.805,TEAK)
        box(x,y,.857,3.58,1.091,.078,OAK)
        box(x,y,.935,3.46,.958,.029,RED)
        for i in range(5):
            xx=x+(i-2)*.614
            box(xx,y,.964,.345,.512,.085, 'signblue' if i%2 else TEAL)
            box(xx+.092,y-.083,1.049,.085,.259,.007,'ivory')
            for k in (-1,1):
                box(xx-.143,y+k*.107,1.049,.014,.124,.006,'gold')
        for s in (-1,1):
            for t in (-1,1):
                box(x+s*1.736,y+t*.493,.935,.046,.046,.383,'gold')
            box(x,y+s*.493,1.318,3.51,.043,.037,'gold')
            box(x+s*1.736,y,1.318,.043,.94,.037,'gold')

    def kiosk(x,y):
        box(x,y,0,.918,.935,.113,INK)
        box(x-.046,y,.113,.764,.81,.91,'tile')
        box(x+.345,y,.493,.03,.485,.086,INK)
        box(x+.095,y,1.023,1.,.934,.054,TEAL)
        box(x-.29,y,1.077,.163,.90,.796,'ivory')
        box(x-.198,y,1.197,.063,.784,.556,INK)
        box(x-.158,y,1.233,.02,.719,.49,'pane')
        for i in range(3):
            box(x-.142,y+.063,1.354+.076*i,.014,.463-.047*i,.019,'pearl')
        box(x+.22,y,1.077,.287,.391,.024,INK)

    def lobby():
        # Side turnstiles and a single clear, east-west accessible lane.
        for s in (-1,1):
            for i in range(5):
                y=383+s*(2.46+i*1.37)
                box(264,y,0,1.69,.246,.095,INK)
                box(264,y,.095,1.62,.21,.825,'metal')
                box(264,y,.92,1.717,.24,.104,INK)
                box(264.566,y,1.024,.305,.174,.026,TEAL)
                box(264.802,y,.788,.047,.142,.09,'lamp')
                if i!=4:
                    box(264,y+s*.318,.179,.065,.413,.66,'pane')
                    box(264,y+s*.318,.839,.068,.413,.042,'metal')
            plant(264.5,383+s*9.8)
        # Reception faces east. Ends canted toward the incoming reader.
        box(253,376.16,0,1.17,7.46,.92,OAK)
        box(253,376.16,.92,1.242,7.545,.101,'pearl')
        box(253.603,376.16,.089,.084,7.45,.204,TEAK)
        for i in range(37):
            box(253.609,376.16+(i-18)*.198,.293,.065,.077,.627,TEAK)
        for s in (-1,1):
            box(251.69,376.16+s*3.346,0,1.45,.772,.92,OAK)
            box(251.682,376.16+s*3.346,.92,1.451,.855,.101,'pearl')
        for y in (373.95,376.16,378.37):
            chair(251.819,y,-1,True,TEAL)
            box(253.12,y,1.021,.24,.33,.037,INK)
            box(253.12,y,1.058,.044,.055,.172,INK)
            box(253.12,y,1.23,.048,.652,.404,INK)
            box(253.15,y,1.268,.018,.592,.323,TEAL)
        box(249.51,376.16,0,.28,7.6,3.271,LINEN)
        box(249.66,376.16,1.71,.138,7.591,1.366,TEAL)
        sign('总 服 务 台',249.74,376.16,2.428,.594)
        sign('INFORMATION',249.74,376.16,1.944,.217,'gold')
        for y in (372.95,379.31):
            plant(255.28,y)
        for y in (387.53,389.64,391.75,393.86):
            kiosk(253.03,y)
        box(251.56,390.69,0,.185,8.1,2.98,TEAL)
        box(251.672,390.69,2.05,.029,7.99,.034,'gold')
        sign('自 助 借 还',251.68,390.69,2.509,.514)
        # West culture foyer and the two wings have distinct programmes.
        banner(214.88,383,'图书漂流','分享阅读')
        for y in (373,377,389,393):
            table(217.4,y,folio=True)
        banner(237.96,358,'读光里','主题书展',TEAL)
        for i in range(4):
            kiosk(249.1,349.1+i*4.64)
            kiosk(253.9,349.1+i*4.64)
        for i in range(4):
            stack(221.4,348.6+i*4.73,i+1)
            case(232.68,348.6+i*4.73)
        for y in (349.15,364.17):
            plant(237.8,y)
        # Campus digital-literacy classroom and low red display stacks.
        for row in range(6):
            for x in (217.27,222.08,226.89):
                table(x,402.5+2.99*row,computers=True)
        box(222.08,398.65,0,14.32,.157,3.32,LINEN)
        box(222.08,398.76,1.055,5.74,.12,1.98,INK)
        sign('信息素养培训',222.08,398.832,2.1,.459,'pearl','S')
        banner(236.41,409.48,'培训室','信息素养')
        # Reference photo 馆舍8. Low, red-edged book islands with white
        # display panels, framing an uncluttered passage to the reading nook.
        for x in (246.41,254.69):
            for y in (402.26,408.82,415.38):
                box(x,y,0,.663,5.4,.111,RED)
                for j in range(4):
                    box(x,y,.111+j*.322,.608,5.4,.027,OAK)
                    box(x,y,.139+j*.322,.494,5.315,.255,SPINE[0])
                for k in range(7):
                    box(x,y+(k-3)*.891,.111,.664,.055,1.398,RED)
                box(x,y,1.509,.705,5.473,.069,RED)
        box(250.55,419.28,0,5.27,.291,2.88,RED)
        sign('红色书房',250.55,419.112,1.997,.59,'gold','N')
        for y in (404.1,410.3,416.5):
            case(250.55,y)
        for y in (400.5,418):
            plant(233.14,y)

    def frame(x,y,s,i):
        # Original layered landscapes on paper, in floating oak frames.
        box(x,y,.454,2.145,.12,2.431,TEAK)
        box(x,y+s*.066,.52,2.02,.031,2.302,'pearl')
        box(x,y+s*.09,.77,1.654,.027,1.812,LINEN)
        tint=(TEAL,INK,RED,LEAF)[i%4]
        dusk=(i%3)*.275-.265
        a.tube((x+dusk,y+s*.099,floor+2.16),(x+dusk,y+s*.122,floor+2.16),.17,RED,16)
        for j,color in enumerate(('pebble',tint,INK)):
            h0=1.45-.183*j
            v=[a.point(x+k*.156,y+s*(.114+j*.008),
                       floor+h0+.196*sin(i*.84+k*.97+j*1.3)+.16*cos(j+k*.428)) for k in range(-5,6)]
            v.extend(a.point(x+k*.156,y+s*(.114+j*.008),floor+.795) for k in range(-5,6))
            faces=[(k,k+1,k+12,k+11) for k in range(10)]
            a.put(v,[tuple(reversed(f)) if s>0 else f for f in faces],color)
        box(x+.73,y+s*.102,.632,.32,.028,.048,'gold')

    def gallery():
        for y,s in ((345.7,1),(420.3,-1)):
            box(227.55,y-s*.17,0,25.04,.203,3.46,'rim')
            box(227.55,y-s*.014,3.181,25.02,.218,.112,OAK)
            for i in range(9):
                frame(216.63+2.73*i,y,s,i+int(s==1))
                box(216.63+2.73*i,y+s*.176,3.182,.23,.21,.08,'lamp')
        banner(214.93,383,'公共文化空间','艺术展览',TEAK)
        for y in (374.8,391.2):
            case(218.37,y)
        for i in range(2):
            for j in range(4):
                table(217.4+5.48*i,351.1+4.523*j,folio=j==2)
            for j in range(3):
                case(249.86,350.94+6.08*j+49.65*i)
        for row in range(6):
            for col in range(7):
                x=230.13+1.27*col
                y=349.19+1.84*row
                box(x,y,0,.53,.53,.059,INK)
                box(x,y,.059,.57,.57,.416,'stem')
        box(233.77,363.52,0,11.43,4.65,.196,OAK)
        box(233.77,365.39,.196,9.523,.23,2.76,TEAL)
        sign('石院 · 艺术沙龙',233.77,365.259,1.821,.556,'pearl','N')
        for x in (229.8,237.73):
            box(x,362.45,.196,.829,.68,1.036,TEAK)
            box(x,362.45,1.232,.94,.77,.063,OAK)
        for j in range(3):
            for k in range(3):
                x=218.32+k*7.9
                y=401.12+j*5.38
                case(x,y)
        for y in (347.04,366.1,400.7,419.08,371.08,394.92):
            plant(215.34,y)

    if level==1:
        gallery()
    elif level==2:
        lobby()
    else:
        reading_room()

def murals11(a, floor, box, sign):
    """Original low-relief landscape studies. Not scans of collection objects.

    The gallery occupies the south bay. The central x=241..245 passage and
    the local-history book spine at x=239.02 remain available for gameplay.
    """
    from math import cos, sin, pi
    from random import Random
    # West-facing screens, divided by both the column grid and reading aisles.
    x=254.61
    def relief(points,depth,ink,y):
        area=sum(p[0]*q[1]-p[1]*q[0] for p,q in zip(points,points[1:]+points[:1]))
        if area<0:points=points[::-1]
        verts=[a.point(x-depth,y+u,floor+v) for u,v in points]
        a.put(verts,[tuple(range(len(verts)))],ink)
    for panel,y in enumerate((401.577,408.524,415.534)):
        rng=Random(73371+panel).random
        box(x,y,0,.245,6.561,3.416,'#472e27')
        box(x-.131,y,1.239,.024,5.994,1.956,'#ad8954')
        box(x-.153,y,1.279,.031,5.895,1.859,'#e4c597')
        box(x-.137,y,3.431,.457,6.632,.074,'#633c30')
        box(x-.321,y,3.414,.106,6.372,.027,'libstrip')
        box(x-.129,y,.096,.246,6.274,.144,'#ad8954')
        box(x-.131,y,.856,.026,2.493,.022,'#ad8954')
        sign(('云巅','渡水','秋山')[panel],x-.158,y,.627,.283,'gold','W')
        # Warm paper, red sun, flowing cloud bands and receding mineral ridges.
        def disc(u,v,r,d,c):
            relief([(u+cos(2*pi*j/23)*r,v+sin(2*pi*j/23)*r) for j in range(23)],d,c,y)
        disc((1.61,-1.13,1.143)[panel],2.704,.231,.172,'#bf5535')
        for j in range(5):
            h=2.495+j*.099
            c=-1.8+.57*j+.38*rng()
            pts=[(c-.972,h),(c-.45,h+.036),(c-.29,h+.092),(c+.15,h+.036),(c+.526,h+.009),(c+.863,h-.036)]
            relief(pts,.178+j*.001,'#f3ddb8',y)
        for i,mat in enumerate(('#baa379','#81957a','#4e8580','#326066','#284047')):
            pts=[]
            for k in range(60):
                u=(k/59-.5)*5.837
                h=2.254-i*.152+.16*sin(1.48*u+panel*1.68+i*.982)+.13*sin(3.11*u-2.27*i+panel)+.056*sin(u*8.8)
                h+=.124*(rng()-.3)
                pts.append((u,max(1.344,h)))
            layer=pts+[(pts[-1][0],1.316),(pts[0][0],1.316)]
            relief(layer,.186+i*.006,mat,y)
        for j in range(7):
            u=-2.22+.092*j+.148*sin(j+panel)-.073*j*j/7
            if panel%2:u=-u
            for k in range(3):
                r=.136-k*.019;h=1.419+k*.167+.155*rng()
                relief([(u-r,h),(u+.02,h+.345),(u+r,h)],.223,'#283b35',y)
        # A pair of eave silhouettes and a small red seal in each panel.
        u=(.412,-.287,-1.306)[panel]
        for j in range(3):
            h=1.651+j*.233;r=.297-.035*j
            relief([(u-r*.47,h),(u-r*.47,h+.239),(u+r*.47,h+.239),(u+r*.47,h)],.232,'#b05939',y)
            relief([(u-r,h+.227),(u-r*.4,h+.295),(u,h+.418),(u+r*.4,h+.295),
                    (u+r,h+.227),(u+.192,h+.187),(u-.192,h+.187)],.237,'#353931',y)
        relief([(2.522,2.566),(2.653,2.566),(2.653,2.82),(2.522,2.82)],.248,'#a93624',y)
        # Leave a 3 m viewing distance and a bypass at both ends of each bench.
        for col in (-1,1):
            box(250.672,y+col*1.09,.013,.562,.163,.413,'#472e27')
        box(250.672,y,.426,.751,2.884,.113,'#895a38')
        for j in range(4):box(250.420+j*.167,y,.539,.146,2.815,.034,'#bd865a')
    box(254.61,396.556,0,.187,2.676,3.319,'#74382c')
    sign('壁画馆',254.488,396.556,2.241,.536,'gold','W')
    sign('山水习作',254.488,396.556,1.64,.227,'libwall','W')
    box(254.469,396.556,1.421,.016,1.59,.025,'gold')
