"""校园模型用的米制树木库。Blender 5.2，外部无依赖。

create_trees([(x, y, z, height, species, seed), ...], collection) 返回对象列表。
物体原点在树干基部。网格、材质按变体共享，单独编辑请先转为单用户数据。
"""

from math import cos, sin, pi, sqrt
from random import Random

import bpy
from mathutils import Vector


TAU = 2 * pi
GOLD = pi * (3 - sqrt(5))
KINDS = ("plane", "poplar", "pine", "flower", "willow", "shrub")
VARIANTS = 5


def _rgb(s):
    return Vector(tuple(x / 255 for x in bytes.fromhex(s)))


def _rad(angle, radius, z=0):
    return Vector((radius*cos(angle), radius*sin(angle), z))


def _v(x=0, y=0, z=0):
    return Vector((x, y, z))


# Colors are authored in sRGB. The glTF exporter reads linear color from Blender.
_PALETTES = {
    "plane": [
        ("284e38", "578644", "aabd62"),
        ("244837", "46784a", "93b858"),
        ("2e5035", "679748", "b6c96e"),
        ("285139", "52854c", "b3be59"),
        ("254e3b", "52814a", "95b85a"),
    ],
    "poplar": [
        ("38532f", "719643", "bfc966"),
        ("2a5038", "619847", "acce61"),
        ("3a5534", "78a051", "c1cb71"),
        ("334e35", "638748", "b6c360"),
        ("2b5132", "678c3f", "b8bf5f"),
    ],
    "pine": [
        ("193d37", "35705a", "729e72"),
        ("173b30", "39684a", "779a5f"),
        ("1c4338", "346752", "6b9771"),
        ("173932", "315c49", "739162"),
        ("1f4130", "3b7052", "82a866"),
    ],
    "flower": [
        ("8c4d53", "dc8c8e", "ffd5c7"),
        ("a55b64", "efaaa8", "ffe8d8"),
        ("a76273", "f0a5b8", "fff2e8"),
        ("94585b", "e89095", "ffcec7"),
        ("aa6f78", "fac7c3", "fff3e8"),
    ],
    "willow": [
        ("284f34", "638e3d", "bdc964"),
        ("334e32", "799a4d", "c6d46f"),
        ("305037", "769e4e", "c4d26e"),
        ("364f38", "759145", "c6d063"),
        ("305136", "699644", "c6cf6d"),
    ],
    "shrub": [
        ("234331", "45703e", "8da745"),
        ("2b4831", "537638", "98b657"),
        ("344a2e", "678738", "adbe59"),
        ("213f35", "41683d", "7ea14b"),
        ("344e32", "669543", "b3ce5c"),
    ],
}


def _ramp(spec):
    return tuple(map(_rgb, spec))


def _sample(ramp, t):
    a, b, c = ramp
    if t < .5:
        return a.lerp(b, max(0., t*2))
    return b.lerp(c, min(1., t*2 - 1))


class _Plant:
    """Closed branching tubes and graduated, irregular, overlapping leaf sprays."""

    def __init__(self, kind, variant):
        self.rng = Random(301919 + KINDS.index(kind)*78901 + variant*13)
        self.u = self.rng.uniform
        self.kind = kind
        self.variant = variant
        self.points, self.faces, self.colors = [], [], []
        self.palette = _ramp(_PALETTES[kind][variant])
        self.greens = _ramp(_PALETTES["plane"][variant])
        self.wood = _ramp(("382e28", "71543d", "a7916e"))
        self.phase = self.u(0, TAU)

    def point(self, p, rgb):
        self.points.append(p)
        self.colors.extend((*rgb, 1.0))
        return len(self.points) - 1

    def bridge(self, a, b):
        for k in range(len(a)):
            j = (k + 1) % len(a)
            self.faces.append((a[k], a[j], b[j], b[k]))

    def tube(self, path, widths, sides=3, leaf=False, shade=0.):
        # A consistent local frame avoids pinched elbows in leaning stems.
        delta = (path[-1] - path[0]).normalized()
        left = delta.orthogonal().normalized()
        previous = None
        angle = self.u(0, TAU)
        for i, p in enumerate(path):
            tangent = (path[min(i+1, len(path)-1)] - path[max(0, i-1)]).normalized()
            up = tangent.cross(left).normalized()
            left = up.cross(tangent).normalized()
            ring = []
            for k in range(sides):
                t = angle + TAU*k/sides
                d = (left*cos(t) + up*sin(t)) * widths[i]
                if leaf:
                    c = _sample(self.palette, shade + .15*i + self.u(-.09, .08))
                else:
                    c = _sample(self.wood, .28 + .29*p.z + self.u(-.1, .16))
                ring.append(self.point(p + d, c))
            if previous:
                self.bridge(previous, ring)
            else:
                self.faces.append(tuple(reversed(ring)))
            previous = ring
        self.faces.append(tuple(previous))

    def spray(self, center, span, angle, shade=0., sides=5, tiny=False,
              green=False, lean=0., tilt=0.):
        """A tuft has a leaning spine, a tilted edge and independently staggered tips."""
        palette = self.greens if green else self.palette
        rx, ry, rz = span
        fwd = _rad(angle, rx)
        across = _rad(angle+pi/2, ry)
        mid = self.u(.0, TAU)
        bias = .12*center.z + shade + self.u(-.07, .04)
        tip = self.u(-.28, .28)
        root = self.point(center - _v(z=rz) - fwd*lean*.6, _sample(palette, .06 + bias))
        previous = None
        rings = [(.02, 1.)] if tiny else [(-.31, .94), (.46, .83)]
        for h, r in rings:
            loop = []
            for j in range(sides):
                a = mid + TAU*(j+self.u(-.12, .12))/sides
                rr = r*self.u(.78, 1.21)
                z = h + self.u(-.205, .205)
                p = (center + fwd*(cos(a)*rr + lean*z) + across*sin(a)*rr
                     + _v(z=(z + tilt*cos(a))*rz))
                c = _sample(palette, .34 + .33*z + bias + self.u(-.105, .125))
                loop.append(self.point(p, c))
            if previous:
                self.bridge(previous, loop)
            else:
                for j in range(sides):
                    self.faces.append((root, loop[j], loop[j-1]))
            previous = loop
            mid += self.u(-.16, .16)
        peak = self.point(center + _v(z=rz) + fwd*lean + across*tip,
                          _sample(palette, .82 + bias))
        for j in range(sides):
            self.faces.append((peak, previous[j-1], previous[j]))

    def deciduous(self):
        flower = self.kind == "flower"
        willow = self.kind == "willow"
        h = .22 if not willow else .28
        scale = 1.14 if flower else 1.
        base = _v()
        pivot = _rad(self.phase, self.u(.012, .037), h)
        mid = pivot + _rad(self.phase+2., self.u(.025, .062), .19)
        head = mid + _rad(self.phase+3., self.u(.035, .075), .29)
        self.tube([base, pivot*.27, pivot, mid, head],
                  [.041, .026, .021, .014, .007], 5)
        count = 7 if willow else 8
        for i in range(count):
            a = self.phase + i*GOLD + self.u(-.17, .17)
            t = i/count
            p0 = pivot.lerp(mid, min(1., t*1.65)) if t<.60 else mid.lerp(head, (t-.6)*1.6)
            reach = self.u(.225, .30) * (1. - .42*t) * scale
            height = .55 + t*.33 if not willow else .665 + t*.23
            p2 = _rad(a, reach, height + self.u(-.035, .045))
            p1 = p0.lerp(p2, .50) + _rad(a+.40, .048, self.u(-.02, .035))
            self.tube([p0, p1, p2], [.013*(1-.3*t), .009, .003], 4)
            direction = -1 if i % 2 else 1
            secondary = p2 + _rad(a+.89*direction, self.u(.071, .12), -.082)
            self.tube([p1, secondary], [.0065, .0025])
            # Low, outer, partly shaded branches remain visibly distinct from the crown.
            m = self.u(.88, 1.04)
            self.spray(secondary, (.103*m, .119*m, .097*m), a, -.12,
                       green=flower and i%2==0, lean=.20, tilt=-.1)
            self.spray(p2, (.153*m, .164*m, .153*m), a, .02, sides=6, lean=.15)
            if willow:
                for j in range(3):
                    theta = a + (j-1)*.82
                    start = p2 + _rad(theta, .087, .033)
                    crest = p2 + _rad(theta, .166, -.064)
                    dip = min(.53, self.u(.23, .52)*(1.-.38*t))
                    low = crest + _rad(theta+.2, self.u(.0, .042), -dip*.65)
                    end = low + _rad(theta-.3, self.u(-.052, .016), -dip*.35)
                    self.tube([start, crest, low, end], [.024, .063, .036, .004], 3,
                              leaf=True, shade=self.u(.18, .36))
                continue
            part = p2 + _rad(a-.82*direction, self.u(.087, .137), .015)
            self.spray(part, (.113*m, .096*m, .125*m), a, .06, sides=5, lean=.24)
            for j in range(3 if flower else 2):
                theta = a + (j-1)*1.35 + self.u(-.37, .37)
                tuft = p2 + _rad(theta, self.u(.09,.135), self.u(.045,.105))
                self.spray(tuft, (.076, .078, .066), theta, self.u(.01,.18),
                           sides=4, tiny=True, lean=.24)
        leader = head + _v(z=.162 if not willow else .12)
        self.spray(leader, (.185, .17, .183), self.phase, .03, 7)
        self.spray(mid + _v(z=.18), (.194, .20, .20), self.phase, -.12, 6,
                   green=flower)

    def poplar(self):
        stem = _rad(self.phase, self.u(.017, .049), .96)
        self.tube([_v(), stem*.08, stem*.29, stem*.64, stem],
                  [.03, .019, .014, .009, .003], 5)
        for i in range(12):
            t = i/12
            a = self.phase + GOLD*i + self.u(-.16, .16)
            r = (.074 + .037*sin(pi*t)) * (1-.47*t)
            mid = stem*(.32+.57*t) + _rad(a, r)
            self.tube([stem*(.16+.62*t), mid - _rad(a, .01, .05), mid+_v(z=.063)],
                      [.007, .004, .0018])
            self.spray(mid, (r*1.16, r*1.34, self.u(.13, .184)),
                       a, .035*t, 6, lean=.22, tilt=.14)
            for j in (-1,1):
                theta = a+j*.86
                tuft = mid + _rad(theta, r*.87, j*.039)
                self.spray(tuft, (r*.67, r*.72, .109), theta, .025, 4,
                           tiny=True, lean=.29)
        self.spray(stem*.90, (.099, .088, .165), self.phase, .07, 6)

    def pine(self):
        stem = _rad(self.phase, .016, 1)
        self.tube([_v(), stem*.062, stem*.46, stem], [.032, .021, .012, .003], 5)
        for i in range(6):
            theta = self.phase+i*GOLD
            t = i/6
            center = stem*(.266 + t*.69)
            radius = .306*(1.-.84*t)
            n = 6 if i < 3 else 5
            for j in range(n):
                a = theta + TAU*(j + self.u(-.11,.11))/n
                reach = radius*self.u(.86,1.15)
                out = center + _rad(a, reach*.55, self.u(-.044, .012))
                if i==0:
                    self.tube([center, out], [.009, .002])
                self.spray(out, (.59*reach, .39*reach, .093*(1-.35*t)), a,
                           -.042+.083*t, 4, tiny=i>2, lean=-.35, tilt=-.35)
                if i < 3:
                    twig = out + _rad(a+.55, .26*reach, .011)
                    self.spray(twig, (.30*reach, .23*reach, .064), a+.55,
                               .12, 3, tiny=True, lean=-.28, tilt=-.25)
            self.spray(center + _v(z=.065), (.53*radius, .53*radius, .107),
                       theta, .006, 5, tiny=True)
        self.spray(stem*.916, (.058,.056,.12), self.phase, .096, 5)

    def shrub(self):
        self.spray(_v(z=.44), (.62,.55,.49), self.phase, -.064, 6)
        for i in range(4):
            a = self.phase + i*TAU/4
            radius = self.u(.29, .42)
            self.spray(_rad(a, .425, radius), (.39,.37,radius), a,
                       self.u(-.08,.05), 5, tiny=i==0, lean=.22)

    def mesh(self, name, mat):
        if self.kind == "poplar":
            self.poplar()
        elif self.kind == "pine":
            self.pine()
        elif self.kind == "shrub":
            self.shrub()
        else:
            self.deciduous()
        bottom = min(p.z for p in self.points)
        height = max(p.z for p in self.points) - bottom
        coords = [(p.x/height, p.y/height, (p.z-bottom)/height) for p in self.points]
        mesh = bpy.data.meshes.new(name)
        mesh.from_pydata(coords, [], self.faces)
        mesh.materials.append(mat)
        colors = mesh.color_attributes.new(name="COLOR_0", type="BYTE_COLOR", domain="POINT")
        colors.data.foreach_set("color_srgb", self.colors)
        mesh.color_attributes.active_color = colors
        mesh.color_attributes.render_color_index = 0
        mesh.polygons.foreach_set("use_smooth", [True]*len(mesh.polygons))
        mesh.update()
        return mesh


def _foliage_material():
    mat = bpy.data.materials.get("Flora_Canopy")
    if mat:
        return mat
    mat = bpy.data.materials.new("Flora_Canopy")
    mat.diffuse_color = (.11, .26, .05, 1)
    mat.use_nodes = True
    mat.use_backface_culling = True
    graph = mat.node_tree
    shader = next(n for n in graph.nodes if n.type == "BSDF_PRINCIPLED")
    shader.inputs["Roughness"].default_value = .92
    shader.inputs["Specular IOR Level"].default_value = .18
    vcol = graph.nodes.new("ShaderNodeVertexColor")
    vcol.layer_name = "COLOR_0"
    vcol.location = (shader.location.x-240, shader.location.y)
    graph.links.new(vcol.outputs["Color"], shader.inputs["Base Color"])
    return mat


def create_trees(items, collection):
    """Create linked mesh objects from (x,y,z,height,kind,seed) tuples."""
    mat = _foliage_material()
    objects = []
    for x, y, z, h, kind, seed in items:
        if kind not in KINDS or h <= 0:
            raise ValueError(f"Unknown tree type or invalid height: {kind} {h}")
        rng = Random(int(seed))
        variant = rng.randrange(VARIANTS)
        label = f"Flora_{kind}_{variant:02d}"
        mesh = bpy.data.meshes.get(label) or _Plant(kind, variant).mesh(label, mat)
        ob = bpy.data.objects.new(label, mesh)
        ob.location = x, y, z
        ob.rotation_euler.z = rng.uniform(0., TAU)
        ob.scale = (h*rng.uniform(.91, 1.09), h*rng.uniform(.91, 1.09), h)
        collection.objects.link(ob)
        objects.append(ob)
    return objects
