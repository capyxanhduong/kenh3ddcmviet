"""Hình khối tự dựng cho build_shot.py: người trơn kiểu LEMMiNO, sạp chợ, nhà mái dốc, cây, nệm, khăn phủ.

Toàn bộ là hình học do repo sinh ra, không phải asset tải ngoài.
Người trơn mảnh cao 1.72 m (Subdivision level 2, shade smooth), chân chạm z = 0, mặt hướng -Y (cùng quy ước face_yaw trong build_shot.py).
"""
import math
import random

import bmesh
import bpy
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

VOXEL = 0.028  # lưới nền; Subdivision level 2 làm mượt sau đó
SUBDIVISION = 2
HEIGHT = 1.72
_CACHE = {}


def _link(name, mesh, material=None):
    obj = bpy.data.objects.new(name, mesh)
    if material is not None:
        mesh.materials.append(material)
    bpy.context.scene.collection.objects.link(obj)
    return obj


def _hull(target, spheres):
    """Bao lồi của vài khối cầu ((x, y, z), bán kính): thành một đoạn chi hoặc thân liền mạch."""
    bm = bmesh.new()
    for center, radius in spheres:
        bmesh.ops.create_icosphere(bm, subdivisions=3, radius=radius, matrix=Matrix.Translation(center))
    result = bmesh.ops.convex_hull(bm, input=bm.verts)
    inner = [v for v in result.get("geom_interior", []) if isinstance(v, bmesh.types.BMVert)]
    bmesh.ops.delete(bm, geom=list(set(inner)), context="VERTS")
    temp = bpy.data.meshes.new("part")
    bm.to_mesh(temp)
    bm.free()
    target.from_mesh(temp)
    bpy.data.meshes.remove(temp)


def _person_mesh(pose):
    walking = pose == "walk"
    parts = bmesh.new()
    _hull(parts, [((0, -0.005, 1.592), 0.108), ((0, 0.0, 1.55), 0.092)])  # đầu
    _hull(parts, [((0, 0, 1.50), 0.047), ((0, 0, 1.40), 0.055)])  # cổ
    _hull(parts, [((-0.135, 0, 1.36), 0.078), ((0.135, 0, 1.36), 0.078), ((-0.055, 0, 1.10), 0.085),
                  ((0.055, 0, 1.10), 0.085)])  # ngực
    _hull(parts, [((-0.055, 0, 1.12), 0.085), ((0.055, 0, 1.12), 0.085), ((-0.075, 0, 0.93), 0.095),
                  ((0.075, 0, 0.93), 0.095)])  # bụng và hông
    for side in (-1, 1):
        swing = (-side if walking else 0)
        shoulder = (side * 0.185, 0, 1.355)
        elbow = (side * 0.250, swing * 0.07, 1.085)
        wrist = (side * 0.285, swing * 0.17 - 0.01, 0.835)
        hand = (side * 0.292, swing * 0.20 - 0.015, 0.76)
        _hull(parts, [(shoulder, 0.062), (elbow, 0.043)])
        _hull(parts, [(elbow, 0.043), (wrist, 0.029)])
        _hull(parts, [(wrist, 0.030), (hand, 0.033)])
        step = side if walking else 0
        hip = (side * 0.085, 0, 0.92)
        knee = (side * 0.105, step * 0.15, 0.50)
        ankle = (side * 0.115, step * 0.31, 0.085 + (0.05 if step > 0 else 0.0))
        toe = (side * 0.118, ankle[1] - 0.15, max(ankle[2] - 0.055, 0.032))
        if pose == "lie":  # nằm ngửa thì bàn chân duỗi xuôi, không dựng đứng dưới khăn
            toe = (side * 0.135, ankle[1] - 0.045, 0.0)
        _hull(parts, [(hip, 0.088), (knee, 0.057)])
        _hull(parts, [(knee, 0.056), (ankle, 0.038)])
        _hull(parts, [((ankle[0], ankle[1] + 0.02, ankle[2] - 0.045), 0.042), (toe, 0.032)])

    raw = bpy.data.meshes.new(f"person_raw_{pose}")
    parts.to_mesh(raw)
    parts.free()
    obj = _link("person_build", raw)
    remesh = obj.modifiers.new("remesh", "REMESH")
    remesh.mode = "VOXEL"
    remesh.voxel_size = VOXEL
    smooth = obj.modifiers.new("smooth", "SMOOTH")
    smooth.factor = 0.6
    smooth.iterations = 2
    subdivide = obj.modifiers.new("subdivision", "SUBSURF")
    subdivide.levels = SUBDIVISION
    subdivide.render_levels = SUBDIVISION
    evaluated = obj.evaluated_get(bpy.context.evaluated_depsgraph_get())
    mesh = bpy.data.meshes.new_from_object(evaluated)
    mesh.name = f"person_{pose}"
    mesh.polygons.foreach_set("use_smooth", [True] * len(mesh.polygons))
    bpy.data.objects.remove(obj, do_unlink=True)
    bpy.data.meshes.remove(raw)
    return mesh


def person(name, location, material, pose="stand", yaw=0.0, height=HEIGHT):
    """Đặt một người trơn. pose: stand | walk | lie (dùng qua lying_person)."""
    if pose not in _CACHE:
        _CACHE[pose] = _person_mesh(pose)
    mesh = _CACHE[pose].copy()
    mesh.materials.clear()
    obj = _link(name, mesh, material)
    scale = height / max(v.co.z for v in mesh.vertices)
    obj.scale = (scale, scale, scale)
    obj.location = Vector(location)
    obj.rotation_euler.z = yaw
    return obj


def lying_person(name, feet_at, material, height=HEIGHT):
    """Người nằm ngửa, bàn chân tại feet_at, đầu về phía +Y, lưng đặt trên mặt phẳng z của feet_at."""
    obj = person(name, (0, 0, 0), material, pose="lie", height=height)
    obj.data.transform(Matrix.Rotation(math.radians(-90), 4, "X"))
    low = min(v.co.z for v in obj.data.vertices)
    obj.data.transform(Matrix.Translation((0, 0, -low)))
    obj.location = Vector(feet_at)
    return obj


def box(name, size, location, material, bevel=0.0, rotation=(0, 0, 0)):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1)
    bmesh.ops.scale(bm, vec=Vector(size), verts=bm.verts)
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    obj = _link(name, mesh, material)
    obj.location = Vector(location)
    obj.rotation_euler = rotation
    if bevel:
        mod = obj.modifiers.new("bevel", "BEVEL")
        mod.width = bevel
        mod.segments = 5
        mesh.polygons.foreach_set("use_smooth", [True] * len(mesh.polygons))
    return obj


def drape(name, body, x_half, y_from, y_to, base_z, material, thickness=0.012):
    """Khăn phủ lên người nằm: dò độ cao cơ thể theo lưới rồi làm mượt, không bao giờ chui xuống dưới."""
    bpy.context.view_layer.update()
    tree = BVHTree.FromPolygons([body.matrix_world @ v.co for v in body.data.vertices],
                                [list(p.vertices) for p in body.data.polygons])
    nx, ny = 70, 110
    floor = []
    for j in range(ny + 1):
        y = y_from + (y_to - y_from) * j / ny
        for i in range(nx + 1):
            x = -x_half + 2 * x_half * i / nx
            hit = tree.ray_cast(Vector((x, y, 3.0)), Vector((0, 0, -1)))[0]
            floor.append(max(base_z, hit.z if hit else base_z) + thickness)
    z = list(floor)
    for _ in range(220):
        new = list(z)
        for j in range(1, ny):
            for i in range(1, nx):
                k = j * (nx + 1) + i
                average = (z[k - 1] + z[k + 1] + z[k - nx - 1] + z[k + nx + 1]) / 4
                new[k] = max(floor[k], average)
        z = new
    verts = [(-x_half + 2 * x_half * i / nx, y_from + (y_to - y_from) * j / ny, z[j * (nx + 1) + i])
             for j in range(ny + 1) for i in range(nx + 1)]
    faces = [(j * (nx + 1) + i, j * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i)
             for j in range(ny) for i in range(nx)]
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(verts, [], faces)
    mesh.polygons.foreach_set("use_smooth", [True] * len(mesh.polygons))
    return _link(name, mesh, material)


def stall(index, spec, material, roof_material):
    """Sạp chợ: bốn cọc, quầy hàng, vài thùng, mái nghiêng về phía trước."""
    x, y = spec["at"]
    w, d = spec["size"]
    front, back = 1.45, 1.85
    face = -1 if y > 0 else 1  # mặt trước quay vào giữa chợ
    for sx in (-1, 1):
        for sy, h in ((face, front), (-face, back)):
            box(f"stall_{index}_post", (0.07, 0.07, h), (x + sx * (w / 2 - 0.05), y + sy * (d / 2 - 0.05), h / 2), material)
    box(f"stall_{index}_counter", (w - 0.12, d * 0.55, 0.55), (x, y, 0.275), material, bevel=0.015)
    rng = random.Random(index)
    for n in range(4):
        s = rng.uniform(0.14, 0.24)
        box(f"stall_{index}_goods_{n}", (s, s, s * 0.8),
            (x - w / 2 + 0.25 + n * (w - 0.5) / 3, y + rng.uniform(-0.08, 0.08), 0.55 + s * 0.4), material, bevel=0.02,
            rotation=(0, 0, rng.uniform(-0.4, 0.4)))
    tilt = math.atan2(back - front, d)
    box(f"stall_{index}_roof", (w + 0.28, math.hypot(d + 0.3, back - front), 0.05), (x, y, (front + back) / 2 + 0.03),
        roof_material, bevel=0.008, rotation=(-face * tilt, 0, 0))


def house(index, spec, material, roof_material):
    """Nhà hộp mái hai dốc, dùng làm hậu cảnh."""
    x, y = spec["at"]
    w, d, h = spec["size"]
    box(f"house_{index}_body", (w, d, h), (x, y, h / 2), material)
    e, rise = 0.14, 0.45
    verts = [(-w / 2 - e, -d / 2 - e, h), (w / 2 + e, -d / 2 - e, h), (w / 2 + e, d / 2 + e, h), (-w / 2 - e, d / 2 + e, h),
             (-w / 2 - e, 0, h + rise), (w / 2 + e, 0, h + rise)]
    faces = [(0, 1, 5, 4), (2, 3, 4, 5), (1, 2, 5), (3, 0, 4), (3, 2, 1, 0)]
    mesh = bpy.data.meshes.new(f"house_{index}_roof")
    mesh.from_pydata(verts, [], faces)
    _link(f"house_{index}_roof", mesh, roof_material).location = (x, y, 0)


def tree(index, spec, trunk_material, leaf_material):
    """Cây tối giản: thân trụ và tán gồm nhiều cụm lá nhỏ. spec: [x, y, cỡ]."""
    x, y, s = spec
    box(f"tree_{index}_trunk", (0.11 * s, 0.11 * s, 1.0 * s), (x, y, 0.5 * s), trunk_material, bevel=0.03)
    rng = random.Random(1000 + index)
    bm = bmesh.new()
    leaf = bmesh.new()
    bmesh.ops.create_icosphere(leaf, subdivisions=1, radius=1.0)
    template = bpy.data.meshes.new("leaf")
    leaf.to_mesh(template)
    leaf.free()
    for _ in range(420):
        while True:
            p = Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-1, 1)))
            if 0.35 < p.length <= 1.0:
                break
        position = Vector((x, y, 1.35 * s)) + Vector((p.x * 0.55, p.y * 0.55, p.z * 0.50)) * s
        piece = template.copy()
        piece.transform(Matrix.Translation(position) @ Matrix.Scale(rng.uniform(0.055, 0.095) * s, 4))
        bm.from_mesh(piece)
        bpy.data.meshes.remove(piece)
    mesh = bpy.data.meshes.new(f"tree_{index}_leaves")
    bm.to_mesh(mesh)
    bm.free()
    bpy.data.meshes.remove(template)
    _link(f"tree_{index}_leaves", mesh, leaf_material)
