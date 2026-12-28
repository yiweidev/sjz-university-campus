"""Corner tenancy underneath the western dormitory, facing Xueyuan Road.

The interior is authored in the original 0.7 fixture coordinates. Its complete
group, including signs, is moved as a unit; the store faces the gateway
on the east. Only the south doors are walkable. Plan units are metres.
"""
from pathlib import Path
import os
import bpy
from base import palette

# Keep ceiling and floor RGB in sync with CampusWalk.cpp's material lookup.
palette.update(shopglass='b9d8df', shoplight='fff5dc', shoptile='e5d9c7',
               shopceiling='f9f6eb', shopbox='dd1626', shopred='a81422')
RED, DEEP, DARK = 'shopbox', 'shopred', '#25313b'
WHITE, PAPER, LIGHT = 'pearl', '#f3ead5', 'shoplight'
AMBER, LIME, TEAL, INDIGO = '#ffcc32', '#739f3b', '#269696', '#2d65b4'
ORANGE, PINK, BROWN = '#ef782d', '#ed7194', '#7c453b'
PACKS = (AMBER, RED, LIME, ORANGE, TEAL, PINK, INDIGO, BROWN, WHITE)


def snack_shop(a):
    b,t=a.box,a.tube
    a.group('s_shop','好想来 · 学苑路',388.7,1100.8,5.01,'生活',
            '从校内出南门向右转。好想来位于西侧红砖宿舍楼一层，转角有两面红色店招。门脸参考现场照片，货架、收银区和冷柜为品牌实景参照下的推定布置。',
            [403,1117,4.7,388.7,1100.3,3.56])
    fontfile=Path(os.environ.get('WINDIR','C:/Windows'))/'Fonts/msyhbd.ttc'
    facefont=bpy.data.fonts.load(str(fontfile)) if fontfile.is_file() else None

    def sign(label,x,y,z,size,mat=WHITE,face='S'):
        a.text(label,x,y,z,size,mat,face)
        curve=a.col.objects[-1].data
        if facefont: curve.font=facefont
        curve.fill_mode='FRONT'
        curve.resolution_u=2
        curve.extrude=0.

    # A single front-facing quad for wafer-thin foil, price cards and labels.
    # Blender plan y increases south, so its positive Y faces north.
    def stamp(x,y,z,w,h,mat,face='S',slant=0.):
        u,v={'S':(1,0),'N':(-1,0),'E':(0,-1),'W':(0,1)}[face]
        pts=[a.point(x+u*i*w,y+v*i*w,z+j*h+slant*i)
             for i,j in ((-.5,0),(.5,0),(.5,1),(-.5,1))]
        a.put(pts,[(0,1,2,3)],mat)

    # Keep the entire sidewalk continuous and the approach level with the curb.
    b(430,1123,.008,18.48,6.4,.105,'walk')
    b(430,1120.19,.11,3.73,.88,.055,'granite')
    for k in range(3):
        b(430,1120.487+k*.046,.165,3.611,.021,.005,'slate')
    b(430,1113.8,.001,16.4,12,.179,'shoptile')
    b(430,1107.9,.18,16.4,.2,3.824,'shopceiling')
    for s in (-1,1):
        x=430+s*8.1
        b(x,1113.88,.18,.2,11.76,3.824,'shopceiling')
        b(x-s*.119,1113.82,2.74,.04,11.54,.72,RED)
        b(x-s*.121,1113.82,.18,.046,11.54,.147,DARK)
    b(430,1113.8,4.,16.4,12.,.23,'shopceiling')
    b(430,1113.8,4.23,16.72,12.3,.13,'roof')
    for s in (-1,1):
        b(430+s*8.21,1113.8,4.36,.21,12.23,.19,'slate')
    # Reference: chain store photographs, red track lights under a warm
    # white ceiling, inset downlights, suspended campaign flags and cassettes.
    for i in (-1,0,1):
        u=430+i*5.29
        b(u,1113.18,3.902,1.34,1.34,.094,'ivory')
        b(u,1113.18,3.891,1.15,1.15,.021,'metal')
        b(u,1113.18,3.875,.918,.918,.038,WHITE)
        for j in range(8):b(u,1112.833+.101*j,3.865,.825,.026,.023,'slate')
    for k in range(-2,3):
        x=430+k*3.044
        b(x,1113.822,3.915,.119,11.18,.08,DEEP)
        for j in range(7):
            y=1109.242+j*1.524;d=.109*(-1 if (k+j)%2 else 1)
            t((x,y,3.965),(x+d,y,3.733),.067,WHITE,8)
            t((x+d,y,3.729),(x+d*1.055,y,3.705),.059,LIGHT,8)
    for i in range(6):
        for j in range(5):
            x=422.71+i*2.905;y=1109.35+j*2.213
            t((x,y,3.97),(x,y,4.009),.115,LIGHT,10)
    for j,y in enumerate((1110.31,1113.51,1116.988)):
        b(430,y,3.881,15.878,.047,.054,RED)
        for i in range(7):
            x=430+(i-3)*2.20;level=3.142-.055*((i+j)%2)
            for s in (-.293,.293):b(x+s,y,level+.422,.012,.012,3.888-level-.411,'metal')
            b(x,y,level,.894,.028,.43,DEEP if (i+j)%2 else RED)
            for s in (-1,1):
                b(x,y+.018*s,level+.047,.812,.014,.022,AMBER)
                b(x,y+.018*s,level+.359,.812,.014,.018,WHITE)
    # Two white square columns interrupt the end of the outer gondolas.
    for x in (425.12,434.88):
        b(x,1111.59,.18,.581,.668,3.811,WHITE)
        b(x,1111.59,3.27,.601,.694,.551,RED)

    # The shop fascia wraps around the side visible from the campus. The
    # white name and smaller category descriptor use independent, scaled type.
    b(430,1119.81,3.00,16.625,.5,1.84,RED)
    b(430,1120.057,3.025,16.62,.057,.079,DEEP)
    b(430,1119.86,4.84,16.744,.635,.095,DEEP)
    b(430,1119.97,2.958,16.54,.23,.044,LIGHT)
    def badge(x,y,side=False):
        # White long-eared fascia mark as seen on the supplied corner view.
        def point(u,v,h):return (x+h,y-u,3.91+v) if side else (x+u,y+h,3.91+v)
        def disc(u,v,d,r,mat,n=16):
            t(point(u,v,d),point(u,v,d+.025),r,mat,n)
        for s in (-1,1):
            t(point(s*.187,.011,.032),point(s*.293,.593,.032),.152,LIGHT,12)
            disc(s*.293,.583,.002,.154,LIGHT)
            t(point(s*.211,.209,.144),point(s*.273,.546,.144),.046,DEEP,8)
        disc(0,-.127,.077,.512,LIGHT,32)
        for s in (-1,1):
            disc(s*.212,-.091,.133,.084,DARK)
            disc(s*.199,-.063,.16,.025,LIGHT,10)
            disc(s*.312,-.239,.136,.061,RED)
        disc(0,-.173,.136,.052,DARK)
        disc(0,-.29,.136,.073,RED)
    badge(425.78,1120.075)
    sign('好想来',429.79,1120.088,3.934,1.729,LIGHT)
    sign('品牌',433.66,1120.09,4.377,.813,LIGHT)
    sign('零食',433.66,1120.09,3.57,.813,LIGHT)
    # The narrow return sign points east, toward the guard booth.
    b(438.228,1116.73,3.005,.26,6.65,1.83,RED)
    badge(438.366,1119.015,True)
    sign('好想来',438.382,1116.046,3.946,1.547,LIGHT,'E')
    b(438.213,1113.818,.175,.115,11.807,2.85,'brick')
    b(438.244,1113.844,.163,.13,11.921,.79,'slate')
    for j in range(5):
        x=423.4+j*3.3
        t((x,1119.94,4.87),(x,1120.71,5.064),.032,'metal')
        b(x,1120.69,4.97,.371,.164,.139,DARK)
        b(x,1120.631,4.946,.336,.151,.031,LIGHT)
    for s in [-1,1]:
        b(430+s*8.078,1119.862,.151,.346,.362,2.848,'ivory')
    b(430,1119.94,2.52,2.943,.129,.44,RED)
    sign('来来来  好想来',430,1120.023,2.743,.263,WHITE)
    # Telescoping doors parked behind the sidelights. 2.94 m clear gap.
    for s in (-1,1):
        x=430+s*4.965
        b(430+s*8.065,1119.668,.18,.31,.42,2.82,RED)
        b(x,1119.625,.18,6.22,.162,.303,DEEP)
        b(x,1119.623,.483,6.22,.061,2.473,'shopglass')
        for i in range(5):
            b(430+s*(1.883+i*1.519),1119.65,.449,.062,.125,2.53,DARK)
        b(x,1119.697,1.26,6.23,.034,.084,RED)
        b(x,1119.701,2.409,6.23,.071,.05,DARK)
        b(430+s*1.55,1119.639,.18,.134,.242,2.82,DARK)
        b(430+s*2.29,1119.826,.253,1.484,.047,2.543,'shopglass')
        for z in (.18,1.269,2.793):
            b(430+s*2.29,1119.832,z,1.498,.1,.089,RED)
        b(430+s*1.566,1119.84,.18,.062,.088,2.661,'metal')
        t((430+s*1.699,1119.948,.98),(430+s*1.699,1119.948,1.74),.031,'metal')
        # Oversized sale cards behind the side windows. Only use category
        # artwork, not fictitious offers or actual purchase prices.
        x=430+s*6.46
        b(x,1119.726,.54,1.267,.078,1.715,RED)
        stamp(x,1119.769,.632,1.116,.91,AMBER)
        sign('新品' if s<0 else '人气',x,1119.8,1.92,.48)
        sign('尝鲜' if s<0 else '零食',x,1119.8,1.106,.523,DEEP)
    b(430,1119.624,2.805,3.42,.24,.196,DARK)
    b(430,1119.782,2.829,.28,.101,.116,'slate')
    b(430,1118.73,.18,2.94,1.69,.019,DEEP)
    sign('欢迎光临',430,1119.477,2.918,.172,WHITE,'N')
    # Continuous line of dark-skirted shelving and colour-blocked bays.
    def shelf(x,count,idx,title):
        length=5.49
        y=1113.53
        step=length/count
        b(x,y,.18,.86,length,.14,DARK)
        b(x,y,.32,.058,length,1.432,'rim')
        # Low open 4-tier end displays. The centre aisle remains clear.
        for s in (-1,1):
            ey=y+s*2.709
            b(x,ey,.32,.867,.055,1.394,PAPER)
            for row in range(4):
                zz=.323+row*.349
                b(x,ey+s*.195,zz,1.037,.367,.052,WHITE)
                b(x,ey+s*.374,zz,.997,.025,.071,DEEP)
                for j in range(5):
                    u=x+(j-2)*.186
                    c=PACKS[(row+idx*2+j//3)%len(PACKS)]
                    b(u,ey+s*.183,zz+.055,.17,.182,.257,c)
                    b(u,ey+s*.281,zz+.125,.136,.019,.073,PAPER)
            b(x,ey+s*.093,1.696,.986,.225,.069,WHITE)
        b(x,y+2.71,1.761,.924,.056,.306,RED)
        sign(title,x,y+2.756,1.914,.151)
        b(x,y,1.779,.928,length,.071,WHITE)
        # Top wire trays are divided by flavour with loose snack bags.
        for j in range(19):
            yy=y+(j-9)*.279
            for s in (-1,1):
                c=PACKS[(idx*3+j//4+(s>0))%len(PACKS)]
                b(x+s*.192,yy,1.851,.316,.244,.166+.037*(j%3),c)
        for s in (-1,1):b(x+s*.436,y,1.903,.022,length,.051,'metal')
        for j in range(5):
            z=.32+j*.36
            b(x,y,z,.898,length,.044,WHITE)
            for s,face in ((1,'E'),(-1,'W')):
                b(x+s*.442,y,z,.045,length,.064,RED)
                if j==4:continue
                for k in range(count):
                    # Each SKU has a different pack width, tint, flavour band
                    # and foil seal. A shared solid connects the two faces.
                    yy=y+(k-(count-1)*.5)*step
                    group=(idx*3+j*4+k//3)
                    c=PACKS[group%len(PACKS)]
                    w=step*.89
                    h=.233+.017*((j*7+idx*2+k//3)%4)
                    if s==1:
                        b(x,yy,z+.044,.717,w,h,c)
                    u=x+s*.361
                    mark=RED if c in (AMBER,WHITE) else WHITE
                    stamp(u,yy,z+.045+h*.56,w*.733,h*.157,mark,face,.012)
                    stamp(u,yy,z+.045+h*.22,w*.42,h*.239,PACKS[(group+4)%9],face,-.007)
                    stamp(u+s*.003,yy+w*.16,z+.045+h*.297,w*.193,h*.178,AMBER,face,.012)
                    stamp(u+s*.003,yy-w*.061,z+.045+h*.783,w*.462,.009,mark,face,-.008)
                    stamp(u,yy,z+.036+h,w,.009,PAPER,face)
                    if k%3==1:
                        stamp(x+s*.468,yy,z-.001,.183,.064,WHITE,face)
                        stamp(x+s*.469,yy,z+.014,.112,.032,DARK,face)
    for i,(x,title) in enumerate(((425.12,'糖果巧克力'),(428.2,'膨化零食'),(431.8,'饼干糕点'),(434.88,'坚果果干'))):
        shelf(x,22,i,title)

    # Backlit beverage fridges on the north wall. Their open fronts let
    # players see the colour-coded bottles from the shop entrance.
    def cooler(x):
        b(x,1108.469,.18,1.49,.871,.223,DARK)
        b(x,1108.079,.403,1.476,.085,2.061,'slate')
        for s in (-1,1):
            b(x+s*.711,1108.462,.399,.066,.855,2.051,DARK)
            b(x+s*.655,1108.796,.421,.022,.033,2.018,LIGHT)
        for j in range(5):
            z=.402+j*.392
            b(x,1108.465,z,1.39,.81,.044,WHITE)
            for k in range(7):
                u=x+(k-3)*.175
                c=(INDIGO,LIME,ORANGE,RED,TEAL)[(j+int(x)+k//4)%5]
                if j<2:
                    t((u,1108.676,z+.044),(u,1108.676,z+.282),.069,c,6)
                    t((u,1108.676,z+.282),(u,1108.676,z+.329),.037,WHITE,6)
                else:
                    b(u,1108.653,z+.044,.151,.169,.275,c)
                stamp(u,1108.748,z+.126,.113,.081,WHITE)
            b(x,1108.878,z,1.413,.04,.034,RED)
        b(x,1108.486,2.362,1.492,.845,.198,DARK)
    for i in range(5):cooler(430+(i-2)*1.485)
    b(430,1108.465,2.56,15.748,.862,.717,RED)
    for j in (-1,1):
        sign('好想来  品牌零食',430+j*5.51,1108.92,2.916,.341,WHITE)
        for k in (0,1):cooler(430+j*(4.454+k*1.485))
    sign('冰 镇 饮 料',430,1108.931,2.915,.50)
    # End-wall merchandising. These bays have solid backing for collision
    # and face labels only to minimise draw and navigation mesh cost.
    for s,face in ((1,'W'),(-1,'E')):
        x=430+s*7.51
        b(x,1113.656,.18,.921,9.069,2.235,'rim')
        for j in range(6):
            z=.26+j*.356
            b(x-s*.438,1113.656,z,.147,9.048,.064,RED)
            for k in range(30):
                yy=1113.656+(k-14.5)*.30
                stamp(x-s*.465,yy,z+.065,.277,.262,PACKS[(k//3+j+2)%9],face)
                stamp(x-s*.467,yy,z+.157,.173,.067,WHITE,face)
        b(x,1113.656,2.415,.968,9.12,.294,DARK)

    # Counter aligned with the open cross-aisle, screens face approaching
    # customers and the scanner and receipt roll sit just above the counter.
    b(434.9,1118.4,.18,3.54,1.023,.821,RED)
    b(434.9,1118.4,1.001,3.656,1.082,.076,PAPER)
    b(434.9,1118.4,.18,3.57,1.043,.124,DARK)
    sign('收银台',434.9,1117.871,.661,.402,WHITE,'N')
    for x in (433.99,435.73):
        b(x,1118.269,1.077,.355,.306,.048,DARK)
        b(x,1118.269,1.124,.09,.108,.231,'slate')
        b(x,1118.233,1.35,.568,.079,.364,DARK)
        b(x,1118.42,1.29,.431,.066,.19,DARK)
        b(x+.485,1118.149,1.34,.146,.154,.278,'slate')
        stamp(x,1118.191,1.38,.518,.303,TEAL,'N')
        for j in range(3):stamp(x,1118.19,1.461+j*.073,.334,.028,WHITE,'N')
        b(x+.45,1118.27,1.077,.249,.235,.182,DARK)
        b(x+.45,1118.27,1.259,.183,.064,.024,WHITE)
        b(x-.461,1118.066,1.077,.23,.228,.022,'slate')
    for i in (-1,1):b(434.9+i*1.112,1118.159,3.015,.028,.028,.947,DARK)
    b(434.9,1118.159,2.43,3.382,.992,.643,RED)
    b(434.9,1118.159,2.388,3.426,1.022,.073,LIGHT)
    sign('收 银 台',434.9,1117.638,2.726,.404,WHITE,'N')
    sign('收银台',434.9,1118.677,2.737,.39,WHITE,'S')

    # Reusable red baskets and a small promo island just west of the entrance.
    for i in range(6):
        b(427.584,1118.799,.183+i*.105,.617,.445,.117,WHITE)
        b(427.584,1118.799,.29+i*.105,.654,.473,.036,'stone')
    b(427.584,1118.799,.85,.52,.37,.013,DARK)
    for side in (-1,1):
        b(427.584+side*.241,1118.799,.86,.041,.421,.124,RED)
        for k in range(7):b(427.584+(k-3)*.077,1118.796+side*.229,.27,.026,.016,.562,'metal')
    b(425.151,1118.342,.18,2.19,.994,.50,DEEP)
    for s in (-1,1):b(425.151,1118.342+s*.459,.68,2.215,.078,.18,RED)
    for k in range(7):
        for j in range(3):
            b(425.151+(k-3)*.287,1118.342+(j-1)*.252,.68,.27,.23,.36,PACKS[(k+j)%7])

    a.flush()
    for obj in a.col.objects:
        obj.location.x -= 41.3
        obj.location.y += 19.
