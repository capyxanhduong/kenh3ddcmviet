---
name: blender-shot-builder
description: Use when building or rendering a [3D] scene from storyboard.json in kenh3ddcmviet — generates a Blender Eevee Python script with a 1–2 m² micro-set, a mannequin, one of the three lighting rigs and a slow dolly/orbit camera within an 8GB VRAM budget.
---

# Blender Shot Builder

## Đọc trước
1. `core/STYLE_BIBLE.md`
2. `core/BLENDER_EEVEE_SPEC.md`

## Đầu vào
- Cảnh `type: "3D"` trong `storyboard.json`
- `durationInFrames` của cảnh đó trong `02_audio/transcript_sync.json` (chưa có thì dùng `est_sec × 30`)

## Quy trình
1. Chép script khung bên dưới thành `blender_kit/scripts/shot_<tập>_<scene_id>.py`.
2. Sửa `SHOT` theo cảnh. Thay mannequin khối cơ bản bằng asset trong `blender_kit/characters/` nếu có; thêm 3–7 đạo cụ theo `shot_description`.
3. **Xem thử 1 frame** (frame giữa), mở ảnh kiểm tra: chủ thể nằm trong khung và nét, không vật nào xuyên nhau.
4. Render cả shot. Tối đa 2 tiến trình Blender cùng lúc.

```powershell
& "C:\Program Files\Blender Foundation\Blender 5.3\blender.exe" -b --factory-startup --python blender_kit/scripts/shot_ep01_s001.py -- --still
```

```powershell
& "C:\Program Files\Blender Foundation\Blender 5.3\blender.exe" -b --factory-startup --python blender_kit/scripts/shot_ep01_s001.py
```

Chạy từ thư mục gốc repo.

## Script khung

```python
import math
import os
import sys

import bpy
from mathutils import Vector

SHOT = {
    "episode": "ep00_template",
    "scene_id": "s001",
    "frames": 150,
    "rig": "RIG_A_RED_BLUE",  # RIG_B_WARM_COLD | RIG_C_CHIAROSCURO
    "mannequin": "grey",      # grey | white
    "move": "dolly_in",       # dolly_in | dolly_out | orbit
    "lens_mm": 65,
    "fstop": 2.2,
    "samples": 48,            # 32–64
}


def srgb(hex_color):
    def lin(c):
        return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
    return tuple(lin(int(hex_color[i:i + 2], 16) / 255) for i in (1, 3, 5))


def material(name, color, roughness=0.6):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = (*color, 1)
    bsdf.inputs["Roughness"].default_value = roughness
    return mat


def add(obj_op, mat, **kwargs):
    obj_op(**kwargs)
    obj = bpy.context.object
    obj.data.materials.append(mat)
    return obj


def aim(obj, target):
    obj.rotation_euler = (Vector(target) - obj.location).to_track_quat("-Z", "Y").to_euler()


def light(name, kind, location, energy, color=None, kelvin=None, target=(0, 0, 1.4), size=0.5):
    data = bpy.data.lights.new(name, kind)
    data.energy = energy
    if color:
        data.color = color
    if kelvin:
        data.use_temperature = True
        data.temperature = kelvin
    if kind == "AREA":
        data.size = size
    if kind == "SPOT":
        data.spot_size = math.radians(40)
        data.spot_blend = 0.3
    obj = bpy.data.objects.new(name, data)
    bpy.context.collection.objects.link(obj)
    obj.location = location
    aim(obj, target)
    return obj


def fog(density):
    mat = bpy.data.materials.new("fog")
    mat.use_nodes = True
    nodes, links = mat.node_tree.nodes, mat.node_tree.links
    nodes.remove(nodes["Principled BSDF"])
    volume = nodes.new("ShaderNodeVolumePrincipled")
    volume.inputs["Density"].default_value = density
    links.new(volume.outputs["Volume"], nodes["Material Output"].inputs["Volume"])
    add(bpy.ops.mesh.primitive_cube_add, mat, size=4, location=(0, 0, 1.5))


def rig(name):
    if name == "RIG_A_RED_BLUE":
        light("key_red", "AREA", (-1.4, -0.7, 2.3), 40, color=srgb("#FF1E2D"))
        light("counter_blue", "AREA", (1.4, -0.2, 1.9), 40, color=srgb("#0066FF"))
    elif name == "RIG_B_WARM_COLD":
        light("desk_warm", "POINT", (-0.55, -0.45, 1.25), 25, kelvin=2900)
        light("window_cold", "AREA", (1.3, 0.8, 2.0), 30, kelvin=7000, size=0.8)
    elif name == "RIG_C_CHIAROSCURO":
        light("key_hard", "SPOT", (-1.5, -0.8, 2.6), 80, kelvin=4300)
        light("rim", "AREA", (0.9, 1.1, 2.1), 35, kelvin=7000, size=0.25)
        fog(0.05)
    else:
        raise ValueError(f"Rig không tồn tại: {name}")


def mannequin(tone):
    color = srgb("#8A8D90") if tone == "grey" else srgb("#E6E6E3")
    mat = material(f"mannequin_{tone}", color, 0.55)
    add(bpy.ops.mesh.primitive_uv_sphere_add, mat, radius=0.13, location=(0, 0, 1.62))
    bpy.ops.object.shade_smooth()
    add(bpy.ops.mesh.primitive_cylinder_add, mat, radius=0.05, depth=0.1, location=(0, 0, 1.47))
    add(bpy.ops.mesh.primitive_cone_add, mat, radius1=0.17, radius2=0.25, depth=0.62, location=(0, 0, 1.11))
    for x in (-0.31, 0.31):
        add(bpy.ops.mesh.primitive_cylinder_add, mat, radius=0.055, depth=0.62, location=(x, 0, 1.08))
    for x in (-0.1, 0.1):
        add(bpy.ops.mesh.primitive_cylinder_add, mat, radius=0.075, depth=0.8, location=(x, 0, 0.4))


def camera(shot):
    scene = bpy.context.scene
    focus = bpy.data.objects.new("focus", None)
    scene.collection.objects.link(focus)
    focus.location = (0, -0.1, 1.45)
    data = bpy.data.cameras.new("cam")
    data.lens = shot["lens_mm"]
    data.dof.use_dof = True
    data.dof.focus_object = focus
    data.dof.aperture_fstop = shot["fstop"]
    cam = bpy.data.objects.new("cam", data)
    scene.collection.objects.link(cam)
    scene.camera = cam
    track = cam.constraints.new("TRACK_TO")
    track.target = focus
    track.track_axis, track.up_axis = "TRACK_NEGATIVE_Z", "UP_Y"

    def position(angle_deg, distance):
        a = math.radians(angle_deg)
        return (distance * math.sin(a), -distance * math.cos(a), 1.55)

    moves = {
        "dolly_in": ((12, 3.0), (12, 2.75)),
        "dolly_out": ((12, 2.75), (12, 3.0)),
        "orbit": ((6, 2.9), (16, 2.9)),
    }
    start, end = moves[shot["move"]]
    bpy.context.preferences.edit.keyframe_new_interpolation_type = "LINEAR"
    for i in range(shot["frames"]):
        t = i / max(shot["frames"] - 1, 1)
        cam.location = position(start[0] + (end[0] - start[0]) * t, start[1] + (end[1] - start[1]) * t)
        cam.keyframe_insert("location", frame=i + 1)


def build(shot):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.world = bpy.data.worlds.new("world")
    scene.world.use_nodes = True
    background = scene.world.node_tree.nodes["Background"]
    background.inputs["Color"].default_value = (*srgb("#0B1418"), 1)
    background.inputs["Strength"].default_value = 0.3

    # Micro-set 2 x 2 m
    add(bpy.ops.mesh.primitive_plane_add, material("floor", srgb("#1B1E20"), 0.8), size=2)
    add(bpy.ops.mesh.primitive_plane_add, material("wall", srgb("#15191C"), 0.9),
        size=2, location=(0, 1, 1), rotation=(math.radians(90), 0, 0))
    mannequin(shot["mannequin"])
    rig(shot["rig"])
    camera(shot)

    scene.render.engine = "BLENDER_EEVEE"
    scene.render.resolution_x, scene.render.resolution_y = 1920, 1080
    scene.render.resolution_percentage = 100
    scene.render.fps = 30
    scene.frame_start, scene.frame_end = 1, shot["frames"]
    scene.eevee.taa_render_samples = shot["samples"]
    scene.eevee.volumetric_tile_size = "8"
    scene.eevee.volumetric_samples = 32
    scene.view_settings.view_transform = "AgX"
    scene.render.image_settings.file_format = "PNG"
    return scene


def main():
    scene = build(SHOT)
    out = os.path.abspath(os.path.join(
        "episodes", SHOT["episode"], "03_blender", "renders", SHOT["scene_id"]))
    os.makedirs(out, exist_ok=True)
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    if "--still" in args:
        scene.frame_set(SHOT["frames"] // 2)
        scene.render.filepath = os.path.join(out, "_preview.png")
        bpy.ops.render.render(write_still=True)
    else:
        scene.render.filepath = os.path.join(out, "frame_")
        scene.render.use_overwrite = False  # chạy lại sẽ làm tiếp frame còn thiếu
        scene.render.use_placeholder = False
        bpy.ops.render.render(animation=True)


main()
```

## Giới hạn
- Chỉ Eevee, không Cycles.
- Một rig mỗi shot. Texture tối đa 2048px trừ đạo cụ cận cảnh.
- `face_closeup` chỉ cho cảnh storyboard đã đánh dấu; cần asset mặt trong `blender_kit/characters/`.
