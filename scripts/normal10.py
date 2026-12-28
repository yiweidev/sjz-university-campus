"""Pack glTF normal vectors as aligned SNORM8. Positions remain full precision.
This runs on a freshly exported GLB before the web-only meshopt step.
"""
import json
import struct
from pathlib import Path
import numpy as np


def pack(path):
    path = Path(path)
    src = path.read_bytes()
    magic, version, length, n, kind = struct.unpack_from('<4sIII4s', src)
    assert (magic, version, length, kind) == (b'glTF', 2, len(src), b'JSON')
    doc = json.loads(src[20:20+n])
    if 'KHR_mesh_quantization' in doc.get('extensionsRequired', ()):
        return
    assert len(doc['buffers']) == 1 and not doc.get('images')
    binary = memoryview(src)[28+n:]
    attrs = doc['accessors']
    normals = {p['attributes']['NORMAL'] for m in doc['meshes'] for p in m['primitives']
               if 'NORMAL' in p['attributes']}
    by_view = {attrs[i]['bufferView']: attrs[i] for i in normals}
    assert len(by_view) == len(normals)
    out = bytearray()
    # Identical vertex streams share their exact binary range. Keep the
    # accessors and views distinct for GLTFLoader and the Web encoder.
    streams = {}
    for j, view in enumerate(doc['bufferViews']):
        start = view.get('byteOffset', 0)
        chunk = binary[start:start+view['byteLength']]
        if j in by_view:
            acc = by_view[j]
            assert acc['componentType'] == 5126 and acc['type'] == 'VEC3'
            assert not acc.get('byteOffset') and len(chunk) == acc['count'] * 12
            normals32 = np.frombuffer(chunk, '<f4').reshape(-1, 3)
            assert np.isfinite(normals32).all() and np.abs(normals32).max() <= 1.00001
            buf = np.zeros((len(normals32), 4), dtype=np.int8)
            buf[:, :3] = np.rint(normals32 * 127)
            chunk = buf.tobytes()
            acc.update(componentType=5120, normalized=True)
            for name in ('min', 'max'):
                if name in acc:
                    acc[name] = getattr(buf[:, :3], name)(axis=0).tolist()
            view['byteStride'] = 4
        key = (view.get('target'), view.get('byteStride'), chunk)
        if key in streams:
            view.update(byteOffset=streams[key], byteLength=len(chunk))
            continue
        streams[key] = len(out)
        view.update(byteOffset=len(out), byteLength=len(chunk))
        out.extend(chunk)
        out.extend(bytes(-len(out) % 4))
    doc['buffers'][0]['byteLength'] = len(out)
    for key in ('extensionsUsed', 'extensionsRequired'):
        doc.setdefault(key, []).append('KHR_mesh_quantization')
    raw = json.dumps(doc, ensure_ascii=False, separators=(',', ':')).encode()
    raw += b' ' * (-len(raw) % 4)
    tmp = path.with_suffix('.glb.part')
    with tmp.open('wb') as target:
        target.write(struct.pack('<4sIII4s', b'glTF', 2, 28+len(raw)+len(out), len(raw), b'JSON'))
        target.write(raw)
        target.write(struct.pack('<I4s', len(out), b'BIN\x00'))
        target.write(out)
    # A thumbnail or antivirus reader may briefly hold the exported GLB on
    # Windows. Wait for the handle, keeping both files intact if still locked.
    import time
    for delay in (0, .15, .35, .75, 1.5, 3.0):
        if delay:
            time.sleep(delay)
        try:
            tmp.replace(path)
            break
        except PermissionError:
            if delay == 3.0:
                raise
    print('Aligned normal vectors', len(normals), 'buffers, GLB', len(src), '->', path.stat().st_size)


if __name__ == '__main__':
    pack(Path(__file__).resolve().parents[1]/'model'/'campus.glb')
