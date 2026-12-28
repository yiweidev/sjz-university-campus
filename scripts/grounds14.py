"""Courts and approach aprons. Extents are a visual interpretation of the
bundled overhead images, not parcel boundaries or measured accessible routes."""
from math import cos,sin,atan2,pi
from base import palette,R
from open14 import EXTRA
from north10 import label
from sport import Frame, _fence

palette.update(skyVault14='123362',star14='accff8',displayGlass14='abdaed',apron14='c1bcb1',bond14='ad9080',joint14='8e8b85',drain14='485156',
               curb14='d6d4ca',kerb14='79786f',pit14='544f3e',belt14='577444',
               hedge14='6f894b',asphalt14='888783',net14='36665b',bronze='956949',marker14='e8dfba')
def apron(a,x,y,w,d,z,m='apron14',edge=5):
    b=a.box
    for s in (-1,1):
        for vertical in (False,True):
            n=(d+edge*2) if vertical else w
            half=(w if vertical else d)*.5
            def strip(offset,u,t,L,base,h,mat):
                if vertical:b(x+s*(half+offset),y+u,base,t,L,h,mat)
                else:b(x+u,y+s*(half+offset),base,L,t,h,mat)
            strip(edge*.5,0,edge,n,.006,z-.006,m)
            strip(.055,0,.13,n,z,.256,'kerb14')
            strip(.56,0,.89,n,z,.022,'curb14')
            strip(.97,0,.104,n,z+.022,.008,'joint14')
            strip(edge-.11,0,.21,n,z,.051,'curb14')
            for v in (-n*.29,n*.29):
                strip(edge-.52,v,.329,1.17,z+.003,.009,'drain14')
                for j in range(7):strip(edge-.52,v+(j-3)*.146,.348,.037,z+.013,.006,'joint14')

def garden(a,x,y,n,dx=1):
    b=a.box
    for i in range(n):
        xx=x+dx*8.17*i;yy=y+(1-dx)*8.17*i
        b(xx,yy,.033,2.317,2.317,.176,'curb14')
        b(xx,yy,.209,2.059,2.059,.034,'pit14')
        a.tree(xx,yy,7.1+i%3,'plane',.231)
        if i==n-1:break
        v=xx+dx*4.13;u=yy+(1-dx)*4.13
        b(v,u,.058,1.83+3.36*dx,5.19-3.36*dx,.183,'curb14')
        b(v,u,.24,1.56+3.51*dx,5.07-3.51*dx,.45,'belt14')
        b(v,u,.68,1.31+3.59*dx,4.9-3.59*dx,.128,'hedge14')
        b(v+.95*(1-dx),u+.95*dx,.124,.139,.139,.658,'drain14')
        b(v+.95*(1-dx),u+.95*dx,.782,.177,.177,.216,'lamp')
        b(v+.95*(1-dx),u+.95*dx,.998,.232,.232,.053,'metal')

def place(a,x,y,title,sub,other):
    b=a.box
    # Direction blades above a backlit notice case. Lettering flattened
    # once in export; one low-cost bilingual sign per precinct.
    b(x,y,.082,.164,.16,3.86,'metal')
    for i,(t,e) in enumerate([(title,sub),(other,'CAMPUS')]):
        z=3.31-i*.567
        b(x,y,z,3.661,.127,.517,'signblue' if not i else 'bronze')
        label(a,('‹  ' if i else '')+t+'   '+e+('  ›' if not i else ''),x,y+.069,z+.266,.199,'ivory','S')
    for s in (-1,1):b(x+3.51+s*1.67,y,.113,.117,.172,2.28,'metal')
    b(x+3.51,y,1.021,3.54,.191,1.211,'bronze')
    b(x+3.51,y,2.236,3.82,.48,.105,'metal')
    for j in range(4):
        u=x+2.296+j*.811
        b(u,y+.104,1.098,.753,.021,1.027,'ivory')
        b(u,y+.125,1.969,.612,.012,.098,'signblue' if j%2 else 'red')
        for k in range(4):b(u,y+.121,1.214+k*.151,.59-.053*(k%2),.012,.056,'joint14')
    b(x-3.1,y,.105,.146,.146,7.31,'metal')
    for s in (-1,1):
        a.tube((x-3.1,y,6.81),(x-3.1+s*1.223,y,7.65),.061,'metal',6)
        b(x-3.1+s*1.22,y,7.608,.71,.32,.149,'lamp')

def bikes(a,x,y):
    b=a.box
    b(x,y,.061,16.26,3.74,.071,'asphalt14')
    for s in (-1,1):b(x,y+s*1.681,.133,15.4,.069,.009,'marker14')
    for j in range(13):
        u=x+(j-6)*1.26
        b(u,y,.133,.064,3.381,.009,'marker14')
        if j in (0,3,7,8,12):continue
        u+=.63
        for v in (-.59,.59):
            a.tube((u-.079,y+v,.438),(u+.079,y+v,.438),.29,'drain14',10)
            a.tube((u-.089,y+v,.438),(u+.089,y+v,.438),.184,'metal',8)
        b(u,y,.572,.401,1.161,.231,('signblue','red','ivory')[j%3])
        b(u,y+.263,.796,.381,.739,.131,'drain14')
        a.tube((u,y-.596,.414),(u,y-.437,1.189),.058,'metal',6)
        b(u,y-.434,1.17,.738,.079,.063,'drain14')

def gate(a,x,y,dx,dy,width,east=False):
    f=Frame(a,x,y,atan2(dy,dx))
    b=f.box
    # The central passage is clear. Pair an upright striped arm and ANPR
    # display with the narrower pedestrian leaves and painted cycle lane.
    side=1 if not east else -1
    v=side*(width-1.01 if width<8 else 4.28)
    if not east:
        for j in range(3 if width>7 else 2):
            t=v+side*1.39*j
            if abs(t)>=width-.29 and width<8:t-=side*2.84
            b(.09,t,.132,1.467,.25,.954,'metal')
            b(.09,t,1.086,1.52,.29,.079,'drain14')
            b(.55,t,1.173,.195,.137,.042,'#54e7ad')
            b(.317,t,1.171,.112,.129,.379,'metal')
            b(.381,t,1.332,.109,.194,.264,'drain14')
            b(.446,t,1.36,.022,.13,.18,'#73c2bc')
        b(.14,-2.32,.122,.429,.471,1.19,'#db9a31')
        f.tube((.14,-2.32,1.27),(.14,-1.13,4.25),.068,'ivory')
        for j in range(4):
            f.tube((.14,-2.31+j*.292,1.29+j*.732),(.14,-2.16+j*.292,1.67+j*.732),.073,'red')
    t=15.72 if east else -2.49
    b(1.38,t,.124,.139,.139,1.997,'metal')
    b(1.41,t,1.48,.191,.611,.447,'drain14')
    b(1.518,t,1.547,.03,.507,.149,'#7acc92')
    b(1.498,t,2.076,.391,.287,.19,'ivory')
    f.tube((1.684,t,2.164),(1.761,t,2.164),.08,'drain14')
    for u in (-1,1):
        b(-1.51,(width-1.45 if width>7 else 1.6)+u*.853,.154,6.6,.087,.011,'marker14')
    for i in range(3):
        b(-3.46+i*.29,width-1.45 if width>7 else 1.6,.157,.11,.475,.012,'marker14')
    for s in (-1,1):
        v=s*(width+.8)
        b(0,v,.15,.52,1.09,2.513,'kerb14')
        b(0,v,2.663,.731,1.243,.167,'lamp')
        b(.267,v,1.258,.052,.832,.829,'ivory')
        f.tube((.301,v,1.665),(.342,v,1.665),.338,'signblue',16)
        f.tube((.344,v,1.665),(.359,v,1.665),.258,'ivory',16)
        for j in (-1,0,1):b(.365,v+.128*j,1.551,.033,.052,.231+.098*(not j),'signblue')

def access(a,w):
    # Use the actual entry basis. Never reorient a roof to fit a ramp.
    q=w.door;B=w.levels[0]
    x,y=w.pos(q,0);X,Y=w.pos(q,-1)
    f=Frame(a,x,y,atan2(Y-y,X-x));b=f.box
    if w.key=='admin':
        # Parallel ramp at the west end of the entrance platform.
        pts=[a.point(x+u,y+v,z) for u,v,z in [(-9,3.87,.627),(-7.25,3.87,.627),(-7.25,10.92,.137),(-9,10.92,.137)]]
        a.put(pts,[(0,1,2,3),(0,3,2,1)],'curb14')
        for u in (-9,-7.25):
            a.tube((x+u,y+3.87,1.48),(x+u,y+10.92,.98),.042,'metal',6)
            for i in range(3):b(3.87+i*3.525,-u,.16,.063,.063,1.348-i*.25,'metal')
        return
    if w.key=='tea':return
    b(2.19,0,.012,1.63,3.45,max(.029,B-.066),'apron14')
    b(3.34,0,.017,.761,3.77,max(.024,B-.104),'curb14')
    for u in (1.66,1.96):b(u,0,B-.047,.078,3.39,.008,'marker14')
    # Low side threshold ramp with a continuous landing.
    a.put([a.point(*f.pt(u,v),z) for u,v,z in ((1.36,1.62,B),(1.36,3.16,B),(4.95,3.16,.109),(4.95,1.62,.109))],
          [(0,1,2,3),(3,2,1,0)],'joint14')
    b(1.622,-1.81,.111,.156,.133,.985,'metal')
    b(1.622,-1.81,1.1,.19,.176,.181,'lamp')

def landscape(a):
    state=R.getstate()
    a.group(a.code+'_apron14','场地 · 散水与铺装')
    b=a.box
    if not a.n:
        specs=[(620,631,54,63,.093),(656.11,639.12,16.53,86.05,.097),
               (620,514,53,58,.101),(630,282,64,63,.132),(480,164,151,61,.094)]
        plazas=[(630,683.2,92,38,.083),(583.5,569,19,211,.086),(671.7,575,15,244,.091),
                (631,577,79,42,.077),(627,315,92,21,.127),(480,203,154,16,.083),
                (657,703.7,111,8,.079),(618,457,76,8,.091)]
        gardens=[(593,676.3,6,1),(601,693.6,6,1),(669.8,611,7,0),(588,491,3,0),
                 (588,524,3,0),(603,321,4,1),(425,207,6,1),(494,207,6,1)]
        signs=[(635,678,'体育馆','GYM','生活区'),(595,554,'活动中心','HALL','运动场'),(618,318,'行政楼','ADMIN','东门'),(462,201,'实训楼','LAB','图书馆')]
        parking=[(604,686.8),(607,550),(640,322.1),(438,200)]
        gates=[(692,377,1,0,17.84,True),(350,74.33,0,-1,11.65),(708.35,917,1,0,10.5)]
        roads=[(679.4,607,6.9,182),(632,700.29,92,5.23),(587,288,5.72,74)]
    else:
        specs=[(362,260,42,26,.103),(376,355,52,33,.114),(371.48,302.87,25.91,54.91,.101),
               (138,262,44,40.2,.099),(287,258,39,40.2,.111),(386,443,49,25,.128),
               (255.7,424,54.8,17,.106),(313.1,422.5,54.8,17,.107)]
        plazas=[(368,307,68,141,.082),(280,439,152,12,.091),(387,425,57,15,.103),
                (138,286,59,12,.094),(286,283,53,12,.091),(182,460,167,11,.081),
                (233,493,233,7,.083),(367,473,100,11,.085)]
        gardens=[(354,274,4,0),(391,284,3,0),(118,289,3,1),(269,287,2,1),(395,423,3,1),(269,439,4,1),(361,465,4,1)]
        from north import NORTH_HOUSING
        for i,(x,y,w,d,angle) in enumerate(NORTH_HOUSING):
            frame=Frame(a,x,y,angle)
            for s in (-1,1):
                frame.box(0,s*(d/2+1.74),.01,w+6.82,3.51,.087,'apron14')
                frame.box(0,s*(d/2+.34),.095,w,.72,.025,'curb14')
                frame.box(s*(w/2+1.694),0,.01,3.42,d,.089,'bond14')
                frame.box(s*(w/2+.33),0,.097,.691,d,.031,'curb14')
        signs=[(362,381,'体育场','SPORT','食堂'),(153,288,'化工中心','LAB','北图'),(367,422,'食堂','DINING','学生公寓')]
        parking=[(376,419.9),(282,438.91),(362,377.65)]
        gates=[(208,94,0,-1,8.63),(217.5,543.29,0,1,6.5)]
        roads=[(348,446,5.6,75),(270,445,152,4.91),(370,388,76,5.5)]
    for v in specs:apron(a,*v)
    if not a.n:
        # The college places a career fair on the plaza. Leave a clear
        # transverse accessible route across the main entrance centreline.
        for j in range(4):
            x=585.47;y=499+j*4.38+(12 if j>=2 else 0)
            for s in (-1,1):
                for t in (-1,1):b(x+1.27*s,y+1.77*t,.092,.067,.067,2.67,'metal')
                a.tube((x+1.27*s,y,2.636),(x,y,3.19),.045,'metal',6)
            b(x,y,2.653,3.22,4.19,.163,'signblue')
            b(x-1.553,y,2.281,.139,4.18,.411,'signblue')
            label(a,'校园招聘',x-1.633,y,2.48,.242,'ivory','W')
            b(x-.61,y,.122,.621,2.87,.775,'curb14')
            b(x-.61,y,.903,.782,2.95,.079,'ivory')
            b(x+.96,y,1.01,.097,2.82,1.23,'ivory')
    for j,(x,y,w,d,z) in enumerate(plazas):
        b(x,y,.011,w,d,z-.011,'bond14' if j%3==1 else 'apron14')
        along=w>d
        for k in range(1,round(max(w,d)/4.7)):
            off=k*4.7-max(w,d)/2
            b(x+(off if along else 0),y+(0 if along else off),z,.044 if along else w,d if along else .044,.005,'joint14')
    for x,y,w,d in roads:
        b(x,y,.006,w,d,.092,'asphalt14')
        for s in (-1,1):
            b(x+(s*w/2 if w<d else 0),y+(s*d/2 if w>d else 0),.098,.189 if w<d else w,d if w<d else .189,.08,'curb14')
    for w in EXTRA:
        if w.site==a.code:access(a,w)
    if not a.n:
        # The south end also opens directly onto the apron, not only the east doors.
        for j in range(6):
            b(656.11,684.49+j*1.79,.079,4.96,1.67,.044,'apron14')
        for xx in (653.26,658.96):
            b(xx,687,.1,.138,.137,.713,'kerb14')
            b(xx,687,.813,.195,.193,.184,'lamp')
    a.group(a.code+'_yard14','树池 · 灯具 · 门禁与导视')
    for i,v in enumerate(gardens):
        a.group(f'{a.code}_yard14_bed{i//3}','树池与灌木')
        garden(a,*v)
    a.group(a.code+'_yard14_signs','双语导视与宣传栏')
    for v in signs:place(a,*v)
    for i,v in enumerate(parking):
        a.group(f'{a.code}_yard14_bikes{i}','划线停车带')
        bikes(a,*v)
    for i,v in enumerate(gates):
        a.group(f'{a.code}_yard14_gate{i}','车闸与门禁')
        gate(a,*v)
    for w in EXTRA:
        if w.site!=a.code:continue
        def clear(t):
            x=a.cx+t[0];y=a.cy-t[1]
            X,Y=w.pos(w.door,-3)
            return abs(x-X)>3.75 or abs(y-Y)>3.75
        a.trees[:]=[t for t in a.trees if clear(t)]
    R.setstate(state)
