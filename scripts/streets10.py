"""Campus fringes in the site.py plan frame. Geometry for near streets and
walls, visual-only horizon and ironwork. No external maps or raster facades."""
from math import hypot, atan2, cos, sin, pi
from random import Random
from base import palette
palette.update(rail10='304349', pier10='a44a39', cap10='d9cfbd', asphalt10='555e65',
               glass10='60939a', bus10='136160', vision10='6c8391', redwall10='a47669',
               city10='c8bfb0', sky10='a5b1b4', field10='829875', shadow10='555e59',
               road10='364952', ivy10='4f8149', clump10='63874e', concrete10='abaea9')
steel,stone='rail10','cap10'

# The outlying pavement is still walkable. The separate horizon below it never
# enters the raycaster. The UE edge ring follows this same walkable outline.
def footprint(north):
    return ([(32,18),(502,18),(640,562),(32,580)] if north else
            [(33,25),(746,14),(772,1168),(200,1168),(200,650),(137,530),(135,357),(33,352)])

def letters(a,s,x,y,z,size,mat,face='S'):
    a.text(s,x,y,z,size,mat,face)
    c=a.col.objects[-1].data
    c.resolution_u=2
    c.extrude=.009

def wall(a):
    # Open the street at the two genuine approaches. At Xueyuan the street
    # blocks form the edge themselves. Do not fence off their shop doors.
    edges=([[(83,78),(187,78)],[(232,78),(470,78),(601,528),(83,540),(83,78)]]
           if a.n else [[(695,346),(688,80),(80,90),(80,316),(171,322),(174,518),(238,640),(238,1100),(336,1100)],
            [(682,1100),(711,1100),(696,409)],[(498,1082),(513,1082)]])
    a.group(a.code+'_edge10','红砖围墙 · 石材压顶')
    rows=[]
    for line in edges:
        for (x,y),(X,Y) in zip(line,line[1:]):
            d=hypot(X-x,Y-y);u,v=(X-x)/d,(Y-y)/d
            theta=atan2(v,u)
            def strip(at,across,h,L,w,H,m):
                a.box(x+u*at-v*across,y+v*at+u*across,h,L,w,H,m,theta)
            count=max(1,round(d/5.4))
            strip(d/2,0,.003,d,.49,.417,'pier10')
            strip(d/2,0,.42,d,.566,.082,stone)
            for z in (.59,1.67,1.82):strip(d/2,0,z,d,.083,.058,steel)
            # Normal points to the inside for both traces after checking the
            # local centre. Keep all planting away from the existing gates.
            cx,cy=(310,310) if a.n else (410,596)
            direction=1 if (cx-x)*(-v)+(cy-y)*u>0 else -1
            strip(d/2,.89*direction,0,d,1.17,.185,'lawn')
            for i in range(count+1):
                k=d*i/count
                strip(k,0,0,.53,.53,1.95,'pier10')
                strip(k,0,1.95,.63,.63,.109,stone)
                if i<count:
                    L=d/count
                    strip(k+L*.5,.89*direction,.14,L-.22,.96,.46+.073*cos(i*2),'hedge')
                    rows.append((x+k*u,y+k*v,u,v,L))
    # Thin flat bars are double-sided faces, not closed solid cuboids.
    a.group(a.code+'_iron10','通透铁艺栏杆')
    for x,y,u,v,L in rows:
        n=round((L-.53)/.235)
        for i in range(n):
            s=.265+(i+.5)*(L-.53)/n
            pts=[a.point(x+u*(s+dx),y+v*(s+dx),z) for dx,z in
                 [(-.019,.50),(.019,.50),(.019,1.86),(-.019,1.86)]]
            a.put(pts,[(0,1,2,3),(3,2,1,0)],steel)

def boulevard(a,P,Q,width,openings,crosses,seed):
    x,y=P;dx,dy=Q[0]-x,Q[1]-y; L=hypot(dx,dy)
    u,v=dx/L,dy/L; an=atan2(v,u);half=width/2
    def pt(along,side):return x+along*u-side*v,y+along*v+side*u
    def bar(k,l,z,d,w,h,m):a.box(*pt(k,l),z,d,w,h,m,an)
    bar(L/2,0,.005,L,width,.076,'road')
    for side in (-1,1):
        bar(L/2,side*(half+3.81),0,L,7.61,.155,'walk')
        bar(L/2,side*(half+.11),.058,L,.24,.123,stone)
        bar(L/2,side*(half-1.87),.082,L,.106,.008,'pearl')
        bar(L/2,side*(half+4.77),.155,L,.41,.014,'#ceb681')
        for k in range(4,int(L)-3,8):
            if any(abs(k-c)<8 for c in crosses):continue
            for lane in (1,2):
                bar(k,side*(1.54+(half-3.49)/3*lane),.0825,3.9,.129,.011,'tile')
        for k in range(13,int(L)-10,31):
            if any(l-5<k<r+5 for l,r in openings):continue
            xx,yy=pt(k,side*(half+1.6))
            xt,yt=pt(k,side*(half-1.39))
            a.tube((xx,yy,.12),(xx,yy,8.47),.096,'metal',6)
            a.tube((xx,yy,7.3),(xt,yt,8.48),.063,'metal',5)
            bar(k,side*(half-1.39),8.41,.43,1.22,.15,'lamp')
            bar(k,side*(half-1.39),8.56,.51,1.31,.097,'slate')
    for start,end in zip([1]+[r for l,r in openings],[l for l,r in openings]+[L-1]):
        if end<=start:continue
        d=end-start; k=(end+start)*.5
        bar(k,0,.065,d,2.88,.202,'curb')
        bar(k,0,.267,d-.25,2.52,.081,'lawn')
        for s in [-1,1]:bar(k,1.135*s,.345,d-.54,.253,.322,'hedge')
        for i in range(int(d/8.2)):
            xx,yy=pt(start+3.8+8.2*i,0)
            a.tree(xx,yy,4.3+.56*sin(i),'shrub' if i%4 else 'flower',.34)
    for along in crosses:
        for i in range(-int(half-.4),int(half-.4)+1):
            bar(along,i,.091,5.8,.5,.009,'tile')
        for s in (-1,1):bar(along+s*4.95,s*half/2,.093,.29,half-.74,.012,'pearl')
    for k in range(7,int(L)-5,12):
        if any(l-4<k<r+4 for l,r in openings):continue
        for side in (-1,1):
            t=side*(half+2.83)
            bar(k,t,.155,1.82,1.65,.07,'curb')
            bar(k,t,.226,1.53,1.37,.046,'lawn')
            # Trees use the campus's instanced geometry and near/far switch.
            a.tree(*pt(k,t),7.55+1.14*sin(k+seed),'plane' if k%5 else 'poplar',.272)

def bus_stop(a,x,y):
    b=a.box
    b(x,y,.16,3.4,12.87,.09,'granite')
    for d in (-5.8,-2.1,2.1,5.8):
        b(x-1.28,y+d,.24,.158,.138,2.84,steel)
        b(x-.21,y+d,2.97,2.52,.121,.14,steel)
    b(x,y,3.1,3.56,12.69,.17,'bus10')
    b(x+1.73,y,2.89,.17,12.67,.25,'bus10')
    b(x+1.843,y,2.912,.039,12.58,.042,'lamp')
    for s in (-1,1):
        b(x-1.31,y+s*3.99,.65,.098,3.49,1.99,'glass10')
        b(x-.67,y+s*3.94,.682,.52,3.27,.081,'#aa7753')
        for j in (-1,1):b(x-.67,y+s*3.94+j*1.22,.25,.32,.142,.44,steel)
    b(x-1.26,y,.44,.14,4.01,2.46,'bus10')
    b(x-1.165,y,1.034,.059,3.87,1.35,'tile')
    for j in range(4):
        b(x-1.118,y,1.25+j*.28,.036,3.32,.035,['#bb4e3c','bus10','#bd9242','signblue'][j])
        for k in range(9):b(x-1.078,y-1.54+k*.385,1.196+j*.28,.036,.038,.106,steel)
    letters(a,'石家庄学院站',x-1.16,y,2.656,.395,'pearl','E')
    letters(a,'石家庄学院站',x-1.35,y,1.97,.485,'pearl','W')
    letters(a,'珠 峰 大 街',x-1.35,y,1.29,.236,'pearl','W')
    b(x+.83,y-7.11,.155,.103,.103,2.96,steel)
    b(x+.83,y-7.11,1.47,.15,.94,1.73,'bus10')
    b(x+.83,y-7.11,1.54,.16,.82,1.04,'tile')
    for s in (-1,1):
        letters(a,'公交',x+.925*s,y-7.11,2.88,.325,'pearl','E' if s>0 else 'W')
    for i in range(6):b(x+.931,y-7.11,1.66+i*.14,.034,.61,.029,steel)

def east_gate(a):
    b=a.box
    a.group('s_arrive10','珠峰大街 · 石家庄学院站',699,347,4,'入口',
            '从公交站沿人行道南行，到东门闸机前向西，可见校名石与南图钟楼。',[688,357,3.1,699,347,1.68])
    b(691.35,377,.086,17.13,49,.056,'walk')
    bus_stop(a,699.46,347.4)
    for s in (-1,1):
        y=377+16.7*s
        # Open vehicle channel alongside the permanent pedestrian gates.
        b(692,y,.15,2.4,1.01,.171,'curb')
        b(692,y,.321,.52,.47,.91,steel)
        b(692,y,1.23,.54,.49,.197,'#e7b33c')
        a.tube((692,y,1.33),(692,y+.81*s,4.83),.069,'pearl',6)
        for j in range(4):
            a.tube((692,y+(.10+.18*j)*s,1.745+j*.775),(692,y+(.17+.18*j)*s,2.075+j*.775),.074,'red',6)
        b(692,377+s*20.92,.146,4.23,3.37,3.06,'glass')
        b(692,377+s*20.92,.146,4.38,3.48,.95,'stone')
        b(692,377+s*20.92,3.16,5.32,4.62,.32,'ivory')
        for j in (-1,0,1):
            b(694.14,377+s*20.92+j*1.47,1.08,.08,.08,2.079,steel)
        for k in range(5):
            yy=377+s*(8.58+k*1.52)
            b(691.22,yy,.15,1.59,.28,.935,'metal')
            b(691.22,yy,1.085,1.62,.317,.093,steel)
            b(691.795,yy,1.181,.26,.175,.029,'#45d197')
            b(691.34,yy,1.182,.09,.087,.47,'metal')
            b(691.34,yy,1.65,.153,.254,.285,'road10')
            b(691.421,yy,1.73,.022,.21,.172,'#7bc2bf')
        b(690.85,377+s*11.58,3.52,5.19,7.52,.14,'glass10')
        b(693.408,377+s*11.58,3.633,.147,7.67,.263,'ivory')
        for k in (-1,1):
            b(690.41,377+s*11.58+k*3.21,.146,.175,.175,3.46,steel)
        for k in range(4):
            b(689,377+s*(2.4+k*1.44),.142,.185,.185,.813,steel)
            b(689,377+s*(2.4+k*1.44),.84,.196,.196,.087,'lamp')
    letters(a,'珠峰大街 288 号',694.23,397.92,2.66,.327,'pearl','E')

def skyline(a):
    rng=Random(2027+int(a.n))
    a.group(a.code+'_city10','街区远景 · 不参与碰撞')
    # A low apron continues under the walkable surface beyond the last kerb.
    cx,cy=(310,310) if a.n else (400,600)
    a.box(cx,cy,-.94,3180,3240,.85,'field10')
    def mass(x,y,w,d,height,k):
        m=('city10','sky10','redwall10','vision10','city10')[k%5]
        a.box(x,y,-.16,w,d,height,m)
        a.box(x,y,height-.16,w+.36,d+.36,.49,'concrete10')
        if k%4:
            a.box(x+w*.19,y-d*.13,height+.33,w*.35,d*.46,2.04,'sky10')
        if height<33:
            a.box(x,y,-.05,w+1.19,d+1.61,3.57,'road10')
            a.box(x,y,3.47,w+1.88,d+2.02,.33,'cap10')
            a.box(x,y,3.80,w+1.24,d+1.53,1.05,('bus10','redwall10','slate','road10')[k%4])
            for j in range(2,int(height/3.18),3):
                a.box(x,y,3.18*j,w+.25,d+.26,.17,'concrete10')
        if k%3!=0:
            a.box(x-w*.28,y,-.03,w*.18,d+.85,height+1.36,'vision10')
        if k%3==1 and height>=33:
            a.box(x,y,-.02,w+.84,d+1.24,4.46,'road10')
    # Recessed shop plinths and shaded service pavements across the road.
    if a.n:
        strips=[(50,11,450,11),(17,34,17,562),(71,586,511,586)]
    else:
        strips=[(750,49,774,1163),(215,1175,762,1171),(80,8,722,0)]
    for x,y,X,Y in strips:
        L=hypot(X-x,Y-y);u,v=(X-x)/L,(Y-y)/L
        a.stripe((x,y),(X,Y),22,-.081,.19,'concrete10')
        for k in range(6,int(L)-6,12):
            px=x+u*k;py=y+v*k
            if not a.n and x==750 and abs(py-377)<24:continue
            a.box(px,py,.102,3.15,3.11,.26,'ivy10')
            a.box(px,py,.356,.39,.39,4.16,'stem')
            for sx,sy in ((-.82,.43),(.77,.21),(0,-.91)):
                hh=5.42+sin(k*32.41+sx)
                pts=[a.point(px+sx,py+sy,hh-2.31),a.point(px+sx+.23,py+sy,hh+3.07)]+[
                    a.point(px+sx+cos(t*pi/4)*2.34,py+sy+sin(t*pi/4)*2.34,hh+.52*cos(t)) for t in range(8)]
                a.put(pts,[(0,2+t,2+(t+1)%8) for t in range(8)]+[(1,2+(t+1)%8,2+t) for t in range(8)],'ivy10' if sx else 'clump10')
    # Blocks east of Zhufeng and south of Xueyuan. Do not close the street
    # at the gate with a solid wall. Cross streets recede into the second row.
    edges=([((10,-39),(516,-39)),((663,3),(683,560)),((616,622),(24,636)),((-41,595),(-49,2))]
       if a.n else [((786,13),(811,1165)),((769,1210),(170,1210)),((118,1191),(99,660)),
                     ((92,632),(75,397)),((-32,357),(-35,-56)),((-15,-45),(775,-62))])
    for j,((x,y),(X,Y)) in enumerate(edges):
        L=hypot(X-x,Y-y);u,v=(X-x)/L,(Y-y)/L
        for row in (0,1,2):
            k=16.
            while k<L-18:
                w=rng.uniform(22,45) if row else rng.uniform(24,53)
                d=rng.uniform(15,28)
                q=5+rng.uniform(4,12)+row*93
                px=x+u*k+v*q;py=y+v*k-u*q
                # Keep the east gate sight line towards Lijiang Road unobstructed.
                if not (not a.n and j==0 and abs(py-377)<44) and not (not a.n and j==3 and py<369):
                    floors=rng.choice((4,5,6,7,9) if row==0 else (10,13,16,18,22,25))
                    mass(px,py,*((w,d) if abs(u)>.5 else (d,w)),3.18*floors,j+int(k)+row)
                k+=w+11+rng.uniform(0,26)
        # Distant trees use closed five-sided crowns. No distant tree trunks
        # are registered as collision obstacles or as nearby instance batches.
        for i in range(0,int(L),10):
            px=x+u*i-v*14;py=y+v*i+u*14
            if not a.n and j==0 and abs(py-377)<20:continue
            h=rng.uniform(5.6,10.25);r=rng.uniform(2.8,4.4)
            a.box(px,py,-.17,.32,.32,h*.54,'stem')
            pts=[a.point(px,py,h*.28),a.point(px+.29,py,h)]+[
                a.point(px+cos(t*2*pi/5)*r,py+sin(t*2*pi/5)*r,h*(.59+.07*cos(t))) for t in range(5)]
            a.put(pts,[(0,2+t,2+(t+1)%5) for t in range(5)]+[(1,2+(t+1)%5,2+t) for t in range(5)],'ivy10' if i%30 else 'clump10')
    if not a.n:
        # Close the suburban perspective with a recessed, staggered skyline.
        for j in range(4):mass(1183+53*j,354+j*22,23,33,41+9*j,2*j)
        # Lijiang Dao recedes from the east gate toward the next block.
        a.box(987,377,-.046,453,18,.111,'asphalt10')
        for y in (364,390):
            a.box(987,y,-.06,453,7,.192,'walk')
            for i in range(19):
                a.box(783+18*i,y,0,.156,.156,7.18,'metal')
                a.box(783+18*i,y,7.18,.4,1.2,.14,'lamp')
        for x in range(770,1180,9):
            a.box(x,377,.067,5,.21,.015,'#e6c262')

def public_space(a):
    b,t=a.box,a.tube
    a.group(a.code+'_amenity10','路口导视 · 分类投放 · 林下休息')
    signs=([(117,311,'图书馆','综合楼','憩园'),(300,387,'综合楼','体育场','学生公寓'),
            (228,113,'图书馆','教学区','北门')] if a.n else
           [(574,400,'图书馆','东门','体育馆'),(424,931,'停车场','学生公寓','南门'),
            (339,337,'图书馆','尚知楼','实训楼'),(459,909,'运动场','公寓','食堂')])
    for x,y,left,right,front in signs:
        b(x,y,0,.51,.44,.19,'granite');b(x,y,.15,.124,.124,3.18,steel)
        for j,(s,label) in enumerate(((-1,left),(1,right),(-1,front))):
            z=3.01-j*.357;u=x+s*.81
            b(u,y,z-.169,1.69,.076,.327,'bus10' if j<2 else 'signblue')
            # An arrowhead and a short shaft remain legible at walking height.
            b(u+s*.619,y+.053,z,.197,.024,.03,'pearl')
            for k in (-1,1):
                t((u+s*.738,y+.057,z),(u+s*.627,y+.057,z+k*.086),.014,'pearl',4)
            letters(a,label,u-s*.091,y+.049,z,.226,'pearl')
    seats=([(125,292),(248,379),(336,411),(281,104)] if a.n else
           [(442,345),(471,413),(336,430),(581,674),(317,928),(506,993),(581,929)])
    for idx,(x,y) in enumerate(seats):
        # Waste bins: two sloped lids, two front openings and colour bands.
        for j,col in enumerate(('signblue','bus10')):
            xx=x+j*.497
            b(xx,y,.09,.462,.432,.86,steel)
            b(xx,y-.005,.23,.471,.441,.536,col)
            b(xx,y,.931,.495,.507,.078,'metal')
            b(xx,y+.222,.788,.317,.024,.105,'#222b2e')
            b(xx,y+.226,.582,.191,.018,.062,'pearl')
        x+=3.12
        t((x,y,0),(x,y,.744),.183,stone,8)
        t((x,y,.744),(x,y,.85),.677,'granite',14)
        for j in range(4):
            px,py=x+cos(j*pi/2)*1.03,y+sin(j*pi/2)*1.03
            t((px,py,0),(px,py,.393),.143,stone,7)
            t((px,py,.393),(px,py,.497),.238,'granite',9)
        if idx%2:continue
        x+=4.76
        for s in (-1,1):b(x+s*1.9,y,0,.106,.137,2.48,'metal')
        b(x,y,.707,3.81,.117,1.69,steel)
        b(x,y+.063,.79,3.67,.025,1.50,'ivory')
        b(x,y,2.39,4.34,.88,.133,'bus10')
        b(x,y+.087,1.994,3.567,.025,.241,'#924939')
        letters(a,'石院 · 校园文化',x,y+.117,2.113,.19,'tile')
        for i in range(4):
            xx=x-1.36+i*.91
            b(xx,y+.086,1.472,.746,.022,.436,['#6c9b98','#ba9065','#c67659','pane'][i])
            for r in range(4):b(xx,y+.087,.968+r*.071,.68-.042*(r%2),.027,.023,'metal')
    # Table tennis and exercise zone outside the playing lines.
    x,y=(366,128) if a.n else (520,871)
    b(x,y,.302 if not a.n else .048,22,7,.028,'#779887')
    z=.33 if not a.n else .076
    for k in range(3):
        xx=x-8.12+4.3*k
        b(xx,y,z+.725,1.525,2.74,.04,'#276387')
        for j in (-1,1):
            b(xx+j*.737,y,z+.765,.027,2.74,.007,'tile')
            b(xx,y+j*1.345,z+.765,1.525,.026,.007,'tile')
            for s in (-1,1):b(xx+j*.582,y+s*.955,z,.068,.076,.736,steel)
        b(xx,y,z+.765,.018,2.73,.006,'tile')
        b(xx,y,z+.77,1.77,.024,.152,'road10')
        b(xx,y,z+.922,1.77,.032,.015,'pearl')
    for j in range(3):
        xx=x+3.7+j*2.45; h=2.27-j*.19
        b(xx,y,z,.101,.104,h,'#d99b3d')
        if j<2:
            t((xx,y,z+h-.235),(xx+2.45,y,z+h-.235),.034,'metal',6)
        if j==0:
            for s in (-1,1):
                for d in (0.,2.3):b(xx+1.8+d,y+1.8+s*.32,z,.087,.09,1.1,'bus10')
                t((xx+1.6,y+1.8+s*.32,z+1.1),(xx+4.31,y+1.8+s*.32,z+1.1),.043,'metal',6)

def streets(a):
    from base import R
    rnd=R.getstate()
    wall(a)
    a.group(a.code+'_roads10','校外街道 · 慢行道与分车带')
    if a.n:
        boulevard(a,(41,44),(494,39),24,[(150,187)],[167],2)
        a.box(209,68,.082,24,30,.041,'walk')
        letters(a,'裕华东路 258 号',184,90.68,.732,.492,'pearl','N')
        a.box(234,71,0,.11,.11,3.82,'metal')
        a.box(234,71,2.65,3.27,.14,.83,'signblue')
        letters(a,'裕 华 东 路',234,70.911,3.09,.435,'pearl','N')
        for d in (3.2,5.3,7.4,9.5):
            for sign in (-1,1):a.box(208+sign*d,75,.12,.16,.16,.88,steel)
    else:
        boulevard(a,(709,54),(732,1116),24,[(288,361)],[323],6)
        boulevard(a,(213,1139),(755,1134),20,[(175,220),(489,540)],[197,519],9)
        a.box(410.4,1112,.087,19,29,.032,'road')
        a.box(410.4,1127,.124,13,1.79,.028,'walk')
        for s in (-1,1):
            a.box(693+s*1.9,1120,0,.104,.104,3.63,'metal')
        a.box(693,1120,2.74,4.12,.142,.781,'signblue')
        letters(a,'学 苑 路',693,1120.081,3.13,.475,'tile')
        a.box(716+15,1125,.026,24,22,.053,'road')
        for x,y in ((741,364),(741,390)):
            a.box(x,y,0,.134,.134,5.31,steel)
            a.box(x,y,4.28,.16,4.83,1.04,'signblue')
            letters(a,'珠 峰 大 街',x-.096,y,4.83,.604,'pearl','W')
        a.box(748,377,.085,42,17,.093,'road')
        east_gate(a)
    transit(a)
    public_space(a)
    aprons(a)
    skyline(a)
    R.setstate(rnd)

def aprons(a):
    """Joints at the wall toe, a shallow graded apron and slot drain."""
    a.group(a.code+'_apron10','墙根散水 · 排水沟与落水管')
    # Centre X, front face Y, width, normal sign, door clear width & slab level.
    entries=([(211,185.7,35,-1,13,.144),(214,311.33,32,-1,16,.15)] if a.n else
      [(461,980,63,1,16,.08),(456,1038.5,64,1,16,.08),
       (620,660,51,1,1,.097),(620,543,52,1,8,.079)]+
      [(x,y+8.50,77,1,6,.093) for x in (547,639) for y in (956,1002,1048)])
    for cx,y,w,sg,gap,z in entries:
        for sign in (-1,1):
            length=(w-gap)/2
            x=cx+sign*(gap+length)*.5
            a.box(x,y+.48*sg,z-.062,length,.96,.062,'concrete10')
            a.box(x,y+.06*sg,z,length,.12,.078,'shadow10')
            a.box(x,y+.95*sg,z,length,.124,.011,steel)
            for j in range(int(length/1.55)):
                a.box(x+sign*(length/2-j*1.55),y+.48*sg,z,.018,.92,.009,'shadow10')
    if a.n:return
    for x,y,sg,word in [(512.8,304,-1,'教学区 · 尚知楼'),(512.8,451,1,'教学区 · 尚学楼'),
                         (653,318.98,-1,'学术报告厅'),(524,193,-1,'实训中心')]:
        front=y-sg*2.34
        a.box(x,front,.126,1.98,.192,1.41,steel)
        a.box(x,front,1.536,2.01,.21,.09,stone)
        a.box(x,front-sg*.108,.88,1.862,.045,.539,'bus10')
        letters(a,word,x,front-sg*.144,1.15,.248,'pearl','S' if sg<0 else 'N')
        for j in range(3):
            a.box(x,front-sg*.108,.46+j*.106,1.47,.025,.026,'pearl')

def transit(a):
    """A low-floor city bus at the southbound curb and a few parked cars."""
    from parking08 import car
    a.group(a.code+'_transit10','公交与路侧车辆')
    if a.n:
        for i,(x,y,heading) in enumerate([(168,34.2,'W'),(232,50.6,'E'),(270,34.2,'W'),(305,50.6,'E')]):
            car(a,x,y,.082,heading,'sedan' if i%2 else 'suv',i+3)
        return
    for i,(x,y,h) in enumerate([(706,414,'S'),(723.6,351,'N'),(724,395,'N'),
                                (448,1131,'E'),(486,1130.5,'E'),(553,1142,'W'),(374,1143,'W')]):
        car(a,x,y,.083,h,'hatch' if i%3==0 else 'sedan',(i*3+1)%8)
    x,y=705.57,348.7
    def box(u,v,z,w,d,h,m):
        a.box(x+u,y+v,z,w,d,h,m)
    for z,w,d,h,m in [(.086,2.52,11.58,.013,'shadow10'),(.291,2.38,11.53,.323,steel),
                      (.531,2.465,11.63,.738,'#208d86'),(1.16,2.465,11.63,.282,'tile'),
                      (1.441,2.424,11.619,1.395,'#213845'),(2.83,2.482,11.638,.303,'ivory'),
                      (3.127,2.34,11.197,.125,'bus10'),(3.25,1.51,4.6,.302,'metal')]:
        box(0,0,z,w,d,h,m)
    for sx in (-1,1):
        for v in (-3.42,3.42):
            for off,rad,m in ((1.262,.497,'#20242a'),(1.277,.303,'metal'),(1.29,.146,steel)):
                a.tube((x+1.083*sx,y+v,.58),(x+off*sx,y+v,.58),rad,m,16)
        for j in range(8):
            v=-4.89+1.39*j
            box(1.22*sx,v,1.52,.024,1.313,1.215,'glass')
            box(1.243*sx,v,2.26,.032,1.303,.042,steel)
        for d in (-1.,4.87):
            box(1.252*sx,d,.524,.035,1.28,2.264,steel)
            for u in (-.29,.29):box(1.28*sx,d+u,.617,.019,.514,2.028,'dark')
        box(.876*sx,5.844,.787,.45,.067,.18,'lamp')
        box(1.283*sx,5.51,2.62,.523,.088,.107,steel)
        box(1.512*sx,5.48,2.234,.125,.262,.439,steel)
        box(.97*sx,-5.835,.88,.247,.063,.352,'red')
    box(0,5.823,1.282,2.316,.038,1.148,'glass')
    box(0,5.87,2.55,2.19,.041,.444,steel)
    letters(a,'石家庄学院',x,y+5.911,2.767,.31,'#ffd079')
    box(0,5.862,.61,.67,.041,.201,'bus10')
    box(0,-5.829,1.28,2.127,.037,1.02,'dark')
    for j in range(6):box(0,-5.831,.61+j*.078,1.58,.042,.036,steel)
    for j in range(8):box(0,-1.81+.48*j,3.553,1.23,.081,.02,steel)
