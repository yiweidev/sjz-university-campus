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


def rock_monument(a, x, y, z0, depth, span, height, mat='granite', front='E'):
    """Weathered multi-faceted natural granite boulder with a clean carving plane."""
    nu, nv = 18, 6
    verts = []
    faces = []
    for j in range(nv + 1):
        v = j / nv
        taper = 1.0 - 0.14 * (v ** 1.7)
        crest = 1.0 + 0.055 * sin(v * pi) - 0.04 * cos(v * 3 * pi)
        for i in range(nu):
            ang = 2 * pi * i / nu
            ca, sa = cos(ang), sin(ang)
            # Carve natural quarry facets while keeping the inscribed face nearly planar.
            ripple = (0.075 * sin(3 * ang + 1.4 * v)
                      + 0.048 * cos(5 * ang - 2.3 * v)
                      + 0.028 * sin(7 * ang + 3.1 * v))
            rx = (depth * 0.5) * taper * (1.0 + ripple)
            ry = (span * 0.5) * (0.98 - 0.08 * (v ** 2)) * (1.0 + 0.035 * cos(4 * ang + 2 * v))
            dx = rx * ca
            dy = ry * sa
            if front == 'E' and ca > 0.28:
                dx = depth * 0.48 * (0.94 + 0.06 * ca)
            elif front == 'S' and sa > 0.28:
                dy = span * 0.48 * (0.94 + 0.06 * sa)
            elif front == 'N' and sa < -0.28:
                dy = -span * 0.48 * (0.94 - 0.06 * sa)
            top_wave = height * (0.045 * sin(2.4 * sa * pi + 0.7) + 0.025 * cos(4.2 * sa * pi))
            pz = z0 + height * v * crest + (top_wave * v if j == nv else 0.0)
            verts.append(a.point(x + dx, y + dy, max(z0, pz)))
    for j in range(nv):
        for i in range(nu):
            i2 = (i + 1) % nu
            p0, p1 = j * nu + i, j * nu + i2
            p2, p3 = (j + 1) * nu + i2, (j + 1) * nu + i
            faces.append((p0, p3, p2, p1))
    top_center = len(verts)
    verts.append(a.point(x, y, z0 + height * 1.01))
    bot_center = len(verts)
    verts.append(a.point(x, y, z0))
    for i in range(nu):
        i2 = (i + 1) % nu
        faces.append((nv * nu + i2, nv * nu + i, top_center))
        faces.append((i, i2, bot_center))
    a.put(verts, faces, mat)


def sail_lamp(a, x, y, h=11.4):
    """White twin-mast multi-sail plaza high-mast light seen in references 00, 08, 14."""
    b, t = a.box, a.tube
    b(x, y, 0, .92, .62, .28, 'slate')
    for sx in (-.21, .21):
        t((x + sx, y, .26), (x + sx, y, h), .068, 'pearl', 8)
    t((x, y, h - .4), (x, y, h + 1.35), .045, 'pearl', 6)
    for k in range(5):
        zk = 5.1 + k * 1.28
        b(x, y, zk, .56, .14, .74, 'ivory')
        b(x, y, zk + .12, .42, .22, .46, 'lamp')
        for sx in (-1, 1):
            # Upward sweeping sail fins on both sides of the twin mast.
            p0 = (x + sx * .26, y, zk + .18)
            p1 = (x + sx * .88, y, zk + .66)
            p2 = (x + sx * 1.16, y, zk + 1.02)
            t(p0, p1, .034, 'pearl', 6)
            t(p1, p2, .022, 'pearl', 6)
            b(x + sx * .62, y, zk + .36, .52, .06, .16, 'ivory', sx * .35)


def banner_lamp(a, x, y, h=4.8, banner=True):
    """Dark tapered cone lantern post with paired campus cultural banners (reference 11)."""
    b, t = a.box, a.tube
    t((x, y, 0), (x, y, .32), .14, 'slate', 8)
    t((x, y, .30), (x, y, h - .62), .068, 'slate', 8)
    # Inverted conical lantern bowl + dark cap.
    for k in range(3):
        z0 = h - .62 + k * .17
        r0 = .10 + k * .085
        t((x, y, z0), (x, y, z0 + .17), r0, 'lamp' if k < 2 else 'slate', 10)
    t((x, y, h - .11), (x, y, h - .03), .34, 'slate', 10)
    if banner:
        for s in (-1, 1):
            bx = x + s * .34
            b(x + s * .18, y, 2.15, .32, .035, .035, 'metal')
            b(x + s * .18, y, 3.18, .32, .035, .035, 'metal')
            b(bx, y, 2.18, .42, .04, .98, 'ivory')
            b(bx, y, 2.24, .34, .052, .22, '#c83e2b' if s < 0 else '#2b6cb0')


def magnolia_lamp(a, x, y, h=4.2):
    """Five-globe magnolia courtyard lamp seen in references 03 and 04."""
    t = a.tube
    t((x, y, 0), (x, y, .35), .15, 'slate', 8)
    t((x, y, .34), (x, y, h - .65), .075, 'slate', 8)
    t((x, y, h - .65), (x, y, h + .12), .055, 'slate', 6)
    t((x, y, h + .08), (x, y, h + .42), .18, 'lamp', 10)
    for k in range(4):
        ang = k * pi / 2 + pi / 4
        gx, gy = x + .42 * cos(ang), y + .42 * sin(ang)
        t((x, y, h - .55), (gx, gy, h - .18), .032, 'slate', 6)
        t((gx, gy, h - .20), (gx, gy, h + .12), .155, 'lamp', 10)


def road_sign(a, x, y, name, east_west=True):
    """Stainless-steel twin-post blue campus street sign (reference 12: 博学路)."""
    b, t = a.box, a.tube
    ang = 0.0 if east_west else pi / 2
    ca, sa = cos(ang), sin(ang)
    def sb(u, v, z, w, d, h, mat):
        b(x + u * ca - v * sa, y + u * sa + v * ca, z, w, d, h, mat, ang)
    for s in (-1, 1):
        px, py = x + s * .92 * ca, y + s * .92 * sa
        t((px, py, 0), (px, py, 2.38), .048, 'metal', 8)
        t((px, py, 2.38), (px, py, 2.45), .068, 'metal', 8)
        # Inner curved-style diagonal brace under sign frame
        bx, by = x + s * .56 * ca, y + s * .56 * sa
        t((px, py, 1.12), (bx, by, 1.48), .028, 'metal', 6)
    sb(0, 0, 1.48, 1.78, .07, .76, 'metal')
    sb(0, 0, 2.04, 1.72, .086, .16, 'tile')
    sb(-.62, 0, 2.08, .12, .096, .08, 'red')
    sb(0, 0, 1.52, 1.72, .086, .50, 'signblue')
    for side in (-1, 1):
        sb(-.68, side * .048, 1.71, .11, .012, .11, 'pearl')
        sb(.68, side * .048, 1.71, .11, .012, .11, 'pearl')
    faces = ('S', 'N') if east_west else ('E', 'W')
    for side, f in zip((1, -1), faces):
        tx, ty = x - side * .055 * sa, y + side * .055 * ca
        a.text(' '.join(name), tx, ty, 1.77, .23, 'pearl', f)
