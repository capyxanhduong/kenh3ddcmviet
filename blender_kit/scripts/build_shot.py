"""Dựng và render một shot 3D từ storyboard.json bằng Blender 5.3 Eevee.

Chạy từ thư mục gốc repo (PowerShell, một dòng):
  & "C:\\Program Files\\Blender Foundation\\Blender 5.3\\blender.exe" -b --factory-startup --python blender_kit/scripts/build_shot.py -- --episode episodes/ep00_template --shot s001 --still

Tham số (sau dấu "--"):
  --episode <đường dẫn>  thư mục tập, chứa 01_script/storyboard.json và 02_audio/transcript_sync.json
  --shot <id>            id shot 3D, ví dụ s001
  --still                render 1 frame giữa (frame floor(số frame / 2)) ra _still.png. BẮT BUỘC duyệt trước khi render full.
  --png                  xuất chuỗi PNG thay vì MP4 (render dừng giữa chừng thì chạy lại để tiếp tục)
  --frames <n>           giới hạn số frame (chỉ để thử nghiệm; không dùng khi xuất bản)
  --allow-legacy         cho phép shot thử cũ không có scene_type (ep00_template). Không dùng cho tập thật.

Storyboard cho mỗi shot 3D:
  scene_type:  01_3D_… đến 07_3D_… hoặc 16_3D_ACTION_TABLEAU (blender_kit/scene_types.py)
  assets[].role: architecture | character | hero (đạo cụ phụ thì bỏ trống)
  assets[].instances: [{"at": [x, y, z], "recolor"?: "#.."}] nhân bản nhẹ (đám đông)
  freeze_pose_frame (shot hoặc asset): đóng băng rig ở đúng một frame của animation, chỉ máy quay chuyển động
  scene_mode:  closeup_glb | diorama_maquette | legacy_primitives
  look_preset: tên trong blender_kit/look.py (PRESETS). Mode của preset phải khớp scene_mode.
  closeup_glb:       "assets": [{name, file, at, face?, scale?}], "camera_path", "extra_lights"?
  diorama_maquette:  "diorama": {...}, "camera_path". Người trong sa bàn dựng bằng figures.py (người trơn).
  camera_move (tùy chọn): một trong 6 cú máy của core/CAMERA_AND_TRANSITION_BIBLE.md, xem camera_rig.py.
  Tùy chọn closeup: asset "recolor", "material_override", "lean"; shot "preset_lights": false, "world", "patient".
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
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
BLENDER_KIT = os.path.normpath(os.path.join(HERE, ".."))
sys.path.insert(0, BLENDER_KIT)
import camera_rig  # noqa: E402
import figures  # noqa: E402
import look  # noqa: E402
import scene_types  # noqa: E402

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
    parser.add_argument("--allow-legacy", action="store_true")
    return parser.parse_args(argv)


def load_shot(episode, shot_id, allow_legacy=False):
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
    errors = scene_types.validate_shot(shot, allow_legacy)
    if errors:
        fail("\n  ".join(errors))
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

    try:
        camera_rig.validate_camera_sequence(storyboard["shots"], shot_id)
    except camera_rig.CameraError as error:
        fail(str(error))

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
    """Xóa mesh phụ của rig trước khi đo height_m: hình xương, Icosphere thừa và mesh ẩn.

    Chúng làm sai bounding box (người ngồi 1.30 m, gạt tàn 0.04 m phải ra đúng cỡ). Empty không được đo
    vì height_m chỉ tính trên mesh.
    """
    shapes = {bone.custom_shape for o in new if o.type == "ARMATURE" for bone in o.pose.bones if bone.custom_shape}
    for o in new:
        if o.type == "ARMATURE":
            for bone in o.pose.bones:
                bone.custom_shape = None
    rigged = any(o.type == "ARMATURE" for o in new)
    for o in new:
        if o.type != "MESH":
            continue
        hidden = o.hide_render or o.hide_viewport or not o.visible_get()
        # Icosphere không vật liệu, không skin trong file có rig: khối phụ còn sót của importer.
        stray = (rigged and o.name.startswith("Icosphere") and not o.data.materials
                 and not any(m.type == "ARMATURE" for m in o.modifiers))
        if hidden or stray:
            shapes.add(o)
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


def bake_meshes(new):
    """Đóng băng tư thế rig thành mesh tĩnh trong toạ độ thế giới, để có thể uốn đỉnh trực tiếp."""
    bpy.context.view_layer.update()
    graph = bpy.context.evaluated_depsgraph_get()
    meshes = [o for o in new if o.type == "MESH"]
    baked = []
    for o in meshes:
        mesh = bpy.data.meshes.new_from_object(o.evaluated_get(graph))
        mesh.transform(o.matrix_world)
        if o.matrix_world.determinant() < 0:  # mesh lật gương (tay phải): đảo lại pháp tuyến
            mesh.flip_normals()
        baked.append((o, mesh))
    for o, mesh in baked:
        o.modifiers.clear()
        o.parent = None
        o.data = mesh
        o.matrix_world = Matrix.Identity(4)
    for o in new:
        if o.type != "MESH":
            bpy.data.objects.remove(o, do_unlink=True)
    return meshes


def lean_forward(meshes, spec):
    """Uốn thân trên về phía +X quanh hông. Trọng số tăng dần theo độ cao nên không đứt khớp.

    spec (toạ độ gốc của model): pivot [x, z], from_z, to_z, deg, keep = tên mesh giữ nguyên (chân, giày),
    arm_x [x0, x1] = cẳng tay và bàn tay phía trước hông ít bị kéo theo, để không lún vào đùi.
    """
    px, pz = spec["pivot"]
    low, high = spec["from_z"], spec["to_z"]
    for o in meshes:
        if o.name.split(".")[0] in spec.get("keep", []):
            continue
        for v in o.data.vertices:
            t = min(max((v.co.z - low) / (high - low), 0.0), 1.0)
            weight = t * t * (3 - 2 * t)
            if "arm_x" in spec:
                x0, x1 = spec["arm_x"]
                u = min(max((v.co.x - x0) / (x1 - x0), 0.0), 1.0)
                weight *= 1.0 - u * u * (3 - 2 * u)
            angle = math.radians(spec["deg"]) * weight
            dx, dz = v.co.x - px, v.co.z - pz
            v.co.x = px + dx * math.cos(angle) + dz * math.sin(angle)
            v.co.z = pz - dx * math.sin(angle) + dz * math.cos(angle)
        o.data.update()


def recolor_material(mat, hex_color):
    """Đưa màu trung bình của texture về đúng hex_color, giữ nguyên vân."""
    import numpy as np
    tree = mat.node_tree
    bsdf = next((n for n in tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
    if bsdf is None:
        return
    socket = bsdf.inputs["Base Color"]
    target = look.hex_linear(hex_color)
    mat.use_backface_culling = True
    if not socket.is_linked:
        socket.default_value = (*target, 1.0)
        return
    source = socket.links[0].from_socket
    image = getattr(source.node, "image", None)
    if image is None:
        fail(f"recolor: {mat.name} không nối thẳng với texture")
    pixels = np.empty(len(image.pixels), dtype=np.float32)
    image.pixels.foreach_get(pixels)
    rgb = pixels.reshape(-1, image.channels)[::97, :3]
    linear = np.where(rgb <= 0.04045, rgb / 12.92, ((rgb + 0.055) / 1.055) ** 2.4).mean(axis=0)
    multiply = tree.nodes.new("ShaderNodeVectorMath")
    multiply.operation = "MULTIPLY"
    multiply.inputs[1].default_value = tuple(float(target[i] / max(linear[i], 1e-4)) for i in range(3))
    tree.links.new(source, multiply.inputs[0])
    tree.links.new(multiply.outputs["Vector"], socket)


def add_patient(spec):
    """Nệm, gối, người nằm ngửa và khăn phủ trên khung giường (giường dài theo trục Y, đầu về +Y)."""
    top = spec["mattress_top"]
    mattress = look.make_material("bed_mattress", spec["mattress_hex"], 0.95)
    figures.box("mattress", (0.82, 1.86, 0.16), (0, 0, top - 0.08), mattress, bevel=0.05)
    pillow = look.make_material("bed_pillow", spec["pillow_hex"], 0.9)
    figures.box("pillow", (0.58, 0.36, 0.11), (0, spec["pillow_y"], top + 0.045), pillow, bevel=0.05)
    skin = look.make_material("patient_skin", spec["skin_hex"], 0.82)
    body = figures.lying_person("patient", (0, spec["feet_y"], top), skin)
    for v in body.data.vertices:  # nâng đầu và vai lên gối
        t = min(max((v.co.y - 1.30) / 0.22, 0.0), 1.0)
        v.co.z += 0.085 * t * t * (3 - 2 * t)
    sheet = look.make_material("bed_sheet", spec["sheet_hex"], 0.92)
    sheet.use_backface_culling = False
    from_y, to_y = spec["sheet_y"]
    figures.drape("sheet", body, 0.43, from_y, to_y, top, sheet)


def freeze_pose(new, frame, label):
    """Đưa rig về đúng một frame của animation rồi nướng thành mesh tĩnh. Sau đó không còn gì chuyển động."""
    scene = bpy.context.scene
    ranges = [o.animation_data.action.frame_range for o in new if o.animation_data and o.animation_data.action]
    if ranges:
        first = math.floor(min(r[0] for r in ranges))
        last = math.ceil(max(r[1] for r in ranges))
        if not first <= frame <= last:
            fail(f"{label}: freeze_pose_frame {frame} ngoài animation {first}–{last}")
    else:
        print(f"CẢNH BÁO {label}: file không có animation, giữ nguyên tư thế sẵn có (kiểm tra still, tránh T-pose)")
    previous = scene.frame_current
    scene.frame_set(frame)
    meshes = bake_meshes(new)
    scene.frame_set(previous)
    for o in meshes:
        o.animation_data_clear()
    return meshes


def add_instances(meshes, spec, origin, placed):
    """Nhân bản dùng chung mesh (nhẹ VRAM). "recolor" chỉ nhuộm bản đó, ví dụ người đỏ giữa đám đông."""
    for i, inst in enumerate(spec["instances"]):
        offset = resolve_xyz(inst["at"], placed) - origin
        for source in meshes:
            copy = source.copy()
            bpy.context.scene.collection.objects.link(copy)
            copy.location = source.location + offset
            if "recolor" in inst:
                copy.data = source.data.copy()
                for slot in copy.material_slots:
                    if slot.material:
                        material_copy = slot.material.copy()
                        look.tint_material(material_copy, inst["recolor"], 0.0)
                        slot.material = material_copy


def place_assets(shot_id, items, preset, freeze_default=None):
    placed = {}
    tinted = set()
    for it in items:
        path = os.path.join(ASSETS_DIR, it["file"])
        before = {o.name for o in bpy.data.objects}
        import_file(path)
        new = [o for o in bpy.data.objects if o.name not in before]
        new = remove_bone_shapes(new)
        freeze = it.get("freeze_pose_frame", freeze_default if it.get("role") == "character" else None)
        if freeze is not None:
            new = freeze_pose(new, freeze, it["name"])
        elif "lean" in it or "instances" in it:
            new = bake_meshes(new)
        if "lean" in it:
            lean_forward(new, it["lean"])
        roots = [o for o in new if o.parent is None]
        meshes = [o for o in new if o.type == "MESH"]
        if not meshes:
            fail(f"{it['file']} không có mesh nào sau khi import")
        if it.get("role") == "character":
            vertices = sum(len(o.data.vertices) for o in meshes)
            if vertices < scene_types.MIN_CHARACTER_VERTS:
                fail(f"{it['file']}: chỉ {vertices} đỉnh, không đạt Zero Primitive Hero "
                     f"(tối thiểu {scene_types.MIN_CHARACTER_VERTS}). Dùng mô hình giải phẫu thật.")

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
                if not slot.material:
                    continue
                override = it.get("material_override", {}).get(slot.material.name.split(".")[0])
                if override:
                    slot.material = look.make_material(f"{it['name']}_override", override["hex"], override["roughness"],
                                                       specular_ior=0.25)
                elif slot.material.name not in tinted:
                    if "recolor" in it:
                        recolor_material(slot.material, it["recolor"])
                    else:
                        look.tint_material(slot.material, preset["tint_hex"], preset["keep_natural"])
                    tinted.add(slot.material.name)
                look.anti_plastic(slot.material, mannequin="mannequin" in it["file"])
                if slot.material and it.get("opaque"):
                    make_opaque(slot.material)

        if "instances" in it:
            add_instances(meshes, it, target, placed)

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
                        size=spec.get("size", 1.0), kelvin=spec.get("kelvin"), spot_deg=spec.get("angle_deg"))


# ---------------------------------------------------------------- camera (closeup, diorama)


def build_camera_move(shot, placed, frames):
    """Shot có camera_move: một trong sáu cú máy chuẩn. Shot còn lại đi theo camera_path."""
    diorama = shot["scene_mode"] == "diorama_maquette"
    scale = float(shot.get("diorama", {}).get("model_scale", 1.0))

    def resolve(value):
        if diorama:
            return resolve_xyz(value, placed) * scale
        return resolve_point(value, placed)

    try:
        cam, animated = camera_rig.build_move(shot, frames, resolve, scale=scale, diorama=diorama)
        camera_rig.finish(cam, animated, drift=shot["scene_mode"] == "closeup_glb")
    except camera_rig.CameraError as error:
        fail(str(error))


def build_camera_path(shot, preset, focus, placed, frames):
    if shot.get("camera_move"):
        build_camera_move(shot, placed, frames)
        return
    cp = shot.get("camera_path")
    if not cp:
        fail(f"{shot['id']}: thiếu camera_path (from, to, focus)")
    model_scale = float(shot.get("diorama", {}).get("model_scale", 1.0))
    start = resolve_xyz(cp["from"], placed) * model_scale
    end = resolve_xyz(cp["to"], placed) * model_scale
    lens = float(cp.get("lens_mm", preset["lens_mm"]))
    fstop = float(cp.get("fstop", preset["fstop"]))
    if not 24 <= lens <= 85:
        fail(f"lens_mm {lens} ngoài dải 24–85 mm")
    min_fstop = 1.2 if shot.get("scene_mode") == "diorama_maquette" else 1.8
    if not min_fstop <= fstop <= 2.8:
        fail(f"fstop {fstop} ngoài dải {min_fstop}–2.8")
    distance = (end - start).length
    if distance < 1e-6:
        fail(f"{shot['id']}: camera đứng yên, phải có chuyển động (core/CAMERA_AND_TRANSITION_BIBLE.md)")
    seconds = frames / 30
    limit = 0.3 * seconds / 5 * model_scale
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

    for frame, position in ((1, start), (frames, end)):
        cam.location = position
        cam.keyframe_insert("location", frame=frame)
    camera_rig.finish(cam, [cam], drift=shot.get("scene_mode") == "closeup_glb")


# ---------------------------------------------------------------- diorama


def build_diorama_scene(scene, shot, preset):
    spec = shot.get("diorama")
    if not spec:
        fail(f"{shot['id']}: diorama_maquette cần khối 'diorama' trong storyboard")
    look.build_world(scene, preset["world_hex"], preset["world_strength"], preset["fog"])
    mats = look.diorama_materials(preset)
    look.apply_diorama_light(scene, preset)

    path = spec.get("path", [])
    walkers = set(spec.get("walkers", []))

    def _spawn(name, loc, mat_mode, face_target):
        mat = mats["red"] if mat_mode == "Highlight_Red" else mats["white"]
        if face_target is None:  # mục tiêu đỏ đi theo hướng của đường neon
            face_target = (loc[0], loc[1] - 1.0, 0.0)
            if len(path) > 1:
                face_target = (2 * loc[0] - path[-2][0], 2 * loc[1] - path[-2][1], 0.0)
        index = int(name.split("_")[1]) if name.startswith("figure_") else None
        walking = mat_mode == "Highlight_Red" or index in walkers
        yaw = face_yaw(loc, face_target)
        figures.person(name, loc, mat, pose="walk" if walking else "stand", yaw=yaw)

    highlight = look.build_diorama(scene, spec, mats, figure_fn=_spawn)

    roof = look.make_material("Clay_Roof", "#9AA0A6", 0.85, specular_ior=0.25)
    trunk = look.make_material("Tree_Trunk", "#4A4038", 0.9)
    leaves = look.make_material("Tree_Leaves", "#2E4A22", 0.95, specular_ior=0.2)
    for i, item in enumerate(spec.get("stalls", [])):
        figures.stall(i, item, mats["clay"], roof)
    for i, item in enumerate(spec.get("houses", [])):
        figures.house(i, item, mats["clay"], roof)
    for i, item in enumerate(spec.get("trees", [])):
        figures.tree(i, item, trunk, leaves)

    rp = preset.get("red_point")
    if rp:
        pt_data = bpy.data.lights.new("LK_red_point", "POINT")
        pt_data.color = rp["rgb"]
        pt_data.energy = rp["energy"]
        pt_data.use_shadow = False  # đèn nằm giữa hai chân, bóng đổ sẽ thành nan quạt trên sàn
        pt_obj = bpy.data.objects.new("LK_red_point", pt_data)
        scene.collection.objects.link(pt_obj)
        pt_obj.location = (highlight.x, highlight.y, rp["height"])
        look.shield_light(pt_obj)

    scale = float(spec.get("model_scale", 1.0))
    if scale != 1.0:  # thu về tỷ lệ mô hình thật: cùng khung hình, DOF nông hơn (tilt-shift)
        bpy.context.view_layer.update()
        for o in scene.collection.all_objects:
            o.location *= scale
            o.scale *= scale
            if o.type == "LIGHT" and o.data.type != "SUN":
                o.data.energy *= scale * scale
        highlight = highlight * scale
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
    for i in range(frames):
        t = i / max(frames - 1, 1)
        angle = angles[0] + (angles[1] - angles[0]) * t
        dist = distances[0] + (distances[1] - distances[0]) * t
        a = math.radians(angle)
        cam.location = (dist * math.sin(a), -dist * math.cos(a), 1.5)
        cam.keyframe_insert("location", frame=i + 1)
    camera_rig.clamp_fcurves(cam)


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
    shot, fps, frames = load_shot(args.episode, args.shot, args.allow_legacy)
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
        look.apply_look(scene, shot["look_preset"], CENTER, lights=shot.get("preset_lights", True),
                        world=shot.get("world"))
        look.add_environment(scene, shot.get("environment"))
        placed = place_assets(shot["id"], items, preset, shot.get("freeze_pose_frame"))
        # Import FBX/glTF có thể đổi fps và dải frame của cảnh: đặt lại.
        scene.render.fps, scene.frame_start, scene.frame_end = 30, 1, frames
        if "patient" in shot:
            add_patient(shot["patient"])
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

    look.enforce_anti_plastic_pass()  # bắt buộc, luôn là bước cuối trước khi render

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
