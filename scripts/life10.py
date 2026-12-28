"""Southern dining halls, service building and the Xueyuan Rd retail frontage.

Plan coordinates use metres east and south. The dining programme follows the
campus brief. Two separate canteens, windows, layouts and prices are examples.
The 2025 logistics office notice confirms renovation of floors one and two.
"""
from math import cos, radians
from base import R, palette
palette['foodglaze']='78abb6'

BRONZE = '#815039'
IVORY = '#f2e6d1'
JADE = '#1c605c'
FRAME = '#33444a'
OAK = '#c48a56'
CREAM = '#edd4a8'
RUST = '#a53b28'
SILVER = '#ccd3ce'
SHADOW = '#695f53'


def label(a, body, x, y, z, size, color='pearl', face='S'):
    # Printed faces sit just above opaque light boxes. Flat, low-resolution
    # outlines cost considerably less than extruded calligraphy at this scale.
    a.text(body, x, y, z, size, color, face)
    font = a.col.objects[-1].data
    font.resolution_u = 1
    font.extrude = 0


def roof(a, x, y, w, d, h):
    b = a.box
    b(x, y, h, w+.82, d+.82, .23, 'ivory')
    b(x, y, h+.23, w-.27, d-.27, .06, 'roof')
    for s in (-1, 1):
        b(x+s*(w*.5-.1), y, h+.23, .2, d, .68, 'rim')
        b(x, y+s*(d*.5-.1), h+.23, w, .2, .68, 'rim')
        b(x+s*w*.34, y-1, h+.28, 4.8, 5.8, 2.1, 'stone')
        b(x+s*w*.34, y-1, h+2.38, 5.2, 6.2, .23, 'ivory')
    # Kitchen exhaust plenum with rain hoods and condenser units.
    v = y-d*.5+3
    b(x, v, h+.3, .63*w, 1.25, .9, 'metal')
    for i in (-2, -1, 0, 1, 2):
        u = x+i*.14*w
        a.tube((u,v,h+1.19),(u,v,h+2.14),.54,'metal',8)
        b(u, v, h+2.14, 1.37, 1.37, .1, 'slate')
        b(u, v+2.7, h+.3, 2.65, 1.52, 1.07, SILVER)
        for s in (-1, 1):
            a.tube((u+s*.64,v+2.7,h+1.36),(u+s*.64,v+2.7,h+1.41),.5,FRAME,8)


def entry(a, x, front, name, accent):
    b = a.box
    # Three shallow risers, flush landing and a clear 4.1 m opening.
    for j in range(3):
        y = front+4.89-j*.44
        b(x,y,.076,13.2,.45,.145*(j+1),'granite')
        b(x,y+.17,.076+.145*(j+1),13.14,.053,.006,SHADOW)
    b(x,front+1.9,.076,13.2,3.805,.435,'granite')
    b(x,front+1.85,4.42,15.42,4.86,.344,accent)
    b(x,front+1.9,4.75,15.67,4.96,.12,'metal')
    b(x,front+4.18,4.71,13.02,.29,1.34,accent)
    label(a,name,x,front+4.34,5.39,.95,'lamp')
    for s in (-1,1):
        b(x+s*6.01,front+3.3,.51,.43,.43,3.93,'tile')
        b(x+s*6.01,front+3.3,.51,.52,.52,.56,FRAME)
        b(x+s*3.44,front+1.9,4.38,5.8,.13,.05,'lamp')
        b(x+s*2.16,front,.51,.135,.422,3.64,FRAME)
        # Open glass door leaves stowed against the entry reveal.
        b(x+s*2.17,front+.82,.56,.08,1.58,2.8,'foodglaze')
        b(x+s*2.17,front+1.6,.55,.105,.095,2.87,FRAME)
        b(x+s*2.069,front+1.32,1.51,.037,.053,.67,'metal')
        b(x+s*3.11,front,.51,1.78,.15,3.54,'foodglaze')
    b(x,front,3.41,8,.22,.77,'dark')
    b(x,front,3.38,8,.316,.08,FRAME)
    b(x,front,4.14,8,.386,.94,'brick')
    b(x,front+5.56,.066,13.16,.22,.019,'slate')
    for j in range(-13,14):
        b(x+j*.473,front+5.56,.085,.035,.216,.009,'metal')


def shell(a, x, y, w, d, name, accent):
    b = a.box
    west, north, front = x-w/2, y-d/2, y+d/2
    b(x,y,.015,w+4.4,d+4.4,.06,'walk')
    b(x,front+4.52,.02,23.6,9.18,.058,'walk')
    b(x,y,.08,w,d,.431,'#dcd5c6')
    b(x,y,5.04,w,d,.34,'ivory')
    b(x,y,5.38,w,d,7.72,'brick')
    b(x,north+.1,.51,w,.24,4.54,'tile')
    roof(a,x,y,w,d,13.1)
    for s in (-1,1):
        # Glass curtain walls flanking the recessed entry.
        cx = x+s*(w*.25+2)
        run = w*.5-4
        b(cx,front,.51,run,.25,.56,'stone')
        b(cx,front,1.07,run,.1,3.39,'foodglaze')
        b(cx,front,4.46,run,.25,.58,'brick')
        b(cx,front,3.48,run,.24,.096,FRAME)
        b(cx,front,.982,run,.47,.109,'tile')
        for k in range(17):
            px = x+s*(4+run*k/16)
            b(px,front,1.044,.085,.249,3.435,FRAME)
            if k%4==0:
                b(px,front,.17,.361,.585,13.03,'rim')
        # Tall side windows and wide continuous upper ribbons.
        wx = x+s*(w*.5-.07)
        b(wx,y,.48,.24,d,.68,'stone')
        b(wx,y,1.16,.13,d,3.51,'foodglaze')
        b(wx,y,4.67,.24,d,.377,'brick')
        b(wx,y,3.51,.28,d,.087,FRAME)
        b(wx,y,.086,.49,d,.263,'slate')
        for j in range(9):
            b(wx,north+j*d/8,.5,.392,.211,12.59,'rim')
        for f in (0,1):
            z=6.14+f*3.85
            b(wx+s*.095,y,z,.16,d-.72,2.42,'pane')
            b(wx+s*.105,y,z-.16,.36,d-.45,.16,'tile')
            b(x,y+s*d/2,z,w-1,.21,2.44,'glass')
            b(x,y+s*(d/2+.097),z+1.78,w-1,.089,.081,FRAME)
            b(x,y+s*(d/2+.08),z-.17,w-.71,.37,.173,'ivory')
            for k in range(33):
                b(west+.51+k*(w-1)/32,y+s*(d/2+.088),z,.117,.144,2.45,'rim')
        for k in range(4):
            ax = x+s*(10.5+k*5.74)
            b(ax,front+.23,5.44,1.04,.51,.61,SILVER)
            b(ax,front+.491,5.51,.9,.026,.47,FRAME)
            b(ax,front+.528,5.727,.91,.021,.038,'metal')
        for t in (-1,1):
            b(x+s*(w/2-.79),y+t*(d/2-.62),.15,1.55,1.6,13.09,'brick')
    # Central vertical glazing and stone fins above the entrance canopy.
    b(x,front+.213,5.12,13.03,.343,7.97,'blueglass')
    for i in range(-5,6):
        b(x+i*1.268,front+.47,5.24,.128,.357,7.96,'ivory')
    for z in (7.54,9.24,11.31):
        b(x,front+.438,z,12.8,.112,.089,'metal')
    entry(a,x,front,name,accent)


def service_counter(a, x, y, i, title, shade):
    """One 5.8 m stall including a pass, hot trays, terminal and price strip."""
    b = a.box
    b(x,y-.09,.52,5.78,.18,4.23,'#c6baa5')
    b(x,y+.016,1.46,5.17,.085,1.27,FRAME)
    b(x,y+.44,.51,5.67,.86,.89,shade)
    b(x,y+.44,1.4,5.74,1.01,.097,SILVER)
    b(x,y+.45,.51,5.72,.94,.137,FRAME)
    b(x,y+.28,2.57,5.7,.59,.184,BRONZE)
    b(x,y+.42,2.735,5.63,.44,1.068,shade)
    b(x,y+.66,2.779,5.46,.05,.953,'lamp')
    label(a,title,x,y+.697,3.265,.439,shade)
    b(x,y+.29,3.81,5.8,.82,.19,BRONZE)
    b(x,y+.58,2.54,5.47,.062,.055,'lamp')
    b(x-2.89,y+.2,.518,.225,.92,3.63,'stone')
    for n in range(4):
        u=x-1.67+n*.89
        b(u,y+.415,1.497,.793,.512,.071,'metal')
        b(u,y+.414,1.568,.719,.438,.043,('#be5636','#718b3d','#edb64a','#eee0c4')[(n+i)%4])
    b(x+2.071,y+.729,1.49,.23,.208,.321,FRAME)
    b(x+2.071,y+.749,1.762,.409,.166,.356,'slate')
    b(x+2.071,y+.84,1.834,.322,.029,.194,'#76d8ce')
    b(x+2.072,y+.875,1.627,.445,.198,.084,'metal')
    b(x+2.072,y+.88,1.711,.218,.135,.011,'#354952')


def bench(a, x, y, accent):
    # A linked four-person unit. Two wide seats share one steel cantilever.
    b = a.box
    b(x,y,1.247,1.711,.751,.062,CREAM)
    b(x,y,.522,.163,.584,.725,FRAME)
    b(x,y,.588,.166,1.634,.103,FRAME)
    for s in (-1,1):
        v=y+s*.74
        b(x,v,.592,.12,.148,.338,'metal')
        b(x,v,.914,1.672,.37,.085,accent)
        b(x,v+s*.177,.98,1.67,.061,.338,accent)


def utilities(a,x,y,accent):
    b=a.box
    # Trays roll into three return hatches. The sinks face the dining room.
    b(x,y,.51,4.4,1.05,2.8,'stone')
    b(x,y+.57,1.39,4.09,.172,1.02,FRAME)
    b(x,y+.72,1.279,4.47,.552,.129,SILVER)
    b(x,y+.555,2.495,4.42,.11,.722,accent)
    label(a,'餐盘回收',x,y+.62,2.85,.445)
    for k in (-1,1):
        b(x+.705*k,y+.676,1.398,.11,.132,1.04,'metal')
    x+=6.3
    b(x,y,.51,4.43,.93,.809,SILVER)
    b(x,y-.37,1.32,4.43,.138,1.73,'tile')
    b(x,y-.288,1.87,4.33,.037,1.063,'pane')
    for k in (-1,0,1):
        u=x+1.376*k
        b(u,y+.06,1.319,1.067,.596,.035,'pearl')
        b(u,y+.06,1.352,.933,.502,.015,'slate')
        b(u,y-.23,1.32,.065,.064,.379,'metal')
        b(u,y-.084,1.66,.065,.359,.062,'metal')
        b(u,y+.067,1.575,.065,.058,.108,'metal')


def dining(a, x, y, w, d, second):
    name = '第二食堂' if second else '第一食堂'
    pid = 's_dining2' if second else 's_lifeservice'
    front = y+d/2
    accent = RUST if second else JADE
    a.group(pid,'南区'+name,x,y,15,'生活',
            '从南侧台阶进入首层。窗口沿北墙排布，两侧设用餐区，西边有回收口和洗手区，东侧楼梯可达二楼和三楼。名称分配、价格和布局为场景设计。',
            [x+10,front+26,6.7,x,front,4.61])
    shell(a,x,y,w,d,name,accent)
    b = a.box
    # Clear centre aisle from the door to the counter. Front wall and roof
    # remain visible from outside when the interior group is culled.
    a.group(pid+'_inside',name+'一层')
    z = y-d/2+3.7
    dishes = (('砂锅面  8元','大盘鸡  12元','自选菜  6元','石锅饭  9元'),
              ('水饺  8元','牛肉面  10元','鱼粉  9元','麻辣香锅  12元'))[int(second)]
    for i in range(8):
        u = x+5.8*(i-3.5)
        service_counter(a,u,z,i,dishes[i%4],(accent,BRONZE,JADE,RUST)[i%4])
    b(x+23.2,z+.2,.518,.225,.92,3.63,'stone')
    b(x,z-.8,4.01,w-.25,3.34,1.03,'ivory')
    utilities(a,x-27.56,y+2.28,accent)
    b(x-24.36,y+1.69,.515,10.72,.15,2.918,'tile')
    # Tile joints, wood-slat ceilings, exposed beams and linear luminaires.
    for i in range(-9,10):
        b(x+3.15*i,y,.511,.019,d-.27,.004,'#a59f94')
    for i in range(1,int(d/3)):
        b(x,y-d/2+i*3,.511,w-.47,.019,.004,'#a59f94')
    from real13 import garden_room,table
    if not second:garden_room(a)
    rows=3 if second else 5
    for i in range(-3,4):
        u=x+7.8*i
        b(u,y,4.673,.41,d-.35,.375,'tile')
        for s in (-1,1):
            b(u+s*1.14,y,4.838,.187,d-1,.218,OAK)
        for j in range(rows):
            v = z+4.27+j*(2.82 if second else 4.14)
            b(u,v,4.597,.185,2.17,.08,'lamp')
    for i in (-2,-1,1,2):
        for k in ((-.115,) if second else (-.174,.263)):
            u,v=x+i*7.8,y+d*k
            if not second and i==-1:u=458.98
            b(u,v,.51,.61,.61,4.24,'tile')
            b(u,v,.51,.704,.704,1.176,accent)
            b(u,v,1.686,.768,.768,.076,OAK)
    for i in (-1,1):
        for k in range(6):
            u=x+i*((3.26,5.97,10.02,13.60,17.55,21.28)[k])
            if i<0 and k==5:continue
            for j in range(rows):
                v=z+5.16+j*(3.15 if second else 3.91)
                if second:bench(a,u,v,('#99704b',accent,'#cf8a40')[(k+j)%3])
                elif i>0 or k==4 or j==0:
                    table(a,u,v,.525,('mint13','office13','teal13')[(k+j)%3])
    for s in (-1,1):
        b(x+s*1.56,y,.515,.069,d-.16,.007,'#a5885b')


def vending(a, x, y):
    b = a.box
    b(x,y,.125,1.45,.877,2.16,FRAME)
    b(x-.159,y+.46,.61,.945,.075,1.478,'#263c44')
    for j in range(4):
        z=.739+j*.305
        b(x-.15,y+.513,z-.059,.974,.067,.046,'lamp')
        for k in range(5):
            b(x-.501+k*.173,y+.548,z,.11,.092,.221,(RUST,'#efb952',JADE,IVORY)[(k+j)%4])
    b(x+.479,y+.463,1.206,.287,.05,.437,'#80c7cd')
    b(x-.159,y+.453,.279,.906,.09,.237,'#142324')


def services(a):
    a.group('s_service10','生活服务综合楼',305,1041,12,'生活',
            '沿东侧步道可达校园超市、快递驿站与售货机。入口位置与商业陈设为示意。',
            [333,1045,4.7,324,1041,2.8])
    b=a.box
    b(305,1041,.06,40,66,9.14,'brick')
    b(305,1041,.086,40.32,66.33,.57,'slate')
    b(328.21,1041,.025,6.93,66,.1,'walk')
    roof(a,305,1041,40,66,9.2)
    for s in (-1,1):
        for i in (0,1):
            h=1.1+4.59*i
            b(305,1041+s*33,h,38,.19,2.68,'pane')
            b(305,1041+s*33,h-.11,38.48,.428,.169,'rim')
            for j in range(-9,10):
                b(305+j*2.01,1041+s*33.09,h,.149,.15,2.69,'tile')
            b(305+s*20,1041,h,.226,64,2.88,'glass')
            b(305+s*20.1,1041,h-.077,.33,64,.13,'tile')
            for j in range(-15,16):
                b(305+s*20.12,1041+j*2.095,h,.116,.149,2.93,'rim')
    for v,title,c in ((1025,'校园超市',JADE),(1057,'快递驿站','#285780')):
        b(325.37,v,3.43,.56,22,1.366,c)
        b(326.21,v,4.77,3.019,22.51,.198,'ivory')
        label(a,title,325.69,v,4.11,.92,'lamp','E')
        b(325.25,v,.15,.285,4.23,3.28,'dark')
        for s in (-1,1):
            b(325.42,v+s*2.08,.15,.17,.108,3.28,SILVER)
            b(325.49,v+s*.2,.94,.12,.079,1.06,'metal')
    for i in range(2):
        vending(a,326.09,1036.62+i*1.39)
    b(325.31,1042.4,3.28,.41,6.87,.97,JADE)
    label(a,'校医务室',325.55,1042.4,3.76,.66,'lamp','E')
    for bay in (1051,1063):
        b(325.78,bay,.126,.739,6.21,2.312,FRAME)
        for i in range(10):
            for j in range(5):
                b(326.186,bay+(i-4.5)*.608,.213+j*.423,.08,.583,.394,
                  ('#e4e4d9','#eaae53','#76a9b5')[0 if j!=3 else (1 if i<5 else 2)])
        b(326.25,bay,1.171,.137,.919,.809,FRAME)
        b(326.332,bay,1.29,.036,.705,.548,'#79c3c8')


def mixue(a):
    # WGS84 node/9650894563 is inside the easternmost street block.
    # Project its longitude to the south-facing retail bays of south08.py.
    from survey11 import plan
    (x,y),=plan('s',9650894563)
    a.group('s_mixue10','蜜雪冰城 · 南校区店',x,y,5,'生活',
            '学苑路东侧商业带。按开放街图店址在该楼沿街面放置门头，进店后左侧点单，右侧取茶。室内外陈设为推定。',
            [x+4.45,1111.25,2.42,x,1101,2.65])
    b=a.box
    red='#d61528'
    # Two existing 7.5 m bays. Fascia stands proud of the original cornice.
    b(607,1101.408,2.93,14.91,.586,1.487,red)
    b(607,1101.429,4.416,14.98,.667,.11,'ivory')
    b(607,1101.54,2.868,14.94,.398,.079,'lamp')
    label(a,'蜜雪冰城',x,1101.716,3.669,1.197,'pearl')
    label(a,'MIXUE',x+4.79,1101.718,3.652,.654,'pearl')
    for side in (-1,1):
        u=607+side*3.73
        b(u,1101.226,.186,7.29,.297,2.688,'dark')
        b(u,1101.405,.154,7.29,.326,.726,red)
        b(u,1101.449,.886,7.2,.361,.071,'ivory')
        for i in range(-2,3):
            b(u+i*1.423,1101.44,.859,.078,.144,2.014,SILVER)
        for i in (-1,0,1):
            v=u+i*1.587
            b(v,1101.409,2.132,1.47,.089,.535,'lamp')
            for k in (-1,0,1):
                b(v+k*.387,1101.475,2.217,.209,.088,.341,(JADE,'#eeab38',red)[k+1])
            b(v,1101.447,1.048,.218,.19,.371,'ivory')
            b(v,1101.447,1.412,.273,.21,.066,red)
        b(607+side*7.397,1101.34,.129,.176,.434,2.814,red)
    b(607,1101.54,.172,2.124,.18,2.691,'glass')
    for s in (-1,1):
        b(607+s*1.059,1101.628,.172,.071,.123,2.692,red)
        b(607+s*.164,1101.691,.881,.038,.103,.649,SILVER)
    b(607,1101.651,.169,.065,.112,2.703,SILVER)
    b(607,1101.731,.133,3.4,.944,.065,'granite')


def life(a):
    # Preserve the random stream consumed by three previous Model.block calls
    # so the existing car park, trees, and unrelated campus details stay put.
    for width, depth, levels in ((65,21,3),(64,32,3),(40,66,2)):
        count = 2*levels*sum(round((v-1.8)/3.5) for v in (width,depth))-2
        R.choices(range(3),k=count)
    dining(a,461,964,64,32,False)
    dining(a,456,1028,65,21,True)
    services(a)
    mixue(a)
    a.box(458.5,1001.5,.014,5,32.5,.035,'walk')
    a.box(461,991.65,.014,5,14,.036,'walk')
    a.box(455,998.37,.018,78,4.1,.035,'walk')
    a.box(456,1057.7,.013,5.65,27.4,.029,'walk')
    a.box(456,1070.27,.012,76,4.6,.027,'walk')
