"""South library. Metres, survey grid east/south, origin in the game (400,600).
Source photographs and the interpretation of unmeasured dimensions: docs/library.md.
"""
from math import cos, sin, pi
from base import palette, ROOT
from reading import furnish

palette.update(libstone='dbd0bc',libwall='f3eee3',libceramic='e5d9c7',
               libceiling='f9f6eb',libpane='368ec0',libclear='a8cfdb',
               libstrip='fff5dc',libbronze='96704f',libgrey='77848a',
               libwood='b37c4f',libcarpet='789389',libink='124940')
H=[.18,5.30,9.80,14.30,18.80,23.30,27.80,32.30,36.8]
TITLES=['文化展厅','总服务台','社会科学阅览一区','社会科学阅览二区','自然科学阅览区','综合借阅一区','综合借阅二区','特色馆藏']

def ramp(a,x0,x1,y,width,z0,z1,height,mat):
    # Sloping cap with plumb end cuts, on top of a solid stone cheek wall.
    p=[a.point(x,y+dy,z) for x,z in ((x0,z0),(x1,z1)) for dy in (-width/2,width/2)]
    if x1<x0:p=p[2:]+p[:2]
    p=[p[i] for i in (1,3,2,0)]
    a.put(p+[(u,v,w+height) for u,v,w in p],
          [(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],mat)

def forecourt(a):
    b,t=a.box,a.tube
    # The apron stops at the building line so the lobby tile never z-fights it.
    b(277.75,383,.01,37.5,101,.17,'walk')
    for y in (337.75,428.25):b(231.25,y,.01,55.5,10.5,.17,'walk')
    b(207.75,383,.01,8.5,80,.17,'walk')
    # Continuous stair foundation, with four flights and three broad rest landings.
    x=292.6
    for flight in range(4):
        origin=x
        z0=.18+flight*1.28
        for k in range(8):
            z=z0+(k+1)*.16
            depth=1.96 if k==7 and flight!=3 else .40
            b(x-depth/2,383,.18,depth,35.4,z-.18,'libstone')
            b(x-.036,383,z-.016,.075,35.38,.019,'#b3a694')
            x-=depth
        for side in (-1,1):
            y=383+side*18.19
            b((origin+x)/2,y,.17,origin-x,1.0,z0+.46,'tile')
            for k in range(8):
                b(origin-.2-k*.4,y,z0+.625,.4,1,.16*(k+1),'tile')
            ramp(a,origin,origin-3.2,y,1.06,z0+.79,z0+2.07,.205,'libwall')
            if flight<3:
                b(x+.78,y,.18,1.56,1,z0+1.89,'tile')
                b(x+.78,y,z0+2.07,1.56,1.06,.205,'libwall')
    assert abs(x-275.12)<.01
    b((x+271.96)/2,383,.18,x-271.96,35.4,5.12,'libstone')
    for j in (-1,1):
        y=383+j*18.19
        b(273.56,y,.18,3.12,1,5.91,'tile')
        b(273.56,y,6.09,3.13,1.06,.205,'libwall')
        # Two low projecting galleries, each with an upper side passage.
        y=383+j*33.65
        b(273.45,y,.18,28.90,12.7,10.75,'libpane')
        b(274.1,y,10.93,30.2,13.4,.83,'tile')
        b(274.1,y,5.03,30.2,13.5,.43,'tile')
        for u in (-6,6):
            b(288.7,y+u,.18,1.68,1.46,10.75,'tile')
        for u in (-3.4,-1.7,0,1.7,3.4):
            b(287.96,y+u,.18,.175,.09,10.75,'metal')
        for k in range(5):
            b(260+6.96*k,y-j*6.5,.18,1.1,.9,10.9,'tile')
        b(274.12,y-j*6.5,10.3,30.12,.94,1.45,'tile')
        b(271.16,383+j*22.91,4.82,8.24,8.48,.48,'libstone')
        b(275.28,383+j*22.91,6.31,.079,8.44,.084,'libgrey')
        for i in range(36):
            b(275.24,383+j*(18.79+i*.235),5.29,.058,.037,1.02,'libgrey')
        b(272.22,383+j*22.85,.18,1.09,8.6,4.65,'tile')
    # Circular linear drains cast into the stone forecourt, flush with the plaza.
    t((311.5,383,.17),(311.5,383,.203),11.4,'granite',96)
    for i,r in enumerate([10.4,8,5.6,3.15,1.06]):
        t((311.5,383,.203+i*.005),(311.5,383,.206+i*.005),r,'libgrey',96)
        t((311.5,383,.206+i*.005),(311.5,383,.208+i*.005),r-.16,'libstone',96)
        for k in range(48):
            ang=k*pi/24
            b(311.5+(r-.081)*cos(ang),383+(r-.081)*sin(ang),.209+i*.005,.138,.046,.003,'slate',ang)
    for j in (-1,1):
        for x1,offset in ((296,23.5),(312,27.4)):
            y=383+j*offset
            for u,v,rad,mat in ((.17,.48,.46,'gold'),(.48,1.38,.33,'gold'),(1.38,6.2,.14,'tile'),(6.20,6.58,.235,'gold')):
                t((x1,y,u),(x1,y,v),rad,mat,12)
            for k in range(4):
                u=x1+.73*cos(k*pi/2); v=y+.73*sin(k*pi/2)
                t((x1,y,5.35),(u,v,5.95),.055,'gold')
                t((u,v,5.95),(u,v,6.05),.29,'gold')
                t((u,v,6.05),(u,v,6.54),.195,'lamp',12)
                t((u,v,6.54),(u,v,6.67),.25,'gold')
        for k in range(6):
            u=299.5+8*k;v=383+j*31
            a.tree(u,v,7.9+(k%2)*.83,'flower' if k%2 else 'plane',.22)
            b(u,v,.17,2.38,2.38,.12,'hedge')
            for s in [-1,1]: b(u+1.34*s,v,.17,.28,2.92,.49,'libwood')
            for s in [-1,1]: b(u,v+1.34*s,.17,2.43,.28,.49,'libwood')

def entrance(a):
    b=a.box
    # Reflective recessed wall at the 2F landing. Three pairs, central pair stowed.
    for s in [-1,1]:
        b(271.9,383+s*11.94,5.29,.20,12.12,4.45,'libpane')
        b(265.35,383+s*17.97,5.29,13.2,.30,4.4,'libpane')
        for k in range(7):
            b(272.019,383+s*(6+k*1.99),5.29,.079,.055,4.45,'dark')
        for u in (1.22,2.47):
            b(272.015,383+s*11.94,5.29+u,.082,12,.05,'dark')
    b(271.875,383,8.38,.28,11.8,1.34,'libpane')
    b(272.04,383,8.13,.57,11.8,.39,'metal')
    for s in (-1,1):
        b(272,383+s*5.795,5.3,.5,.27,2.92,'metal')
    for off in [-3.8,0,3.8]:
        y=383+off
        for j in [-1,1]:
            b(272.04,y+1.33*j,5.3,.21,.115,2.82,'libwall')
            b(272.01,y+1.62*j,5.3,.14,.49,2.82,'libclear')
        b(272,y,8.036,.26,3.73,.135,'libwall')
        if off:
            for j in (-1,1):
                v=y+j*.636
                b(272.02,v,5.33,.109,1.25,2.65,'libclear')
                b(272.11,v,5.36,.13,1.27,.15,'metal')
                b(272.11,v,6.44,.13,1.27,.089,'metal')
                b(272.12,y+.048*j,5.3,.117,.078,2.69,'libwall')
                b(272.22,y+.168*j,6.08,.072,.049,.81,'gold')
    # Landing edge and door threshold.
    b(271.99,383,5.296,.41,2.54,.022,'metal')
    b(269.91,383,5.30,3.59,6.96,.025,'libcarpet')
    for i in range(9):b(269.89,380.04+.74*i,5.323,3.55,.025,.005,'libink')
    # Light curtain wall, including a white frame, clock and asymmetric band ends.
    for s in (-1,1):
        b(264.05,383+s*29,.18,10.10,22,38.94,'tile')
        b(265.55,383+17.66*s,9.47,7.34,1.34,29.74,'tile')
        for k in range(6 if s<0 else 0):
            b(269.16,383-18.42-k*1.42,10.1,.18,.89,28.83,'libpane')
        if s==1:
            b(269.19,410.35,10.1,.19,6.27,26.26,'libpane')
            b(269.19,416.97,10.1,.19,5.27,21.2,'libpane')
            for k in range(5): b(269.31,416.97,12.8+k*4.63,.25,5.32,1.61,'tile')
            b(269.19,401.88,10.12,.28,.86,28.79,'libpane')
        b(272.08,383+s*22.76,5.3,.18,9,4.23,'libpane')
    b(265.4,383,9.48,13.88,80,.92,'tile')
    b(264.08,383,39.12,11.09,80,1.3,'tile')
    b(264.08,383,40.42,11.47,81,.36,'libwall')
    for i in range(6):b(264.12,371.45+4.53*i,36.82,9.76,.25,.6,'tile')
    for i,width in enumerate((18.5,14.4,10.3,6.2,2.1)):
        z=13.2+i*4.48
        b(260,400-width*.5,z,2.15,width,1.76,'tile')
        b(259.56,383,z-.23,1.23,33.98,.24,'libwall')
    # Glass grid and window heads on main eastern facade.
    for k in range(-8,9):b(259.24,383+1.97*k,10.44,.14,.052,25.98,'metal')



def slab(a,x0,x1,y0,y1,z,thick,m):
    if x1>x0 and y1>y0:
        a.box((x0+x1)/2,(y0+y1)/2,z-thick,x1-x0,y1-y0,thick,m)

def rail(a,x,y,u,v,z):
    # Glazed guards and bronze capping.
    b=a.box
    length=abs(x-u)+abs(y-v)
    if not length:return
    count=max(1,round(length/1.45))
    for k in range(count+1):
        b(x+(u-x)*k/count,y+(v-y)*k/count,z,.061,.061,1.08,'libgrey')
    for dz,h,d,m in [(.03,.085,.085,'libgrey'),(.115,.91,.042,'libclear'),(1.04,.073,.103,'libwood')]:
        b((x+u)*.5,(y+v)*.5,z+dz,abs(x-u) or d,abs(y-v) or d,h,m)

def stair(a,level,z,next_z):
    b,t=a.box,a.tube
    mid=(z+next_z)/2
    n=16 if level==1 else 14
    dz=(mid-z)/n
    d=6.4/n
    slab(a,226.5,229,372.04,377.56,mid,.23,'libceramic')
    for i in range(2):
        side=1 if i else -1
        yc=373.4+2.8*i
        start=229 if i else 235.4
        h=mid if i else z
        for k in range(n):
            x=start+side*d*(k+.5)
            top=h+(k+1)*dz
            b(x,yc,top-dz-.14,d+.0001,2.72,dz+.14,'libstone')
            b(x-side*(d*.5-.055),yc,top-.004,.051,2.67,.007,'libgrey')
        for sign in (-1,1):
            y=yc+sign*1.32
            t((start,y,h+1.03),(start+side*6.4,y,h+1.03+dz*n),.051,'libwood',8)
            for k in range(0,n,2):
                b(start+side*d*(k+.5),y,h+(k+.9)*dz,.048,.048,.999,'libgrey')
    # Walls protect the open sides and the half landing.
    for y in (372,377.6):
        b(231,y,z,8.97,.115,next_z-z,'libwall')
        b(231,y,z+1.14,8.97,.14,.13,'libwood')
    b(226.50,374.8,z,.14,5.77,next_z-z,'libwall')
    b(226.596,374.8,mid+1.31,.15,2.65,1.37,'libink')
    a.text(str(level)+'  /  '+str(level+1),226.689,374.8,mid+1.33,.86,'libwall','E')
    b(226.83,374.8,mid+2.13,.61,2.65,.053,'libstrip')
    b(235.335,374.8,z,.14,.089,next_z-z,'libgrey')
    b(231.96,374.8,z+1.6,6.72,.07,1.49,'libgrey')
    for k in range(4):
        b(229.8+1.6*k,372.076,mid+.38-k*.25,.38,.05,.115,'libstrip')
        b(229.8+1.6*k,377.524,mid+.59+k*.51,.38,.05,.115,'libstrip')

def shell(a):
    b=a.box
    for j in [-1,1]:
        # Daylight around the perimeter. Protected edges above and below the frame.
        y=383+40.22*j
        b(235.5,y,.18,47,.38,36.62,'libpane')
        for u in range(17):b(212+2.94*u,y,.18,.18,.68,36.69,'tile')
        b(259.15,383+j*29,.18,.31,22,36.62,'libwall')
    b(211.85,383,.18,.32,80.86,36.62,'libpane')
    b(259.055,383,9.8,.17,36,27,'libpane')
    b(259.12,383,.18,.22,36,4.85,'libwall')
    for i in range(33):b(211.89,343+i*2.5,.18,.55,.132,36.62,'tile')
    for z in H:
        b(211.8,383,z-.06,.94,81.22,1.07,'tile')
        for j in [-1,1]: b(235.5,383+j*40.2,z-.06,47.78,.98,1.07,'tile')
    b(235.5,383,36.81,47.54,80.6,.38,'libceiling')
    b(235.5,383,37.19,46.91,79.94,.11,'roof')
    # The upper glazed lantern crowns a central well.
    b(230,384.5,37.3,9.5,10.4,1.13,'libpane')
    for i in range(6):b(225.3+i*1.88,384.5,38.43,.145,10.52,.19,'tile')
    for i in range(6):b(230,379.3+i*2.08,38.45,9.7,.135,.19,'tile')

def storey(a,level):
    z,h=H[level-1],H[level]
    b=a.box
    a.group('s_lib_F'+str(level),str(level)+'F · '+TITLES[level-1])
    # A single double-return stair opening through seven slabs, plus the atrium.
    def deck(w,e,n,s):
        # Keep the well open on all elevated storeys, including the underside.
        if level>1 and w<233.08 and e>235.68 and n<391.55 and s>394.35:
            deck(w,e,n,391.55)
            deck(w,233.08,391.55,394.35)
            deck(235.68,e,391.55,394.35)
            deck(w,e,394.35,s)
            return
        slab(a,w,e,n,s,z,.21 if level>1 else .06,'libceramic')
        if level>1:slab(a,w,e,n,s,z-.211,.034,'libceiling')
    if level==1:
        deck(212,259,343,423)
    else:
        deck(212,259,343,372)
        deck(212,226.5,372,377.6)
        deck(235.4,259,372,377.6)
        if level==2:
            deck(212,259,377.6,423)
            deck(259,271.96,365,401)
        else:
            deck(212,259,377.6,380)
            deck(212,226,380,389)
            deck(234,259,380,389)
            deck(212,259,389,423)
            for u in (226,234): rail(a,u,380,u,389,z)
            for v in (380,389): rail(a,226,v,234,v,z)
    if level<8:
        stair(a,level,z,h)
    if level==8:
        for x in (226.5,235.4):
            if x==226.5:rail(a,x,372,x,377.6,z)
            else:rail(a,x,372,x,374.8,z)
        for y in (372,377.6):rail(a,226.5,y,235.4,y,z)
    if level==1:rail(a,235.4,374.8,235.4,377.6,z)
    # Wayfinding arch and marble pilasters on both wings.
    for j in (-1,1):
        y=383+13.3*j
        for x in (216.1,224.5,230,238.25,247.8,256.55):
            b(x,y,z,.63,.65,h-z-.23,'libwall')
            b(x,y,z,.68,.7,.225,'libgrey')
            b(x,y,z+.225,.672,.69,.031,'libbronze')
        b(235.5,y,h-.70,46.83,.70,.46,'libwall')
        for i in range(5):
            u=218+i*8.2
            b(u,y,h-.73,5,.12,.04,'libstrip')
        b(243,y,h-1.32,5.2,.143,.58,'libink')
        a.text(TITLES[level-1],243,y-j*.100,h-1.039,.433,'libwall','N' if j==1 else 'S')
    # Lift shaft, clear opening 2.20 x 2.66 m on the north side. Web and
    # UE attach the door leaves and moving car at runtime.
    b(230.47,393.2,z,5.22,3.25,h-z-.245,'libwall')
    b(236.91,393.2,z,2.46,3.25,h-z-.245,'libwall')
    b(234.38,394.58,z,2.60,.46,h-z-.245,'libgrey')
    for side in (-1,1):
        b(234.38+side*1.20,391.635,z,.20,.235,2.66,'libgrey')
        b(234.38+side*1.215,391.46,z,.197,.16,2.88,'libbronze')
        b(234.38+side*1.19,391.365,z+.11,.022,.043,2.55,'libstrip')
    b(234.38,391.71,z+2.66,2.60,.32,h-z-2.905,'libwall')
    b(234.38,391.46,z+2.67,2.63,.16,.21,'libbronze')
    b(234.38,391.52,z-.026,2.19,.094,.034,'metal')
    b(230.38,391.50,z+.12,3.98,.182,3.16,'libink')
    a.text(str(level)+'F',230.38,391.376,z+2.37,.76,'libwall','N')
    a.text('乘客电梯  →',230.38,391.376,z+1.54,.405,'libwall','N')
    a.text('L I F T',230.38,391.376,z+.98,.259,'gold','N')
    b(232.84,391.45,z+.97,.264,.166,.74,'libgrey')
    for k in (1.14,1.43):b(232.84,391.344,z+k,.118,.046,.079,'libstrip')
    b(237.22,391.444,z,1.41,.31,3.54,'libink')
    a.text(str(level)+'F',237.22,391.258,z+2.18,.88,'libwall','N')
    # Display the floor number and collection at the stair landing.
    b(235.52,371.6,z,.4,1.37,h-z-.243,'libink')
    a.text(str(level)+'F',235.76,371.6,z+2.17,.77,'libwall','E')
    for x0 in (216.5,223.5,230.5,237.5,244.5,251.5,256.5):
        for v in range(11):
            y=348+7*v
            if y>419 or (225<x0<236 and 370<y<391):continue
            b(x0,y,h-.296,2.86,.61,.051,'libgrey')
            for lane in (-1,1):
                b(x0,y+.134*lane,h-.307,2.77,.218,.014,'libstrip')
    if level==2:
        for u in (261.4,265.65,269.98):
            for v in range(6):b(u,370.5+v*5,h-.391,1.68,.53,.068,'libstrip')
        # Vertical brass fins, reveal lighting and suspended atrium feature.
        for k in range(20):
            ang=k*pi/10
            x=230+2.34*cos(ang); y=384.5+2.34*sin(ang)
            zz=11.8+k*.75
            b(x,y,zz,.022,.022,36.73-zz,'libbronze')
            a.tube((x,y,zz-.63),(x,y,zz+.57),.07,'libstrip')
        for u in range(8):
            b(230,380.4+u*1.15,36.57,8,.08,.19,'libwood')
        b(230,384.5,36.764,8,9,.028,'libstrip')
    furnish(a,level,z)

def build_library(a):
    forecourt(a)
    entrance(a)
    shell(a)
    atlas=[]
    for level in range(1,9):
        storey(a,level)
        atlas.append(occlusion(a,H[level-1]))
    import json, gzip, base64
    # Store this as data so the web build can also run without Blender.
    raw=b''.join(tile.tobytes() for tile in atlas)
    data=base64.b64encode(gzip.compress(raw,mtime=0)).decode()
    (ROOT/'data/library.json').write_text(json.dumps(dict(floors=H[:8],titles=TITLES,ao=data),ensure_ascii=False),encoding='utf8')
    a.group('s_lib','钟楼与题字')

def occlusion(a,z):
    """Bake a soft footprint for each low furnishing in a 320 x 400 floor map."""
    import numpy as np
    occ=np.zeros((400,320),dtype=np.float32)
    for verts,faces,_,_ in a.buf.values():
        v=np.asarray(verts)
        for poly in faces:
            if len(poly)!=4:continue
            p=v[list(poly)]
            lo=p.min(axis=0);hi=p.max(axis=0)
            if lo[2]<z-.02 or lo[2]>z+.88 or hi[2]-lo[2]>.01:continue
            x,y,w=(lo[0]+190)*5,(-hi[1]+257)*5,(hi[0]-lo[0])*5
            d=(hi[1]-lo[1])*5
            if w*d>500:continue
            box=occ[max(0,round(y-.4)):max(0,round(y+d+.4)),max(0,round(x-.4)):max(0,round(x+w+.4))]
            np.maximum(box,1.-.58*(lo[2]-z),out=box)
    def blur(arr,r):
        for _ in range(2):
            for axis in range(2):
                pad=[(0,0),(0,0)];pad[axis]=(r+1,r)
                sums=np.cumsum(np.pad(arr,pad),axis=axis)
                arr=(np.take(sums,range(2*r+1,sums.shape[axis]),axis=axis)-np.take(sums,range(arr.shape[axis]),axis=axis))/(2*r+1)
        return arr
    return np.clip(255.-70*occ-93*blur(occ,1)-115*blur(occ,4),35,255).astype(np.uint8)
