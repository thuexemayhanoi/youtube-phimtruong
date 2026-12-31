"""Blender 4.3 import, invoked by export.py. No add-ons or network."""

from pathlib import Path
import sys, numpy as np, bpy
from mathutils import Matrix

src, name, out = sys.argv[-3:]
actor = dict(np.load(Path(__file__).with_name("actor.npz")))
clip = dict(np.load(src))
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.fps = 24
scene.frame_start = 1
scene.frame_end = len(clip["face"])
basis = Matrix.Rotation(np.pi / 2, 4, "X")


def convert(v):
    return (float(v[0]), float(-v[2]), float(v[1]))


joint = dict(zip(actor["joints"], actor["points"]))
names = list(map(str, actor["bones"]))
parents = {"spine-3": "pelvis", "neck": "spine-3", "head": "neck"}
tips = {"pelvis": "spine-3", "spine-3": "neck", "neck": "head", "head": "head-2"}
for k in ("l-", "r-"):
    for parent, chain in [
        ("pelvis", ["upper-leg", "knee", "ankle", "foot-1"]),
        ("spine-3", ["shoulder", "elbow", "hand", "finger-3-1"]),
    ] + [(k + "hand", [f"finger-{d}-{i}" for i in range(1, 5)]) for d in range(1, 6)]:
        for a, b in zip(chain, chain[1:]):
            parents[k + a] = parent
            tips[k + a] = k + b
            parent = k + a
arm = bpy.data.armatures.new("MV2")
rig = bpy.data.objects.new("Performer", arm)
scene.collection.objects.link(rig)
bpy.context.view_layer.objects.active = rig
bpy.ops.object.mode_set(mode="EDIT")
for key in names:
    b = arm.edit_bones.new(key)
    b.head = convert(joint[key])
    b.tail = convert(joint[tips[key]])
for key, parent in parents.items():
    arm.edit_bones[key].parent = arm.edit_bones[parent]
bpy.ops.object.mode_set(mode="OBJECT")
mesh = bpy.data.meshes.new("Preview")
verts = actor["vertices"]
mesh.from_pydata(list(map(convert, verts)), [], actor["tri"].tolist())
obj = bpy.data.objects.new("Wardrobe blockout", mesh)
scene.collection.objects.link(obj)
for label, color in [
    ("Jade", (0.04, 0.19, 0.11, 1)),
    ("Linen", (0.055, 0.064, 0.09, 1)),
    ("Skin", (0.5, 0.26, 0.14, 1)),
    ("Hair", (0.024, 0.018, 0.016, 1)),
]:
    mat = bpy.data.materials.new(label)
    mat.diffuse_color = color
    mesh.materials.append(mat)
for poly in mesh.polygons:
    x, y, z = poly.center
    poly.use_smooth = True
    poly.material_index = (
        3
        if z > 1.563
        else 2 if z > 1.37 or (abs(x) > 0.42 and y < -0.163) else 1 if z < 1 else 0
    )
for i, key in enumerate(names):
    group = obj.vertex_groups.new(name=key)
    weights = actor["weights"][:, i]
    for vertex in np.flatnonzero(weights):
        group.add([int(vertex)], float(weights[vertex]), "REPLACE")
obj.modifiers.new("MV2", "ARMATURE").object = rig
obj.shape_key_add(name="Basis")
shapes = []
for label, delta in zip(actor["shapes"], actor["delta"]):
    key = obj.shape_key_add(name=str(label), from_mix=False)
    key.data.foreach_set(
        "co", np.array(list(map(convert, verts + delta)), dtype="f").ravel()
    )
    shapes.append(key)
last = {}
for frame, (pose, face) in enumerate(zip(clip["transforms"], clip["face"]), 1):
    world = {}
    for b, m in zip(names, pose):
        mat = Matrix(np.vstack((m, [0, 0, 0, 1])).tolist())
        world[b] = basis @ mat @ basis.inverted() @ arm.bones[b].matrix_local
    for b in names:
        bone = rig.pose.bones[b]
        bind = bone.bone.matrix_local
        relative = bind.inverted()
        if bone.parent:
            p = bone.parent.name
            relative = relative @ arm.bones[p].matrix_local @ world[p].inverted()
        bone.matrix_basis = relative @ world[b]
        q = bone.rotation_quaternion
        if b in last:
            q.make_compatible(last[b])
        last[b] = q.copy()
        for field in ["location", "rotation_quaternion"]:
            bone.keyframe_insert(field, frame=frame, group=b)
    for key, value in zip(shapes, face):
        key.value = float(value)
        key.keyframe_insert("value", frame=frame)
rig.animation_data.action.name = name
mesh.shape_keys.animation_data.action.name = name + "-face"
scene.frame_set(scene.frame_end)
for key in names:
    assert (rig.pose.bones[key].head - world[key].translation).length < 1e-4, key
scene.frame_set(1)
bpy.ops.wm.save_as_mainfile(filepath=out, compress=True)
