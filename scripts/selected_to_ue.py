"""Convert rig_selected.py's local GLB + JSON pairs to CampusWalk's textured AV03.

Requires NumPy and Pillow. Run from WalkV2 with py -3.11 scripts/selected_to_ue.py
to validate both models in memory. --out DIR writes a new preview, --apply installs
both into UE5/CampusWalk/Content/CampusData. Existing files require --apply.
"""
import argparse
import io
import json
import math
import struct
import tempfile
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
LIVE = ROOT / 'UE5/CampusWalk/Content/CampusData'
# UE cm, pelvis-relative. Each successive pair is left, right.
ORIGIN = np.array([(0, 0, 0)] + [(0, side * width, z)
                  for width, z in [(18.6, 39.6), (18.6, 9.2), (9, 0),
                                   (9, -41.1), (18.6, -21.1), (9, -79.9)]
                  for side in [-1, 1]], float)
PART = {'pelvis': 0, 'spine': 0, 'neck': 0, 'head': 0}
for name, part in [('upper_arm', 1), ('forearm', 3), ('hand', 3),
                   ('thigh', 5), ('shin', 7), ('foot', 7)]:
    PART[name + '.L'], PART[name + '.R'] = part, part + 1

# The AV03 buffers still have nine owners. SK01 skinning alone drives the
# two soles and head independently from the shins and torso respectively.
SKIN_PART = {**PART, 'foot.L': 9, 'foot.R': 10, 'head': 11}


def require(test, message):
    if not test:
        raise ValueError(message)


class GLB:
    """Only the embedded, uncompressed Blender glTF 2 profile used by rig_selected."""
    def __init__(self, path):
        with path.open('rb') as f:
            magic, version, length, size, kind = struct.unpack('<4sIII4s', f.read(20))
            require((magic, version, length, kind) == (b'glTF', 2, path.stat().st_size, b'JSON'),
                    f'Bad GLB 2 header: {path}')
            self.doc = json.loads(f.read(size))
            size, kind = struct.unpack('<I4s', f.read(8))
            self.raw = f.read(size)
            require(kind == b'BIN\0' and len(self.raw) == size, 'Bad GLB payload')
        self.meta = json.loads(path.with_suffix('.json').read_text(encoding='utf-8'))
        require(self.meta['id'] == path.stem and any(
            n.get('extras', {}).get('source_sha256') == self.meta['source_sha256']
            for n in self.doc['nodes']), f'Wrong rig metadata: {path}')
        self.joints = {k: np.array([v['head'], v['tail']])[:, [2, 0, 1]] * [-100, 100, 100]
                       for k, v in self.meta['joint'].items()}

    def view(self, index):
        v = self.doc['bufferViews'][index]
        start = v.get('byteOffset', 0)
        end = start + v['byteLength']
        require(v['buffer'] == 0 and 0 <= start <= end <= len(self.raw), 'Bad buffer view')
        return memoryview(self.raw)[start:end], v.get('byteStride')

    def get(self, index):
        a = self.doc['accessors'][index]
        require('sparse' not in a, 'Expected regular Blender accessors')
        data, stride = self.view(a['bufferView'])
        dtype = np.dtype({5121: 'u1', 5123: '<u2', 5125: '<u4', 5126: '<f4'}[a['componentType']])
        cols = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4, 'MAT4': 16}[a['type']]
        arr = np.ndarray((a['count'], cols), dtype, data, a.get('byteOffset', 0),
                         (stride or dtype.itemsize * cols, dtype.itemsize))
        if a.get('normalized'):
            arr = arr.astype(float) / np.iinfo(dtype).max
        require(np.isfinite(arr).all(), 'Nonfinite accessor value')
        return arr

    def primitives(self):
        for node in self.doc['nodes']:
            if 'mesh' not in node:
                continue
            skin = self.doc['skins'][node['skin']]
            names = [self.doc['nodes'][idx]['name'] for idx in skin['joints']]
            # rig_selected bakes the mesh transform into its positions. Inverting
            # the GLB bind matrices should give the same anchors as the sidecar.
            inv = self.get(skin['inverseBindMatrices']).astype(float).reshape(-1, 4, 4)
            anchors = np.linalg.inv(inv)[:, 3, [2, 0, 1]] * [100, -100, 100]
            require(np.allclose(anchors, [self.joints[n][0] for n in names], atol=.002),
                    'Incorrect bind frame. Re-export via rig_selected.py.')
            for p in self.doc['meshes'][node['mesh']]['primitives']:
                require(p.get('mode', 4) == 4, 'Expected indexed triangles')
                a = p['attributes']
                pos = self.get(a['POSITION'])[:, [2, 0, 1]] * [100., -100., 100.]
                norm = self.get(a['NORMAL'])[:, [2, 0, 1]] * [1., -1., 1.]
                weights = self.get(a['WEIGHTS_0']).astype(float)
                ids = self.get(a['JOINTS_0'])
                require(np.allclose(weights.sum(1), 1., atol=.002) and weights.min() >= 0
                        and ids.max() < len(names), 'Invalid skin weights')
                faces = self.get(p['indices']).reshape(-1, 3)
                require(faces.max() < len(pos), 'Face index out of range')
                uv, key = self.uv_map(p, len(pos))
                yield pos, norm, weights / weights.sum(1)[:, None], ids, names, faces, uv, key

    def uv_map(self, p, count):
        mat = self.doc['materials'][p['material']] if 'material' in p else {}
        base = mat.get('pbrMetallicRoughness', {})
        tint = tuple(base.get('baseColorFactor', [1., 1., 1., 1.])[:3])
        tex = base.get('baseColorTexture')
        if not tex:
            return np.full((count, 2), .5), (None, tint)
        slot = self.doc['textures'][tex['index']]
        source = slot.get('source', slot.get('extensions', {}).get('EXT_texture_webp', {}).get('source'))
        require(source is not None, 'Re-export the base color image as PNG or JPEG')
        tr = tex.get('extensions', {}).get('KHR_texture_transform', {})
        idx = tr.get('texCoord', tex.get('texCoord', 0))
        uv = self.get(p['attributes'][f'TEXCOORD_{idx}']).astype(float)
        angle = tr.get('rotation', 0.)
        c, s = math.cos(angle), math.sin(angle)
        uv = (uv * tr.get('scale', [1, 1])) @ [[c, s], [-s, c]] + tr.get('offset', [0, 0])
        return uv, (source, tint)

    def image(self, key):
        source, tint = key
        if source is None:
            img = Image.new('RGB', (8, 8), 'white')
        else:
            blob, _ = self.view(self.doc['images'][source]['bufferView'])
            with Image.open(io.BytesIO(blob)) as ims:
                require(max(ims.size) <= 8192, 'Texture too large for CampusWalk')
                img = ims.convert('RGB')
        if tint != (1, 1, 1):
            srgb = np.arange(256) / 255.
            linear = np.where(srgb <= .04045, srgb / 12.92, ((srgb + .055) / 1.055) ** 2.4)
            x = np.asarray(tint)[:, None] * linear
            lut = np.where(x <= .0031308, x * 12.92, 1.055 * x ** (1/2.4) - .055)
            img = img.point(np.rint(255 * np.clip(lut, 0, 1)).astype(int).ravel().tolist())
        return img


def atlas(glb, parts):
    keys = list(dict.fromkeys(key for *_, key in parts))
    require(any(k[0] is not None for k in keys), 'No base color texture in GLB')
    images = {k: glb.image(k) for k in keys}
    if len(keys) == 1:
        return images[keys[0]]
    # Add a two-pixel gutter for bilinear filtering at material borders.
    cols = math.ceil(math.sqrt(len(keys)))
    width = max(im.width for im in images.values()) + 4
    height = max(im.height for im in images.values()) + 4
    dims = cols * width, math.ceil(len(keys) / cols) * height
    require(max(dims) <= 8192, 'Atlas exceeds 8192 px')
    result = Image.new('RGB', dims)
    for i, (key, im) in enumerate(images.items()):
        origin = (i % cols * width, i // cols * height)
        padded = np.pad(np.asarray(im), ((2, 2), (2, 2), (0, 0)), mode='edge')
        result.paste(Image.fromarray(padded), origin)
        for *_, uv, tile in parts:
            if tile == key:
                require(uv.min() >= -.001 and uv.max() <= 1.001,
                        'Bake tiled UVs before exporting a multi-material model')
                uv[:] = (np.clip(uv, 0, 1) * im.size + origin + np.array([2, 2])) / dims
    return result

def smooth(a, b, v):
    t = np.clip((v-a) / (b-a), 0, 1)
    return (3 - 2*t) * t*t


def torso(p, n, j):
    pelvis = j['pelvis'][0]
    shoulder = j['upper_arm.R'][0]
    hip = j['thigh.R'][0]
    # Preserve the head itself while adjusting just the space between hip
    # and shoulder. Pull sleeve attachment points out to the game's anchors.
    q = p - pelvis
    span = shoulder - pelvis
    alpha = np.clip(q[:, 2] / span[2], 0, 1)
    q[:, 0] -= alpha * span[0]
    q[:, 2] += alpha * (39.6 - span[2])
    side = np.sign(q[:, 1])
    y = abs(q[:, 1])
    q[:, 1] += side * ((9 - hip[1]) * smooth(0, hip[1], y) * (1-smooth(0, 20, q[:, 2]))
                       + (18.6 - shoulder[1]) * smooth(.36 * shoulder[1], shoulder[1], y)
                       * smooth(15, 36, q[:, 2]) * (1-smooth(41, 49, q[:, 2])))
    return q, n


def transform(name, p, n, j):
    part = PART[name]
    if not part:
        return torso(p, n, j)
    side = name[-1]
    a, b = j[name]
    if name.startswith('foot'):
        # Let the sole touch z = -89.3 in the neutral pose.
        matrix = np.diag([1., 1., 9.4 / a[2]])
        target = ORIGIN[part + 4]
    else:
        if part in (3, 4):
            a, b = j['forearm.' + side]
            # The game IK target is the bar grip, near the palm center.
            b = b * .64 + j['hand.' + side][1] * .36
        target = ORIGIN[part]
        tip = ORIGIN[part + (6 if part in (3, 4) else 4 if part in (7, 8) else 2)]
        length = np.linalg.norm(b-a)
        require(length > 1 and b[2] < a[2], f'Unexpected rest pose for {name}')
        v = (b-a) / length
        # Minimum-twist rotation from the original A-pose into vertical
        # joint space. Scale only along the bone to preserve sleeve width.
        x, y, z = np.cross(v, [0., 0., -1.])
        k = np.array([[0, -z, y], [z, 0, -x], [-y, x, 0]])
        matrix = np.eye(3) + k + k @ k / (1-v[2])
        matrix[2] *= np.linalg.norm(tip-target) / length
    return (p-a) @ matrix.T + target, n @ np.linalg.inv(matrix)


def remap(glb, parts):
    groups, faces = [], []
    total = 0
    for p, n, w, ids, names, idx, uv, _ in parts:
        points = np.zeros_like(p)
        normals = np.zeros_like(n)
        influences = np.zeros((len(p), 12))
        for i, name in enumerate(names):
            weight = (w * (ids == i)).sum(1)
            mask = weight > 0
            if mask.any():
                xyz, ns = transform(name, p[mask], n[mask], glb.joints)
                points[mask] += weight[mask, None] * xyz
                normals[mask] += weight[mask, None] * ns
                influences[:, SKIN_PART[name]] += weight
        normals /= np.maximum(1e-9, np.linalg.norm(normals, axis=1, keepdims=True))
        groups.append(np.column_stack([points, normals, uv, influences]))
        faces.append(idx.astype(np.int64) + total)
        total += len(p)
    data, idx = np.vstack(groups), np.vstack(faces)
    require(np.isfinite(data).all(), 'Nonfinite vertex after retargeting')
    require(abs(data[:, 2].min()+89.3) < 3., 'Soles too far from the ground')
    require(60 < data[:, 2].max() < 105, 'Head height out of range')
    w = data[:, 8:]
    ids = np.argsort(-w, axis=1)[:, :4]
    quant = np.rint(np.take_along_axis(w, ids, axis=1) * 255).astype(np.int32)
    quant[:, 0] += 255 - quant.sum(1)
    require(quant.min() >= 0 and quant.max() <= 255, 'Bad joint weight')
    skin = np.column_stack([ids, quant]).astype(np.uint8)
    return data, idx, skin


def sections(data, idx, skin):
    # Use one consistent weighted vertex position on both sides of a seam.
    # .skin provides the additional influences for the UE runtime. Large,
    # rigid regions (especially the face) need no vertex updates per frame.
    owner_weights = data[:, 8:17].copy()
    owner_weights[:, 7:9] += data[:, 17:19]
    owner_weights[:, 0] += data[:, 19]
    owners = np.argmax(owner_weights[idx].sum(1), axis=1)
    for joint in range(9):
        f = idx[owners == joint]
        require(len(f) > 0, f'No triangles assigned to joint {joint}')
        moving = (skin[:, 0] != joint) | (skin[:, 4] != 255)
        used = np.unique(f)
        dynamic = moving[f].any(1)
        if (len(used) > 1500 and moving[used].mean() < .25
                and dynamic.any() and not dynamic.all()):
            chunks = (f[~dynamic], f[dynamic])
        else:
            chunks = (f,)
        for faces in chunks:
            original, indices = np.unique(faces.ravel(), return_inverse=True)
            v = data[original, :8].copy()
            v[:, :3] -= ORIGIN[joint]
            v = v.astype('<f4')
            indices = indices.reshape(-1, 3)
            a, b, c = v[:, :3][indices].astype(float).transpose(1, 0, 2)
            cross = np.cross(b - a, c - a)
            size = np.linalg.norm(cross, axis=1)
            keep = size > 1e-8
            indices = indices[keep]
            if not len(indices):
                continue
            # UE uses clockwise fronts, opposite to the glTF convention.
            front = -cross[keep] / size[keep, None]
            dot = np.einsum('ij,ikj->ik', front, v[:, 3:6][indices])
            flip = dot.sum(1) < 0
            indices[flip] = indices[flip][:, [0, 2, 1]]
            front[flip] *= -1
            # Only split singular corners on tight folds with bad normals.
            bad = np.einsum('ij,ikj->ik', front, v[:, 3:6][indices]) < 1e-6
            row, col = np.where(bad)
            if len(row):
                retry = indices[row, col]
                extra = v[retry]
                extra[:, 3:6] = front[row]
                indices[row, col] = len(v) + np.arange(len(row))
                v = np.vstack([v, extra])
                original = np.concatenate([original, original[retry]])
            require(3 <= len(v) <= 2_000_000 and indices.size <= 6_000_000
                    and np.allclose(np.linalg.norm(v[:, 3:6], axis=1), 1., atol=.001),
                    f'Invalid UE vertex buffer for joint {joint}')
            mixed = np.flatnonzero(moving[original]).astype('<u4')
            records = np.column_stack([mixed.view('u1').reshape(-1, 4), skin[original[mixed]]])
            yield joint, v, indices.astype('<u4'), records


def build(path):
    glb = GLB(path)
    parts = list(glb.primitives())
    im = atlas(glb, parts)
    png = io.BytesIO()
    im.save(png, 'PNG')
    data, idx, skin = remap(glb, parts)
    chunks = list(sections(data, idx, skin))
    require({j for j, *_ in chunks} == set(range(9)), 'Incomplete UE skeleton')
    av = io.BytesIO(struct.pack('<4sI', b'AV03', len(chunks)))
    sk = io.BytesIO(struct.pack('<4sI', b'SK01', len(chunks)))
    av.seek(8)
    sk.seek(8)
    texture = np.asarray(im)
    mixed = triangles = 0
    for joint, v, indices, records in chunks:
        # Mean swatch is used only if the UE material cannot load the image.
        u, t = ((v[:, 6:8] % 1.) * im.size).astype(int).T
        r, g, b = np.rint(texture[t, u].mean(0)).astype(int)
        av.write(struct.pack('<4I', joint, int((r << 16) | (g << 8) | b), len(v), indices.size))
        av.write(v.tobytes())
        av.write(indices.tobytes())
        sk.write(struct.pack('<I', len(records)))
        sk.write(records.tobytes())
        triangles += len(indices)
        mixed += len(records)
    print(f'{path.stem} | {len(chunks)} sections | {triangles}/{len(idx)} triangles'
          f' | {mixed} dynamic vertices | {im.width}x{im.height} base color'
          f' | z={data[:, 2].min()+89.3:.2f}..{data[:, 2].max()+89.3:.2f} cm')
    return {path.stem + ext: stream.getvalue() for ext, stream
            in [('.bin', av), ('.skin', sk), ('.png', png)]}


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--source', type=Path, default=ROOT / 'dist/Selected')
    cli.add_argument('--out', type=Path, help='Optional separate preview directory')
    cli.add_argument('--apply', action='store_true', help='Install both, allowing replacement')
    args = cli.parse_args()
    target = (args.out or LIVE).resolve()
    if not args.apply and args.out and target == LIVE.resolve():
        cli.error('--apply is required to write to CampusData')
    files = {}
    for key in ['girl', 'boy']:
        files.update(build(args.source / (key + '.glb')))
    if not args.apply and not args.out:
        print('Dry run. No files changed.')
        return
    if not args.apply and any((target / name).exists() for name in files):
        cli.error('Preview already exists. Use a new directory or --apply.')
    target.mkdir(parents=True, exist_ok=True)
    # Prepare both models fully before replacing any live files.
    with tempfile.TemporaryDirectory(prefix='campus-', dir=target) as tmp:
        for name, payload in files.items():
            (Path(tmp) / name).write_bytes(payload)
        for name in files:
            (Path(tmp) / name).replace(target / name)
    print(f'Wrote {len(files)} files to {target}')


if __name__ == '__main__':
    main()
