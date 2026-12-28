"""Campus sport facilities. Site coordinates in metres, x east, y south."""
from math import atan2, cos, hypot, sin, radians, pi
from survey11 import plan

WHITE = '#f5efd6'
LINE = '#ffe0c4'
GREEN = ['#46885a', '#549760']
TRACK = '#b55649'
RUNOFF = '#8caaa4'
FENCE = '#416f6b'


class Frame:
    def __init__(self, api, x, y, a=0):
        self.api, self.x, self.y, self.a = api, x, y, a
        self.c, self.s = cos(a), sin(a)

    def pt(self, x, y, *z):
        return (self.x + x*self.c-y*self.s, self.y+x*self.s+y*self.c, *z)

    def box(self, x,y,z,w,d,h,m, a=0):
        self.api.box(*self.pt(x,y),z,w,d,h,m,self.a+a)

    def tube(self, a,b,r,m,n=6):
        self.api.tube(self.pt(*a),self.pt(*b),r,m,n)

    def poly(self, pts,z,h,m):
        self.api.poly([self.pt(x,y) for x,y in pts],z,h,m)

    def arc(self,x,y,r,lo,hi,n,z=.25,w=.18,m=WHITE):
        # The two paths describe a single simple polygon, including the flat caps.
        path=[]
        for rad,seq in [(r+w/2, range(n+1)), (r-w/2,range(n,-1,-1))]:
            for i in seq:
                a=lo+(hi-lo)*i/n
                path.append((x+rad*cos(a),y+rad*sin(a)))
        self.poly(path,z,.016,m)


def _capsule(radius, half, n=24):
    return [(radius*cos(a),y+radius*sin(a))
            for y,start in [(-half,-pi),(half,0)]
            for i in range(n+1) for a in [start+pi*i/n]]


def _mapped_pitch(api, way):
    """Fit one orthogonal field to the four projected OSM corner points.

    The two ways start at different corners. Average the opposed touchlines
    and goal lines in the same direction, independent of winding. The local
    +x axis points east, and +y is its clockwise normal in the plan frame.
    """
    points=plan('s',way)
    if len(points)!=4:
        raise ValueError(f'Expected four field corners for OSM way/{way}')
    edges=[]
    for (x,y),(u,v) in zip(points,points[1:]+points[:1]):
        dx,dy=u-x,v-y
        edges.append((hypot(dx,dy),dx,dy))
    edges.sort()
    width=(edges[0][0]+edges[1][0])*.5
    length=(edges[2][0]+edges[3][0])*.5
    if not (60<width<76 and 95<length<115):
        raise ValueError(f'Unexpected football pitch dimensions for way/{way}')
    # A long edge (dx,dy) contributes the perpendicular (dy,-dx).
    ux=uy=0
    for i,(size,dx,dy) in enumerate(edges):
        if i>=2:
            dx,dy=dy,-dx
        factor=(1 if dx>=0 else -1)/size
        ux+=dx*factor
        uy+=dy*factor
    cx=sum(p[0] for p in points)*.25
    cy=sum(p[1] for p in points)*.25
    return Frame(api,cx,cy,atan2(uy,ux)),width,length


def _fence(f,x1,y1,x2,y2,height,ground=.16):
    distance=((x2-x1)**2+(y2-y1)**2)**.5
    count=max(1,round(distance/5.5))
    for i in range(count+1):
        x,y=x1+(x2-x1)*i/count,y1+(y2-y1)*i/count
        f.box(x,y,ground,.092,.092,height,FENCE)
    for z in [ground+.25, ground+height-.04]:
        f.tube((x1,y1,z),(x2,y2,z),.054,FENCE,4)


def _flood(f,x,y,h=18):
    side=1 if x<0 else -1
    f.box(x,y,.14,.94,.94,.55,'#a1a5a1')
    f.tube((x,y,.65),(x,y,h),.17,'metal',8)
    f.box(x,y,h-.18,.36,3.1,1.3,'#536469')
    for dy in (-1.08,-.36,.36,1.08):
        for dz in (0,.61):
            f.box(x+.19*side,y+dy,h+dz,.14,.61,.44,'lamp')


def _goal(f,side,half_length):
    y=half_length*side
    for s in (-1,1):
        f.box(3.66*s,y,.24,.13,.13,2.49,WHITE)
        f.box(3.66*s,y+side,.25,.09,2,.1,WHITE)
        f.tube((3.66*s,y,2.66),(3.66*s,y+2*side,.29),.039,WHITE,4)
    f.box(0,y,2.67,7.46,.13,.13,WHITE)
    f.box(0,y+2*side,.25,7.38,.1,.1,WHITE)
    # A light, slightly sloped net, open toward the pitch.
    for i in range(-6,7):
        f.tube((i*.54,y,2.68),(i*.54,y+2*side,.30),.017,'#c4d1c6',4)
    for i in range(1,5):
        f.box(0,y+i*.4*side,2.68-i*.476,7.3,.034,.034,'#d7dece')


def _pitch(f,width=68,length=105):
    # Keep the goal, penalty area, spot and centre circle in metres. Only
    # the perimeter and the lengths of the turf strips vary between pitches.
    half_w,half_l=width*.5,length*.5
    band=length/14
    spot=half_l-11
    f.box(0,0,.20,width+2,length+3,.018,'#417c54')
    for i in range(14):
        f.box(0,band*(i-6.5),.218,width,band,.022,GREEN[i%2])
    f.box(0,0,.24,width-.2,.19,.018,WHITE)
    for a in (0,pi):
        f.arc(0,0,9.15,a,a+pi,16,.24,.2)
    f.box(0,0,.24,.45,.45,.02,WHITE)
    for s in (-1,1):
        f.box(half_w*s,0,.24,.20,length+.2,.015,WHITE)
        f.box(0,half_l*s,.24,width-.2,.20,.018,WHITE)
        f.box(0,spot*s,.24,.42,.42,.016,WHITE)
        for box_w,dep in ((40.32,16.5),(18.32,5.5)):
            for edge in (-1,1):
                f.box(edge*box_w/2,s*(half_l-dep/2),.24,.18,dep-.2,.019,WHITE)
            f.box(0,s*(half_l-dep),.24,box_w+.18,.18,.019,WHITE)
        f.arc(0,spot*s,9.15,-pi*s/2-.918,-pi*s/2+.918,10,.24)
        _goal(f,s,half_l)
        for edge in (-1,1):
            f.box(half_w*edge,half_l*s,.25,.048,.048,1.48,WHITE)
            f.box((half_w+.21)*edge,half_l*s,1.43,.42,.05,.29,'#eab949')


def _track(f,main,width=68,length=105):
    f.box(0,0,0,108,186,.16,RUNOFF)
    f.poly(_capsule(48.55,42.2),.16,.02,TRACK)
    f.poly(_capsule(36.38,42.2),.18,.02,'#bb6651')
    f.box(-42.4 if main else 42.4,0,.18,10.8,123,.013,'#bd5c4c')
    for i in range(9):
        r=36.5+1.22*i
        for side in (-1,1):
            thick=.31 if i in (0,8) else .21
            f.box(side*r,0,.20,thick,84.4,.02,LINE)
            a=0 if side==1 else -pi
            f.arc(0,side*42.2,r,a,a+pi,24,.20,thick,LINE)
    xsign=-1 if main else 1
    for y in (-59,-42,42,51):
        f.box(41.38*xsign,y,.221,9.76,.18,.014,LINE)
    for i in range(9):
        f.box((36.5+i*1.22)*xsign,-50.7,.20,.108,16.98,.02,LINE)
    for i in range(8):
        r=37.11+i*1.22
        a=-.048*i
        f.box(r*cos(a),-42.2+r*sin(a),.22,1.18,.2,.015,WHITE,a)
    _pitch(f,width,length)
    for s in (-1,1):
        _fence(f,-52,92*s,52,92*s,2.4)
        _fence(f,53*s,-89,53*s,89,1.5)
        for t in (-1,1):
            _flood(f,51.5*s,78*t)
    # Scoreboard at the north bend.
    f.box(0,-91,3.7,9,.38,3.8,'#364857')
    for s in (-1,1):
        f.box(s*3,-91,.16,.22,.22,3.55,'metal')
        f.box(s*2,-90.78,4.2,3,.08,2.6,'#223942')


def _tribune(f):
    def arch(y):
        return 16.15-4.12*(y/72)**2
    f.box(0,0,0,28,151,.28,'#babcb2')
    f.box(-9,0,.28,8,132,6.9,'#79909e')
    f.box(-13.05,0,4,.15,131,2,'glass')
    # Three long banks of raked seats broken into six blocks by aisles.
    for i in range(14):
        x=12-i*1.25
        top=1+.47*i
        f.box(x,0,.28,1.25,130,top-.28,'#d6d9d2')
        for j in range(6):
            y=(j-2.5)*21.5
            f.box(x-.28,y,top,.67,19,.32,['#447ea9','#4075a5','#73a5c1'][(i//4+j//2)%3])
    f.box(12.8,0,.3,.3,132,.92,'#386690')
    for y in (-66,-44,-22,0,22,44,66):
        f.box(-10.8,y,6.9,.55,.62,5,'ivory')
        f.tube((-10.8,y,8.1),(3,y,12.74),.18,'ivory')
        f.tube((-12,y,11.8),(10.5,y,13.3),.24,'ivory')
        for x,z in [(-7,12.15),(0,12.65),(7,13.1)]:
            f.tube((x,y,z),(x,y,arch(y)-.18),.11,'metal')
    # Metallic folded roof: the roofline tapers towards both ends.
    for i in range(48):
        y=-70.5+3*i
        w=26-7*(y/72)**2
        z=arch(y)
        f.box(-13+w/2,y,z-.42,w,3,.42,'#90b2cc' if i%5 else '#abc7dc')
        f.box(-13+w/2,y-1.4,z,w,.13,.10,'#cbdbe0')
    for i in range(24):
        y=-72+i*6
        for x,off in ((-13,0),(13,-7)):
            f.tube((x+off*(y/72)**2,y,arch(y)),(x+off*((y+6)/72)**2,y+6,arch(y+6)),.32,'ivory',6)
        f.tube((-11,y,arch(y)+5*(1-(y/72)**2)),(-11,y+6,arch(y+6)+5*(1-((y+6)/72)**2)),.215,'ivory',6)
        if i>0 and i%2==0:
            f.tube((-11,y,arch(y)+5*(1-(y/72)**2)),(9-7*(y/72)**2,y,arch(y)),.064,'ivory',4)


def _courts(api,x,y,n,width=19,d=34,blue=False,game="basket"):
    f=Frame(api,x+width*n/2,y+d/2)
    f.box(0,0,0,width*n,d,.15,'#cc9476' if not blue else '#7599b6')
    for i in range(n):
        cx=(i-(n-1)/2)*width
        if game!="basket":
            tennis=game=="tennis"
            W,H=(10.97,23.77) if tennis else (9.,18.)
            f.box(cx,0,.15,W+1.1,H+2.27,.018,"#447999" if tennis else "#bb7252")
            for s in (-1,1):
                f.box(cx+s*W/2,0,.17,.069,H,.01,WHITE)
                f.box(cx,s*H/2,.17,W,.079,.01,WHITE)
                f.box(cx,s*(6.4 if tennis else 3),.17,W,.073,.011,WHITE)
                if tennis:f.box(cx+s*4.117,0,.17,.058,H,.011,WHITE)
                f.box(cx+s*(W/2+.57),0,.17,.1,.1,1.071 if tennis else 2.52,FENCE)
            if tennis:f.box(cx,0,.17,.054,12.8,.011,WHITE)
            h=1.12 if tennis else 2.61
            f.box(cx,0,h,W+1.14,.047,.065,WHITE)
            f.box(cx,0,h-.86,W+1.14,.032,.86,"net14")
            continue
        w=width*.79
        length=d*.83
        f.box(cx,0,.15,w,length,.021,'#57968a' if not blue else '#497da6')
        f.box(cx,0,.171,w-.14,.14,.018,WHITE)
        for side in (-1,1):
            start=0 if side<0 else pi
            f.arc(cx,0,1.77,start,start+pi,6,.171,.16,WHITE)
            f.box(cx+side*w/2,0,.171,.14,length,.018,WHITE)
            f.box(cx,length*side/2,.171,w+.12,.14,.018,WHITE)
            f.box(cx,side*(length/2-2.67),.171,4.55,5.19,.017,'#c27b5e' if not blue else '#5c98b7')
            f.box(cx,side*(length/2-5.35),.171,4.67,.15,.016,WHITE)
            f.arc(cx,side*(length/2-1.5),w*.422,start,start+pi,9,.171,.14,WHITE)
            # Freestanding hoop, backboard and cantilever.
            f.box(cx,side*(length/2+.72),.15,.23,.23,3.05,FENCE)
            f.box(cx,side*(length/2-.26),3.15,.18,2.10,.18,FENCE)
            f.box(cx,side*(length/2-1.26),2.92,1.86,.09,1.10,WHITE)
            f.box(cx,side*(length/2-1.55),3.04,.47,.51,.078,'#d86135')
    for s in (-1,1):
        _fence(f,s*(width*n/2-.12),-d/2+.5,s*(width*n/2-.12),d/2-.5,2.95)
        if not api.n:
            f.box(s*(width*n/2-.12),0,.32,.024,d-1,2.71,"net14")
            for t in (-1,1):
                _fence(f,t*1.64,s*(d/2-.43),t*(width*n/2-.12),s*(d/2-.43),2.95)
                f.box(t*(width*n/4+.76),s*(d/2-.43),.32,width*n/2-1.76,.029,2.71,"net14")
    for i in range(0,n+1,2):
        f.box((i-n/2)*width,-d/2+.4,.15,.15,.15,8.3,'metal')
        f.box((i-n/2)*width,-d/2+.4,8.3,1.03,.38,.53,'lamp')


def build_sports(api,north=False):
    if north:
        _track(Frame(api,454,284,radians(-16.1)),False)
        _courts(api,332,158,3,15,30)
        _courts(api,332,192,3,14.4,32,True)
        _courts(api,377,156,3,18,32)
        api.group('n_adjacent11','东南侧校界外 · 相邻地块球场')
        _courts(api,529,443,2,16,35)
        small=Frame(api,495,419,pi/2)
        small.box(0,0,0,45,100,.15,'#c97f6c')
        small.poly(_capsule(17,22,16),.15,.035,'#739553')
        small.box(0,0,.185,33,.18,.02,WHITE)
        for s in (-1,1):
            small.box(0,31*s,.185,25,.17,.02,WHITE)
            small.box(s*12.5,0,.185,.17,62,.018,WHITE)
        return

    track,w,h=_mapped_pitch(api,1296659409)
    api.group('s_sport','田径场',track.x,track.y,3,'运动','西场环形跑道包围足球内场，蓝白拱形看台在西侧。向北是成排的球类场地，向东可到训练场。',[564,976,167,track.x,track.y,2])
    _track(track,True,w,h)
    _tribune(Frame(api,*track.pt(-70,0),track.a))
    field,w,h=_mapped_pitch(api,1296659408)
    api.group('s_pitch','足球训练场',field.x,field.y,2,'运动','东侧训练场与田径场由林荫道分隔，南端与学生生活区相接。',[701,888,146,field.x,field.y,1])
    # The rotated surface and its rails must clear the west footpath at x=464
    # and the approach from the north ending at (478,640).
    field.box(0,-9,0,106,198,.16,'#c4b6a2')
    field.poly(_capsule(48,39),.16,.04,'#94ad7b')
    _pitch(field,w,h)
    for side in (-1,1):
        _fence(field,52*side,-104,52*side,88,2.2)
        _fence(field,-49.7,89*side,49.7,89*side,2.55)
        for t in (-1,1):
            _flood(field,51*side,t*64,16)
    _courts(api,264,556,4,17,33,True,"tennis")
    _courts(api,270,590,5,17,31,False,"volley")
    _courts(api,270,622,6,17,33)
    _courts(api,270,656,7,17.65,36)
