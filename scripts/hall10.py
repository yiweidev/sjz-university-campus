"""South campus west courts, teaching wings and the sports centre.

Survey anchors use the existing south aerial. +X is east, +Y is south.
The arena, entrances, metalwork and the two teaching courts are reconstructions,
not a survey of the interiors. All geometry is generated in metres.
"""
from math import cos, sin, pi, hypot, atan2
from base import R, palette

palette.update(sportseat='246796', sportseat2='538fc1', sportseat3='eda04c',
               sportkey='287579', sportline='fffcf0', sportfloor='e3ad71',
               sportelm='e7b67b', sportarch='b9c8ce', sportink='203f54',
               sportwing='7995a6', sportnet='4b6270', sportboard='1b3548',
               sportball='df643a', sportsign='137576', sportedge='c59663',
               courttile='dbdcd7', courtbrick='924434', courtrim='f3eee6',
               courtshadow='716862', courtmetal='50616a')


def _legacy(w,d,n):
    # Replacing a block must not change tree/vehicle variation elsewhere.
    for _ in range(2*(n*(max(1,round((w-1.8)/3.5))+max(1,round((d-1.8)/3.5)))-1)):
        R.random()


def _line(a,x1,y1,x2,y2,z,width,mat):
    """Two triangles for a flat floor or rooftop marking."""
    r=width*.5/hypot(x2-x1,y2-y1)
    dx=(y2-y1)*r
    dy=(x1-x2)*r
    v=[a.point(x+q*dx,y+q*dy,z) for x,y,q in (
        (x1,y1,-1),(x2,y2,-1),(x2,y2,1),(x1,y1,1))]
    a.put(v,[(0,1,2,3)],mat)


def _span(a,start,end,w,h,mat):
    """Long steel channel spanning in the XZ plane, with actual inclined sides."""
    x,y,z=start
    x1,_,z1=end
    dx,dz=x1-x,z1-z
    n=h*.5/hypot(dx,dz)
    v=[a.point(xx-s*dz*n,y+t*w*.5,zz+s*dx*n)
       for xx,zz in [(x,z),(x1,z1)] for t,s in [(-1,-1),(1,-1),(1,1),(-1,1)]]
    a.put(v,[(0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)],mat)


def _wing(a,x,y,w,d,n=4,base=.12,fh=3.72,wall='brick',face_doors=True):
    """Deep jambs, stair bays and cast fascia shared by the three teaching courts."""
    b=a.box
    top=base+n*fh
    b(x,y,base-.06,w,d,n*fh+.06,wall)
    b(x,y,base-.015,w+.39,d+.39,.41,'courtshadow')
    b(x,y,base+.395,w+.44,d+.44,.087,'rim')
    b(x,y,top,w+.43,d+.43,.19,'courtrim')
    b(x,y,top+.19,w-.32,d-.32,.045,'roof')
    # Public-facing stair tower breaks the parapet line.
    wide=w>=d
    b(x,y,top+.18,6.7,5.36,1.55,'courttile')
    b(x,y,top+1.73,7,5.7,.19,'rim')
    for sx,sy,L,D in [(0,1,w,d),(0,-1,w,d),(1,0,d,w),(-1,0,d,w)]:
        def add(u,t,z,l,deep,height,m):
            b(x+u*abs(sy)+sx*(D/2+t),y+u*abs(sx)+sy*(D/2+t),base+z,
              l if sy else deep,deep if sy else l,height,m)
        def foil(u,t,z,l,height):
            # Upper-level mullion faces share the window backing. No hidden
            # sides or tiny backs are needed on these sealed teaching wings.
            # This surface is a single face, so box subtraction cannot
            # remove it. Omit suspended mullions inside carved-up rooms.
            if a.cuts:
                mid=(x+u*abs(sy)+sx*(D/2+t),y+u*abs(sx)+sy*(D/2+t),base+z+height*.5)
                if any(all(q[2*k] <= mid[k] <= q[2*k+1] for k in range(3)) for q in a.cuts):return
            v=[a.point(x+i*abs(sy)+sx*(D/2+t),y+i*abs(sx)+sy*(D/2+t),base+j)
               for i,j in ((u-l/2,z),(u+l/2,z),(u+l/2,z+height),(u-l/2,z+height))]
            a.put(v,[(0,1,2,3) if sy>sx else (3,2,1,0)],'courttile')
        add(0,-.12,n*fh+.18,L,.21,.39,'courttile')
        add(0,-.12,n*fh+.57,L+.09,.31,.075,'metal')
        main=abs(sy)==int(wide)
        count=max(1,round((L-1.2)/4.0))
        if main and count%2==0:count+=1
        spacing=(L-1.16)/count
        long=spacing*.765
        for k in range(n):
            h=k*fh
            add(0,.064,h+fh-.205,L,.18,.174,'courtrim')
            # One panel per bay. Aperture frames are shared between floors.
            for j in range(count):
                u=(j-(count-1)*.5)*spacing
                if main and j==count//2:continue
                light=['glass','dark','pane','glass','glass'][(k*3+j*7+int(x+y))%5]
                add(u,.065,h+.91,long,.16,fh*.56,light)
                if k:
                    foil(u,.211,h+.91,.091,fh*.56)
                    foil(u,.203,h+fh*.635,long,.083)
                else:
                    add(u,.172,h+.91,.091,.077,fh*.56,'courttile')
                    add(u,.162,h+fh*.635,long,.088,.083,'courttile')
                add(u,.115,h+.803,long+.26,.35,.112,'courtrim')
                if k==0:
                    for s in (-1,1):add(u+s*long*.5,.103,h+.91,.108,.22,fh*.56,'courttile')
                if k and main and (j+2*k)%5==0:
                    add(u+.74,.341,h+.19,.911,.57,.586,'courttile')
                    add(u+.61,.64,h+.269,.549,.052,.403,'courtmetal')
                    add(u+.66,.37,h+.12,1.154,.652,.081,'metal')
        for sign in (-1,1):
            add(sign*(L/2-.245),.057,.09,.361,.198,n*fh-.07,'courttile')
            if main:add(sign*(L/2-.78),.098,.44,.096,.161,n*fh-.36,'metal')
        if not main:continue
        # Full-height vertical glazing protects the stair core, with a hood
        # and a recessed double door at the ground-level unit entrance.
        add(0,.204,0,spacing+1.09,.54,n*fh+.89,'courttile')
        add(0,.494,3.22,spacing-.11,.18,n*fh-2.9,'blueglass')
        for u in (-.22,.22):
            add(u*spacing,.602,3.22,.09,.106,n*fh-2.89,'metal')
        for q in range(2,n*2+1):
            add(0,.592,q*fh/2,spacing,.178,.129,'courtrim')
        add(0,.193,n*fh+.88,spacing+1.46,.97,.141,'courtrim')
        if not face_doors:continue
        add(0,.55,.011,3.91,.253,2.99,'dark')
        add(0,.79,2.98,6.5,3.02,.228,'courtmetal')
        add(0,.902,3.207,6.56,2.94,.11,'rim')
        for u in (-1.885,-1.183,0,1.183,1.885):
            add(u,.712,0,.077,.116,2.95,'metal')
        add(0,.714,2.354,3.82,.123,.092,'metal')
        for sign in (-1,1):
            add(sign*.17,.802,.783,.045,.107,.88,'courtrim')
            add(sign*2.893,1.974,.026,.187,.184,2.965,'courtmetal')
        add(0,1.08,.005,6.73,2.87,.112,'granite')


def _octagon(a,x,y,rad,phase):
    """Blue polygonal pavilions visible on the aerial in the west courtyard."""
    b=a.box
    p=[(x+rad*cos(phase+i*pi/4),y+rad*sin(phase+i*pi/4)) for i in range(8)]
    a.poly(p,.072,10.96,'courttile')
    for k,(px,py) in enumerate(p):
        qx,qy=p[(k+1)%8]
        r=atan2(qy-py,qx-px)
        span=hypot(qx-px,qy-py)
        def panel(u,d,z,w,t,h,m):
            b((px+qx)*.5+cos(r)*u+sin(r)*d,(py+qy)*.5+sin(r)*u-cos(r)*d,
              z,w,t,h,m,r)
        panel(0,.062,.08,span,.21,.58,'courtshadow')
        panel(0,.101,.855,span-.384,.294,9.65,'glass' if k%3 else 'blueglass')
        for i in range(1,5):
            panel((i/5-.5)*span,.316,.863,.106,.177,9.68,'courtrim')
        for h in (3.98,7.42,10.79):
            panel(0,.204,h-.46,span+.25,.52,.473,'courtrim')
            panel(0,.291,h-1,span-.32,.118,.096,'metal')
        panel(-span/2,.205,.105,.469,.589,10.95,'courttile')
        panel(0,.369,10.919,span+.65,.744,.36,'courtrim')
        # Faceted hipped cap and standing seams with a raised central skylight.
        roof=[a.point(x+(xx-x)*k,y+(yy-y)*k,h) for xx,yy,k,h in (
            (px,py,1.066,11.28),(qx,qy,1.066,11.28),(qx,qy,.31,13.54),(px,py,.31,13.54))]
        a.put(roof,[(3,2,1,0)],'sportwing' if k%2 else 'sportarch')
        a.tube((x+(px-x)*1.066,y+(py-y)*1.066,11.3),(x+(px-x)*.31,y+(py-y)*.31,13.56),
               .082,'courtrim',4)
    a.tube((x,y,13.49),(x,y,13.98),rad*.323,'dark',8)
    a.tube((x,y,13.98),(x,y,14.12),rad*.352,'rim',8)


def _bridge(a,x,y,length,along_y=False):
    """A glazed bridge at 2F with a completely clear ground-level passage."""
    def b(u,v,z,w,d,h,m):
        if along_y:a.box(x+v,y+u,z,d,w,h,m)
        else:a.box(x+u,y+v,z,w,d,h,m)
    b(0,0,3.72,length,4.41,.379,'courttile')
    b(0,0,4.099,length,3.88,2.96,'glass')
    b(0,0,7.06,length+.19,4.64,.31,'courtrim')
    steps=max(2,round(length/2.05))
    for sign in (-1,1):
        for k in range(steps+1):
            b(length*(k/steps-.5),sign*1.991,4.061,.106,.188,3.036,'courttile')
        b(0,sign*1.992,6.147,length,.143,.101,'metal')
        b(0,sign*2.041,4.094,length,.148,.569,'rim')
        for u in (-length*.31,length*.31):
            b(u,sign*1.668,.09,.462,.46,3.63,'courttile')
            b(u,sign*1.668,0,.78,.78,.47,'slate')


def west(a):
    a.group('s_west','尚美楼 · 西侧教学组团',262,273,20,'教学',
            '南北两翼与两座折面采光厅围合西侧庭院，南翼正门可进入四层教学区，二层有三维图形实验室，三层有摄影实验室。室内布置为推定。',
            [337,310,42,265,271,8])
    for y in (246,303):
        _legacy(98,17,4)
        _wing(a,262,y,98,17)
    a.box(262,274.5,.005,98,40,.079,'walk')
    a.box(304.12,311.87,10.2,8.42,.23,2.46,'courtmetal')
    a.text('尚 美 楼',304.12,312.007,11.43,1.38,'ivory','S')
    _octagon(a,239,275,10.7,pi/8)
    _octagon(a,298,294,11.5,.109)
    _bridge(a,239,260.09,11.67,True)
    _bridge(a,267,274.5,40.11,True)
    _bridge(a,279.9,288.12,23.61)
    b=a.box
    for x in (222,254,283,308):
        b(x,271,.081,6.24,10.88,.216,'stone')
        b(x,271,.296,5.83,10.49,.134,'lawn')
        for s in (-1,1):b(x+s*2.44,271,.429,.61,9.74,.466,'hedge')


def teaching_court(a,y0,sgn):
    y=lambda v:y0+sgn*v
    _legacy(149,17.7,5)
    _wing(a,478,y(74),149,17.7,5,.13,3.92)
    for x in (414,542,473):
        _legacy(15.5,46,5)
        _wing(a,x,y(42),15.5,46,5,.13,3.92,'courttile')
    for x in (443,509):
        _bridge(a,x,y(58.45),43.66 if x==443 else 53.59)
        # The short seating wall doubles as a stone planter edging.
        for side in (-1,1):
            a.box(x+side*16.124,y(42),.25,.757,3.89,.393,'stone')
            a.box(x+side*16.124,y(42),.64,.88,4.04,.105,'granite')

def _roof(a,cx,cy,w,d,eave,rise,inside):
    """Two skins and raised seams. Curved chords follow the parabolic roof."""
    n=24
    def arc(u):return eave+rise*(1-(u*2/w)**2)
    xs=[w*(i/n-.5) for i in range(n+1)]
    for x0,x1 in zip(xs,xs[1:]):
        z0,z1=arc(x0),arc(x1)
        _span(a,(cx+x0,cy,z0),(cx+x1,cy,z1),d,.325,'sportarch')
        a.box(cx+x0,cy,z0+.154,.087,d,.112,'metal')
        for s in (-1,1):
            y=cy+s*(d/2-.148)
            _span(a,(cx+x0,y,z0-.257),(cx+x1,y,z1-.257),.38,.689,'courtrim')
            # Close both end gables inside the fascia.
            y=cy+s*(d/2-2.18)
            h=min(z0,z1)-eave+.618
            a.box(cx+(x0+x1)*.5,y,eave-.63,x1-x0,.348,h,'sportarch')
    if not inside:return
    # Seven curved steel trusses, supported at both side walls.
    for row in range(-3,4):
        yy=cy+row*9.9
        for j in range(12):
            x0,x1=xs[2*j],xs[2*j+2]
            z0,z1=arc(x0)-.285,arc(x1)-.285
            _span(a,(cx+x0,yy,z0-1.29),(cx+x1,yy,z1-1.29),.225,.22,'courtmetal')
            _span(a,(cx+x0,yy,z0),(cx+x1,yy,z1),.249,.19,'metal')
            _span(a,(cx+x0,yy,z0-1.28*(j%2)),(cx+x1,yy,z1-1.28*(1-j%2)),.133,.133,'metal')
            a.box(cx+x0,yy,z0-1.28,.135,.155,1.26,'metal')
        for s in (-1,1):
            xx=cx+s*26.2
            _span(a,(xx,yy,eave-4.5),(cx+s*28.66,yy,arc(28.66)-1.55),.265,.245,'courtmetal')
            if s<0 and row==0:
                # Transfer the centre truss load to the entrance jambs.
                a.box(xx,yy,4.74,.47,6.29,.53,'courtmetal')
                a.box(xx,yy,5.27,.47,.57,eave-5.98,'courttile')
            else:
                a.box(xx,yy,.1,.47,.57,eave-.81,'courttile')
    for x in (-17,-8,0,8,17):
        z=arc(x)-2.043
        a.box(cx+x,cy,z,.16,d-5.55,.156,'sportink')
        for n in range(-3,4):
            a.box(cx+x,cy+n*9.9,z-.125,.437,4.37,.185,'lamp')


def _field(a):
    b=a.box
    level=1.15
    X,Y=620,631
    def line(x1,y1,x2,y2,w=.076,m='sportline',z=.027):
        _line(a,X+x1,Y+y1,X+x2,Y+y2,level+z,w,m)
    def bow(x,y,r,start=0,end=2*pi,n=32,w=.074):
        points=[(x+r*cos(start+(end-start)*i/n),y+r*sin(start+(end-start)*i/n)) for i in range(n+1)]
        for p,q in zip(points,points[1:]):line(*p,*q,w,z=.031)
    # Long parquet strips with staggered board joints and coloured run-off.
    b(X,Y,level-.023,26,53.1,.031,'sportfloor')
    for i in range(52):
        x=-12.75+i*.5
        if i%3==1:line(x,-26.5,x,26.5,.493,'sportelm',.011)
        line(x-.25,-26.5,x-.25,26.5,.012,'sportedge',.014)
        for j in range(8):
            y=-25+(i*2.77)%5.4+6.12*j
            line(x-.25,y,x+.25,y,.014,'sportedge',.015)
    for s in (-1,1):
        line(7.5*s,-14,7.5*s,14)
        line(-7.54,14*s,7.54,14*s)
        line(8.13*s,-15.23,8.13*s,15.23,1.22,'sportkey',.019)
        line(-7.54,14.62*s,7.54,14.62*s,1.22,'sportkey',.018)
        line(0,8.2*s,0,14*s,4.9,'sportkey',.021)
        line(-2.46,8.2*s,2.46,8.2*s)
        for sign in (-1,1):
            line(2.45*sign,8.2*s,2.45*sign,14*s)
            line(6.6*sign,11.01*s,6.6*sign,14*s)
        bow(0,8.2*s,1.8)
        bow(0,12.425*s,6.75,-.212*s,(-pi+.212)*s,27)
        # Regulation rim height. Blue stanchion, padded wheeled base and white target.
        y=Y+16.35*s
        b(X,y,level,.99,1.66,.43,'sportink')
        b(X,y,level+.42,.61,.72,2.39,'sportseat')
        for side in (-1,1):
            a.tube((X+side*.24,y,level+1.76),(X+side*.32,Y+13.07*s,level+3.35),.091,'sportseat',6)
            b(X+side*.29,Y+14.64*s,level+3.254,.105,3.57,.169,'sportseat')
        b(X,Y+12.829*s,level+2.90,1.8,.085,1.05,'tile')
        b(X,Y+12.772*s,level+2.954,1.689,.034,.945,'pane')
        for q in (-1,1):
            b(X+q*.30,Y+12.751*s,level+3.054,.043,.027,.457,'pearl')
            b(X,Y+12.751*s,level+3.266+q*.216,.63,.027,.046,'pearl')
        b(X,Y+12.718*s,level+3.006,.167,.189,.074,'sportball')
        for i in range(12):
            u=i*pi/6
            def rim(angle):return (X+.231*cos(angle),Y+12.425*s+.231*sin(angle),level+3.05)
            a.tube(rim(u),rim(u+pi/6),.019,'sportball',5)
            a.tube(rim(u),(X+.119*cos(u+.52),Y+12.425*s+.119*sin(u+.52),level+2.65),.009,'pearl',4)
    line(-7.5,0,7.5,0,.093)
    a.tube((X,Y,level+.017),(X,Y,level+.023),1.783,'sportkey',32)
    bow(0,0,1.8)
    # Two perpendicular badminton courts, beyond the basket end-lines.
    for s in (-1,1):
        y=s*21.72
        line(-6.7,y,6.7,y,6.097,'sportkey',.022)
        for dy in (-3.05,-2.59,2.59,3.05):line(-6.7,y+dy,6.7,y+dy,.055)
        for dx in (-6.7,-5.94,-1.98,1.98,5.94,6.7):line(dx,y-3.07,dx,y+3.07,.056)
        for j in (-1,1):
            line(1.98*j,y,6.7*j,y,.055)
            b(X,Y+y+3.08*j,level,.07,.072,1.55,'sportink')
            b(X,Y+y+3.08*j,level,.54,.375,.097,'sportseat')
        b(X,Y+y,level+1.49,.042,6.21,.06,'pearl')
        for j in range(7):b(X,Y+y,level+.78+j*.101,.016,6.17,.017,'sportnet')
        for j in range(-18,19):b(X,Y+y+j*.164,level+.78,.014,.013,.72,'sportnet')


def _stands(a):
    b=a.box
    # The west passage aligns with the front stair. Four stair aisles break
    # the rows. Fold-down shells share a bench rail instead of small feet.
    for s in (-1,1):
        for level in range(9):
            x=620+s*(14.4+level*1.165)
            h=1.15+.526*(level+1)
            for bay in (-2,-1,1,2):
                y=631+(1 if bay>0 else -1)*(8.39+(abs(bay)-1)*12.26)
                b(x,y,1.146,1.166,11.08,h-1.146,'courttile')
                b(x-.11*s,y,h+.024,.519,10.79,.27,'sportink')
                shade=('sportseat','sportseat2','sportseat3')[(level//3+(abs(bay)-1))%3]
                for j in range(17):
                    pos=y+(j-8)*.634
                    # Open L-shaped spectator chair. Four visible faces only.
                    verts=[a.point(x+q*s,pos+v,z+h) for q,z in (
                        (-.41,.264),(-.41,.384),(.026,.384),(.116,.849),(.218,.85)
                    ) for v in (-.299,.299)]
                    faces=[(i,i+1,i+3,i+2) for i in (0,2,4,6)]
                    a.put(verts,faces if s>0 else [f[::-1] for f in faces],shade)
            for row in (-1,1):
                for rise in range(3):
                    b(x+s*(rise-1)*.3883,631+row*14.523,h-.526,.389,1.196,(rise+1)*.526/3,'stone')
        for q in (-1,1):
            a.tube((620+s*13.84,631+q*2.77,2.618),(620+s*24.35,631+q*2.77,7.002),.057,'metal',6)
            for i in (0,4,8):
                b(620+s*(14.25+1.166*i),631+q*2.77,1.65+i*.526,.084,.088,1.14,'metal')
    # East wall scoreboard and a school-colour banner above the seating.
    b(645.96,631,7.3,.407,13.4,4.06,'sportboard')
    b(645.71,631,10.761,.12,12.865,.16,'sportball')
    a.text('08   10:00   06',645.693,631,9.08,1.817,'lamp','W')
    b(594.051,631,7.83,.153,22.5,1.775,'red')
    a.text('厚 德 博 学    崇 实 求 新',594.162,631,8.68,1.168,'gold','E')

def _arena(a):
    b=a.box
    # 53 by 64 m. Approach is on the west side of the arena, aligned with
    # the training ground. The six-metre door gap continues into the tribune.
    b(620,631,.036,53,64,1.114,'granite')
    for s in (-1,1):
        x=620+26.34*s
        if s<0:
            for t in (-1,1):
                b(x,631+t*20.46,1.141,.322,23.08,7.45,'courttile')
                b(x-.05,631+t*20.46,1.14,.361,23.08,.669,'courtshadow')
                b(x,631+t*5.847,1.15,.219,6.081,3.657,'glass')
                for dy in (2.844,4.87,6.9,8.86):
                    b(x-.121,631+dy*t,1.15,.159,.128,3.65,'metal')
                b(593.526,631+t*5.87,3.855,.131,6.045,.11,'metal')
                b(594.368,631+t*2.90,1.149,1.65,.103,2.789,'glass')
                b(595.205,631+t*2.90,1.149,.091,.155,2.792,'metal')
                b(594.921,631+t*2.773,2.066,.071,.046,.944,'courtrim')
            b(x,631,4.75,.347,17.89,3.83,'courttile')
            b(x,631,3.916,.32,5.74,.94,'dark')
            b(593.468,631,3.897,.136,5.87,.133,'metal')
        else:
            b(x,631,1.141,.322,64.013,7.45,'courttile')
        b(x,631,8.58,.29,64,4.209,'glass')
        for h in (8.398,12.491):
            b(x,631,h,.935,64.7,.39,'rim')
        for j in range(31):
            y=631+j*2.1-31.5
            b(x,y,8.642,.53,.081,3.97,'courttile')
            if abs(y-631)>10.35:
                if j%3==0:
                    b(x+.104*s,y,.118,.878,.566,12.674,'sportwing')
                else:
                    b(x,y,2.318,.452,1.292,4.825,'blueglass')
                    b(x,y,4.772,.56,1.4,.138,'courttile')
        b(x,631,11.08,.524,63.98,.108,'metal')
        y=631+s*31.836
        b(620,y,1.149,52.48,.328,7.424,'courttile')
        b(620,y,8.573,52.48,.294,4.03,'glass')
        for k in range(-12,13):
            b(620+k*2.098,y,8.554,.103,.59,4.04,'metal')
            if k%3==0:b(620+k*2.098,y,1.149,.463,.822,11.38,'sportwing')
        for h in (1.15,8.4,12.342):
            b(620,y,h,53.03,.911,.392,'rim')
        for k in range(-3,4):
            b(620+k*6.294,y,3.095,3.83,.52,2.383,'dark')
            b(620+k*6.294,y,3.095,.14,.669,2.543,'metal')
            b(620+k*6.294,y,3.013,4.03,.869,.13,'courtrim')
    b(592.711,631,.008,2.037,20.64,1.142,'granite')
    for i in range(7):
        x=589.22+.381*i
        h=.16*(i+1)+.028
        b(x,631,.022,.389,20.64,h-.022,'granite')
        b(x-.154,631,h,.061,20.58,.003,'courtmetal')
    for side in (-1,1):
        for v in (5.537,10.141):
            y=631+side*v
            for i in (0,3,6):
                b(589.22+.381*i,y,.16*i+.108,.065,.066,1.08,'metal')
            a.tube((589.09,y,1.166),(591.63,y,2.221),.054,'metal',6)
        b(592.76,631+side*9.54,.71,.681,.739,5.014,'courtmetal')
        b(592.76,631+side*9.54,1.146,.97,1.077,.563,'stone')
    b(592.02,631,4.739,4.72,20.37,.32,'sportink')
    b(592.12,631,5.059,4.88,20.49,.164,'sportarch')
    for j in range(-4,5):
        b(591.779,631+j*2.185,4.71,2.556,.128,.065,'lamp')
    b(593.276,631,5.24,.665,17.972,2.83,'sportink')
    a.text('文 体 中 心',592.896,631,6.753,1.641,'gold','W')
    a.text('S P O R T S    C E N T R E',592.895,631,5.666,.376,'pearl','W')
    _roof(a,620,631,58.84,68.032,12.89,4.8,True)


def hall(a):
    a.group('s_hall','文体中心 · 体育馆',620,631,18,'公共',
            '从西侧主阶进入综合球馆，中间是木地板篮球场，南北两端布置羽毛球场。看台、钢桁架和场地布局按功能推定。',
            [551,612,17,620,631,5.85])
    _legacy(17,136,4)
    _legacy(53,19,4)
    b=a.box
    _wing(a,656,528,17,136,4,.09,3.86,'stone')
    _wing(a,620,472,53,19,4,.09,3.86,'courttile')
    _bridge(a,620,569.05,60.118,True)
    # The north-up exam map labels this parcel as the student activity centre.
    a.group('s_activity11','大学生活动中心',620,514,13,'公共',
            '位于东门南侧、尚学楼东侧，朝向与场馆连接按影像推定。从西侧进入招聘展览厅，楼梯通往二、三层排练厅。',
            [552,504,15,617,512,5])
    a.box(592.71,514,7.72,.245,20.83,2.33,'courtmetal')
    a.text('大学生活动中心',592.56,514,8.91,1.45,'ivory','W')
    b(620,514,.019,53,58,10.31,'courttile')
    b(620,514,.119,53.4,58.4,.566,'slate')
    b(620,514,6.685,53.43,58.416,3.86,'glass')
    for j in range(-12,13):
        b(593.192,514+j*2.29,6.623,.278,.129,4.131,'rim')
        for s in (-1,1):b(620+j*2.097,514+s*29.208,6.623,.216,.495,4.131,'rim')
        if j%2==0:
            b(593.225,514+j*2.29,0,.697,.445,10.721,'sportwing')
        else:
            b(593.245,514+j*2.29,1.015,.672,2.668,4.58,'glass')
            b(593.012,514+j*2.29,3.781,.311,2.768,.14,'metal')
    for z in (6.557,10.219):b(620,514,z,54.11,59.039,.287,'rim')
    _roof(a,620,514,56.86,62.36,10.92,3.8,False)
    a.group('s_hall','文体中心 · 主馆外墙')
    _arena(a)
    # No tree trunks within the arena envelope or through the entrance steps.
    a.trees[:]=[p for p in a.trees if not
                (588.36<a.cx+p[0]<647.16 and 598.8<a.cy-p[1]<663.4)]
    a.group('s_hall_in','体育馆 · 球场与看台')
    _field(a)
    _stands(a)
