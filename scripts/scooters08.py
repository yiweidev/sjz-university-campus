"""Parked electric mopeds outside the south shops. All dimensions in metres."""
from math import sin, cos, pi, radians


RUBBER = '#24252b'
SADDLE = '#36333a'
ALLOY = '#b8babc'
PINK = '#d8a3ac'
ICE = '#a9ced0'


def _moped(a, x, y, heading, paint, cover, box, scale):
    # The bike's local +Y points towards the front wheel.
    turn = radians(heading)
    c, s = cos(turn)*scale, sin(turn)*scale

    def point(i, j, z):
        return x+c*i-s*j, y+s*i+c*j, .132+scale*z

    def rod(p, q, r, mat, n=6):
        a.tube(point(*p), point(*q), r*scale, mat, n)

    def slab(i, j, z, w, d, h, mat):
        a.box(*point(i, j, z), scale*w, scale*d, scale*h, mat, turn)

    def skin(rings, mat, n=10, axle=None, close=False):
        # Body shells are stacked ellipses. Wheel shells use sections along
        # the axle instead. Reverse plan Y for Blender's right-handed basis.
        v, f = [], []
        for ring in rings:
            for k in range(n):
                t = 2*pi*k/n
                if axle is None:
                    z, mid, rx, ry = ring
                    p = rx*cos(t), mid-ry*sin(t), z
                else:
                    along, rad = ring
                    p = along, axle-rad*cos(t), .225+rad*sin(t)
                v.append(a.point(*point(*p)))
        for j in range(0, len(v) if close else len(v)-n, n):
            for k in range(n):
                i, h = j+k, j+(k+1)%n
                f.append((i, h, (h+n)%len(v), (i+n)%len(v)))
        if not close:
            f.extend([tuple(range(n-1, -1, -1)), tuple(range(len(v)-n, len(v)))])
        a.put(v, f, mat)

    for axle in (-.535, .535):
        skin([(-.047, .173), (-.046, .204), (-.022, .225), (.022, .225),
              (.046, .204), (.047, .173)], RUBBER, 16, axle, True)
        skin([(-.039, .148), (-.039, .176), (.039, .176), (.039, .148)],
             ALLOY, 16, axle, True)
        rod((-.056, axle, .225), (.056, axle, .225),
            .115 if axle < 0 else .061, 'metal', 12)
        for k in range(3):
            u, v = .157*cos(k*pi/3), .157*sin(k*pi/3)
            rod((0, axle-u, .225-v), (0, axle+u, .225+v), .014, ALLOY)
        for side in (-1, 1):
            i = side*.067
            rod((i, axle, .225), (i, .393, .719) if axle > 0 else (i, -.174, .253),
                .022, 'metal')
            if axle < 0:
                rod((i, axle, .225), (i, -.394, .506), .027, SADDLE)

    skin([(.198, .055, .147, .38), (.256, .07, .19, .395),
          (.296, .076, .184, .392)], paint)
    slab(0, .075, .296, .292, .398, .027, RUBBER)
    # Rear side fairings, saddle with raised pillion and tail reflector.
    skin([(.276, -.25, .143, .178), (.453, -.339, .199, .282),
          (.541, -.395, .221, .369), (.639, -.389, .209, .351),
          (.70, -.385, .167, .299)], paint, 14)
    skin([(.678, -.378, .155, .297), (.743, -.379, .19, .338),
          (.798, -.392, .16, .299)], SADDLE, 14)
    slab(0, -.746, .563, .178, .048, .062, 'red')
    slab(0, -.712, .403, .181, .027, .102, '#457c66')
    for side in (-1, 1):
        i = side*.157
        rod((i, -.095, .236), (i*1.33, -.214, .016), .014, RUBBER)
        rod((i, -.474, .63), (i, -.805, .764), .015, ALLOY)
        slab(i, -.14, .28, .065, .172, .029, SADDLE)
    if box:
        skin([(.76, -.785, .14, .127), (.955, -.779, .225, .172),
              (.995, -.779, .206, .165)], paint)
        skin([(.99, -.779, .216, .171), (1.04, -.779, .184, .152)], SADDLE)
    # Curved shield and mudguard. Steerer is raked back towards the rider.
    skin([(.281, .315, .139, .087), (.497, .39, .188, .12),
          (.694, .398, .211, .121), (.87, .358, .144, .085)], paint)
    skin([(.437, .566, .069, .197), (.499, .541, .093, .156),
          (.523, .522, .071, .088)], paint)
    rod((0, .39, .715), (0, .294, 1.07), .046, 'metal')
    skin([(.947, .306, .091, .076), (1.035, .318, .184, .122),
          (1.103, .31, .133, .088)], paint)
    rod((0, .38, 1.036), (0, .448, 1.036), .086, ALLOY, 12)
    rod((0, .448, 1.036), (0, .459, 1.036), .070, 'pearl', 12)
    for side in (-1, 1):
        i = .268*side
        rod((0, .304, 1.04), (i, .235, 1.037), .021, ALLOY)
        rod((i*.81, .245, 1.037), (i*1.29, .21, 1.034), .026, RUBBER)
        rod((i*.61, .265, 1.04), (i*1.08, .306, 1.213), .009, 'metal')
        rod((i*1.08, .298, 1.213), (i*1.08, .341, 1.213), .063, RUBBER, 10)
        rod((i*1.08, .292, 1.213), (i*1.08, .297, 1.213), .053, ALLOY, 10)
    # Open wire basket, with wider lip than base.
    slab(0, .627, .605, .31, .234, .025, RUBBER)
    for d in (-1, 1):
        rod((-.196, .627+d*.147, .849), (.196, .627+d*.147, .849), .011, RUBBER)
        rod((d*.196, .48, .849), (d*.196, .774, .849), .011, RUBBER)
        for k in range(-2, 3):
            rod((.072*k, .627+d*.114, .621), (.092*k, .627+d*.147, .849), .006, SADDLE, 4)
        for k in (-1, 0, 1):
            rod((.15*d, .627+k*.098, .62), (.196*d, .627+k*.135, .85), .006, SADDLE, 4)
    if cover:
        # Padded wind apron wraps the bars and trails over the rider's knees.
        skin([(.366, .235, .217, .097), (.642, .235, .267, .122),
              (.895, .186, .32, .171), (1.064, .206, .35, .118),
              (1.106, .203, .321, .079)], cover, 12)
        for d in (-1, 1):
            rod((d*.22, .198, 1.01), (d*.345, .086, 1.045), .086, cover, 8)
            rod((d*.345, .084, 1.045), (d*.351, .078, 1.048), .065, SADDLE, 8)
            for k in range(3):
                j = .437+.169*k
                rod((d*(.222+.028*k), .21, j), (d*(.245+.028*k), .212, j+.135), .011, 'rim')


def scooters(a):
    for row in [
        (393.12, 1104.26, 19, ICE, None, True, .96),
        (394.26, 1104.51, 23, 'pearl', PINK, False, 1.02),
        (395.47, 1104.29, 16, PINK, None, True, .95),
        (396.69, 1104.58, 27, 'ivory', ICE, False, 1.01),
        (397.90, 1104.33, 12, '#613845', None, True, 1.05),
        (424.62, 1105.06, -17, SADDLE, None, False, 1.02),
        (425.91, 1104.83, -22, 'pearl', PINK, True, .96),
        (427.23, 1105.04, -13, ICE, None, False, 1.04)
    ]:
        _moped(a, *row)
