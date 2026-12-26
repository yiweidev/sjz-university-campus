"""South gate grocery stop. The owner's nearby-store identification and
street context inform its location. The frontage and stock layout are inferred
from chain photography, not a surveyed floor plan of this branch.

Plan metres east / south. Entry centre (430,1119.8); cashier faces north.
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
    a.group('s_shop','好想来 · 南门店',430,1119.8,5.35,'生活',
            '从南门出来左转，沿学苑路北侧找红色招牌。店铺位置、外观和货架按街区与品牌资料示意。',
            [418,1138,5.95,430,1117,2.35])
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
    # Light troughs, overhead service rails and flush diffusers.
    for k in range(-3,4):
        x=430+k*2.23
        b(x,1113.82,3.907,.344,10.78,.084,'metal')
        for j in range(4):
            b(x,1109.97+2.57*j,3.884,.303,2.45,.026,LIGHT)
    for j in range(4):
        b(430,1109.18+j*2.96,3.865,15.97,.055,.039,DARK)

    # The shop fascia wraps around the side visible from the campus. The
    # white name and smaller category descriptor use independent, scaled type.
    b(430,1119.81,3.00,16.625,.5,1.84,RED)
    b(430,1120.057,3.025,16.62,.057,.079,DEEP)
    b(430,1119.86,4.84,16.744,.635,.095,DEEP)
    b(430,1119.97,2.958,16.54,.23,.044,LIGHT)
    sign('好想来',428.16,1120.088,3.956,1.56,LIGHT)
    b(430.99,1120.082,3.366,.044,.024,1.07,WHITE)
    sign('品牌零食',433.51,1120.09,3.937,1.008,LIGHT)
    b(421.773,1114.41,3.001,.238,11.11,1.54,RED)
    sign('好想来',421.626,1116.44,3.791,1.261,WHITE,'W')
    # Side-facing, inset advertising panels are visible from the south gate.
    b(421.757,1114.17,.18,.113,11.52,.34,DEEP)
    for i,(heading,colour) in enumerate((('冰 饮',TEAL),('饼 干',ORANGE),('薯 片',LIME))):
        yy=1110.56+3.446*i
        b(421.741,yy,.683,.139,3.065,2.008,DARK)
        b(421.647,yy,2.692,.383,3.203,.082,RED)
        stamp(421.659,yy,.762,2.924,1.853,PAPER,'W')
        stamp(421.65,yy-.751,.762,1.414,1.853,RED,'W')
        sign(heading,421.628,yy-.75,1.701,.452,WHITE,'W')
        for j in (-1,0,1):
            v=yy+.69+.40*j
            h=1.225-abs(j)*.241
            stamp(421.633,v,.996,.359,h,colour,'W')
            stamp(421.63,v,1.316,.22,.281,WHITE,'W',.041*j)
            stamp(421.63,v,.908+h,.279,.031,AMBER,'W')
        b(421.566,yy,2.659,.109,2.832,.04,LIGHT)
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
        for s in (-1,1):
            b(x,y+s*2.724,.32,.867,.055,1.482,PAPER)
            b(x,y+s*2.755,1.29,.88,.047,.49,RED)
        sign('%02d'%(idx+1),x,y+2.795,1.545,.382)
        for j in range(3):
            b(x,y+(j-1)*1.73,1.792,.029,.029,.763,DARK)
        b(x,y,2.515,.061,3.52,.522,RED)
        for s,face in ((1,'E'),(-1,'W')):
            sign(title,x+s*.048,y,2.786,.362,WHITE,face)
        # Suspended signs can be read straight down the entry aisle.
        b(x,1115.91,2.33,1.59,.064,.53,RED)
        for s in (-1,1):b(x+.645*s,1115.91,2.86,.018,.018,1.112,DARK)
        sign(title,x,1115.954,2.6,.31)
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
    b(430,1108.465,2.56,7.425,.862,.667,RED)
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
        stamp(x,1118.191,1.38,.518,.303,TEAL,'N')
        for j in range(3):stamp(x,1118.19,1.461+j*.073,.334,.028,WHITE,'N')
        b(x+.45,1118.27,1.077,.249,.235,.182,DARK)
        b(x+.45,1118.27,1.259,.183,.064,.024,WHITE)
        b(x-.461,1118.066,1.077,.23,.228,.022,'slate')
    for i in (-1,1):b(434.9+i*1.112,1118.159,3.015,.028,.028,.947,DARK)
    b(434.9,1118.159,2.45,2.78,.088,.565,RED)
    sign('收 银 台',434.9,1118.096,2.726,.404,WHITE,'N')

    # Reusable red baskets and a small promo island just west of the entrance.
    for i in range(6):
        b(427.584,1118.799,.183+i*.105,.617,.445,.117,RED)
        b(427.584,1118.799,.29+i*.105,.654,.473,.036,DEEP)
    b(427.584,1118.799,.85,.52,.37,.013,DARK)
    b(425.151,1118.342,.18,2.19,.994,.50,DEEP)
    for s in (-1,1):b(425.151,1118.342+s*.459,.68,2.215,.078,.18,RED)
    for k in range(7):
        for j in range(3):
            b(425.151+(k-3)*.287,1118.342+(j-1)*.252,.68,.27,.23,.36,PACKS[(k+j)%7])
