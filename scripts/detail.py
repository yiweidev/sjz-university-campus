"""Pedestrian-scale details in metres. All faces use the site's coordinate frame."""
from math import pi, sin, cos


def portal(face, width, height, canopy=True):
    """A closed pair of glazed leaves, transom and handles below an optional canopy.

    face(lateral, outward, bottom, span, depth, height, material) is wall-relative.
    The origin is on the facade at the adjacent floor elevation.
    """
    r = width * .5
    leaf = min(.96, r - .13)
    deck = .095
    lintel = 2.34
    face(0, .058, deck, width, .204, height-deck, 'dark')
    face(0, .458, -.016, width + .36, 1.04, deck + .016, 'stone')
    face(0, .201, deck, 2*leaf, .146, .025, 'metal')
    # Recessed transom. A thin cap catches sunlight under the projecting eave.
    face(0, .177, lintel, width, .124, .105, 'metal')
    face(0, .164, height-.092, width+.042, .148, .09, 'slate')
    face(0, .179, deck+.024, .056, .087, lintel-deck-.024, 'metal')
    for side in (-1,1):
        face(side*(r-.026), .166, deck, .103, .154, height-deck, 'slate')
        face(side*leaf, .181, deck, .073, .074, height-deck-.07, 'metal')
        face(side*leaf*.5, .178, .124, leaf-.114, .051, .16, 'metal')
        face(side*leaf*.5, .164, 1.445, leaf-.105, .019, .046, 'ivory')
        for level in (.925,1.307):
            face(side*.157,.239,level,.035,.181,.037,'metal')
        face(side*.157,.318,.842,.036,.039,.588,'gold')
    if canopy:
        face(0,.768,height,width+.86,1.827,.189,'ivory')
        face(0,1.658,height+.037,width+.88,.063,.062,'metal')
        face(0,.87,height-.025,width*.59,.137,.033,'lamp')
        for side in (-1,1):
            face(side*(r+.17),.39,height-.118,.097,.97,.127,'slate')


def bench(a, x, y, side):
    """Benches face into the square. Legs are embedded in the paving."""
    b = a.box
    t = a.tube
    for dx in (-.972, .972):
        b(x+dx,y,.141,.127,.586,.078,'slate')
        for dy in (-.18,.18):
            b(x+dx,y+dy,.217,.07,.07,.305,'slate')
        b(x+dx,y,.517,.079,.56,.065,'slate')
        t((x+dx,y+side*.194,.54),(x+dx,y+side*.337,1.04),.037,'slate',6)
    for j in range(5):
        b(x,y+(j-2)*.107,.577,2.52,.095,.052,
          '#a65d3e' if j%2 else '#b1714b')
    for j in range(3):
        b(x,y+side*(.199+j*.029),.731+j*.109,2.52,.075,.095,'#a65d3e')
    for dx in (-1.153,1.153):
        for dy in (-.159,.155):
            b(x+dx,y+dy,.615,.043,.043,.182,'metal')
        b(x+dx,y,.795,.059,.416,.044,'slate')


def pennant(a, x, y, h, colour, phase):
    """A single closed cloth shell. Shared, curved edges eliminate the stair-step silhouette."""
    nu,nv=32,6
    vertices=[]
    faces=[]
    def index(i,j,layer):
        return ((nu+1)*layer+i)*(nv+1)+j
    for layer in (0,1):
        for i in range(nu+1):
            u=i/nu
            for j in range(nv+1):
                v=j/nv
                ripple=sin(10*u+phase+.67*v)
                px=x-.91*u+u*(.217*ripple+.056*sin(22*u-1.44*v))+.009*(2*layer-1)
                py=y-.091-2.781*u+.128*u*(v-.5)
                pz=h-2.35+1.922*v+u*(.162*cos(7.7*u+phase+v)-.254)
                vertices.append(a.point(px,py,pz))
        for i in range(nu):
            for j in range(nv):
                v=(index(i,j,layer),index(i+1,j,layer),
                   index(i+1,j+1,layer),index(i,j+1,layer))
                faces.append(v if layer else v[::-1])
    edge=([index(i,0,0) for i in range(nu)]
          +[index(nu,j,0) for j in range(nv)]
          +[index(i,nv,0) for i in range(nu,0,-1)]
          +[index(0,j,0) for j in range(nv,0,-1)])
    delta=(nu+1)*(nv+1)
    for p,q in zip(edge,edge[1:]+edge[:1]):
        faces.append((p,q,q+delta,p+delta))
    a.put(vertices,faces,colour)
    for z in (h-2.318,h-.462):
        a.tube((x,y,z),(x,y-.135,z),.032,'ivory')
    a.tube((x,y-.091,h-2.35),(x,y-.091,h-.428),.018,'ivory')
    a.tube((x,y,.74),(x,y,.94),.187,'metal',12)
    a.tube((x,y,.93),(x,y,1.15),.131,'slate',12)


def library_entry(a):
    """Seven supported risers across the forecourt, protected railings and five entrance bays."""
    b=a.box
    t=a.tube
    foot=.16
    rise=.17
    west=271.8
    for i in range(7):
        east=291-i*1.5
        b((west+east)*.5,383,foot+i*rise,east-west,49,rise,'stone')
        b(east-.095,383,foot+(i+1)*rise-.004,.121,48.84,.012,'#9d8874')
    for offset in (-23.86,-8.42,8.42,23.86):
        y=383+offset
        for i in (0,2,4,6):
            x=290.65-i*1.5
            z=foot+(i+1)*rise
            t((x,y,z-.005),(x,y,z+.911),.042,'metal',10)
            t((x,y,z-.009),(x,y,z+.036),.104,'slate',10)
        for dz in (.446,.915):
            t((291.12,y,.278+dz),(281.65,y,1.35+dz),.048,'metal',10)
            t((281.65,y,1.35+dz),(280.65,y,1.35+dz),.048,'metal',10)
    # Deep glazing and a continuous base tie the porch into the main glass volume.
    b(261.72,383,.152,20.56,33,.165,'slate')
    b(261.72,383,.31,20.56,33,8.4,'glass')
    for i in range(14):
        b(272.054,383+(i-6.5)*2.48,.308,.284,.145,7.47,'metal')
    for z in (1.35,4.33,6.13,7.49):
        b(272.079,383,z,.191,32.91,.104,'metal')
    for j in (-4,-2,0,2,4):
        def jamb(d,u,z,w,depth,h,mat):
            b(272.08+u,383+j*2.48+d,1.35+z,depth,w,h,mat)
        portal(jamb,2.162,2.97,False)
    for side in (-1,1):
        for i in range(8):
            b(252.7+i*2.53,383+16.55*side,.31,.108,.156,7.47,'metal')
    b(273.6,383,7.74,7,38,.68,'rim')
    b(277.063,383,7.855,.122,38.1,.186,'slate')
    for j in range(-4,5):
        b(274.76,383+4*j,7.696,1.347,.281,.052,'lamp')
    b(271,383,9.2,4.7,81,1.23,'pearl')
    # Keep the canopy supported beyond the entrance glazing.
    for dy in (-17.23,17.23):
        b(274.97,383+dy,1.35,.559,.573,6.4,'ivory')
        b(274.97,383+dy,1.345,.902,.915,.376,'slate')
