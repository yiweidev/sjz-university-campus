"""East approach and central promenade in the south survey frame.

The paving joint rhythm, three-flag composition and discontinuous topiary
islands follow the school's east view. Bed centres and the dry-deck centre
are read from the local aerial, not surveyed engineering points.
"""
from math import cos, sin, pi, hypot, sqrt
from random import Random

from base import palette, R
from detail import pennant, rock_monument

palette.update(axisPave='b8bab8',axisRed='9d736b',axisGrate='373d40',
               axisWet='848f94',axisRing='b6b0a7',axisGranite='c3b6aa',
               axisRim='e4dfd6',axisSoil='5b4838',axisTurf='79934c',
               leafShade='304d28',leafFresh='607d36',leafOlive='4d6b33',
               leafTip='718c42',pineDeep='224a38',pineMid='335944',
               pineLight='42684a',bark11='655142',bronze11='a6804c',
               stepLight='f9e1a4',letterRed='9a261c',slabGrey='777b7b',
               axisJet='647f88',deckBrass='b99c5c',axisLamp='e7f3f5')

STONE_X=571.
FOUNTAIN=(384.,377.)
BEDS=(409,421,433,445,457,501,513,525,537,549)
TAU=2*pi


def crown(a,x,y,z,rx,ry,rz,seed,tones=('leafShade','leafOlive','leafFresh'),n=11,flat=.83):
    """A clipped, lobed canopy with a much darker undercut and a tapered rim."""
    rng=Random(seed)
    loops=[]
    for level,(height,scale) in enumerate(((-.96,.56),(-.46,.955),(.28,1.0),(flat,.74))):
        ring=[]
        for i in range(n):
            angle=TAU*(i+.13*(level%2))/n
            r=scale*rng.uniform(.918,1.052)
            ring.append(a.point(x+r*rx*cos(angle),y+r*ry*sin(angle),z+rz*(height+rng.uniform(-.092,.092))))
        loops.append(ring)
    for j in range(3):
        a.put(loops[j]+loops[j+1],
              [(i,i+n,n+(i+1)%n,(i+1)%n) for i in range(n)],tones[j])
    a.put(loops[0],[tuple(range(n))],tones[0])
    a.put(loops[-1]+[a.point(x,y,z+rz)],
          [(i,n,(i+1)%n) for i in range(n)],tones[-1])


def edging(a,x,y,w,d,z=.157):
    """Low granite curb, narrow planting reveal and turf."""
    b=a.box
    b(x,y,z-.08,w,d,.205,'axisGranite')
    b(x,y,z+.118,w-.32,d-.32,.022,'axisSoil')
    b(x,y,z+.137,w-.55,d-.55,.018,'axisTurf')
    for i in (-1,1):
        b(x+i*(w/2-.088),y,z+.119,.165,d,.026,'axisRim')
        b(x,y+i*(d/2-.088),z+.119,w-.36,.165,.026,'axisRim')


def garden(a,x,y,k):
    # Short evergreens, with a continuous view above and underneath foliage.
    rng=Random(7603+k)
    edging(a,x,y,8.98,13.6)
    for s in (-1,1):
        for j in (-1,1):
            xx=x+2.46*s
            yy=y+3.82*j
            crown(a,xx,yy,.605,1.42,2.24,.368,k*36+(s+1)*3+j)
            crown(a,x+1.37*s,y+2.61*j,.682,1.55,1.52,.432,k*29+(s+1)*3+j,
                  ('leafShade','leafFresh','leafTip'),9)
        for j in (-1,1):
            xx=x+3.82*s
            yy=y+5.83*j
            a.box(xx,yy,.307,.157,.157,.463,'axisGrate')
            a.box(xx,yy,.67,.198,.198,.095,'stepLight')
            a.box(xx,yy,.763,.214,.214,.039,'axisGrate')
    pine=('pineDeep','pineMid','pineLight')
    # Pine cut into asymmetric cloud pads, not the avenue's large tree assets.
    u=x+rng.uniform(-.17,.17)
    a.tube((x,y,.277),(u,y+.18,2.25),.123,'bark11',8)
    for j in range(8):
        theta=TAU*j*.38197+k*2.09
        r=1.48-.095*j
        xx=u+r*cos(theta)
        yy=y+1.21*r*sin(theta)
        h=1.16+j*.201+rng.uniform(-.09,.09)
        a.tube((u,y,max(.37,h-.75)),(xx,yy,h-.066),.053,'bark11',6)
        crown(a,xx,yy,h,rng.uniform(.72,1.13),rng.uniform(.87,1.26),.335,k*493+j,pine,10)
    crown(a,u,y,2.89,.972,1.16,.421,391+k,pine)


def centre_bed(a):
    x,y=479,377
    edging(a,x,y,14.45,12.51)
    for s in (-1,1):
        for i in range(5):
            crown(a,x-4.8+i*2.4,y+4.74*s,.602,1.41,.868,.317,72+i+s)
        for j in range(-1,2):
            crown(a,x+s*5.64,y+2.49*j,.62,.899,1.47,.392,72+j+s)
    for i in range(22):
        theta=i*TAU/22
        crown(a,x+3.81*cos(theta),y+2.95*sin(theta),.565,1.062,.772,.319,812+i,
              ('#5d393b','#944645','#b05c53') if i%3 else ('leafShade','leafFresh','leafTip'),7)
    crown(a,x,y,.784,2.91,2.22,.509,303,('leafShade','leafFresh','leafTip'))


def paving(a):
    b=a.box
    # Match the granite grid over the broad pedestrian axis. The wet circle
    # sits above the inlays so it never shares their top surface.
    b(490,377,.025,405,51,.13,'axisPave')
    for i in range(-23,75):
        x=384+4*i
        b(x,377,.155,.171 if i%4 else .224,51,.009,'axisRed')
    for i in range(-6,7):
        b(490,377+4*i,.155,405,.177 if i else .235,.013,'axisRed')
    for y in (351.86,402.14):
        b(490,y,.155,405,.27,.023,'axisGrate')
    for x in (579.3,580.74):
        b(x,377,.154,.234,50.4,.024,'axisGrate')
    for k,x in enumerate(BEDS):
        garden(a,x,377,k)
    centre_bed(a)
    # Two traffic lanes continue east of the transverse campus road.
    for x in (610,628,646):
        edging(a,x,377,14.35,3.38)
        for j in range(7):
            crown(a,x-5.52+j*1.85,377,.677,1.31,1.19,.388,1187+j+int(x))
    for y in (367.5,386.5):
        for j in range(10):
            b(602.5+8*j,y,.169,3.86,.124,.014,'pearl')
    for i in range(-6,7):
        b(588,377+i*3.13,.167,3.86,.41,.013,'axisRim')


def dry_deck(a):
    """Level, walkable dry deck. The animated water is a local Web effect."""
    x,y=FOUNTAIN
    b,t=a.box,a.tube
    # Top faces meet without overlapping. Horizontal annuli project cleanly
    # down to the GLB and keep a level pad for walking and riding.
    n=96
    def band(inner,outer,mat,z=.194):
        ring=[a.point(x+r*cos(i*TAU/n),y+r*sin(i*TAU/n),z)
              for r in (inner,outer) for i in range(n)]
        a.put(ring,[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)],mat)
    t((x,y,.112),(x,y,.188),11.06,'axisRing',n)
    inner=.036
    for radius in (1.82,4.32,7.12,9.98):
        band(inner,radius-.162,'axisWet')
        band(radius-.162,radius+.162,'axisGrate')
        for s in (-1,1):band(radius+s*.173-.013,radius+s*.173+.013,'slabGrey',.196)
        inner=radius+.162
    band(inner,10.87,'axisRing')
    band(10.87,11.05,'deckBrass')
    for ring,(radius,count) in enumerate(((0,1),(1.82,12),(4.32,16),(7.12,24),(9.98,32))):
        for j in range(count):
            theta=TAU*j/count
            xx=x+radius*cos(theta)
            yy=y+radius*sin(theta)
            t((xx,yy,.188),(xx,yy,.210),.142,'slabGrey',10)
            t((xx,yy,.210),(xx,yy,.217),.093,'deckBrass',8)
            t((xx,yy,.217),(xx,yy,.219),.046,'axisJet',8)
            if ring>0 and not j%2:
                q=theta+.5*TAU/count
                u=x+radius*cos(q)
                v=y+radius*sin(q)
                t((u,v,.187),(u,v,.204),.16,'axisGrate',10)
                t((u,v,.204),(u,v,.207),.122,'axisLamp',10)


def gateway(a):
    b,t=a.box,a.tube
    x=STONE_X
    a.group('s_gate','东门校名石',x,377,4,'入口',
            '东门入校后，校名石和三根旗杆立在广场东端。经过两列修剪成云片的常青树，沿主轴向西抵达旱喷泉和图书馆。',
            [x+41,386,5.45,x-2,377,4.26])
    b(x-1,377,.144,6.1,20.62,.119,'slabGrey')
    b(x-1,377,.263,5.57,20.14,.083,'axisTurf')
    b(x,377,.346,3.21,18.4,.146,'axisGranite')
    rock_monument(a,x,377,.492,2.54,17.7,2.92,'granite','E')
    a.text('石 家 庄 学 院',x+1.309,377,1.98,2.35,'letterRed','E')
    for yy in (370,374.5,379.5,384):
        b(x+1.63,yy,.329,.31,.43,.09,'slate')
        b(x+1.607,yy,.419,.205,.34,.037,'lamp')
    # Looking west from the east gate, south is left, north is right.
    for j,(dy,colour) in enumerate(((-3.49,'#339cba'),(0,'#d22e2c'),(3.49,'#982422'))):
        v=377+dy
        h=(16.67,18.23,16.67)[j]
        b(x-3.09,v,.346,1.08,1.08,.324,'axisRim')
        t((x-3.09,v,.67),(x-3.09,v,h),.081,'metal',10)
        t((x-3.09,v,.672),(x-3.09,v,1.08),.148,'slabGrey')
        t((x-3.09,v,h),(x-3.09,v,h+.159),.118,'gold')
        pennant(a,x-3.09,v,h,colour,.72*j)


def preserve_planting_stream():
    # Keep the seed of every pre-existing southern tree after the three
    # old placeholder shrubs on the library forecourt were removed.
    for _ in range(3):
        R.randrange(100000000)
