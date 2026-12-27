"""Georeferenced entrance routes. Road widths, finishes and booths are illustrative."""
from math import hypot,atan2
from survey11 import along,plan,reference_axes,chainage,road

def ribbon(a,A,B,width,level=.076,paint=True):
    x,y=A; X,Y=B
    L=hypot(X-x,Y-y); u,v=(X-x)/L,(Y-y)/L
    angle=atan2(v,u)
    def piece(k,t,z,length,w,h,mat):
        a.box(x+k*u-t*v,y+k*v+t*u,z,length,w,h,mat,angle)
    piece(L/2,0,.002,L,width,level-.002,'road')
    if not paint:return
    for side in (-1,1):
        piece(L/2,side*(width/2-.26),level,L,.111,.009,'pearl')
        piece(L/2,side*(width/2+1.24),.007,L,2.47,.133,'walk')
        piece(L/2,side*(width/2+.08),.139,L,.15,.018,'stone')
    for k in range(4,int(L)-3,9):
        piece(k,0,level+.002,4.6,.13,.01,'tile')

def zebra(a,x,y,w,along_x=False,z=.164):
    for j in range(-int(w*.5),int(w*.5)+1):
        a.box(x+j if along_x else x,y if along_x else y+j,z,.49 if along_x else 5.0,
              5.0 if along_x else .49,.011,'tile')

def sign(a,letters,x,y,text):
    a.box(x,y,0,.102,.102,3.6,'metal')
    for scale,m,z in ((1,'pearl',2.531),(.96,'signblue',2.56)):
        a.box(x,y,z,4.14*scale,.115 if scale==1 else .133,.94*scale,m)
    for sg,f in ((1,'S'),(-1,'N')):
        letters(a,text,x,y+.071*sg,3.01,.422,'pearl',f)

def access(a,letters,id,title,street,point,heading,width):
    """Open station between the traced wall ends. Never draw a solid gate across the lane."""
    x,y=point
    dx,dy=heading
    def p(k,t):
        return x+dx*k-dy*t,y+dy*k+dx*t
    def box(k,t,z,L,W,H,mat):
        a.box(*p(k,t),z,L,W,H,mat,atan2(dy,dx))
    a.group(id,title,x,y,2.7,'入口',f'通往{street}。校门方位按学校示意图与影像定位，门宽、岗亭和门牌按场景估算。',
            [*p(-20,1.5),4.05,x,y,1.86])
    for side in (-1,1):
        t=side*width
        box(0,t,0,1.29,1.32,2.41,'pier10')
        box(0,t,2.41,1.56,1.64,.21,'cap10')
        box(0,t,.065,1.5,1.58,.33,'slate')
        box(0,t,2.62,.88,.87,.17,'lamp')
        for k in (-1.4,.48):
            box(k,side*3.04,.112,.154,.154,.86,'rail10')
            box(k,side*3.04,.79,.163,.163,.078,'tile')
    # One compact security booth off the pedestrian strip.
    t=-width+1.98
    box(-1.91,t,.064,3.14,2.44,1.01,'ivory')
    box(-1.91,t,1.074,3.092,2.38,1.42,'glass10')
    for side in (-1,1):
        for k in (-3.432,-2.24,-.41):box(k,t+1.191*side,1.07,.111,.122,1.44,'metal')
        box(-1.91,t+1.192*side,2.19,3.12,.109,.073,'metal')
    box(-1.91,t,2.47,3.6,2.97,.29,'ivory')
    box(-1.91,t,2.758,3.76,3.06,.098,'rail10')
    box(-1.91,t,2.858,3.16,2.67,.84,'bus10')
    for k,f in ((-3.502,'N' if dy>0 else 'S'),(-.32,'S' if dy>0 else 'N')):
        if dx:f='W' if k<-1 else 'E'
        letters(a,title,*p(k,t),3.27,.365,'pearl',f)
    # Reserve a 7 m wide strip through old scattered trees.
    a.trees[:]=[q for q in a.trees if not (
        abs((a.cx+q[0]-x)*dy-(a.cy-q[1]-y)*dx)<3.6 and
        abs((a.cx+q[0]-x)*dx+(a.cy-q[1]-y)*dy)<35)]

def municipal(a,letters,boulevard):
    axes=reference_axes()
    if a.n:
        # Dual carriageway centrelines on Yuhua are separately mapped.
        north=road('n',151283354,0,38,633)
        south=road('n',473513821,0,38,633)
        ribbon(a,*north,12.8,.081)
        ribbon(a,*south,12.8,.081)
        a.poly([north[0],north[1],south[1],south[0]],.002,.062,'road')
        # Keep the median broken at intersections, not at arbitrary intervals.
        for x0,x1 in ((89,193),(222,584)):
            p,q=(along(axes['n_yuhua'],0,x) for x in (x0,x1))
            a.stripe(p,q,18.8,.065,.122,'curb')
            a.stripe(p,q,18.3,.187,.067,'lawn')
            for i in range(x0+6,x1-4,14):
                x,y=along(axes['n_yuhua'],0,i)
                a.tree(x,y,6.5,'plane',.254)
        for x in range(94,593,37):
            if abs(x-208)<18:continue
            for k,sg in ((north,-1),(south,1)):
                _,y=along(k,0,x)
                lane=y+sg*7.55
                a.box(x,lane,.08,.119,.119,8.11,'metal')
                a.tube((x,lane,7.24),(x,lane-sg*1.64,8.17),.059,'metal',5)
                a.box(x,lane-sg*1.64,8.15,.363,.922,.105,'lamp')
        ribbon(a,*axes['n_zhufeng'],12.35,.083)
        ribbon(a,*axes['n_xiangjiang'],12.9,.085)
        ribbon(a,*axes['n_tianshan'],23.8,.091)
        x,y=along(axes['n_yuhua'],0,208)
        a.box(x,y,.151,5.6,55,.011,'road')
        zebra(a,x,y,51)
        x,y=along(axes['n_xiangjiang'],0,217.5)
        zebra(a,x,y,13,z=.103)
        # Continue both pavements to the public edge and plant street rows
        # behind their curbs. Keep the approach to the dorm lane open.
        A,B=axes['n_xiangjiang']
        a.stripe((A[0],A[1]+11.2),(B[0],B[1]+11.2),6.8,.01,.119,'walk')
        for x in range(105,586,12):
            if abs(x-217.5)<14:continue
            _,sy=along((A,B),0,x)
            a.tree(x,sy+10.1,7.32+1.4*((x//12)%3),'plane',.132)
        for y0 in range(109,521,13):
            wx,_=along(axes['n_zhufeng'],1,y0)
            a.tree(wx-9.8,y0,7.4+(y0%3),'poplar',.018)
        sign(a,letters,230,y-7.77,'湘 江 道')
        sign(a,letters,97,526,'珠峰大街')
        sign(a,letters,594,370,'天山大街')
        return
    # Use the mapped road centrelines, not the decorative residential strips.
    z,x=axes['s_zhufeng'],axes['s_xueyuan']
    for seg,axis,width,windows,crosses,seed in (
        (z,1,24,[(48,69),(335,409),(418,454),(900,933),(1117,1142)],[377,917],6),
        (x,0,20,[(392,430),(711,755)],[410.4,734],9)):
        ranges=[(chainage(seg,axis,l),chainage(seg,axis,r)) for l,r in windows]
        boulevard(a,*seg,width,ranges,[chainage(seg,axis,q) for q in crosses],seed)
    # Huai'an East Rd is represented by two traces, one per carriageway.
    for j,way in enumerate((204167724,473514326)):
        line=plan('s',way)
        first=along(line,0,52.8);last=along(line,0,749)
        middle=sorted([p for p in line if 52.8<p[0]<749],key=lambda p:p[0])
        pts=[first,*middle,last]
        for p,q in zip(pts,pts[1:]):
            if hypot(q[0]-p[0],q[1]-p[1])>.4:ribbon(a,p,q,10.8,.079+j*.004)
    # West-side street turns gently southwest after the northwestern plot.
    line=plan('s',594126408)
    pts=[along(line,1,410),*sorted([p for p in line if 50<p[1]<410],key=lambda p:-p[1]),along(line,1,50)]
    for p,q in zip(pts,pts[1:]):ribbon(a,p,q,12,.082)
    # North verge carried past the gate. Keep Huai'an North gate sightlines.
    a.stripe((70,32),(710,18),11,.012,.119,'walk')
    for x in range(86,695,13):
        if abs(x-350)<13:continue
        _,sy=along(plan('s',204167724),0,x)
        a.tree(x,sy-10.04,7.8+.6*(x%4),'plane',.133)
    sign(a,letters,82,277,'封龙大街')
    sign(a,letters,372,65,'槐安东路')
    # The cross street begins ~60m south of the campus axis.
    start,stop=axes['s_lijiang']
    far=along((start,stop),0,767)
    ribbon(a,start,far,18,.096)
    a.box(732,436,.152,16.36,18,.017,'road')
    a.box(350,47,.154,5.6,28,.011,'road')
    zebra(a,350,47,27,z=.169)
    # Remove a narrow strip of planting on the real east/south approaches.
    a.trees[:]=[t for t in a.trees if not (
        (abs(a.cx+t[0]-410.4)<3.8 and a.cy-t[1]>1118) or
        (a.cx+t[0]>692 and abs(a.cy-t[1]-377)<4.5))]

def extra_entrances(a,letters):
    if a.n:
        access(a,letters,'n_south11','北区南门','湘江道',(217.5,543.29),(0,1),6.5)
        a.box(217.5,544,.061,8.7,9.1,.043,'road')
        return
    access(a,letters,'s_north11','南区北门','槐安东路',(350,74.33),(0,-1),11.65)
    a.box(350,64,.066,11,18,.057,'road')
    access(a,letters,'s_se11','南区东南门','珠峰大街南段',(708.35,917),(1,0),10.5)
    a.box(709,917,.052,19,9.2,.067,'road')
    a.group('s_cross11','漓江道口',*plan('s',158845605)[0],2.2,'入口',
        '漓江道从珠峰大街向东延伸。路口位于主校门以南约 60 米，详见 OSM 道路中心线。',[694,449,5,742,436,3])
    # A road sign gives the guide target a native 3D landmark.
    sign(a,letters,742,448,'漓 江 道')
