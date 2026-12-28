"""Small-scale, metre-based campus features and planting.

Building envelopes are separate from optional hardware. Positions of the paths
in the living area follow the image frame. Furnishings are representative.
"""
from math import sin, cos, pi, hypot
from random import Random
from base import R, palette
from axis11 import crown
from detail import magnolia_lamp, bench
from facades11 import condenser

palette.update(gardenStone11='bcb5a7',park11='a0988f',gardenWood11='765845',
               gardenBed11='5f6b3e',gardenJoint11='9a8778',pinstripe11='c9c5b8',
               respipe11='9daca8',resgrey11='969b99',resInk11='154c4e',
               sticker11='c1d0c9',paint11='e8e0c9',letterbox11='365f57',
               rope11='acad9e',line11='f5f1e2',dark11='263338',slate11='646c6e',
               tileCool11='cad0cb',gardenWell11='b4aea3',redbud11='bc667b',
               spring11='e0baaa',juniper11='226349',poolTile11='bead9d',
               cream11='f4ebd3',yellow11='dfaa4d',banner11='9f3035')


def residence_threshold(a,x,y):
    """Unobstructed lobby, numbered by wing and row, not invented addresses."""
    b=a.box
    # Canopy sill, side supports, drain, light and outer door surround.
    for s in (-1,1):
        x1=x+s*2.198
        b(x1,y+8.591,.131,.464,.37,3.776,'libAsh11')
        b(x1,y+8.734,.114,.488,.202,.517,'slate11')
        b(x+s*2.517,y+9.169,.119,.176,.192,2.803,'resrail')
        b(x+s*2.517,y+9.169,.119,.278,.301,.304,'resgrey11')
        b(x+s*1.958,y+8.707,2.822,.586,.44,.058,'reslight')
        b(x+s*2.68,y+9.1,3.061,.087,2.181,.094,'libAsh11')
        b(x+s*2.248,y+9.441,.017,1.062,1.305,.062,'gardenStone11')
        # Small end blocks to stop cycles cutting across the doorway.
        b(x+s*2.13,y+10.86,.055,.253,.232,.62,'resgrey11')
        b(x+s*2.13,y+10.86,.667,.26,.234,.062,'pinstripe11')
        b(x+s*2.13,y+10.86,.732,.257,.234,.082,'resgrey11')
        # Water barrier and skirt around the footprint.
        for sign in (-1,1):
            b(x+s*20.79,y+sign*8.867,.006,36.93,.713,.061,'gardenStone11')
            b(x+s*20.79,y+sign*8.511,.048,36.93,.099,.269,'resgrey11')
            b(x+s*20.79,y+sign*9.296,.052,36.92,.13,.013,'libSlit11')
        b(x+s*39.027,y,.061,.218,17.36,.48,'resgrey11')
        # A shallow return and two projecting stairwell piers on each end wall.
        for v in (-1,1):
            b(x+s*39.113,y+v*1.72,.186,.39,.452,19.26,'resmetal')
        for f in range(6):
            z=.168+f*3.23
            b(x+s*39.063,y,z+.709,.143,2.891,1.933,'resglass')
            b(x+s*39.176,y,z+.683,.177,.106,1.97,'resmetal')
            b(x+s*39.181,y,z+2.096,.191,2.952,.065,'resmetal')
            b(x+s*39.192,y,z+.622,.306,2.985,.097,'resmetal')
            b(x+s*38.761,y,z+.769,.097,2.103,1.71,'resglass')
    # A dark red over-door transom is kept visible from the far lane.
    b(x,y+9.96,2.934,5.54,.14,.172,'resInk11')
    b(x,y+9.968,2.851,5.5,.143,.075,'libAsh11')
    b(x,y+8.654,4.003,4.805,.241,.108,'resgrey11')
    b(x,y+9.703,.086,3.517,.379,.014,'granite')
    # The ground-floor residential assistant's counter.
    b(x+1.879,y+5.11,1.226,.088,.686,.398,'dark11')
    b(x+1.832,y+5.11,1.259,.009,.606,.331,'resglass')
    b(x+1.891,y+5.11,1.201,.115,.112,.12,'slate11')
    b(x+1.892,y+5.11,1.211,.287,.272,.025,'resrail')
    b(x+1.637,y+4.276,1.215,.246,.419,.058,'resjade')
    b(x+1.637,y+4.276,1.27,.247,.421,.023,'cream11')
    b(x+2.177,y+5.208,1.877,.047,1.113,.448,'resInk11')
    a.text('公寓值班室',x+2.129,y+5.208,2.1,.175,'pearl','W')
    # Parcel slots fitted to the western wall, clear of the stairwell.
    b(x-2.058,y+6.89,.178,.263,1.634,1.834,'resrail')
    for row in range(4):
        for k in range(4):
            v=y+6.31+k*.387;z=.266+row*.419
            b(x-1.906,v,z,.065,.367,.396,'resjade' if row%2 else 'resmetal')
            b(x-1.865,v,z+.279,.01,.127,.036,'letterbox11')
    for u in (-.86,.86):
        b(x+u,y+7.54,.169,1.677,1.076,.013,'resInk11')
    # Bulletin board papers, with tapes and lines; no names or personal data.
    for i,col in enumerate(('ivory','paint11','rescloth','libAsh11')):
        v=y+3.449+i*.507
        b(x-2.049,v,1.337,.022,.409,.602,col)
        b(x-2.034,v,1.901,.012,.146,.055,'yellow11')
        for l in range(4):
            b(x-2.034,v,1.425+l*.105,.008,.283-.027*(l%3),.016,'resrail')
    # Wayfinding across the actual traversable six-storey stair core.
    for f in range(6):
        z=.168+3.23*f
        b(x,y-5.969,z+1.245,1.212,.094,.67,'resInk11')
        a.text(str(f+1)+' F',x,y-5.897,z+1.587,.396,'pearl','S')
        for s in (-1,1):
            b(x+s*2.187,y+2.475,z+.047,.131,2.271,.803,'resjade')
            b(x+s*2.178,y+2.475,z+.825,.147,2.284,.069,'resrail')
    # Adjacent green belts and weather-protected benches follow the lane.
    for s in (-1,1):
        b(x+s*13.431,y+12.9,.003,19.9,2.88,.154,'gardenStone11')
        b(x+s*13.431,y+12.9,.147,19.64,2.68,.066,'gardenBed11')
        for k in range(8):
            crown(a,x+s*(4.94+2.402*k),y+12.59,.513,1.387,1.037,.427,
                  359+k+int(y)*2+s,n=8)
        bench(a,x+s*10.55,y+15.997,1)


def residence_hardware(a,x,y):
    """Distant silhouettes are in residence09. This group is near-only."""
    b,t=a.box,a.tube
    rng=Random(x*3+y*91)
    a.group('s_orn11_res%d_%d'%(x,y),'公寓窗外 · 衣架与设备')
    for s in (-1,1):
        for wing in (-1,1):
            for offset in (6.974,23.034,38.324):
                x1=x+wing*offset
                b(x1,y+s*8.914,.269,.097,.108,19.017,'respipe11')
                for f in range(6):
                    b(x1,y+s*8.812,.8+f*3.23,.138,.37,.078,'resmetal')
                t((x1,y+s*8.914,.32),(x1,y+s*9.122,.167),.047,'respipe11',6)
            for f in range(6):
                z=.168+3.23*f
                # Split condensers and short drain hoses below the sill.
                for i in range(3):
                    xx=x+wing*(9.273+11.297*i+2.261*(f%2))
                    if (f+i+int(x)+wing+s)%5==0:continue
                    condenser(a,xx,y+s*8.794,z+.042,'S' if s>0 else 'N',f==0)
                # The two demonstration bedrooms have open bays. Leave their
                # central sight lines intact and set the rods just outside.
                xx=x+wing*4.568
                b(xx,y+s*8.902,z+2.45,3.56,.039,.039,'rope11')
                for h in (-1,1):
                    b(xx+h*1.716,y+s*8.709,z+2.433,.057,.493,.056,'resmetal')
                if f==0 or rng.random()<.18:continue
                for k in range(1+(f%2)):
                    u=xx+(rng.uniform(-.1,.15)+.837-2.343*k)*wing
                    shade=rng.choice(('resjade','line11','rescloth','libAsh11','gardenJoint11'))
                    b(u,y+s*8.924,z+1.59,.576,.042,.866,shade)
                    b(u,y+s*8.96,z+1.664,.57,.037,.063,'paint11')
                    for side in (-1,1):
                        b(u+side*.193,y+s*8.969,z+2.388,.025,.044,.119,'letterbox11')
    # Cooler muted colour than an illuminated commercial sign.
    letter=('北排' if y==956 else '中排' if y==1002 else '南排')+('西座' if x==547 else '东座')
    b(x-2.229,y+8.823,1.456,.485,.053,.861,'resInk11')
    for j,pair in enumerate((letter[:2],letter[2:])):
        a.text(pair,x-2.229,y+8.873,2.061-j*.367,.196,'pearl','S')
    b(x+2.219,y+8.843,1.337,.369,.054,.52,'slate11')
    b(x+2.219,y+8.876,1.52,.256,.039,.271,'dark11')
    b(x+2.219,y+8.914,1.413,.119,.019,.047,'stepLight')

def garden(a):
    """Open cruciform paths and circular bed between parking and the shops."""
    from north import ring
    rng=Random(380040)
    b,t=a.box,a.tube
    a.group('s_garden11','生活区 · 林下庭院')
    # The through path runs at x=364 and the secondary one at x=392.
    b(368.1,1034.6,.012,70.86,65.09,.046,'lawn')
    for x in (339.15,364.08,393.27):
        b(x,1036.4,.059,2.508,71.26,.046,'gardenStone11')
        for j in (-1,1):b(x+j*1.324,1036.4,.079,.143,71.25,.041,'gardenJoint11')
    for y in (1014.29,1044.77,1065.99):
        b(368.4,y,.062,77.53,2.57,.055,'gardenStone11')
        for j in (-1,1):b(368.4,y+j*1.326,.097,77.53,.144,.028,'gardenJoint11')
    # Central court and entrance from the commercial street.
    b(377.69,1030.64,.066,26.76,2.299,.055,'gardenStone11')
    b(355.08,1071.78,.065,37.83,3.38,.064,'gardenStone11')
    for x in (337.91,365.65,392.61):
        b(x,1073.26,.031,2.713,7.68,.079,'gardenStone11')
    x,y=377.11,1030.64
    t((x,y,.063),(x,y,.139),9.63,'gardenStone11',44)
    ring(a,x,y,9.26,9.605,.139,.012,'gardenJoint11',n=48)
    ring(a,x,y,6.11,6.4,.139,.013,'gardenJoint11',n=48)
    t((x,y,.14),(x,y,.504),5.052,'gardenWell11',40)
    t((x,y,.504),(x,y,.577),5.12,'pinstripe11',40)
    t((x,y,.577),(x,y,.596),4.64,'gardenBed11',40)
    for i in range(16):
        angle=i*pi/8
        u=x+3.61*cos(angle);v=y+3.61*sin(angle)
        crown(a,u,v,.909,.917,.951,.431,139+i,n=8)
        for j in (-1,1):
            crown(a,u+j*.27,v+.286*j,1.298,.218,.229,.177,i*131+j,
                  ('#9b233d','redbud11','spring11'),6)
        if i%4==0:continue
        b(x+5.08*cos(angle),y+5.08*sin(angle),.522,.114,.072,.041,'gardenJoint11',angle)
    # Seats are set outside the walking line, in paired bays.
    for x0,y0 in ((351.82,1016.71),(352.29,1042.21),(380.95,1047.19),(351.29,1063.82)):
        bench(a,x0,y0,1 if y0 in (1016.71,1047.19) else -1)
    for xy in ((341.55,1011.92),(361.78,1016.75),(361.93,1042.37),
               (396.19,1047.38),(366.841,1063.73),(395.79,1012.09)):
        magnolia_lamp(a,*xy,3.84)
    for u,v in ((346.2,1021),(355,1036),(351.92,1055),(381.34,1055)):
        t((u,v,.079),(u,v,.153),2.786,'gardenStone11',20)
        t((u,v,.143),(u,v,.786),.233,'gardenWell11',10)
        t((u,v,.754),(u,v,.865),.785,'pinstripe11',16)
        for j in range(4):
            cx,cy=u+1.323*cos(j*pi/2+.34),v+1.323*sin(j*pi/2+.34)
            t((cx,cy,.149),(cx,cy,.516),.197,'gardenWell11',10)
            t((cx,cy,.504),(cx,cy,.599),.292,'pinstripe11',12)
    # Keep the old random sequence independent of the new landscape.
    old=R.getstate()
    try:
        a.tree(x,y,8.83,'plane',.59)
        for xx in (334.56,343.27,357.93,368.34,388.34,398.23):
            for yy in (1007.71,1020.8,1038.59,1051.09,1059.77):
                if (xx-x)**2+(yy-y)**2<115:continue
                for j in range(2):
                    u,v=xx+rng.uniform(-1.42,1.42),yy+rng.uniform(-1.63,1.63)
                    crown(a,u,v,.48,1.481,1.239,.464,173*round(u+v)+j,n=9)
                a.tree(xx,yy,rng.uniform(4.7,8.3),rng.choice(('plane','flower','pine','willow')),.067)
    finally:R.setstate(old)

def north_facades(a):
    """Reference views 02, 04. Faces looking towards the forecourt."""
    from north import ring
    b,t=a.box,a.tube
    a.group('n_northedge11','综合教学楼与北图 · 入口庭院')
    palette.update(nTile11='dddad1',nReveal11='687778',nPane11='4a5b66',
                   nBronze11='95543b',nSilver11='b9babc',nGold11='c89e55',
                   nWood11='793b26',nCopper11='b77c45',shadow11='3d4646')
    # Arc and the ball already stand on the correct centre line. The name is
    # in the band *between* rows 5 and 6, with the recessed windows above.
    b(214,311.235,18.29,16.37,.395,1.66,'nTile11')
    b(214,310.99,18.25,16.584,.242,.107,'libJoint11')
    for j,character in enumerate('综合教学楼'):
        u=214+(2-j)*3.063
        a.text(character,u,310.937,19.14,1.341,'nGold11','N')
    b(214,311.332,20.183,28.64,.59,3.123,'nPane11')
    for i in range(20):
        b(200.16+i*1.457,310.964,20.183,.081,.132,3.168,'nSilver11')
    for z in (20.165,21.36,22.33,23.343):
        b(214,311.014,z,28.02,.148,.085,'nSilver11')
    for s in (-1,1):
        for x in (8.34,14.40):
            b(214+s*x,311.286,6.716,.33,.388,11.5,'nTile11')
        for z in (8.76,12.517,16.297):
            for u in (3.992,11.556):
                x=214+s*u
                b(x,311.316,z,2.236,.431,1.812,'nTile11')
                b(x+.643,311.007,z-.283,.158,.219,.06,'nReveal11')
                if z<16:condenser(a,x-.355,311.077,z-.848,'N')
        # The eaves of the outer teaching wings follow the arc, not the road.
        for l,r in ((9,30),(30,42)):
            theta=(l+r)*pi/360
            angle=-theta*s
            L=2*116*sin((r-l)*pi/360)
            d=116*cos((r-l)*pi/360)
            for f in range(6):
                z=1.05+((22.65 if r==30 else 22.1)-1.6)*f/6
                x=214+s*(d-.426)*sin(theta)
                y=197+(d-.426)*cos(theta)
                b(x,y,z+1.468,L-1.538,.137,.077,'nReveal11',angle)
                b(x,y,z+1.974,L-1.541,.14,.092,'nSilver11',angle)
                for j in range(1,round(L/2.65)):
                    u=-L/2+.758+j*2.554
                    if u>L*.5-.58:continue
                    b(x+u*cos(angle),y+u*sin(angle),z,.079,.154,1.672,'nSilver11',angle)
    # Clipped gardens are interrupted by a through avenue aligned with the lobby.
    rng=Random(921873)
    keep=R.getstate()
    try:
        for s in (-1,1):
            for k,(x,y,w,d) in enumerate(((13.94,291.19,14.97,9.59),
                                           (33.92,290.29,20.01,10.52),
                                           (23.63,277.15,26.16,6.77))):
                x=214+s*x
                b(x,y,.138,w,d,.132,'libAsh11')
                b(x,y,.267,w-.237,d-.21,.062,'gardenBed11')
                for row in (-1,1):
                    for i in range(round(w/2.2)):
                        u=x-w*.5+1.16+i*(w-2.32)/max(1,round(w/2.2)-1)
                        crown(a,u,y+row*(d/2-.77),.702,1.57,.834,.49,
                              int(u*71+row),('leafShade','leafOlive','leafFresh'),8)
                for j in range(5):
                    u=x+rng.uniform(-w*.349,w*.349)
                    v=y+rng.uniform(-d*.219,d*.219)
                    crown(a,u,v,.737,rng.uniform(.84,1.44),1.28,rng.uniform(.68,1.034),int(u*96),n=8)
                for j in (-1,1):
                    a.tree(x+j*w*.239,y+j*.782,5.628+rng.uniform(-.5,1.36),
                           'flower' if j*s>0 or k==0 else 'plane',.318)
            # Reference 04: clipped hedges wrap a flowering tree, with fir
            # behind and a white tiled round pier either side of the atrium.
            for u in (11.89,15.88,20.09,24.07):
                crown(a,211+s*u,163.317,.504,2.279,1.13,.587,int(u*29),n=10)
            for j,u in enumerate((14.61,19.77,25.89)):
                a.tree(211+s*u,160.149+j*.68,5.407+j*.671,'flower' if j<2 else 'pine',.136)
            for j,u in enumerate((10.,39.)):
                x=211+s*u
                for z in (.362,5.093,9.067,13.045,17.003,20.974,24.935):
                    t((x,182.2,z),(x,182.2,z+.062),1.598,'libJoint11',20)
                for d in (-.707,.707):
                    b(x+d,180.784,.68,.078,.067,24.98,'libAsh11')
            for u in (12.967,20.07,28.33,36.32):
                for j in range(1,6):
                    z=1.26+3.96*j
                    b(211+s*u,182.247,z+1.471,5.11,.128,.057,'nSilver11')
                    if (j+round(u))%3==0:condenser(a,211+s*u,182.09,z-.871,'N',False)
        for x in (185.9,236.91):
            for j in range(4):a.tree(x-6.1+4.024*j,173.34,5.96+j*.436,'flower' if j%2==0 else 'pine',.128)
    finally:R.setstate(keep)
    for u in (-1,1):
        b(214+u*4.6,291.04,.142,.267,32.44,.013,'gardenJoint11')
        for j in range(10):
            b(214+u*4.59,277.468+j*3.035,.157,.399,.463,.008,'pinstripe11')
    for j in range(9):b(214,278.33+j*3.198,.142,8.93,.149,.01,'pinstripe11')
    # Thin perimeter mouldings on the north library arch, following its curve.
    for k in range(36):
        def pt(i,z):
            u=-1+i/18
            return 211+7.15*u,176.697,7.52-2.75*u*u+z
        t(pt(k,.078),pt(k+1,.078),.071,'nBronze11',6)
        if k%2==1:t(pt(k,.128),pt(k,.623),.023,'nCopper11',5)
    for x in (201.34,220.64):
        b(x,176.743,.631,5.39,.158,.369,'slate')
        for j in range(5):
            b(x,176.709,1.271+.77*j,4.982,.047,.024,'nBronze11')


def veranda11(a):
    """Shingled roofs, open wood fretwork and planting at Qiyuan."""
    a.group('n_orn11_qiyuan','憩园 · 廊檐木构')
    b,t=a.box,a.tube
    rows=(((346.,121.),(352.4,121.)),((365.8,121.),(390.,121.)),((388.4,121.),(388.4,137.5)))
    for (x,y),(u,v) in rows:
        length=hypot(u-x,v-y)
        ca,sa=(u-x)/length,(v-y)/length
        yaw=0 if ca else pi/2
        def pt(s,d,z):
            return x+s*ca-d*sa,y+s*sa+d*ca,z
        count=round(length/3.6)
        for j in range(-1,2,2):
            for i in range(round(length/.249)+1):
                q=i*length/round(length/.249)
                t(pt(q,.05*j,3.765),pt(q,1.712*j,3.052),.026,'nWood11',5)
                t(pt(q,1.674*j,3.049),pt(q,1.747*j,3.005),.037,'nCopper11',5)
            for z in (2.396,2.623):
                b(*pt(length*.5,j*1.28,z),length,.106,.059,'nWood11',yaw)
            for k in range(count):
                w=length/count
                c=(k+.5)*w
                for s in (-1,1):
                    b(*pt(c+s*(w/2-.286),1.279*j,2.218),.13,.113,.461,'nWood11',yaw)
                    t(pt(c+s*(w/2-.213),1.271*j,2.013),pt(c+s*(w/2-.645),1.271*j,2.425),.046,'nWood11',6)
                for m in range(9):
                    q=c+(m-4)*((w-.77)/9)
                    b(*pt(q,j*1.274,2.444),.041,.08,.218,'nCopper11',yaw)
                    b(*pt(q,j*1.421,.364),.103,.049,.263,'nWood11',yaw)
                    if m%2:t(pt(q-.079,j*1.418,.404),pt(q+.086,j*1.418,.581),.025,'nWood11',5)
            for k in range(count+1):
                q=length*k/count
                b(*pt(q,1.279*j,.241),.412,.412,.207,'libJoint11',yaw)
                b(*pt(q,1.279*j,.447),.391,.391,.068,'pinstripe11',yaw)
                b(*pt(q,1.279*j,2.754),.524,.483,.163,'nWood11',yaw)
    for x in (355.,363.2):
        for s in (-1,1):
            for k in range(13):
                q=x+(k-6)*.321
                b(q,121+2.43*s,2.869,.106,.093,.284,'nWood11')
                b(q,121+1.661*s,4.64,.113,.103,.139,'nCopper11')
            b(x,121+2.443*s,2.824,4.04,.099,.064,'nWood11')
            b(x,121+2.433*s,2.624,4.04,.099,.064,'nWood11')
    a.group('n_garden11','憩园 · 乔木与花境')
    keep=R.getstate()
    try:
        for i,(x,y,r) in enumerate(((338.8,139,1.862),(345.886,139.3,1.224),(340.52,136.18,1.641),
                                    (352.,136.,1.411),(355.1,136.91,1.498),(349.24,138.,1.091),
                                    (360.1,133.81,1.267),(359.3,138.17,1.072),(375.91,137.12,1.477),
                                    (381.03,137.14,1.618),(381.31,134.04,1.052),(395.93,132.81,2.041),
                                    (342.32,112.83,1.291),(349.32,113.11,1.399),(338.82,128.68,1.629))):
            h=.38 if 347<x<359 and y>134 or 373<x<387 and y>133 or y<115 else .041
            crown(a,x,y,h+r*.43,r,1.17*r,r*.54,i*33+9,n=11,flat=.763)
            crown(a,x-.149,y-.18,h+r*.737,.765*r,.782*r,.46*r,i*53+180,n=10,flat=.637)
        for i,(x,y) in enumerate(((340,141),(336,134),(358,113),(338,119),(354,141),
                                  (374,113),(393,119),(391,128),(393,137),(387,113),(382,141))):
            a.tree(x,y,6.09+1.2*(i%3),('pine','flower','plane','willow')[i%4],.134)
    finally:R.setstate(keep)
    # Little granite blocks flank the stone. Keep the visitor side open.
    for k in range(19):
        ang=k*pi/18
        x,y=343.06+2.72*cos(ang),138.35+1.25*sin(ang)
        b(x,y,.072,.385,.221,.097,'gardenWell11',pi/2+ang)
    for x,y in ((349.2,130.4),(360.08,129.3),(384.64,129.44)):
        b(x,y,.113,2.63,.594,.395,'gardenWell11')
        b(x,y,.51,2.87,.688,.104,'pinstripe11')
