"""Extract the unrounded design surfaces in the original Blender camera frame."""

import json

import bpy
import numpy as np
from mathutils import Vector

s = bpy.context.scene
assert s.name.startswith("A | ") and bpy.app.background
cam = next(x for x in s.objects if x.name.startswith("02 | Assembly"))
assert cam.data.type == "ORTHO"
s.camera = cam
bpy.context.view_layer.update()
w, h = s.render.resolution_x, s.render.resolution_y
ratio = w / cam.data.ortho_scale
T = np.array(cam.matrix_world.inverted(), dtype=float)
T[0, :] *= ratio
T[1, :] *= -ratio
T[2, :] *= ratio
T[:3, 3] += [w / 2, h / 2, ratio * (cam.location - Vector((0, 0, 8.5))).length]
X = []
F = []
obj = []
ids = []
axes = []
offset = 0
for ob in s.objects:
    if ob.name.startswith("G | ") or ob.hide_render or ob.type != "MESH":
        continue
    # Small cosmetic bevels are ignored in the technical illustration.
    m = ob.data
    local = np.array([tuple(v.co) for v in m.vertices], float)
    mat = T @ np.array(ob.matrix_world, dtype=float)
    pts = local @ mat[:3, :3].T + mat[:3, 3]
    if "surface mark" in ob.name:
        axes.append(mat[:2, [0, 1, 3]].tolist())
        continue
    m.calc_loop_triangles()
    tri = np.array([tuple(t.vertices) for t in m.loop_triangles], np.int32)
    ids.extend([len(obj)] * len(tri))
    obj.append([ob.name, ob.active_material.name])
    X.append(pts)
    F.append(tri + offset)
    offset += len(pts)
assert len(axes) == 4 and (w, h) == (2160, 1920)
np.savez(
    "camera_mesh.npz",
    X=np.concatenate(X),
    F=np.concatenate(F),
    ids=np.array(ids),
    objects=json.dumps(obj),
    axes=np.array(axes),
    size=np.array([w, h]),
)
print("Projection:", cam.name, w, h, cam.data.ortho_scale, len(obj), len(axes))
