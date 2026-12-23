"""Read-only validation of the UE project, raw sections, spawn rows and game controls."""
from pathlib import Path
import array
import json
import struct
import sys
import csv
import math
from collections import Counter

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


def unpack(path, avatar):
    vertices = indices = 0
    found = set()
    with path.open('rb') as f:
        magic, count = struct.unpack('<4sI', f.read(8))
        assert magic in ((b'AV02', b'AV03') if avatar else (b'SCV2',))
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
            samples.fromfile(f, nv*(8 if uv else 6))
            if sys.byteorder!='little': samples.byteswap()
            assert all(map(math.isfinite, samples))
            faces = array.array('I')
            faces.fromfile(f, ni)
            if sys.byteorder!='little': faces.byteswap()
            assert max(faces) < nv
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
    print(path.name, count, 'sections', vertices, 'vertices', indices//3, 'triangles')

unpack(data/'campus.bin', False)
for character in ('girl', 'boy'):
    unpack(data/(character+'.bin'), True)
