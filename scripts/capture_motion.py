"""Process four Open Motion Project takes from the ACCAD BVH archives.

See docs/motion.md for attribution, license, downloads and build instructions.
The resulting curves are baked offline. No network or motion library at runtime.
"""
from pathlib import Path
from zipfile import ZipFile
from hashlib import sha256
from argparse import ArgumentParser
import json
import numpy as np
from scipy.spatial.transform import Rotation

ARCHIVE_HASH = {
    "Female1": "84543297a24fe9900449675837b5b7758c5208d0f56b699d10a3eb362a46530a",
    "Male1": "1cd26aeac2ee7f20e3c0fe5082e633201bb136a714ae8f684a4f34c4421f4627",
}
FILES = ["Female1_B03_Walk1", "Female1_C03_Run", "Male1_B3_Walk", "Male1_C03_Run"]


def read_bvh(folder, name):
    """Forward kinematics for the ZXY skeleton used by the ACCAD files."""
    base = name.partition('_')[0]
    path = folder / (base + "_bvh.zip")
    if sha256(path.read_bytes()).hexdigest() != ARCHIVE_HASH[base]:
        raise ValueError(f"Unexpected archive {path}")
    with ZipFile(path) as z:
        body = z.read(name + ".bvh").decode('ascii').replace('\r', '')
    header, samples = body.split('MOTION\n')
    count, dt, *rows = samples.strip().splitlines()
    frames = int(count.split()[-1])
    x = np.array([s.split() for s in rows], dtype=float)
    assert len(x) == frames and abs(float(dt.split()[-1]) - 1/30) < 1e-6
    joints, parent, off, stack = [], {}, {}, []
    for line in header.splitlines():
        fields = line.split()
        if not fields:
            continue
        tag = fields[0]
        if tag in ('ROOT', 'JOINT', 'End'):
            key = fields[1]
        elif tag == '{':
            stack.append(key)
        elif tag == '}':
            stack.pop()
        elif tag == 'OFFSET':
            off[key] = np.array(fields[1:], dtype=float)
        elif tag == 'CHANNELS':
            assert fields[-3:] == ['Zrotation', 'Xrotation', 'Yrotation']
            joints.append(key)
            if len(stack) > 1:
                parent[key] = stack[-2]

    positions, rotations = {}, {}
    for j, key in enumerate(joints):
        local = Rotation.from_euler('ZXY', x[:, 3*j+3:3*j+6], degrees=True)
        if key not in parent:
            positions[key] = x[:, :3]
            rotations[key] = local
        else:
            p = parent[key]
            positions[key] = positions[p] + rotations[p].apply(off[key])
            rotations[key] = rotations[p] * local
    return positions

def world(p):
    # Remove the mean heading. The game looks along -Z, with +X to the right.
    direction = p['Hips'][-1] - p['Hips'][0]
    direction[1] = 0
    direction /= np.linalg.norm(direction)
    up = np.array([0, 1., 0])
    basis = np.column_stack((np.cross(direction, up), up, -direction))
    return {k: v @ basis * .01 for k, v in p.items()}

# Zero-based strike frames from the 30 Hz motion capture. Runs have short
# takes, so use both feet for one stride, wrapping the other foot at 50%.
CUTS = [
    [(36,73,111,148,185), (54,92,130,167,203)],
    [(), (6.4,28.4)],
    [(31,65,98,132,166), (48,81,115,149)],
    [(9,28.6), (19,39)],
]


def curves(p, side):
    sign = 1 if side == 'Right' else -1
    hips = (p['RightUpLeg'] + p['LeftUpLeg']) * .5
    belt = p['RightUpLeg'] - p['LeftUpLeg']
    shoulder = p['RightArm'] - p['LeftArm']
    spine = p['Neck'] - hips
    upper = p[side+'ForeArm'] - p[side+'Arm']
    lower = p[side+'Hand'] - p[side+'ForeArm']
    foot = p[side+'Foot'] - hips
    toe = p[side+'ToeBase'] - p[side+'Foot']
    knee = p[side+'Leg'] - hips

    def angle(a, b):
        return np.arctan2(a, b)

    def unit(v):
        return v/np.linalg.norm(v, axis=1, keepdims=True)

    return np.column_stack((
        hips[:, 0] * sign, hips[:, 1],
        angle(-belt[:, 2], belt[:, 0]) * sign, angle(belt[:, 1], belt[:, 0]) * sign,
        angle(spine[:, 2], spine[:, 1]), angle(-shoulder[:, 2], shoulder[:, 0]) * sign,
        angle(shoulder[:, 1], shoulder[:, 0]) * sign,
        angle(upper[:, 2], -upper[:, 1]),
        np.arccos(np.clip((unit(upper)*unit(lower)).sum(axis=1), -1, 1)),
        (upper[:, 0]+lower[:, 0]) * sign,
        angle(toe[:, 1], -toe[:, 2]), foot[:, 2], p[side+'Foot'][:, 1],
        knee[:, 2], foot[:, 0] * sign,
    ))


def sample_cycle(values, start, end):
    ts = np.arange(32) * (end-start) / 32 + start
    cycle = np.column_stack([
        np.interp(ts, np.arange(len(channel)), channel) for channel in values.T
    ])
    # Remove gradual floor drift and close the pelvis trajectory.
    for i in (0, 1):
        cycle[:, i] -= np.arange(32) / 32 * (
            np.interp(end, np.arange(len(values)), values[:, i]) - cycle[0, i])
    return cycle


def extract(folder, index):
    p = world(read_bvh(folder, FILES[index]))
    cycles = []
    for side, marks in zip(('Right', 'Left'), CUTS[index]):
        trace = curves(p, side)
        cycles.extend(sample_cycle(trace, a, b) for a,b in zip(marks, marks[1:]))
        # Fold the opposite leg into the only complete running stride.
        if index == 1 and side == 'Left':
            cycles.append(np.roll(sample_cycle(curves(p,'Right'), *marks), -16, axis=0))
    table = np.mean(cycles, axis=0)
    for j in (0, 2, 3, 5, 6):
        table[:, j] = .5*(table[:, j] - np.roll(table[:, j], 16))
    for j in (1, 4):
        table[:, j] = .5*(table[:, j] + np.roll(table[:, j], 16))
    table[:, 1] -= table[:, 1].max()
    table[:, 12] -= table[:, 12].min()
    # Remove high frequency marker flutter and guarantee a smooth wrap.
    spectrum = np.fft.rfft(table, axis=0)
    spectrum[7:] = 0
    return np.fft.irfft(spectrum, axis=0)

def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('archives', type=Path, help='Folder containing Female1_bvh.zip and Male1_bvh.zip')
    parser.add_argument('--out', type=Path, default=Path(__file__).resolve().parents[1]/'src/mocap.json')
    args = parser.parse_args()
    clips = [np.rint(10000*extract(args.archives, i)).astype(int).tolist() for i in range(4)]
    data = {
        'credit': 'Open Motion Project, ACCAD/The Ohio State University. Edited, mirrored and retargeted.',
        'source': 'https://accad.osu.edu/research/motion-lab/mocap-system-and-data',
        'license': 'https://creativecommons.org/licenses/by/3.0/',
        'files': FILES,
        'clips': clips,
    }
    args.out.write_text(json.dumps(data, separators=(',', ':')) + '\n', encoding='utf8', newline='\n')


if __name__ == '__main__':
    main()
