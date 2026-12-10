"""Dựng và render một shot 3D từ storyboard.json bằng Blender 5.3 Eevee.

Chạy từ thư mục gốc repo (PowerShell, một dòng):
  & "C:\\Program Files\\Blender Foundation\\Blender 5.3\\blender.exe" -b --factory-startup --python blender_kit/scripts/build_shot.py -- --episode episodes/ep00_template --shot s001 --still

Tham số (sau dấu "--"):
  --episode <đường dẫn>  thư mục tập, chứa 01_script/storyboard.json và 02_audio/transcript_sync.json
  --shot <id>            id shot 3D, ví dụ s001
  --still                render 1 frame giữa (frame floor(số frame / 2)) ra _still.png. BẮT BUỘC duyệt trước khi render full.
  --png                  xuất chuỗi PNG thay vì MP4 (render dừng giữa chừng thì chạy lại để tiếp tục)
  --frames <n>           giới hạn số frame (chỉ để thử nghiệm; không dùng khi xuất bản)

Storyboard cho mỗi shot 3D:
  scene_mode:  closeup_glb | diorama_maquette | legacy_primitives
  look_preset: tên trong blender_kit/look.py (PRESETS). Mode của preset phải khớp scene_mode.
  closeup_glb:       "assets": [{name, file, at, face?, scale?}], "camera_path", "extra_lights"?
  diorama_maquette:  "diorama": {...}, "camera_path"
  legacy_primitives: "character_level", "camera_motion" (mannequin khối, chỉ cho shot cũ)

Đầu ra: <tập>/03_blender/renders/<shot>.mp4 (mặc định), <shot>/_still.png (--still), <shot>/frame_NNNN.png (--png).
Quy tắc: core/BLENDER_EEVEE_SPEC.md, core/ERROR_PREVENTION_MATRIX.md.
"""
import argparse
import json
import math
import os
import sys

import bpy
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
BLENDER_KIT = os.path.normpath(os.path.join(HERE, ".."))
sys.path.insert(0, BLENDER_KIT)
import look  # noqa: E402

ASSETS_DIR = os.path.join(BLENDER_KIT, "assets")
SCENE_MODES = ("closeup_glb", "diorama_maquette", "legacy_primitives")
CENTER = (0.0, 0.0, 1.2)  # điểm chủ thể giữa khung, dùng để đặt đèn
MANNEQUIN_COLORS = {"grey": "#8A8D90", "white": "#E6E6E3"}
ACCESSORY_COLOR = "#D92B2B"


def fail(message):
    print(f"LỖI build_shot: {message}")
    sys.exit(1)


def parse_args():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    parser = argparse.ArgumentParser(prog="build_shot.py")
    parser.add_argument("--episode", required=True)
    parser.add_argument("--shot", required=True)
    parser.add_argument("--still", action="store_true")
    parser.add_argument("--png", action="store_true")
    parser.add_argument("--frames", type=int)
    return parser.parse_args(argv)


def load_shot(episode, shot_id):
    sb_path = os.path.join(episode, "01_script", "storyboard.json")
    if not os.path.isfile(sb_path):
        fail(f"không thấy {sb_path}")
    with open(sb_path, encoding="utf-8-sig") as f:
        storyboard = json.load(f)
    shot = next((s for s in storyboard["shots"] if s["id"] == shot_id), None)
    if shot is None:
        fail(f"storyboard không có shot {shot_id}")
    if shot["type"] != "3D":
        fail(f"{shot_id} có type {shot['type']}, build_shot chỉ dựng shot 3D")
    mode = shot.get("scene_mode")
    if mode not in SCENE_MODES:
        fail(f"{shot_id}: scene_mode {mode!r} không hợp lệ, phải là một trong {SCENE_MODES}")
    preset_name = shot.get("look_preset")
    if preset_name not in look.PRESETS:
        fail(f"{shot_id}: look_preset {preset_name!r} không có trong blender_kit/look.py")
    preset_mode = look.PRESETS[preset_name]["mode"]
    if mode != "legacy_primitives" and preset_mode != mode:
        fail(f"{shot_id}: preset {preset_name} thuộc mode {preset_mode}, nhưng scene_mode là {mode}")
    if mode == "legacy_primitives" and shot.get("character_level") not in (None, 1, 2, 3):
        fail(f"{shot_id}: character_level phải là 1, 2, 3 hoặc null")

    fps = storyboard.get("fps", 30)
    frames = round(shot.get("duration_sec", 5) * fps)
    sync_path = os.path.join(episode, "02_audio", "transcript_sync.json")
    if os.path.isfile(sync_path):
        with open(sync_path, encoding="utf-8-sig") as f:
            sync = json.load(f)
        for item in sync.get("shots", []):
            if item["id"] == shot_id:
                frames = item["durationInFrames"]
    return shot, fps, frames


def srgb(hex_color):
    return look.hex_linear(hex_color)


def material(name, color, roughness=0.6):
    return look.make_material(name, color, roughness)


def add_object(kind, mat, name, **kwargs):
    kind(**kwargs)
    obj = bpy.context.object
    obj.name = name
    obj.data.materials.append(mat)
    return obj


# ---------------------------------------------------------------- closeup_glb


def verify_assets(items):
    missing = []
    for it in items:
        path = os.path.join(ASSETS_DIR, it["file"])
        if not os.path.isfile(path):
            missing.append(it["file"])
    if missing:
        fail("thiếu file asset trong blender_kit/assets/: " + ", ".join(missing) +
             ". Không dựng thay bằng hình khối.")


def import_file(path):
    ext = os.path.splitext(path)[1].lower()
    if ext in (".glb", ".gltf"):
        bpy.ops.import_scene.gltf(filepath=path)
    elif ext == ".fbx":
        bpy.ops.import_scene.fbx(filepath=path, automatic_bone_orientation=True)
    else:
        fail(f"định dạng asset không hỗ trợ: {path}")


def _mixamo_material(material_mode):
    specs = {
        "matte_gray": ("Mixamo_Matte_Gray", "#6E7378", 0.75, None, 0.0),
        "Highlight_Red": ("Highlight_Red", "#FF2A2A", 0.5, "#FF2A2A", 4.5),
        "Highlight_White": ("Highlight_White", "#F2F2F2", 0.5, "#F2F2F2", 2.0),
    }
    if material_mode not in specs:
        fail(f"material_mode {material_mode!r} không hợp lệ, phải là một trong {tuple(specs)}")
    name, hex_color, roughness, em_hex, em_strength = specs[material_mode]
    existing = bpy.data.materials.get(name)
    if existing is not None:
        return existing
    return look.make_material(name, hex_color, roughness, emission_hex=em_hex, emission=em_strength)


def import_mixamo(fbx_path, location, face_target, material_mode="matte_gray"):
    """Nhập nhân vật Mixamo (.fbx 30fps) từ blender_kit/assets/mixamo/, giữ xương và animation,
    căn đáy Z=0 tại location, xoay hướng theo face_yaw(), và thay vật liệu Y Bot theo material_mode.
    """
    mixamo_dir = os.path.join(ASSETS_DIR, "mixamo")
    if os.path.isabs(fbx_path):
        resolved = fbx_path
    elif os.path.isfile(os.path.join(mixamo_dir, fbx_path)):
        resolved = os.path.join(mixamo_dir, fbx_path)
    else:
        resolved = os.path.join(ASSETS_DIR, fbx_path)
    if not os.path.isfile(resolved):
        fail(f"thiếu file Mixamo FBX: {resolved}")

    before = {o.name for o in bpy.data.objects}
    bpy.ops.import_scene.fbx(
        filepath=resolved,
        automatic_bone_orientation=True,
        use_anim=True,
        anim_offset=1.0,
    )
    new = [o for o in bpy.data.objects if o.name not in before]
    roots = [o for o in new if o.parent is None]
    meshes = [o for o in new if o.type == "MESH"]
    if not meshes:
        fail(f"{resolved} không có mesh nào sau khi import")

    loc = (float(location[0]), float(location[1]), float(location[2]) if len(location) > 2 else 0.0)
    if face_target is not None:
        yaw = face_yaw(loc, face_target)
        for r in roots:
            r.rotation_mode = "XYZ"
            r.rotation_euler.z = yaw
    bpy.context.view_layer.update()

    corners = [o.matrix_world @ Vector(c) for o in meshes for c in o.bound_box]
    mn_x = min(c.x for c in corners)
    mx_x = max(c.x for c in corners)
    mn_y = min(c.y for c in corners)
    mx_y = max(c.y for c in corners)
    mn_z = min(c.z for c in corners)
    bottom_center = Vector(((mn_x + mx_x) / 2, (mn_y + mx_y) / 2, mn_z))
    delta = Vector(loc) - bottom_center
    for r in roots:
        r.location += delta
    bpy.context.view_layer.update()

    mat = _mixamo_material(material_mode)
    for m in meshes:
        m.data.materials.clear()
        m.data.materials.append(mat)
    return {"roots": roots, "meshes": meshes}


def resolve_xyz(value, placed):
    """Chuyển [x, y, z] thành Vector. z có thể là "on:<tên>" = mặt trên của asset đã đặt."""
    x, y, z = value
    if isinstance(z, str):
        if not z.startswith("on:"):
            fail(f"toạ độ z không hợp lệ: {z!r}")
        name = z[3:]
        if name not in placed:
            fail(f"'{z}' tham chiếu asset chưa được đặt; đặt asset đó trước trong danh sách assets")
        z = placed[name]["top"]
    return Vector((float(x), float(y), float(z)))


def resolve_point(value, placed):
    if isinstance(value, str):
        if value not in placed:
            fail(f"camera focus tham chiếu asset không tồn tại: {value}")
        return placed[value]["center"]
    return resolve_xyz(value, placed)


def face_yaw(at, toward):
    """Hàm face(obj, target): góc Z để mặt trước của model (mặc định hướng -Y) nhìn về điểm toward."""
    dx = toward[0] - at[0]
    dy = toward[1] - at[1]
    return math.atan2(dx, -dy)


def remove_bone_shapes(new):
    """glTF có rig sinh ra mesh phụ (Icosphere) làm hình xương. Chúng làm sai bounding box nên phải xóa."""
    shapes = {bone.custom_shape for o in new if o.type == "ARMATURE" for bone in o.pose.bones if bone.custom_shape}
    for o in new:
        if o.type == "ARMATURE":
            for bone in o.pose.bones:
                bone.custom_shape = None
    kept = [o for o in new if o not in shapes]
    for shape in shapes:
        bpy.data.objects.remove(shape, do_unlink=True)
    return kept


def make_opaque(mat):
    """Cho asset xuất vật liệu BLENDED (Eevee xếp lớp sai, vật bên trong hiện xuyên ra ngoài)."""
    bsdf = next((n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
    if bsdf:
        alpha = bsdf.inputs["Alpha"]
        for link in list(alpha.links):
            mat.node_tree.links.remove(link)
        alpha.default_value = 1.0
    mat.surface_render_method = "DITHERED"
    mat.use_backface_culling = False  # chao đèn chỉ có một lớp mặt, cull sẽ làm thủng


def recline_back(meshes, spec, axes):
    """Ngả lưng ghế ra sau (+Y của model) để khớp tư thế ngồi ngả.

    spec: above = cao độ mặt ngồi, behind = mép trước của lưng ghế (toạ độ gốc của model), deg = góc ngả thật.
    """
    slope = math.tan(math.radians(spec["deg"])) * axes[2] / axes[1]
    for o in meshes:
        for v in o.data.vertices:
            if v.co.z > spec["above"] and v.co.y > spec["behind"]:
                v.co.y += (v.co.z - spec["above"]) * slope
        o.data.update()


def place_assets(shot_id, items, preset):
    placed = {}
    tinted = set()
    for it in items:
        path = os.path.join(ASSETS_DIR, it["file"])
        before = {o.name for o in bpy.data.objects}
        import_file(path)
        new = [o for o in bpy.data.objects if o.name not in before]
        new = remove_bone_shapes(new)
        roots = [o for o in new if o.parent is None]
        meshes = [o for o in new if o.type == "MESH"]
        if not meshes:
            fail(f"{it['file']} không có mesh nào sau khi import")

        bpy.context.view_layer.update()
        raw = [o.matrix_world @ Vector(c) for o in meshes for c in o.bound_box]
        raw_height = max(c.z for c in raw) - min(c.z for c in raw)
        if "height_m" in it:
            if raw_height <= 0:
                fail(f"{it['file']}: không đo được chiều cao để áp height_m")
            scale = float(it["height_m"]) / raw_height
        else:
            scale = it.get("scale", 1.0)
        axes = tuple(float(v) for v in scale) if isinstance(scale, list) else (float(scale),) * 3
        print(f"{it['name']}: chiều cao gốc {raw_height:.3f} (đơn vị file), scale {tuple(round(v, 4) for v in axes)}")
        for r in roots:
            r.scale = tuple(r.scale[i] * axes[i] for i in range(3))
        if "recline" in it:
            recline_back(meshes, it["recline"], axes)
        if "face" in it:
            yaw = face_yaw(it["at"], it["face"])
            for r in roots:
                r.rotation_mode = "XYZ"  # glTF import dùng quaternion, gán euler sẽ bị bỏ qua
                r.rotation_euler.z = yaw
        bpy.context.view_layer.update()

        corners = [o.matrix_world @ Vector(c) for o in meshes for c in o.bound_box]
        mn = Vector((min(c.x for c in corners), min(c.y for c in corners), min(c.z for c in corners)))
        mx = Vector((max(c.x for c in corners), max(c.y for c in corners), max(c.z for c in corners)))
        bottom_center = Vector(((mn.x + mx.x) / 2, (mn.y + mx.y) / 2, mn.z))

        target = resolve_xyz(it["at"], placed)
        delta = target - bottom_center
        for r in roots:
            r.location += delta
        bpy.context.view_layer.update()

        for i, r in enumerate(roots):
            r.name = f"{shot_id}_{it['name']}" if len(roots) == 1 else f"{shot_id}_{it['name']}_{i:02d}"

        for o in meshes:
            for slot in o.material_slots:
                if slot.material and slot.material.name not in tinted:
                    look.tint_material(slot.material, preset["tint_hex"], preset["keep_natural"])
                    tinted.add(slot.material.name)
                if slot.material and it.get("opaque"):
                    make_opaque(slot.material)

        top = mx.z + delta.z
        center = (mn + mx) / 2 + delta
        placed[it["name"]] = {"center": center, "top": top}
        print(f"Đã đặt {it['name']} ({it['file']}) tại {tuple(round(v, 3) for v in target)}, mặt trên z={top:.3f}")
    return placed


def add_extra_lights(shot, placed):
    for i, spec in enumerate(shot.get("extra_lights", [])):
        at = resolve_xyz(spec["at"], placed)
        target = resolve_point(spec["target"], placed)
        look.make_light(f"LK_extra_{i:02d}", spec.get("type", "SPOT"), spec["hex"], spec["power"], at, target,
                        kelvin=spec.get("kelvin"), spot_deg=spec.get("angle_deg"))


# ---------------------------------------------------------------- camera (closeup, diorama)


def build_camera_path(shot, preset, focus, placed, frames):
    cp = shot.get("camera_path")
    if not cp:
        fail(f"{shot['id']}: thiếu camera_path (from, to, focus)")
    start = resolve_xyz(cp["from"], placed)
    end = resolve_xyz(cp["to"], placed)
    lens = float(cp.get("lens_mm", preset["lens_mm"]))
    fstop = float(cp.get("fstop", preset["fstop"]))
    if not 24 <= lens <= 85:
        fail(f"lens_mm {lens} ngoài dải 24–85 mm")
    min_fstop = 1.2 if shot.get("scene_mode") == "diorama_maquette" else 1.8
    if not min_fstop <= fstop <= 2.8:
        fail(f"fstop {fstop} ngoài dải {min_fstop}–2.8")
    distance = (end - start).length
    if distance < 1e-6:
        fail(f"{shot['id']}: camera đứng yên, phải có chuyển động (CLAUDE.md mục 4.4)")
    seconds = frames / 30
    limit = 0.3 * seconds / 5
    if distance > limit:
        print(f"CẢNH BÁO camera: di chuyển {distance:.2f} m trong {seconds:.1f} s, vượt {limit:.2f} m "
              f"(core/BLENDER_EEVEE_SPEC.md mục 5.2). Giữ nguyên theo storyboard.")

    scene = bpy.context.scene
    focus_empty = bpy.data.objects.new("focus", None)
    focus_empty.location = focus
    scene.collection.objects.link(focus_empty)

    data = bpy.data.cameras.new("cam")
    data.lens = lens
    data.dof.use_dof = True
    data.dof.focus_object = focus_empty
    data.dof.aperture_fstop = fstop
    cam = bpy.data.objects.new("cam", data)
    scene.collection.objects.link(cam)
    scene.camera = cam
    track = cam.constraints.new("TRACK_TO")
    track.target = focus_empty
    track.track_axis, track.up_axis = "TRACK_NEGATIVE_Z", "UP_Y"

    bpy.context.preferences.edit.keyframe_new_interpolation_type = "LINEAR"
    for i in range(frames):
        t = i / max(frames - 1, 1)
        cam.location = start.lerp(end, t)
        cam.keyframe_insert("location", frame=i + 1)


# ---------------------------------------------------------------- diorama


def build_diorama_scene(scene, shot, preset):
    spec = shot.get("diorama")
    if not spec:
        fail(f"{shot['id']}: diorama_maquette cần khối 'diorama' trong storyboard")
    look.build_world(scene, preset["world_hex"], preset["world_strength"], preset["fog"])
    mats = look.diorama_materials(preset)
    look.apply_diorama_light(scene, preset)

    mixamo_idle = os.path.join(ASSETS_DIR, "mixamo", "ybot_standing_idle.fbx")
    figure_fn = None
    if os.path.isfile(mixamo_idle):
        def _spawn_mixamo(name, loc, mat_mode, face_target):
            return import_mixamo(mixamo_idle, loc, face_target, material_mode=mat_mode)
        figure_fn = _spawn_mixamo

    highlight = look.build_diorama(scene, spec, mats, figure_fn=figure_fn)

    rp = preset.get("red_point")
    if rp:
        pt_data = bpy.data.lights.new("LK_red_point", "POINT")
        pt_data.color = rp["rgb"]
        pt_data.energy = rp["energy"]
        pt_obj = bpy.data.objects.new("LK_red_point", pt_data)
        scene.collection.objects.link(pt_obj)
        pt_obj.location = (highlight.x, highlight.y, 0.85)
    return highlight


# ---------------------------------------------------------------- legacy_primitives (shot cũ)


def add_floor_and_wall():
    floor_mat = material("floor", srgb("#1B1E20"), 0.8)
    wall_mat = material("wall", srgb("#15191C"), 0.9)
    add_object(bpy.ops.mesh.primitive_plane_add, floor_mat, "floor", size=2)
    add_object(bpy.ops.mesh.primitive_plane_add, wall_mat, "wall", size=2, location=(0, 1, 1),
               rotation=(math.radians(90), 0, 0))


def build_legacy_mannequin(level, tone, marker):
    if level is None:
        return
    body = material(f"mannequin_{tone}", srgb(MANNEQUIN_COLORS[tone]), 0.55)
    add_object(bpy.ops.mesh.primitive_uv_sphere_add, body, "head", radius=0.13, location=(0, 0, 1.62))
    bpy.ops.object.shade_smooth()
    add_object(bpy.ops.mesh.primitive_cylinder_add, body, "neck", radius=0.05, depth=0.1, location=(0, 0, 1.47))
    add_object(bpy.ops.mesh.primitive_cone_add, body, "torso", radius1=0.17, radius2=0.25, depth=0.62,
               location=(0, 0, 1.11))
    for x, side in ((-0.31, "arm_l"), (0.31, "arm_r")):
        add_object(bpy.ops.mesh.primitive_cylinder_add, body, side, radius=0.055, depth=0.62, location=(x, 0, 1.08))
    for x, side in ((-0.1, "leg_l"), (0.1, "leg_r")):
        add_object(bpy.ops.mesh.primitive_cylinder_add, body, side, radius=0.075, depth=0.8, location=(x, 0, 0.4))
    if level == 2:
        if marker not in ("glasses", "hair", "tie", "blur_strip"):
            fail("cấp 2 cần identity_marker: glasses, hair, tie hoặc blur_strip")
        accent = material("identity", srgb(ACCESSORY_COLOR), 0.4)
        if marker == "glasses":
            for x in (-0.05, 0.05):
                add_object(bpy.ops.mesh.primitive_cylinder_add, accent, f"lens_{x}", radius=0.03, depth=0.01,
                           location=(x, -0.125, 1.64), rotation=(math.radians(90), 0, 0))
        elif marker == "hair":
            add_object(bpy.ops.mesh.primitive_cube_add, accent, "hair", size=1, location=(0, 0, 1.73))
            bpy.context.object.scale = (0.2, 0.17, 0.05)
        elif marker == "tie":
            add_object(bpy.ops.mesh.primitive_cube_add, accent, "tie", size=1, location=(0, -0.235, 1.22))
            bpy.context.object.scale = (0.035, 0.012, 0.22)
        elif marker == "blur_strip":
            dark = material("blur_strip", srgb("#111315"), 0.9)
            add_object(bpy.ops.mesh.primitive_plane_add, dark, "blur_strip", size=0.24,
                       location=(0, -0.13, 1.64), rotation=(math.radians(90), 0, 0))
            bpy.context.object.scale = (1.0, 0.2, 1.0)
    if level == 3:
        fail("character_level 3 cần asset gương mặt trong chế độ closeup_glb, không dùng legacy_primitives")


def build_legacy_camera(move, amount, lens_mm, fstop, frames):
    start_distance, start_angle = 2.2, 15.0
    if not 24 <= lens_mm <= 85:
        fail(f"lens_mm {lens_mm} ngoài dải 24–85 mm")
    min_fstop = 1.2 if shot.get("scene_mode") == "diorama_maquette" else 1.8
    if not min_fstop <= fstop <= 2.8:
        fail(f"fstop {fstop} ngoài dải {min_fstop}–2.8")
    if move["type"] == "dolly_in":
        if not 0.1 <= amount <= 0.3:
            fail(f"dolly_in amount {amount} m ngoài dải 0.1–0.3 m")
        distances = (start_distance, start_distance - amount)
        angles = (start_angle, start_angle)
    elif move["type"] == "dolly_out":
        if not 0.1 <= amount <= 0.3:
            fail(f"dolly_out amount {amount} m ngoài dải 0.1–0.3 m")
        distances = (start_distance, start_distance + amount)
        angles = (start_angle, start_angle)
    elif move["type"] == "orbit":
        if not 3 <= amount <= 8:
            fail(f"orbit amount {amount}° ngoài dải 3–8°")
        distances = (start_distance, start_distance)
        angles = (start_angle - amount / 2, start_angle + amount / 2)
    else:
        fail(f"camera_motion.type {move['type']!r} không hợp lệ")

    scene = bpy.context.scene
    focus = bpy.data.objects.new("focus", None)
    focus.location = Vector((0.0, 0.0, 1.45))
    scene.collection.objects.link(focus)
    data = bpy.data.cameras.new("cam")
    data.lens = lens_mm
    data.dof.use_dof = True
    data.dof.focus_object = focus
    data.dof.aperture_fstop = fstop
    cam = bpy.data.objects.new("cam", data)
    scene.collection.objects.link(cam)
    scene.camera = cam
    track = cam.constraints.new("TRACK_TO")
    track.target = focus
    track.track_axis, track.up_axis = "TRACK_NEGATIVE_Z", "UP_Y"
    bpy.context.preferences.edit.keyframe_new_interpolation_type = "LINEAR"
    for i in range(frames):
        t = i / max(frames - 1, 1)
        angle = angles[0] + (angles[1] - angles[0]) * t
        dist = distances[0] + (distances[1] - distances[0]) * t
        a = math.radians(angle)
        cam.location = (dist * math.sin(a), -dist * math.cos(a), 1.5)
        cam.keyframe_insert("location", frame=i + 1)


# ---------------------------------------------------------------- output


def render_still(scene, out_dir, frames):
    look.configure_output(scene, png=True)
    scene.frame_set(max(1, frames // 2))
    scene.render.filepath = os.path.join(out_dir, "_still.png")
    bpy.ops.render.render(write_still=True)
    print(f"Đã render still frame {scene.frame_current} -> {scene.render.filepath}")


def render_mp4(scene, renders_dir, shot_id, frames):
    look.configure_output(scene, png=False)
    final = os.path.join(renders_dir, f"{shot_id}.mp4")
    partial = os.path.join(renders_dir, f"{shot_id}.part.mp4")
    scene.render.filepath = partial
    bpy.ops.render.render(animation=True)
    if not os.path.isfile(partial):
        fail(f"Blender không tạo ra {partial}")
    os.replace(partial, final)
    print(f"Đã render {frames} frame vào {final}")


def render_png_sequence(scene, out_dir, frames):
    look.configure_output(scene, png=True)
    scene.render.filepath = os.path.join(out_dir, "frame_")
    scene.render.use_overwrite = False
    scene.render.use_placeholder = False
    bpy.ops.render.render(animation=True)
    print(f"Đã render {frames} frame PNG vào {out_dir}")


def purge_orphans():
    try:
        bpy.ops.outliner.orphans_purge(do_recursive=True)
    except RuntimeError as err:
        print(f"CẢNH BÁO: không purge được dữ liệu mồ côi: {err}")


def main():
    args = parse_args()
    shot, fps, frames = load_shot(args.episode, args.shot)
    if args.frames:
        frames = min(frames, args.frames)

    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    look.configure_render(scene, frames)
    look.configure_bloom(scene)

    mode = shot["scene_mode"]
    preset = look.PRESETS[shot["look_preset"]]

    if mode == "closeup_glb":
        items = shot.get("assets") or []
        if not items:
            fail(f"{shot['id']}: closeup_glb cần danh sách 'assets' trong storyboard")
        verify_assets(items)
        look.apply_look(scene, shot["look_preset"], CENTER)
        look.add_environment(scene, shot.get("environment"))
        placed = place_assets(shot["id"], items, preset)
        add_extra_lights(shot, placed)
        focus = resolve_point(shot["camera_path"]["focus"], placed)
        build_camera_path(shot, preset, focus, placed, frames)
    elif mode == "diorama_maquette":
        highlight = build_diorama_scene(scene, shot, preset)
        build_camera_path(shot, preset, highlight, {}, frames)
    else:
        cam = shot.get("camera_motion")
        if not cam:
            fail(f"{shot['id']} thiếu camera_motion")
        look.apply_look(scene, shot["look_preset"], CENTER)
        add_floor_and_wall()
        tone = shot.get("mannequin_tone") or ("white" if shot.get("character_level") in (2, 3) else "grey")
        if tone not in MANNEQUIN_COLORS:
            fail(f"{shot['id']}: mannequin_tone phải là grey hoặc white")
        build_legacy_mannequin(shot.get("character_level"), tone, shot.get("identity_marker"))
        build_legacy_camera(cam, float(cam["amount"]), float(cam["lens_mm"]), float(cam["fstop"]), frames)

    out = os.path.join(os.path.abspath(args.episode), "03_blender", "renders")
    os.makedirs(os.path.join(out, args.shot) if (args.still or args.png) else out, exist_ok=True)
    if args.still:
        render_still(scene, os.path.join(out, args.shot), frames)
    elif args.png:
        render_png_sequence(scene, os.path.join(out, args.shot), frames)
    else:
        render_mp4(scene, out, args.shot, frames)
    purge_orphans()


main()
