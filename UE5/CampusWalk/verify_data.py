"""Read-only validation of the UE project, raw sections, spawn rows and game controls."""
from pathlib import Path
import array
import json
import struct
import zlib
import sys
import csv
import math
from collections import Counter
from bisect import bisect_left, bisect_right

root = Path(__file__).resolve().parent
data = root / 'Content' / 'CampusData'
source = root / 'Source' / 'CampusWalk'
game = json.loads((root / 'CampusWalk.uproject').read_text(encoding='utf8'))
assert any(x['Name'] == 'ProceduralMeshComponent' and x['Enabled'] for x in game['Plugins'])
assert 'Path="CampusData"' in (root / 'Config' / 'DefaultGame.ini').read_text(encoding='utf8')
rows = list(csv.reader((data / 'stops.csv').read_text(encoding='utf8').splitlines()))
assert all(len(r)==7 and all(math.isfinite(float(n)) for n in r[2:]) for r in rows)
assert Counter(r[0] for r in rows) == {'s':6, 'n':6}
assert len({tuple(r[:2]) for r in rows}) == len(rows)
assert all(math.hypot(float(r[2])-float(r[4]), float(r[3])-float(r[5])) > 800 for r in rows)
web_path = root.parents[1] / 'data' / 'stops.json'
if web_path.is_file():
    web = json.loads(web_path.read_text(encoding='utf8'))
    assert len(web) == len(rows)
    for row, stop in zip(rows, web):
        assert row[0] == stop['id'][0]
        # Three.js uses east / south in metres. Unreal uses north / east in cm.
        expected = [-100 * stop['z'], 100 * stop['x'], -100 * stop['sz'],
                    100 * stop['sx'], math.degrees(stop['yaw'])]
        assert all(math.isclose(float(a), b, abs_tol=.000051)
                   for a, b in zip(row[2:], expected)), stop['id']
    print('Validated marker, spawn and bearing against', web_path.name)
walker = (source/'CampusWalker.cpp').read_text(encoding='utf8')
for k in 'W A S D E B C N R V M G F SpaceBar LeftShift One Two Three Four Five Six Seven'.split():
    assert ('EKeys::'+k) in walker, k
impl = '\n'.join(f.read_text(encoding='utf8') for f in source.glob('*.cpp'))
for method in 'Welcome EnterCampus ShowAtlas FrameAtlas JumpToGround SetView Travel Stamp FindStops NotifyPlayer MakeRider MakeCycle ReadLook Pose Tick BeginPlay StampCount'.split():
    assert impl.count('ACampusWalker::'+method+'(') == 1, method
assert 'ACampusHUD::DrawHUD()' in impl
print('Project', game['EngineAssociation'], 'verified config, inputs, gameplay methods and',len(rows),'stops')


def library_probes(with_lift):
    """Independent SCV2/3 checks, without requiring Blender or a local audit JSON."""
    points = []
    def probe(east, south, top_cm):
        # Group by height, keeping 1 cm tolerance in the actual intersection.
        points.append((top_cm, (600.-south)*100., (east-400.)*100.))

    edge = 292.6
    for step in range(32):
        probe(edge-.2, 383., 18 + 16*(step+1))
        edge -= .4
        if step in (7, 15, 23):
            probe(edge-.78, 383., 18 + 16*(step+1))
            edge -= 1.56
    for east in (274., 272., 265., 239.):
        probe(east, 383., 530.)
    levels = [18] + [530 + 450*i for i in range(7)]
    for z in levels:
        probe(237.2, 373.4, z)
        probe(237.2, 376.2, z)
        if with_lift:
            probe(234.38,390.18,z)
            probe(234.38,391.38,z)
            probe(236.45,389.3,z)
    for i, (start, end) in enumerate(zip(levels, levels[1:])):
        count = 16 if i == 0 else 14
        rise = (end - start) / (2*count)
        probe(227.9, 374.8, (start+end)/2)
        for k in range(count):
            d = (k+.5)*6.4/count
            probe(235.4-d, 373.4, start+(k+1)*rise)
            probe(229.+d, 376.2, start+(count+k+1)*rise)
    return sorted(points)


def library_surfaces(samples, faces, probes, matched, with_lift):
    # UE's procedural mesh uses clockwise winding. Test only the horizontal
    # walkable triangles in the decoded collision sections, never visual trim.
    for i in range(0, len(faces), 3):
        a = faces[i]*6
        x0 = samples[a]
        # Include the corners of the full 80 m ground slab, not only the aisle.
        if not 16500. <= x0 <= 27500. or samples[a+5] < .9999:
            continue
        y0, z0 = samples[a+1], samples[a+2]
        if not -19500. <= y0 <= -9800. or not 17. <= z0 <= 3231.:
            continue
        b, c = faces[i+1]*6, faces[i+2]*6
        if abs(samples[b+2]-z0) > .1 or abs(samples[c+2]-z0) > .1:
            continue
        dx1, dy1 = samples[b]-x0, samples[b+1]-y0
        dx2, dy2 = samples[c]-x0, samples[c+1]-y0
        det = dx1*dy2-dx2*dy1
        if det >= -1.e-5:
            continue
        if with_lift and 23 < z0 < 3500:
            # The elevator traverses a genuine opening. No old floor slab
            # or shelf top may cut the vertical centreline in the new model.
            dx,dy = 20705.-x0, -16562.-y0
            u,v = (dx*dy2-dy*dx2)/det,(dy*dx1-dx*dy1)/det
            assert u < -1.e-5 or v < -1.e-5 or u+v > 1.00001, ('lift blocked',z0)
        for p in range(bisect_left(probes, (z0-1.,)), bisect_right(probes, (z0+1., math.inf))):
            if p in matched:
                continue
            _, x, y = probes[p]
            u = ((x-x0)*dy2-(y-y0)*dx2) / det
            v = ((y-y0)*dx1-(x-x0)*dy1) / det
            if u >= -1.e-5 and v >= -1.e-5 and u+v <= 1.00001:
                matched.add(p)


def unpack(path, avatar):
    vertices = indices = 0
    found = set()
    with path.open('rb') as f:
        magic, count = struct.unpack('<4sI', f.read(8))
        assert magic in ((b'AV02', b'AV03') if avatar else (b'SCV2', b'SCV3'))
        probes, matched = ([], set()) if avatar else (library_probes(magic==b'SCV3'), set())
        uv = magic == b'AV03'
        sizes = []
        if uv:
            with path.with_suffix('.png').open('rb') as tex:
                assert tex.read(8) == b'\x89PNG\r\n\x1a\n'
        assert 0 < count <= (5000 if avatar else 20000)
        for _ in range(count):
            key, color, nv, ni = struct.unpack('<4I', f.read(16))
            assert key <= (8 if avatar else 3)
            found.add(key)
            assert 3 <= nv <= (2_000_000 if avatar else 8_000_000)
            assert 3 <= ni <= (6_000_000 if avatar else 24_000_000)
            assert not ni % 3
            samples = array.array('f')
            sizes.append(nv)
            if magic == b'SCV3':
                nbytes, = struct.unpack('<I', f.read(4))
                assert 0 < nbytes <= path.stat().st_size - f.tell()
                decoder = zlib.decompressobj()
                raw = decoder.decompress(f.read(nbytes),nv*24+ni*4+1)
                assert len(raw) == nv*24+ni*4 and decoder.eof and not decoder.unused_data
                samples.frombytes(raw[:nv*24])
            else:
                samples.fromfile(f, nv*(8 if uv else 6))
            if sys.byteorder!='little': samples.byteswap()
            assert all(map(math.isfinite, samples))
            faces = array.array('I')
            if magic == b'SCV3':
                faces.frombytes(raw[nv*24:])
            else:
                faces.fromfile(f, ni)
            if sys.byteorder!='little': faces.byteswap()
            assert max(faces) < nv
            if not avatar and key & 1:
                library_surfaces(samples, faces, probes, matched, magic==b'SCV3')
            vertices += nv
            indices += ni
        assert not f.read(1)
    if avatar:
        assert found == set(range(9))
        if uv and path.with_suffix('.skin').exists():
            with path.with_suffix('.skin').open('rb') as sf:
                assert struct.unpack('<4sI',sf.read(8)) == (b'SK01',count)
                for size in sizes:
                    n, = struct.unpack('<I',sf.read(4))
                    assert n <= size
                    mixed = set()
                    for j in range(n):
                        i,*values = struct.unpack('<I8B',sf.read(12))
                        assert i < size and i not in mixed
                        # SK01 joints 9/10 are the ankles, 11 is the head.
                        assert max(values[:4]) < 12 and sum(values[4:]) == 255
                        mixed.add(i)
                assert not sf.read(1)
    else:
        assert 1 in found or 3 in found
        missing = [p for i,p in enumerate(probes) if i not in matched]
        assert not missing, ('missing library collision (Z,X,Y cm)', len(missing), missing[:6])
        print('Library collision:', len(matched), 'floor, landing and tread probes on 8 levels')
    print(path.name, count, 'sections', vertices, 'vertices', indices//3, 'triangles')

unpack(data/'campus.bin', False)
for character in ('girl', 'boy'):
    unpack(data/(character+'.bin'), True)
