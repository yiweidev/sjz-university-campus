"""Check the actual Blender GLB against the bundled WGS84 controls.

Run python qa/geo11.py [--baseline] [path/to/campus.glb] after a Blender
export. Baseline reports 1.0 offsets without enforcing the new fits.
Requires NumPy from requirements.txt, no network, viewer or Blender.
"""
import argparse
import json
from math import atan2, degrees, dist, hypot
from pathlib import Path
import struct
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
from survey11 import BORDERS, OFFSETS, along, plan


def check(ok, msg):
    if not ok:
        raise ValueError(msg)


def read_model(path):
    """Read float positions and unsigned triangle indices, including strides."""
    with path.open('rb') as f:
        magic, version, total, length, kind = struct.unpack('<4sIII4s', f.read(20))
        check((magic, version, total, kind) == (b'glTF', 2, path.stat().st_size, b'JSON'), 'Bad GLB header')
        doc = json.loads(f.read(length))
        size, kind = struct.unpack('<I4s', f.read(8))
        raw = f.read()
        check(kind == b'BIN\0' and len(raw) == size, 'Missing or truncated BIN chunk')

    def values(index):
        a = doc['accessors'][index]
        v = doc['bufferViews'][a['bufferView']]
        check(v['buffer'] == 0 and 'sparse' not in a, 'Expected one dense GLB buffer')
        dtype = np.dtype({5121: 'u1', 5123: '<u2', 5125: '<u4', 5126: '<f4'}[a['componentType']])
        dim = {'SCALAR': 1, 'VEC3': 3}[a['type']]
        offset = v.get('byteOffset', 0) + a.get('byteOffset', 0)
        stride = v.get('byteStride', dtype.itemsize * dim)
        return np.ndarray((a['count'], dim), dtype, raw, offset, (stride, dtype.itemsize))

    # site.py bakes solid meshes into world coordinates. Type objects have
    # their own local transforms. Never silently treat a local mesh as world.
    model = {}
    for i in doc['scenes'][doc.get('scene', 0)]['nodes']:
        node = doc['nodes'][i]
        uid = node.get('extras', {}).get('pid', '')
        if not uid or 'mesh' not in node or '_type' in node.get('name', ''):
            continue
        if uid not in TARGETS:
            continue
        check(not any(k in node for k in ('translation', 'rotation', 'scale', 'matrix')),
              f'{uid} requires a world transform, check the Blender export')
        for part in doc['meshes'][node['mesh']]['primitives']:
            mat = doc['materials'][part['material']]['name']
            pos = values(part['attributes']['POSITION'])
            check(pos.dtype == np.float32 and np.isfinite(pos).all(), f'{uid}: invalid POSITION')
            model.setdefault(uid, []).append((mat, pos, part.get('indices')))

    def points(uid, mats=None, triangles=False):
        pieces = []
        for name, xyz, index in model.get(uid, ()):
            if mats and name not in mats:
                continue
            if triangles:
                xyz = xyz[values(index).ravel()] if index is not None else xyz
            pieces.append(xyz)
        check(pieces, f'Missing geometry for {uid} / {mats}')
        pts = np.concatenate(pieces)[:, [0, 2, 1]].astype(float)
        pts[:, :2] -= OFFSETS[uid[0]]
        return pts
    return points


BUILDINGS = ('s_admin s_lab s_learn s_study s_east s_west s_lib s_hall s_lifeservice '
             's_dining2 s_service10 s_frontage n_hall n_lib n_side n_wings n_east n_life').split()
BUILDINGS += [f's_res{x}_{y}' for x in (547, 639) for y in (956, 1002, 1048)]
TARGETS = set(BUILDINGS + ['n_sportwing13','s_sportwing13','s_plaza','s_lib_F8','s_garden11','n_orn11_qiyuan','n_approach11','s_sdwing11','s_activity11','n_chem11','n_xingzhi_in','s_sport', 's_pitch', 's_mixue10', 's_gate', 'n_sport', 'n_adjacent11'])


def interiors(xy, ring):
    x, y = xy.T
    inside = np.zeros(len(x), bool)
    for (x0, y0), (x1, y1) in zip(ring, ring[1:] + ring[:1]):
        if y0 != y1:
            inside ^= ((y0 > y) != (y1 > y)) & (x < x0 + (y-y0)*(x1-x0)/(y1-y0))
    return inside


def fit(points, uid, way, baseline):
    # Diagonal extremes of the two alternating actual grass materials give
    # the four turf corners independently of the white paint and goals.
    turf = points(uid, {'SJ_rgb46885a', 'SJ_rgb549760'})[:, :2]
    corners = turf[(turf @ np.array([[-1, 1, 1, -1], [-1, -1, 1, 1]])).argmax(axis=0)]
    check(len(np.unique(corners, axis=0)) == 4, f'{uid}: degenerate turf rectangle')
    ref = np.array(plan('s', way))
    nearest = np.linalg.norm(corners[:, None, :] - ref, axis=2)
    check(len(set(nearest.argmin(axis=1))) == 4, f'{uid}: ambiguous corner matches')
    err = nearest.min(axis=1).max()
    center, target = corners.mean(axis=0), ref.mean(axis=0)
    edge = corners[1] - corners[0]
    print(f'{uid} way/{way}: centre {center.round(3)} m, size {hypot(*edge):.3f} x '
          f'{dist(corners[1], corners[2]):.3f} m, clockwise {degrees(atan2(*edge[::-1])):+.3f} deg, '
          f'centre offset {dist(center,target):.4f} m, worst corner {err:.4f} m')
    if not baseline:
        check(err <= .02, f'{uid}: turf misses projected map corners')
    return center, target


def landmarks(points, baseline=False):
    rock = points('s_gate', {'SJ_granite'})[:, :2]
    x, y = (rock.min(axis=0) + rock.max(axis=0)) / 2
    street = along(plan('s', 151283390), 1, y)
    print(f'East gate stone at ({x:.2f}, {y:.2f}), {street[0]-x:.2f} m west of Zhufeng axis. '
          'Model anchor only. The OSM file has no surveyed gate point.')
    check(dist((x, y), (656 if baseline else 571, 377)) < .5 and street[0] > x, 'East gate anchor moved')
    shop, = plan('s', 9650894563)
    roof = points('s_frontage', {'SJ_roof'}, triangles=True)[:, :2].reshape(-1, 3, 2)
    delta = roof - shop
    cross = delta[:, :, 0] * np.roll(delta[:, :, 1], -1, axis=1) - delta[:, :, 1] * np.roll(delta[:, :, 0], -1, axis=1)
    check(((cross > 0).all(1) | (cross < 0).all(1)).any(), 'Mixue POI outside the host roof')
    sign = points('s_mixue10', {'SJ_rgbd61528'})
    lo, hi = sign[:, :2].min(axis=0), sign[:, :2].max(axis=0)
    check(lo[0] < shop[0] < hi[0] and 0 < lo[1]-shop[1] < 18, 'Mixue fascia on wrong frontage')
    print(f'Mixue node/9650894563 {np.round(shop,3)} under street block roof, facade '
          f'{lo[1]-shop[1]:.2f} m south. The POI is not the door.')


def check_screens(points):
    # Project only the front surface onto XZ. A painted silhouette or a
    # filled pane would intercept these rays and fail the aperture check.
    for uid, y in [('s_learn', 306.56), ('s_study', 448.44)]:
        tri = points(uid, triangles=True).reshape(-1, 3, 3)
        front = tri[(np.abs(tri[:, :, 1]-y) < .001).all(1)][:, :, (0, 2)]
        check(len(front) > 0, f'{uid}: missing plaza screen')
        def solid(x, z):
            d = front - [x, z]
            cross = d[:, :, 0]*np.roll(d[:, :, 1], -1, 1) - d[:, :, 1]*np.roll(d[:, :, 0], -1, 1)
            return ((cross >= -1e-7).all(1) | (cross <= 1e-7).all(1)).any()
        check(not solid(465.05, 11.45) and solid(458.05, 15), f'{uid}: aperture filled or missing')
        check(solid(466.05, 14.45) == (uid == 's_study'), f'{uid}: circle/diamond mismatch')
        for z in (6.8, 9.2, 13.2, 15.6):
            for x in (471.83, 473.94, 476.05):
                check(not solid(x, z) and solid(x+.9, z), f'{uid}: window missing at {x}, {z}')
    print('PASS circle, diamond and 24 window openings in the exported plaza screens')


def check_detail(points):
    # These checks compare meshes with authored reference centres. A pass
    # does not establish the accuracy of the underlying imagery.
    def centre(uid, name):
        p = points(uid, {'SJ_'+name})
        return (p.min(0) + p.max(0)) * .5

    jets = points('s_plaza', {'SJ_axisJet'})[:, :2] - [384.,377.]
    length = np.linalg.norm(jets,axis=1)
    for r,n in [(0,1),(1.82,12),(4.32,16),(7.12,24),(9.98,32)]:
        subset = jets[np.abs(length-r)<.06]
        # Every nozzle has an octagonal rim, with vertices split at hard
        # edges. Compare with the nearest centre independently of ordering.
        angle = np.arange(n)*2*np.pi/n
        centres = r*np.stack((np.cos(angle),np.sin(angle)),axis=1)
        separation=np.linalg.norm(subset[:,None,:]-centres[None,:,:],axis=2)
        check(len(subset) and len(np.unique(separation.argmin(1)))==n and
              separation.min(1).max()<.047, f'Jet ring missing at {r} m')
    check(dist(centre('s_lib','clockFace11'),(269.5985,400.2,44.1))<.01,
          'Clock face must remain at the photography target')
    tower=points('s_east',{'SJ_brick'})
    high=tower[tower[:,2]>22,:2]
    check(len(high) and high[:,1].min()>487, 'Shangde tower belongs south of the entrance')
    wall=points('s_sdwing11',{'SJ_brick'})
    check(wall[:,1].max()>522 and wall[:,0].min()<230,'Shangde west and south wings')
    mural=points('s_lib_F8',{'SJ_rgbbf5535'})
    check((mural[:,1]>400).all() and (mural[:,2]>34).all() and
          len(np.unique(np.floor((mural[:,1]-400)/6.7)))==3,'Mural triptych outside 8F south')
    garden=points('s_garden11',{'SJ_gardenWell11'})
    check(garden[:,1].min()>1002 and garden[:,1].max()<1075,'Living court out of bounds')
    wood=points('n_orn11_qiyuan',{'SJ_nCopper11'})
    check(np.ptp(wood[:,0])>42 and np.ptp(wood[:,1])>16,'Missing return of Qiyuan gallery')
    print('PASS 85 deck jets, clock axis, Shangde orientation, 8F mural, living garden and Qiyuan')


def check_layout(points):
    # Read upper-storey geometry, not camera targets. Exclude the detached
    # sail lamp (12.55 m to tip) batched with the administration building.
    def extent(uid, height=13):
        p = points(uid)
        xy = p[p[:, 2] > height, :2]
        check(len(xy), f'{uid}: missing upper structure')
        return xy.min(0), xy.max(0)

    west, library, shangde, admin, north, south, activity = [
        extent(uid) for uid in ('s_west', 's_lib', 's_east', 's_admin', 's_learn', 's_study', 's_activity11')]
    check(west[1][1] < library[0][1] < library[1][1] < shangde[0][1],
          'Expected Shangmei, library, Shangde from north to south')
    check(max(b[1][0] for b in (west, library, shangde)) < min(north[0][0], south[0][0]),
          'Library group must be west of the two teaching courtyards')
    check(north[1][0] < admin[0][0] and south[1][0] < activity[0][0] and
          admin[1][1] < 377 < activity[0][1], 'Wrong side of the east gate axis')
    chem, lib, centre, hall, lecture = [extent(uid, 5) for uid in
                                       ('n_chem11', 'n_lib', 'n_side', 'n_hall', 'n_xingzhi_in')]
    x = lambda box: (box[0][0] + box[1][0]) / 2
    check(x(chem) < x(lib) < x(centre) and centre[0][0] < x(lecture) < centre[1][0]
          and lib[1][1] < lecture[0][1] < lecture[1][1] < hall[0][1],
          'Expected Xingzhi lecture theatre in east court, separate from main hall')
    print('PASS relative locations of campus buildings against the guide diagrams')


def run(path, baseline):
    points = read_model(path)
    fits = [fit(points, uid, way, baseline) for uid, way in
            [('s_sport', 1296659409), ('s_pitch', 1296659408)]]
    actual, expected = np.subtract(fits[1], fits[0])
    print(f'West to east field baseline {hypot(*actual):.3f} m vs {hypot(*expected):.3f} m, '
          f'delta (E, S) = {(actual-expected).round(4)} m')
    if not baseline:
        check(dist(actual, expected) <= .02, 'Field baseline mismatch')
        check_layout(points)
        check_screens(points)
        check_detail(points)
    landmarks(points, baseline)
    borders = {s: plan(s, BORDERS[s]) for s in ('s', 'n')}
    groups = BUILDINGS + ([] if baseline else ['s_sportwing13', 'n_sportwing13', 'n_chem11', 'n_xingzhi_in', 's_activity11', 's_sdwing11', 'n_approach11'])
    for uid in groups:
        pts = points(uid)
        upper = pts[pts[:, 2] > 5, :2]
        check(len(upper) and interiors(upper, borders[uid[0]]).all(), f'{uid}: check upper structure vs campus boundary')
    print(f'PASS {len(groups)} main groups, upper vertices (>5 m) inside OSM rings. '
          'No building footprints or heights in source. This checks containment only.')
    if not baseline:
        check((~interiors(points('n_adjacent11')[:, :2], borders['n'])).any(),
              'Expected separate off-campus courts southeast of north campus')
        sport = points('n_sport')
        check(interiors(sport[sport[:, 2] > 5, :2], borders['n']).all(), 'North sports fixtures exceed campus')
    print('NOTE Southeast neighbour courts are not campus reference points. '
          'Shop interiors, city background, railings and street fixtures excluded from building coverage.')
    print('BASELINE measured' if baseline else 'PASS model consistency with map controls, not field-survey precision')


if __name__ == '__main__':
    args = argparse.ArgumentParser(description=__doc__)
    args.add_argument('glb', nargs='?', type=Path, default=ROOT / 'model/campus.glb')
    args.add_argument('--baseline', action='store_true', help='Report legacy pitch errors and grouped neighbour courts')
    opts = args.parse_args()
    run(opts.glb, opts.baseline)
