"""Export the dual-campus Blender scene to UE5's CampusWalk SCV3 stream.

blender -b dist/石院漫游-1.4-双校区.blend --python-exit-code 1 -P scripts/ue_export.py

No add-ons or external mesh files required. Only the map binary and its audit
report are written. The source scene is never saved. Units in the stream are cm.
"""
import csv
import hashlib
import json
from collections import Counter, defaultdict
from pathlib import Path
from mathutils import Vector
from mathutils.geometry import closest_point_on_tri
import struct
import zlib

import bpy
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "UE5/CampusWalk/Content/CampusData"
OUTPUT = DATA / "campus.bin"
REPORT = ROOT / "qa/ue-mesh.json"
DATA.mkdir(parents=True, exist_ok=True)
REPORT.parent.mkdir(exist_ok=True)

# A component is shared across meshes for each (flags, sRGB) combination.
# 0 = visual, 1 = visual and collision, 3 = invisible collision.
parts = defaultdict(list)
trees = Counter()
templates = {}
smooth = defaultdict(list)
source = Counter()


def collect(array, field, count, dtype=np.float32):
    result = np.empty((len(array), count), dtype=dtype)
    array.foreach_get(field, result.ravel())
    return result


def triangles(mesh):
    mesh.calc_loop_triangles()
    return collect(mesh.loop_triangles, 'vertices', 3, np.int32)


def pack_color(material):
    c = np.clip(np.array(material.diffuse_color[:3]), 0, 1)
    encoded = np.where(c < .0031308, c * 12.92, 1.055 * c**(1/2.4) - .055)
    r, g, b = np.rint(encoded * 255).astype(int).tolist()
    return (r << 16) + (g << 8) + b


def points_in_world(ob, coords):
    # X north, Y east, Z up. Swapping the first two axes reverses the
    # coordinate system exactly once. Retain Blender's triangle order for UE.
    matrix = np.array(ob.matrix_world, dtype=np.float64)[[1, 0, 2], :]
    return ((coords @ matrix[:, :3].T + matrix[:, 3]) * 100).astype('<f4')


def architecture(ob):
    mesh = ob.data
    # Walkable interiors keep upper walls, landings, floors and furniture.
    interior = str(ob.get('pid', '')).startswith(('s_up12_','n_up12_','s_lib','s_shop','s_study','s_learn','s_east','s_lab','s_southgate','s_res','s_hall','s_lifeservice','s_dining2','n_hall','n_lib','n_xingzhi_in'))
    ids = triangles(mesh)
    pos = points_in_world(ob, collect(mesh.vertices, 'co', 3))
    tri = pos[ids]
    source['static_triangles'] += len(ids)
    slot = collect(mesh.loop_triangles, 'material_index', 1, np.int32).ravel()
    # Retain complete wall and ground intersections. Decorative lights,
    # lettering, paint, door handles and very small trim need no physics.
    for i, m in enumerate(mesh.materials):
        group = tri[slot == i]
        if not len(group):
            continue
        # Net panels in WebGL use a wire shader. The standalone game
        # keeps posts/rails only rather than exporting an opaque slab.
        if m.name in ('SJ_net14','SJ_displayGlass14'):continue
        rgb = pack_color(m)
        if '_type' in ob.name or str(ob.get('pid', '')).startswith(('s_iron10','n_iron10','s_city10','n_city10','n_orn10','s_orn11','n_orn11','n_adjacent11')) or m.name in ('SJ_lamp','SJ_star14','SJ_skyVault14', 'SJ_gold', 'SJ_red', 'SJ_libstrip','SJ_shoplight'):
            parts[0, rgb].append(group)
            continue
        spans = np.ptp(group, axis=1)
        lo = group[:, :, 2].min(axis=1)
        hi = group[:, :, 2].max(axis=1)
        decor = spans.max(axis=1) < 16.
        if not interior:
            decor |= lo > 450.
        # Ground base plates and surface markings under 3 cm thick.
        decor |= ((hi <= 0) & (lo < -800))
        decor |= ((hi < 27) & (lo > 15.9) & (spans[:, 2] < 3.5)
                  & (rgb in (0xf5efd6, 0xffe0c4)))
        if np.any(~decor):
            parts[1, rgb].append(group[~decor])
        if np.any(decor):
            parts[0, rgb].append(group[decor])
    # Use the model's own outline to generate inward-facing edge blockers.
    if ob.name.startswith(('s_land_主体', 'n_land_主体')):
        ground = max((p for p in mesh.polygons if p.normal.z > .99 and abs(p.center.z) < .001),
                     key=lambda p: p.area)
        assert ground.area > 50000
        ring = pos[list(ground.vertices)]
        rise = np.array([0., 0., 410.], dtype=np.float32)
        for p, q in zip(ring, np.roll(ring, -1, axis=0)):
            parts[3, 0].append(np.array([[p, q + rise, q], [p, p + rise, q + rise]], dtype='<f4'))
        source['boundary_loops'] += 1


# Quantize tree vertex colours to a small fixed palette. Each surviving
# cluster comes from the artist's tree, including its orientation and scale.
PALETTE = [0x14332b, 0x284838, 0x396348, 0x487849, 0x679147, 0x92b755, 0xb5c66a,
           0x274b40, 0x2b5f4b, 0x346956, 0x569469, 0x81a571,
           0x884f52, 0xbc7777, 0xe6959c, 0xf9b9b8, 0xffdbcc, 0xfff1f4]
RGB = np.array([[(c >> s) & 255 for s in (16, 8, 0)] for c in PALETTE])


def plant(mesh):
    """Keep complete trunk and selected closed sprays, never individual leaves' faces."""
    pos = collect(mesh.vertices, 'co', 3)
    colors = collect(mesh.color_attributes["COLOR_0"].data, 'color_srgb', 4)[:, :3]
    ids = triangles(mesh)
    # Each tree consists of disjoint tubes and closed, irregular ellipsoids.
    roots = np.arange(len(pos))
    def find(k):
        while roots[k] != k:
            roots[k] = roots[roots[k]]
            k = roots[k]
        return k
    for a, b in collect(mesh.edges, 'vertices', 2, np.int32):
        ra, rb = find(a), find(b)
        roots[max(ra, rb)] = min(ra, rb)
    tags = np.array([find(i) for i in range(len(roots))])
    components = tags[ids[:, 0]]
    kind = mesh.name.split('_')[1]
    groups = defaultdict(list)
    for ix in np.unique(components):
        faces = ids[components == ix]
        subtree = tags == ix
        dx, dy, dz = np.ptp(pos[subtree], axis=0)
        c = colors[subtree].mean(axis=0)
        trunk = ix == 0 and kind != 'shrub'
        woody = bool(c[0] > c[1] and c[1] > c[2] * 1.1 and c[2] < .35)
        if trunk:
            groups[1, 0x684c38].append(faces)
        elif woody:
            if max(dx, dy, dz) > .135:
                groups[0, 0x7a5a43].append(faces)
        else:
            # Reject small accent clumps as whole components, avoiding holes.
            cutoff = {'plane': .011, 'flower': .01, 'willow': .0025,
                      'pine': .0012, 'poplar': .003, 'shrub': 0.}.get(kind, .005)
            if dx * dy * dz < cutoff:
                continue
            color = PALETTE[np.sum((RGB - c * 255) ** 2, axis=1).argmin()]
            groups[0, color].append(faces)
    assert any(key[0] == 0 for key in groups)
    normals = collect(mesh.vertex_normals, 'vector', 3)
    return pos, normals, {k: np.concatenate(v) for k, v in groups.items()}, len(ids)


def foliage(ob):
    mesh = ob.data
    if mesh.name not in templates:
        templates[mesh.name] = plant(mesh)
    local, normals, groups, count = templates[mesh.name]
    transformed = points_in_world(ob, local)
    axes = np.array(ob.matrix_world, dtype=np.float64)[[1, 0, 2], :3]
    normal = normals @ np.linalg.inv(axes)
    normal /= np.maximum(np.linalg.norm(normal, axis=1, keepdims=True), 1.e-9)
    for key, faces in groups.items():
        smooth[key].append(np.concatenate((transformed, normal.astype('<f4')), axis=1)[faces])
        source['kept_foliage_triangles'] += len(faces)
        if key[0]:
            source['tree_trunks'] += 1
    source['foliage_triangles'] += count
    trees[mesh.name.split('_')[1]] += 1

def indexed(pts, smooth_normals=None):
    # Compute the exact transformed flat normal. The negative sign compensates
    # for UE's handedness. Preserve hard corners by indexing position + normal.
    normal = np.cross(pts[:, 2] - pts[:, 0], pts[:, 1] - pts[:, 0])
    length = np.linalg.norm(normal, axis=1)
    ok = np.isfinite(length) & (length > 1.e-4)
    source['degenerate_removed'] += int((~ok).sum())
    normal = normal[ok] / length[ok, None]
    pts = pts[ok]
    n = len(pts)
    if n == 0:
        return None, None
    packed = np.empty((n, 3, 6), dtype='<f4')
    packed[:, :, :3] = pts
    if smooth_normals is None:
        packed[:, :, 3:] = np.round(normal[:, None, :], 5)
    else:
        corner = smooth_normals[ok]
        # Correct sharply folded tips whose vertex normal would point inversely.
        flip = np.any(np.sum(corner * normal[:, None, :], axis=2) <= .0001, axis=1)
        corner[flip] = normal[flip, None, :]
        packed[:, :, 3:] = corner
    packed[packed == 0] = 0
    packed = packed.reshape(-1, 6)
    # Sort opaque rows by bytes, avoiding slow record-by-record float sorting.
    _, take, indices = np.unique(packed.view('V24').ravel(), return_index=True, return_inverse=True)
    return packed[take], indices.astype('<u4').ravel()


def write(path):
    count = 0
    with path.open('wb') as stream:
        stream.write(struct.pack('<4sI', b'SCV3', 0))
        for flags, color in sorted(set(parts) | set(smooth)):
            batches = []
            if (flags, color) in parts:
                faces = np.concatenate(parts.pop((flags, color)))
                batches.append(indexed(faces))
            if (flags, color) in smooth:
                plant_data = np.concatenate(smooth.pop((flags, color)))
                batches.append(indexed(plant_data[:, :, :3], plant_data[:, :, 3:]))
            batches = [e for e in batches if e[0] is not None]
            if not batches:
                continue
            points, index = batches[0]
            if len(batches) == 2:
                more, seq = batches[1]
                index = np.concatenate((index, seq + len(points)))
                points = np.concatenate((points, more))
            # One compressed stream per section keeps the loader's scratch
            # allocation bounded without discarding faces, colours or normals.
            packed = zlib.compress(points.tobytes()+index.tobytes(), level=4)
            stream.write(struct.pack('<5I', flags, color, len(points), len(index), len(packed)))
            stream.write(packed)
            count += 1
        stream.seek(4)
        stream.write(struct.pack('<I', count))


def floors_at(tri, x, y):
    # Intersect a vertical line with candidate (projected) triangles.
    xy = tri[:, :, :2]
    q = np.array([x, y])
    near = np.all((xy.min(axis=1) <= q) & (xy.max(axis=1) >= q), axis=1)
    t = tri[near].astype(np.float64)
    a, b, c = t[:, 0], t[:, 1], t[:, 2]
    ab, ac = b - a, c - a
    det = ab[:, 0]*ac[:, 1] - ac[:, 0]*ab[:, 1]
    ok = det < -1e-5
    ab, ac, a, det = ab[ok], ac[ok], a[ok], det[ok]
    dx, dy = x - a[:, 0], y - a[:, 1]
    u = (dx*ac[:, 1] - dy*ac[:, 0]) / det
    v = (dy*ab[:, 0] - dx*ab[:, 1]) / det
    z = a[:, 2] + u*ab[:, 2] + v*ac[:, 2]
    return z[(u >= -1.e-6) & (v >= -1.e-6) & (u+v <= 1.000001)]


def trace_route(tri, start, marker, floor, margin=700., check_rise=False):
    """Conservative straight approach to within margin cm, checked every 20 cm.

    This checks static surface continuity and body clearance, not character
    dynamics. Ignore obstacles below the 28 cm step limit during this test.
    """
    length = np.linalg.norm(marker - start)
    end = max(length - margin, 0.)
    axis = (marker - start) / max(length, 1.)
    lo, hi = tri.min(axis=1), tri.max(axis=1)
    largest = 0.
    risers = 0
    for d in np.linspace(0., end, int(np.ceil(end / 20)) + 1):
        xy = start + d * axis
        surfaces = floors_at(tri, *xy)
        hits = surfaces[(surfaces <= floor + 28.01) & (surfaces > -.1)]
        if not len(hits):
            return dict(passable=False, at_cm=round(float(d)), reason='no landing')
        landing = max(hits)
        if check_rise and floor - landing > 28.01:
            return dict(passable=False, at_cm=round(float(d)), reason='drop over a step')
        if landing - floor > 9.:
            risers += 1
        largest = max(largest, abs(floor - landing))
        floor = landing
        overlap = np.all((lo[:, :2] < xy + 36) & (hi[:, :2] > xy - 36), axis=1)
        overlap &= (lo[:, 2] < floor + 184) & (hi[:, 2] > floor + 28.01)
        for t in tri[overlap]:
            face = [Vector(row) for row in t]
            for k in range(36, 149, 8):
                center = Vector((*xy, floor + k))
                if (closest_point_on_tri(center, *face) - center).length < 35.99:
                    return dict(passable=False, at_cm=round(float(d)), reason='capsule candidate')
    return dict(passable=True, distance_cm=round(float(end)), max_step_cm=round(float(largest), 2),
                end_z_cm=round(float(floor), 2), risers=risers)


def test_stops(tri):
    results = []
    lo, hi = tri.min(axis=1), tri.max(axis=1)
    with (DATA / 'stops.csv').open(encoding='utf-8-sig', newline='') as f:
        for site, title, mx, my, sx, sy, yaw in csv.reader(f):
            spawn = np.array([int(sx), int(sy)])
            marker = np.array([int(mx), int(my)])
            xymin = np.minimum(spawn, marker) - 60
            xymax = np.maximum(spawn, marker) + 60
            mask = np.all((lo[:, :2] < xymax) & (hi[:, :2] > xymin), axis=1)
            candidates = tri[mask]
            z = max(h for h in floors_at(candidates, *spawn) if h < 260)
            marker_limit = 558 if (site, title) == ('s', 'South Library') else 260
            z2 = max(h for h in floors_at(candidates, *marker) if h < marker_limit)
            # Conservative box test at the initial actor position. This is
            # independent of the engine's capsule sweep and cooking phase.
            overlap = np.all((lo[:, :2] < spawn + 36) & (hi[:, :2] > spawn - 36), axis=1)
            overlap &= (lo[:, 2] < 257) & (hi[:, 2] > 73)
            # AABB corner overlap is not a collision. Check actual closest
            # surface distance to the vertical axis of the 36/92 cm capsule.
            clearance = 999.
            for t in tri[overlap]:
                face = [Vector(row) for row in t]
                for k in range(109, 222, 4):
                    center = Vector((*spawn, k))
                    point = closest_point_on_tri(center, *face)
                    clearance = min(clearance, (point - center).length)
            assert clearance > 36.1 and z < 73 and z >= 0
            route = trace_route(candidates, spawn, marker, z)
            assert route['passable'], (title, route)
            results.append(dict(title=title, marker_xy_cm=marker.tolist(), spawn_xy_cm=spawn.tolist(),
                                spawn_z_cm=round(float(z), 2),
                                marker_z_cm=round(float(z2), 2),
                                initial_capsule_clear=True, approach=route))
    return results


def test_library(tri):
    """Check the decoded physics mesh from the plaza to the 2F hall and up all flights."""
    def cm(x, y):
        return np.array([(600-y)*100., (x-400)*100.])

    # Restrict the expensive capsule probes to the two intersecting corridors.
    low, high = tri.min(axis=1), tri.max(axis=1)
    nearby = np.all((high[:, :2] > cm(226, 395)) & (low[:, :2] < cm(308, 372)), axis=1)
    tri, low, high = tri[nearby], low[nearby], high[nearby]

    def route(name, points, initial, expected, risers):
        level = initial
        checks = []
        for start, finish in zip(points, points[1:]):
            a, b = cm(*start), cm(*finish)
            mask = np.all((low[:, :2] < np.maximum(a,b)+40) &
                          (high[:, :2] > np.minimum(a,b)-40), axis=1)
            mask &= (high[:, 2] >= initial-30) & (low[:, 2] <= expected+205)
            result = trace_route(tri[mask], a, b, level, margin=0., check_rise=True)
            assert result['passable'], (name, start, finish, result)
            checks.append(result)
            level = result['end_z_cm']
        assert abs(level-expected) < 3., (name, 'floor', level, expected)
        observed = sum(s['risers'] for s in checks)
        assert observed == risers, (name, 'risers', observed, risers, checks)
        return dict(name=name, start_z_cm=initial, end_z_cm=level, risers=observed,
                    max_step_cm=max(s['max_step_cm'] for s in checks),
                    distance_cm=sum(s['distance_cm'] for s in checks),
                    plan_xy_m=points, passable=True)

    heights = [18] + [530 + i*450 for i in range(7)]
    reports = [route('east stairs and open door to 2F',
                     [(307,383), (274,383), (239,383), (239,373.4)],
                     heights[0], heights[1], 32)]
    # A visitor can reverse direction at the west half-landing and walk the
    # full east landing across to the next flight, not just stand on its ends.
    for i, (floor, top) in enumerate(zip(heights, heights[1:]), 1):
        path = [(239,373.4), (227.9,373.4), (227.9,376.2), (239,376.2), (239,373.4)]
        reports.append(route(f'{i}F to {i+1}F', path, floor, top, 32 if i == 1 else 28))
    # The cabin and door pairs are runtime meshes. Static solids must leave
    # room for every car position, and for the entire passenger at each door.
    for x in (233.37, 234.38, 235.39):
        for y in (392.,392.95,394.):
            levels = floors_at(tri, *cm(x,y))
            assert not np.any((levels>20)&(levels<3500)), ('blocked lift well',x,y,levels)
    for i, floor in enumerate(heights,1):
        mask = (np.all((high[:,:2] > cm(233.55,392.23)) & (low[:,:2] < cm(235.21,391.25)),axis=1) &
                (low[:,2] < floor+218) & (high[:,2] > floor+12))
        assert not np.any(mask), ('blocked lift entrance',i,tri[mask][:3])
        reports.append(route(f'{i}F lift approach',[(236.45,389.3),(236.45,390.18),(234.38,390.18),
                                                   (234.38,391.43)],floor,floor,0))
    return dict(floors_cm=heights, sample_interval_cm=20, capsule_radius_cm=36,
                capsule_height_cm=184, routes=reports)


def test_landmarks(tri):
    # Probe actual corners from scripts/south08.py and scripts/landmarks.py after SCV3 decoding.
    xyz = tri.reshape(-1, 3)
    corners = {'south_gate_west': [-49382.5, -37., 322.6],
               'south_gate_east': [-49123.25, 1917.5, 601.2],
               'ziqiang_stone_base': [-2865, -6563, 41]}
    for name, point in corners.items():
        assert np.any(np.all(abs(xyz - point) < .05, axis=1)), name
    start, finish = np.array([-52200, 1000]), np.array([-48400, 1000])
    region = tri[np.all((tri[:, :, :2].max(axis=1) > start - 60) &
                        (tri[:, :, :2].min(axis=1) < finish + 60), axis=1)]
    floor = max(z for z in floors_at(region, *start) if 0 <= z < 73)
    passage = trace_route(region, start, finish, floor, margin=0.)
    assert passage['passable'], passage
    return dict(corners_cm=corners, south_gate_center_xy_cm=[-49130, 1040],
                entrance_path_xy_cm=[start.tolist(), finish.tolist()], passage=passage)


def verify(path):
    raw = path.read_bytes()
    magic, sections = struct.unpack_from('<4sI', raw)
    assert magic == b'SCV3' and 0 < sections <= 20000
    assert len(raw) < 100*1024*1024
    count_v, count_t = 0, 0
    off = 8
    collider = []
    types = Counter()
    for _ in range(sections):
        flags, color, nv, ni, packed = struct.unpack_from('<5I', raw, off)
        off += 20
        assert flags in (0, 1, 3) and color < (1 << 24)
        assert 3 <= nv <= 8000000 and 3 <= ni <= 24000000 and ni % 3 == 0
        chunk = zlib.decompress(raw[off:off+packed])
        assert len(chunk) == nv*24+ni*4
        off += packed
        v = np.frombuffer(chunk, '<f4', 6 * nv).reshape(nv, 6)
        i = np.frombuffer(chunk, '<u4', ni, 24*nv).reshape(-1, 3)
        assert np.all(np.isfinite(v)) and i.max() < nv
        assert np.allclose(np.linalg.norm(v[:, 3:], axis=1), 1., atol=.00002)
        t = v[i, :3]
        cp = np.cross(t[:, 2] - t[:, 0], t[:, 1] - t[:, 0])
        for corner in range(3):
            assert np.all(np.sum(cp * v[i[:, corner], 3:], axis=1) > 0.)
        if flags & 1:
            collider.append(t)
        types[str(flags)] += len(t)
        count_t += len(t)
        count_v += len(v)
    assert off == len(raw)
    col = np.concatenate(collider)
    assert source['boundary_loops'] == 2
    assert source['tree_trunks'] == sum(trees.values()) - trees.get('shrub', 0)
    assert sum(trees.values()) > 1500
    scene = Path(bpy.data.filepath)
    return dict(file=OUTPUT.name, sha256=hashlib.sha256(raw).hexdigest(), bytes=off,
                scene=scene.name, scene_sha256=hashlib.sha256(scene.read_bytes()).hexdigest(),
                basis='cm X north, Y east, Z up', sections=sections,
                vertices=count_v, triangles=count_t, collision_triangles=len(col),
                triangles_by_flags=types, trees_by_species=trees, source=source,
                checks='SCV3 zlib sections, indices, face orientation, normals, spawn/marker ground probes, spawn capsule axis sampled every 4 cm and 20 cm approach samples to 7 m',
                stops=test_stops(col), landmarks=test_landmarks(col),
                library=test_library(col), runtime_tested=False)


def main():
    for ob in sorted(bpy.context.scene.objects, key=lambda o: o.name):
        if ob.type != 'MESH':
            continue
        if ob.name.startswith('Flora_'):
            foliage(ob)
        else:
            architecture(ob)
    print('Collected', len(set(parts) | set(smooth)), 'batches', dict(source), flush=True)
    pending = OUTPUT.with_suffix('.bin.pending')
    try:
        write(pending)
        result = verify(pending)
        pending.replace(OUTPUT)
    finally:
        pending.unlink(missing_ok=True)
    REPORT.write_text(json.dumps(result, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')
    print('SCV3', result['sections'], result['bytes'], result['triangles'],
          'triangles', len(result['stops']), 'stops', flush=True)


if __name__ == '__main__':
    main()
