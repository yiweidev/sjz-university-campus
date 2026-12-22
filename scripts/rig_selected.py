"""Fit a humanoid skin to the two locally provided, upright A-pose GLBs.

From WalkV2 (Blender 5.2, no extra Python dependencies):
  blender -b -t 4 --factory-startup --python-exit-code 1 -P scripts/rig_selected.py
  blender -b --python-exit-code 1 -P scripts/rig_selected.py -- --only girl

The defaults read selected/{girl,boy}.glb and write dist/Selected. A yaw
override in degrees is applied *after* automatic fitting. No download or
network access occurs. Input meshes are never overwritten.
"""
import argparse
import hashlib
import json
import math
from pathlib import Path
import struct
import sys

import bpy
from mathutils import Matrix
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
HEIGHT = {"girl": 1.69, "boy": 1.79}
SIDES = (("L", 1), ("R", -1))


def smooth(a, b, v):
    t = np.clip((v - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def points(mesh):
    co = np.empty(len(mesh.vertices) * 3, np.float32)
    mesh.vertices.foreach_get("co", co)
    return co.reshape(-1, 3).astype(float)


def extent_center(s, fallback):
    if len(s) < 4:
        return np.asarray(fallback, float)
    return np.mean(np.percentile(s, [2, 98], axis=0), axis=0)


def fit_frame(raw, height, yaw):
    """Use the arm span to find the lateral axis and shoes to resolve front."""
    bottom = raw[:, 2].min()
    scale = np.ptp(raw[:, 2])
    if not np.isfinite(raw).all() or scale < 1e-8:
        raise ValueError("Empty or invalid surface")
    xyz = (raw - (0, 0, bottom)) / scale
    z = xyz[:, 2]
    arms = xyz[(z > .45) & (z < .70), :2]
    if len(arms) < 16:
        raise ValueError("Expected a full standing character in A-pose")
    # The two horizontal extremes are fingertips. Averaging nearby points
    # reduces bias from asymmetric hair, clothing and face topology.
    axis = np.linalg.eigh(np.cov(arms.T))[1][:, -1]
    for _ in range(2):
        d = arms @ axis
        axis = arms[d > d.max() - .016].mean(0) - arms[d < d.min() + .016].mean(0)
        axis /= np.linalg.norm(axis)
    if axis[0] < 0:
        axis *= -1
    angle = -math.atan2(axis[1], axis[0])

    def rotate(r):
        return xyz @ np.asarray(Matrix.Rotation(r, 3, "Z")).T

    local = rotate(angle)
    calf = extent_center(local[(z > .065) & (z < .12), :2], (0, 0))
    shoe = extent_center(local[z < .05, :2], calf)
    if shoe[1] - calf[1] > .008:
        angle += math.pi
    angle += math.radians(yaw)
    local = rotate(angle)
    center = extent_center(local[(z > .16) & (z < .39), :2], (0, 0))
    if not .25 < np.ptp(local[:, 0]) < .85:
        raise ValueError("Unexpected arm span. Check scale, orientation and input A-pose")
    return (Matrix.Translation((-height * center[0], -height * center[1], 0))
            @ Matrix.Rotation(angle, 4, "Z")
            @ Matrix.Scale(height / scale, 4)
            @ Matrix.Translation((0, 0, -bottom))), math.degrees(angle)


def measure(xyz, girl):
    """All lengths here and in skin_weights are fractions of standing height."""
    x, y, z = xyz.T
    u = abs(x)
    width = np.max(u)
    # Fold the body about its sagittal plane to get a symmetrical bind pose.
    def section(h, lo, hi, fallback, band=.014):
        mask = (abs(z - h) < band) & (u > lo) & (u < hi)
        return extent_center(np.column_stack((u[mask], y[mask])), fallback)

    def body_y(h):
        mask = (abs(z - h) < .017) & (u < .065)
        return float(np.clip(extent_center(y[mask], 0), -.022, .022))

    # Estimate hand length and slant from the silhouettes around each wrist.
    tip = z[(u > .82 * width) & (z < .68)]
    end = float(np.clip(np.percentile(tip, 1) if len(tip) else .41, .345, .505))
    wrist = end + .064
    shoulder = .772 if girl else .782
    elbow = (shoulder + wrist) * .5
    shoulder_x = .086 if girl else .098
    tx, ty = section(end + .014, width * .78, width + .001, (width - .01, 0))
    wx, wy = section(wrist, .65 * width, width + .001, (tx - .028, 0))
    # Detect the empty strip between torso and arms in horizontal slices.
    cuts = []
    for h in np.linspace(end + .012, shoulder - .05, 40):
        predicted = np.interp(h, [wrist, shoulder], [wx, shoulder_x])
        strip = np.sort(u[(abs(z - h) < .009) & (u > .045)])
        if len(strip) < 10:
            continue
        jumps = np.diff(strip)
        mid = (strip[1:] + strip[:-1]) * .5
        valid = (mid > .069) & (mid < predicted - .009) & (jumps > .006)
        if valid.any():
            i = np.argmax(jumps * valid)
            cuts.append((h, mid[i], .45 * jumps[i]))
    # In the axilla there is no gap. Terminate the strip inside the sleeve.
    cuts += [(shoulder - .026, shoulder_x * .76, .013),
             (shoulder + .025, shoulder_x * .88, .023)]
    if len(cuts) < 5:
        cuts = [(end, .133, .012), (wrist, .117, .012),
                (elbow, (wx + shoulder_x) * .5 - .037, .012)] + cuts[-2:]
    cuts = np.asarray(cuts)
    ex, ey = section(elbow, np.interp(elbow, *cuts.T[:2]), width, ((wx + shoulder_x) / 2, wy / 2))
    sx, sy = section(shoulder - .044, shoulder_x * .82, .16, (shoulder_x + .012, 0))
    sx = float(np.clip(sx - (wx - shoulder_x) * .14, shoulder_x - .009, shoulder_x + .009))
    if girl:
        # Back hair otherwise biases the sleeve centre by up to 5 cm.
        sy, ey = .007, .001
    hip_h = .516 if girl else .523
    # Sample just above the shoe collar. Taking the toe box into account can
    # shift the ankle pivot forward by several cm and pull the knee with it.
    ankle_x, ankle_y = section(.089, 0, .16, (.04, .006), band=.011)
    knee_x, knee_y = section(.274, 0, .16, (.044, 0))
    hip_x, _ = section(.337, 0, .14, (.046, 0))
    hip_x = float(np.clip(hip_x, .036, .061))
    hip_y = body_y(hip_h)
    knee_y = min(knee_y, (hip_y + ankle_y) * .5 - .004)
    neck_h = .823 if girl else .831
    neck_y = body_y(neck_h)
    joints = {}

    def add(name, parent, a, b):
        joints[name] = (parent, np.asarray(a), np.asarray(b))

    add("pelvis", None, (0, hip_y, hip_h), (0, body_y(.595), .595))
    add("spine", "pelvis", joints["pelvis"][2], (0, body_y(.789), .789))
    add("neck", "spine", joints["spine"][2], (0, neck_y, neck_h))
    add("head", "neck", joints["neck"][2], (0, body_y(.91), .974))
    for side, sign in SIDES:
        arm = (sign * sx, sy, shoulder)
        fore = (sign * ex, ey, elbow)
        hand = (sign * wx, wy, wrist)
        hip = (sign * hip_x, hip_y, hip_h)
        knee = (sign * knee_x, knee_y, .274)
        foot = (sign * ankle_x, ankle_y, .061)
        add("upper_arm." + side, "spine", arm, fore)
        add("forearm." + side, "upper_arm." + side, fore, hand)
        add("hand." + side, "forearm." + side, hand, (sign * tx, ty, end + .006))
        add("thigh." + side, "pelvis", hip, knee)
        add("shin." + side, "thigh." + side, knee, foot)
        add("foot." + side, "shin." + side, foot, (sign * ankle_x, ankle_y - .081, .022))
    return joints, cuts


def skin_weights(mesh, xyz, joints, cuts, girl):
    x, y, z = xyz.T
    u = abs(x)
    hip = joints["pelvis"][1][2]
    shoulder = joints["upper_arm.L"][1][2]
    neck = joints["head"][1][2]
    elbow = joints["forearm.L"][1][2]
    wrist = joints["hand.L"][1][2]
    tips = joints["hand.L"][2][2]
    edge = np.interp(z, cuts[:, 0], cuts[:, 1])
    feather = np.clip(np.interp(z, cuts[:, 0], cuts[:, 2]), .004, .018)
    arms = smooth(edge - feather, edge + feather, u)
    arms *= smooth(tips - .031, tips - .008, z) * (1 - smooth(shoulder, shoulder + .036, z))
    # Hair falling over the shoulder can occupy the arm's XZ silhouette
    # while lying in front of or behind the actual sleeve.
    if girl:
        sleeve_y = np.interp(z, [elbow, shoulder], [joints["forearm.L"][1][1],
                                                   joints["upper_arm.L"][1][1]])
        overlap = smooth(elbow, shoulder - .014, z) * (1 - smooth(.095, .128, u))
        arms *= 1 - overlap * smooth(.035, .058, abs(y - sleeve_y))
        arms *= 1 - smooth(.607,.638,z) * smooth(.013, .037, y)
    # Keep skirt panels together above the hem and share the center across
    # both legs. Trousers below the crotch stay on the corresponding leg.
    legs = (1 - arms) * (1 - smooth(hip - (.119 if girl else .052), hip + .03, z))
    if girl:
        # Girl 5 has a single mesh for hair, jacket, pleats and both legs.
        # Separate the flared plaid hem from the inner legs using a local
        # elliptical section. Use a stronger drape across the centre front.
        depth = np.clip((.512-z)/.102,0,1)
        rho = np.hypot(u/(.105+.015*depth), (y+.012)/(.079+.010*depth))
        cloth = smooth(.75, .868, rho) * smooth(.39, .406, z) * (1-smooth(.492,.524,z)) * (1-smooth(.124,.142,u))
        front = smooth(-.030, -.076, y)
        drop = cloth*(1-smooth(.409,.487,z))
        xyz[:,2] -= (.032+.013*front)*drop
        xyz[:,1] += .012*drop*front
        # Add 5–7.6 cm of fabric, progressively drawing in the front pleats.
        # Correct cloth coordinates in the exported mesh only.
        mesh.vertices.foreach_set("co", np.asarray(xyz * HEIGHT["girl"], np.float32).ravel())
        mesh.update()
        # Give the fabric a separate drape over the front and back of a
        # bent thigh. Keep the rear pleats clear of the bicycle saddle.
        rear = smooth(-.039,.033,y)
        leg = 1 - smooth(.345+.083*rear,.485+.006*rear,z)
        drape = (1 - smooth(.406,.547,z))*(.74+.055*front-.25*rear)
        legs = (1-arms)*(leg+(drape-leg)*cloth)
    trunk = 1 - arms - legs
    head = smooth(neck - .014, neck + .015, z)
    upper = smooth(.535, .649, z)
    throat = smooth(.773, .807, z)
    weights = {
        "pelvis": trunk * (1 - upper),
        "spine": trunk * upper * (1 - throat),
        "neck": trunk * throat * (1 - head),
        "head": trunk * head,
    }
    for side, sign in SIDES:
        arm = arms * (sign * x > 0)
        hand = 1 - smooth(wrist - .016, wrist + .016, z)
        fore = 1 - smooth(elbow - .036, elbow + .036, z)
        weights["upper_arm." + side] = arm * (1 - fore)
        weights["forearm." + side] = arm * fore * (1 - hand)
        weights["hand." + side] = arm * hand
        seam = .001 + (.057 if girl else .029) * smooth(.342 if girl else .456, hip, z)
        if girl:
            seam = seam*(1-cloth) + cloth*(.044 + .023*front)
        leg = legs * smooth(-seam, seam, sign * x)
        shin = 1 - smooth(.224, .318, z)
        foot = 1 - smooth(.043, .091, z)
        weights["thigh." + side] = leg * (1 - shin)
        weights["shin." + side] = leg * shin * (1 - foot)
        weights["foot." + side] = leg * foot
    w = np.column_stack([weights[n] for n in joints])
    # Smooth over mesh topology, welding duplicate vertices at UV boundaries
    # for the calculation only. Nearby, disconnected limbs never exchange weights.
    if len(mesh.edges):
        _, idx = np.unique(np.round(xyz, 5), axis=0, return_inverse=True)
        idx = idx.ravel()
        edges = np.empty(2 * len(mesh.edges), np.int32)
        mesh.edges.foreach_get("vertices", edges)
        edge_ids = idx[edges].reshape(-1, 2)
        a, b = np.concatenate((edge_ids, edge_ids[:, ::-1])).T
        n = int(idx.max()) + 1
        deg = np.maximum(1, np.bincount(a, minlength=n))[:, None]
        base = np.zeros((n, w.shape[1]))
        np.add.at(base, idx, w)
        base /= np.bincount(idx)[:, None]
        blur = base.copy()
        for _ in range(3):
            total = np.zeros_like(base)
            np.add.at(total, a, blur[b])
            blur = .42 * base + .58 * (total / deg)
        w = blur[idx]
    # Exactly four or fewer normalized influences per vertex for glTF and UE.
    order = np.argsort(-w, axis=1)
    np.put_along_axis(w, order[:, 4:], 0, axis=1)
    w /= w.sum(1, keepdims=True)
    w = np.rint(w * 1000).astype(int)
    w[np.arange(len(w)), order[:, 0]] += 1000 - w.sum(1)
    return w


def bind(meshes, joints, cuts, girl, height):
    data = bpy.data.armatures.new("CampusSkeleton")
    rig = bpy.data.objects.new("CampusRig", data)
    bpy.context.collection.objects.link(rig)
    bpy.context.view_layer.objects.active = rig
    rig.select_set(True)
    bpy.ops.object.mode_set(mode="EDIT")
    for name, (parent, a, b) in joints.items():
        bone = data.edit_bones.new(name)
        bone.head, bone.tail = a * height, b * height
        if parent:
            bone.parent = data.edit_bones[parent]
            bone.use_connect = np.allclose(joints[parent][2], a)
    bpy.ops.object.mode_set(mode="OBJECT")
    for obj in meshes:
        w = skin_weights(obj.data, points(obj.data) / height, joints, cuts, girl)
        obj.vertex_groups.clear()
        for i, name in enumerate(joints):
            group = obj.vertex_groups.new(name=name)
            ids = np.nonzero(w[:, i])[0]
            if not len(ids):
                continue
            ids = ids[np.argsort(w[ids, i])]
            for block in np.split(ids, np.nonzero(np.diff(w[ids, i]))[0] + 1):
                group.add(block.tolist(), float(w[block[0], i]) / 1000, "REPLACE")
        obj.parent = rig
        obj.matrix_parent_inverse = Matrix.Identity(4)
        obj.modifiers.new("CampusSkin", "ARMATURE").object = rig
    bpy.context.view_layer.update()
    return rig


def read_glb(path):
    with path.open("rb") as stream:
        magic, version, length, size, kind = struct.unpack("<4sIII4s", stream.read(20))
        if (magic, version, length, kind) != (b"glTF", 2, path.stat().st_size, b"JSON"):
            raise ValueError(f"Invalid GLB 2.0: {path}")
        return json.loads(stream.read(size))


def attribution(key, source, header):
    """Attach the project credits only to the selected originals, never QA rigs."""
    catalog = ROOT / "data" / "selected.json"
    if source != (ROOT / "selected").resolve() or not catalog.is_file():
        return ""
    models = json.loads(catalog.read_text(encoding="utf-8-sig"))
    chosen = next(m for m in models if m["key"] == key)
    triangles = sum(header["accessors"][p["indices"]]["count"] // 3
                    for m in header.get("meshes", []) for p in m["primitives"]
                    if "indices" in p and p.get("mode", 4) == 4)
    if any(m["key"] != key and m["triangles"] == triangles for m in models):
        raise ValueError(f"{key}.glb matches the other model's triangle count. Check the filenames.")
    return (f'{chosen["title"]} by {chosen["author"]}. {chosen["url"]} '
            f'CC BY 4.0 {chosen["license"]} '
            'Campus adaptation: scale, orientation, armature and skin weights.'
            + (' Adjusted pleat length and skirt drape.' if key == "girl" else ""))


def build(key, source, out, yaw):
    height = HEIGHT[key]
    src = source / (key + ".glb")
    dst = out / (key + ".glb")
    if src.resolve() == dst.resolve():
        raise ValueError("Source and output must be separate directories")
    header = read_glb(src)
    credits = attribution(key, source, header)
    if any("uri" in item and not item["uri"].startswith("data:")
           for section in ("buffers", "images") for item in header.get(section, [])):
        raise ValueError("Provide a self-contained GLB with textures embedded")
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.import_scene.gltf(filepath=str(src))
    bpy.context.view_layer.update()
    scene = bpy.context.scene
    # Blender may add a hidden Icosphere as a bone display widget when a
    # static source includes an unused rig. It must not affect the bounds.
    widgets = {b.custom_shape for o in scene.objects if o.type == "ARMATURE"
               for b in o.pose.bones if b.custom_shape}
    meshes = [o for o in scene.objects
              if o.type == "MESH" and len(o.data.polygons) and o not in widgets]
    if not meshes:
        raise ValueError(f"No mesh imported from {src}")
    # Bake transforms on copies so instanced meshes, import empties and
    # Blender's +Y to +Z conversion don't become extra runtime skeleton roots.
    worlds = [obj.matrix_world.copy() for obj in meshes]
    for obj, world in zip(meshes, worlds):
        obj.parent = None
        obj.animation_data_clear()
        obj.modifiers.clear()
        obj.data = obj.data.copy()
        obj.data.transform(world)
        obj.matrix_world = Matrix.Identity(4)
    for obj in list(bpy.context.scene.objects):
        if obj not in meshes:
            bpy.data.objects.remove(obj, do_unlink=True)
    frame, angle = fit_frame(np.vstack([points(m.data) for m in meshes]), height, yaw)
    for obj in meshes:
        obj.data.transform(frame)
        obj.data.update()
    xyz = np.vstack([points(m.data) for m in meshes]) / height
    joints, cuts = measure(xyz, key == "girl")
    rig = bind(meshes, joints, cuts, key == "girl", height)
    rig["source_sha256"] = hashlib.sha256(src.read_bytes()).hexdigest()
    copyright_text = " ".join(filter(None, (header.get("asset", {}).get("copyright"), credits)))
    if copyright_text:
        rig["source_copyright"] = copyright_text
    bpy.data.orphans_purge(do_recursive=True)
    for image in bpy.data.images:
        if image.source == "FILE" and not image.packed_file:
            image.pack()
    out.mkdir(exist_ok=True, parents=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(dst.with_suffix(".blend")), compress=True)
    bpy.ops.export_scene.gltf(filepath=str(dst), export_format="GLB", export_yup=True,
                              export_animations=False, export_skins=True, export_extras=True,
                              export_cameras=False, export_lights=False,
                              export_copyright=copyright_text)
    bpy.ops.export_scene.fbx(filepath=str(dst.with_suffix(".fbx")),
                             object_types={"MESH", "ARMATURE"}, add_leaf_bones=False,
                             bake_anim=False, embed_textures=True, path_mode="COPY", use_custom_props=True,
                             axis_forward="-Z", axis_up="Y", use_mesh_modifiers=False)
    saved = read_glb(dst)
    names = {saved["nodes"][i]["name"] for s in saved.get("skins", []) for i in s["joints"]}
    if not set(joints).issubset(names):
        raise ValueError(f"Missing bones in export: {set(joints) - names}")
    if header.get("textures") and not saved.get("images"):
        raise ValueError("Missing embedded textures in exported GLB")

    def world(v):
        return np.round(v * [-height, height, height], 6)[[0, 2, 1]].tolist()

    report = {
        "id": key, "height": height, "source_sha256": rig["source_sha256"],
        "credit": copyright_text,
        "yaw_degrees": angle, "vertices": len(xyz), "images": len(saved.get("images", [])),
        "coordinates": "metres, +Y up, -Z forward after Three.js root.rotation.y = Math.PI",
        "joint": {n: {"parent": p, "head": world(a), "tail": world(b)}
                  for n, (p, a, b) in joints.items()},
    }
    dst.with_suffix(".json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(f"OK {key}: {len(xyz)} vertices, {len(names)} bones, {report['images']} images, yaw={angle:.1f}")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--source", type=Path, default=ROOT / "selected")
    cli.add_argument("--out", type=Path, default=ROOT / "dist" / "Selected")
    cli.add_argument("--only", choices=HEIGHT, nargs="+", default=list(HEIGHT))
    for key in HEIGHT:
        cli.add_argument("--yaw-" + key, type=float, default=0)
    args = cli.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])
    for key in args.only:
        build(key, args.source.resolve(), args.out.resolve(), getattr(args, "yaw_" + key))
