"""Campus car park. Coordinates in site metres, with plan Y pointing south."""
from math import cos, sin, pi
from base import R, material

PAINT = ('#eaece9','#acb6bf','#272e38','#67717b','#355d87','#a53936','#c7b9a5','#416466')
TYRE, TRIM, RIM, GLASS = '#20242a', '#30373e', '#ccd3d8', '#304e60'
TAIL, HEAD, BLUE = '#cb292c', '#d7edf9', '#155faa'
PAVE = '#888987'
ANGLES={'N':0,'S':pi,'E':pi/2,'W':-pi/2}

def _finish(k):
    # Paint, glass and bare aluminium are distinct from architectural shaders.
    m=material(k)
    p=m.node_tree.nodes.get('Principled BSDF').inputs
    p['Metallic'].default_value=.23 if k in PAINT else .58 if k==RIM else .13
    p['Roughness'].default_value=.18 if k==GLASS else .28
    if 'Coat Weight' in p:p['Coat Weight'].default_value=.56
    if 'Coat Roughness' in p:p['Coat Roughness'].default_value=.17

def car(a,x,y,z=.12,heading='N',kind='sedan',paint=0):
    """Grounded parked car, measured from its plan centre. +v is the nose."""
    yaw=ANGLES[heading]
    C,S=cos(yaw),sin(yaw)
    body=PAINT[paint%len(PAINT)]
    suv=kind=='suv'
    hatch=kind=='hatch'
    length,wide,axle,r,belt,roof=[
        (2.37,.911,1.361,.332,.917,1.466),
        (2.39,.954,1.396,.366,1.026,1.743),
        (2.109,.878,1.284,.318,.881,1.493)][2 if hatch else 1 if suv else 0]
    def pt(u,v,h):
        return (x+C*u+S*v,y+S*u-C*v,z+h)
    def verts(nodes):
        return [a.point(*pt(*p)) for p in nodes]
    def panel(nodes,m,reverse=False):
        ids=tuple(range(len(nodes)))
        a.put(verts(nodes),[ids[::-1] if reverse else ids],m)
    def b(u,v,h,w,d,H,m):
        a.box(*pt(u,v,h),w,d,H,m,yaw)
    def pipe(i,j,rad,m,n=10):
        a.tube(pt(*i),pt(*j),rad,m,n)
    def strip(lower,upper,m,reverse=False):
        n=len(lower)
        faces=[(i,i+1,i+n+1,i+n) for i in range(n-1)]
        a.put(verts(lower+upper),[f[::-1] for f in faces] if reverse else faces,m)
    # Contact darkness is visible with or without dynamic shadows.
    for k,(size,m) in enumerate(((1.,'#737778'),(.955,'#64686b'),(.885,'#464b4d'))):
        corners=[(-.78,-1),(.78,-1),(1,-.87),(1,.87),(.78,1),(-.78,1),(-1,.87),(-1,-.87)]
        panel([(u*wide*size,v*length*size,.004+k*.003) for u,v in corners],m)
    b(0,0,.194,wide*1.45,length*1.85,.23,TRIM)
    # Cross sections taper into each bumper. The actual lower skin rises
    # over each tyre, avoiding a black disc stuck to the side of a box.
    ys=[-length,-length+.105,-length+.29,0,length-.29,length-.105,length]
    for centre in [-axle,axle]:
        for f in (-1.11,-1.08,-.93,-.54,0,.54,.93,1.08,1.11):
            ys.append(centre+r*f)
    ys.sort()
    rings=[]
    for v in ys:
        inset=max(0.,(abs(v)-length+.29)/.29)**2
        w=wide-.157*inset
        h=belt-.035*inset-.085*max(0.,(v-axle)/1.1)
        dh=abs(abs(v)-axle)/r
        arch=.195 if dh>1.10 else r*(1+max(0.,1.1**2-dh*dh)**.5)
        shoulder=max(h-.158,arch+.022)
        points=[(.72*w,arch),(.967*w,arch),(w,shoulder),(.988*w,h-.079),(.907*w,h-.009)]
        rings.append([(-u,v,t) for u,t in points]+[(u,v,t) for u,t in points[::-1]])
    n=len(rings[0])
    quads=[(j*n+i,j*n+i+1,(j+1)*n+i+1,(j+1)*n+i)
           for j in range(len(ys)-1) for i in range(n-1)]
    a.put(verts([p for ring in rings for p in ring]),quads,body)
    panel(rings[0],body,True)
    panel(rings[-1],body)
    # Raked windshield, shoulder rails, C pillars and the roof crown.
    front=1.12 if suv else 1.085
    rear=-length+(.218 if suv or hatch else .55)
    frontTop=.47 if suv else .355
    rearTop=rear+(.249 if suv or hatch else .75)
    lo,hi=belt-.017,roof-.087
    w0,w1=wide*.9,wide*(.81 if suv else .752)
    def crown(v,mid):
        return [(-w1,v,hi),(-w1*.83,v,roof-.034),(0,mid,roof),(w1*.83,v,roof-.034),(w1,v,hi)]
    for q in (-1,1):
        v,v1=(front,frontTop) if q>0 else (rear,rearTop)
        glass=GLASS if q>0 else '#243c4c'
        top=crown(v1,v1+.053*q)
        bottom=[(u*w0,v+.025*q*(1.-abs(u)),lo) for u in (-1,-.83,0,.83,1)]
        def between(t):
            return [tuple(x+(y-x)*t for x,y in zip(a,b)) for a,b in zip(bottom,top)]
        strip(bottom,between(.83),glass,q>0)
        strip(between(.83),between(.94),TRIM,q>0)
        strip(between(.94),top,body,q>0)
        pipe((-w1,v1,hi),(-w0,v,lo),.033,body,6)
        pipe((w1,v1,hi),(w0,v,lo),.033,body,6)
    strip(crown(rearTop,rearTop-.053),crown(frontTop,frontTop+.053),body)
    if suv or paint in (2,3,5):
        # Dark panoramic glass follows the crown of the roof.
        y0,y1=rearTop+.14,frontTop-.093
        strip([(-.532,y0,roof-.021),(0,y0,roof+.004),(.532,y0,roof-.021)],
              [(-.532,y1,roof-.021),(0,y1,roof+.004),(.532,y1,roof-.021)],'#233d50')
    for side in (-1,1):
        # Side windows and painted pillars sit between roof and beltline.
        u,u1=side*w0,side*w1
        mid=-.224 if not hatch else -.135
        panels=[(rear,rearTop,rear+.34,rearTop+.10,body),
                (rear+.34,rearTop+.10,mid-.092,mid-.09,'#233d50'),
                (mid-.092,mid-.09,mid+.032,mid+.032,TRIM),
                (mid+.032,mid+.032,front,frontTop,GLASS)]
        for vl,vt,vr,vtr,m in panels:
            panel([(u,vl,lo),(u,vr,lo),(u1,vtr,hi),(u1,vt,hi)],m,side<0)
        b(u, (rear+front)/2,lo+.012,.03,front-rear,.022,RIM)
        b(side*wide*.985,0,.207,.06,2*(axle-r*1.07),.082,TRIM)
        for seam in (mid,front-.235,-axle+r+.13):
            panel([(side*(wide*.971),seam,.223),(side*(wide*.971),seam+.013,.223),
                   (side*(wide+.001),seam+.011,belt-.148),(side*(wide+.001),seam,belt-.148)],TRIM,side<0)
        for handle in (mid+.245,mid-.763):
            b(side*wide*.997,handle,belt-.174,.039,.181,.037,RIM)
        # Wing mirror with an inset reflector.
        b(side*(w0+.074),front-.265,belt+.046,.239,.143,.103,TRIM)
        b(side*(w0+.094),front-.269,belt+.088,.206,.141,.076,body)
        b(side*(w0+.101),front-.341,belt+.066,.162,.012,.071,RIM)
        if suv:
            b(.608*side,(frontTop+rearTop)/2,roof-.049,.046,frontTop-rearTop,.078,TRIM)
        for v in (-axle,axle):
            # Three concentric surfaces with five swept alloy spokes.
            outer=wide+.011
            pipe((side*(outer-.205),v,r),(side*outer,v,r),r,TYRE,16)
            pipe((side*outer,v,r),(side*(outer+.014),v,r),r*.691,RIM,14)
            def point(t,rad,depth):
                return (side*(outer+depth),v+cos(t)*r*rad,r+sin(t)*r*rad)
            panel([point(i*pi/7,.614,.016) for i in range(14)],TRIM,side<0)
            for k in range(5):
                phi=k*2*pi/5
                panel([point(phi-.57,.175,.019),point(phi-.05,.652,.019),
                       point(phi+.225,.652,.019),point(phi+.69,.175,.019)],RIM,side<0)
            panel([point(i*pi/4,.216,.021) for i in range(8)],RIM,side<0)
            panel([point(i*pi/4,.102,.024) for i in range(8)],TRIM,side<0)
    # Front and rear fascias. Plates are blank, with no real registrations.
    b(0,length,.274,1.25,.037,.166,TRIM)
    b(0,length+.007,belt-.398,.9,.036,.212,TRIM)
    b(0,length+.036,belt-.242,.927,.019,.029,RIM)
    b(0,length+.036,belt-.344,.733,.019,.017,'#606873')
    b(0,length+.055,belt-.278,.104,.022,.094,RIM)
    for q in (-1,1):
        # Hood and boot pressed ridges, flush with the deck.
        panel([(q*.61,1.115,belt-.005),(q*.63,1.115,belt-.005),
               (q*.502,length-.258,belt-.062),(q*.466,length-.258,belt-.062)],body,q>0)
    b(0,-length-.009,.262,1.303,.058,.11,TRIM)
    b(0,-length-.009,belt-.221,1.392,.024,.042,TAIL if suv else RIM)
    for q in [-1,1]:
        b(0,length*q+.055*q,.405 if q>0 else belt-.414,.432,.02,.141,BLUE)
        b(0,length*q+.067*q,.414 if q>0 else belt-.405,.43,.007,.01,RIM)
        b(q*.587,length+.022,belt-.323,.312,.055,.122,TRIM)
        b(q*.588,length+.053,belt-.292,.29,.014,.084,HEAD)
        b(q*.608,length+.027,.325,.123,.023,.04,HEAD)
        b(q*.579,-length-.025,belt-.267,.31,.044,.125,TAIL)
        b(q*.55,-length-.051,belt-.231,.143,.011,.04,HEAD)
        for s in [-1,1]:
            v=length*s
            h=belt-(.307 if s>0 else .264)
            panel([(q*(wide-.168),v,h),(q*(wide-.016),v-.198*s,h+.056),
                   (q*(wide-.016),v-.198*s,h+.146),(q*(wide-.168),v,h+.101)],
                  HEAD if s>0 else TAIL,q*s>0)
    for k in (body,GLASS,RIM,'#233d50','#243c4c'):_finish(k)

def parking(a):
    """Student district east-west bays. Coordinates trace the aerial photo."""
    # Preserve subsequent tree and facade random streams from the old markers.
    colors=[R.choice(range(4)) for i in range(32)]
    b=a.box
    a.trees[:]=[t for t in a.trees if not
                (341.5<t[0]+a.cx<400.8 and 933.8<a.cy-t[1]<994.5)]
    b(371.5,964,.036,59,60,.084,PAVE)
    b(371.5,995,.011,59,2,.065,PAVE)
    # A broad entry lane south and narrow double rows with drive aisles.
    white='#f5f0dc'
    rows=[(344.92,'E',(1,2,4,6,8,10,11,15)),
          (357.05,'W',(0,1,4,5,9,13,15)),
          (362.31,'E',(1,4,6,13)),
          (372.68,'W',(1,5,12,15)),
          (377.98,'E',(1,2,6,7,9,14,16)),
          (388.09,'W',(1,3,5,7,8,10,11,16)),
          (393.35,'E',(0,1,2,3,9,10,12,14,16))]
    count=0
    for j,(x,heading,slots) in enumerate(rows):
        start,pitch=936.45,2.634
        for i in range(18):
            b(x,start+pitch*i,.121,5.09,.087,.006,white)
        for dx in (-2.507,2.507):
            b(x+dx,start+pitch*8.5,.121,.075,pitch*17,.006,white)
        for i in slots:
            y=start+pitch*(i+.5)
            color=colors[count%32]
            paint=([0,1,3,2,4,5,6,7][(i+j)%8] if count%5==1 else color)
            kind=['sedan','suv','hatch','sedan','sedan','suv','sedan'][count%7]
            sign=1 if heading=='E' else -1
            face=(heading if count%4 else 'W' if sign==1 else 'E')
            car(a,x+sign*((count*23)%9-4)*.027,y+((count*7)%5-2)*.046,.127,face,kind,paint)
            count+=1
    for i in range(9):
        b(372.37+2.69*i,990.59,.121,.083,5.29,.006,white)
    b(383.13,993.2,.121,21.56,.085,.006,white)
    for i in (0,1,4,6,7):
        car(a,372.37+2.69*(i+.5),990.59,.127,'N' if i%2 else 'S',
            'suv' if i==1 else 'sedan',[1,0,2,0,3,4,2,0][i])
    for x,sign in ((351,1),(367,-1),(383,1),(398,-1)):
        for y in (949,968):
            b(x,y,.124,.16,2.76,.006,white)
            for k in (-1,1):
                a.stripe((x,y+sign*1.36),(x+k*.63,y+sign*.329),.154,.124,.006,white)
    # Entry sign with a recessed white P, facing south towards the approach.
    for x in (343.5,394.87):
        a.tube((x,992,.12),(x,992,3.29),.064,'metal',8)
        b(x,992,2.28,.985,.096,1.09,white)
        b(x,992.05,2.316,.907,.034,1.013,'signblue')
        b(x-.161,992.083,2.468,.109,.025,.704,white)
        for h in (2.768,3.061):b(x+.045,992.083,h,.308,.025,.111,white)
        b(x+.202,992.083,2.819,.105,.025,.288,white)
