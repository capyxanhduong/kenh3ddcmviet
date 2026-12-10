"""Dựng và render một shot 3D từ storyboard.json bằng Blender Eevee.

Chạy từ thư mục gốc repo (PowerShell, một dòng):
  & "C:\\Program Files\\Blender Foundation\\Blender 5.3\\blender.exe" -b --factory-startup --python blender_kit/scripts/build_shot.py -- --episode episodes/ep00_template --shot s010 --still

Tham số (sau dấu "--"):
  --episode <đường dẫn>  thư mục tập, chứa 01_script/storyboard.json và 02_audio/transcript_sync.json
  --shot <id>            id shot 3D, ví dụ s001
  --still                chỉ render frame giữa ra _still.png để kiểm tra
  --png                  xuất chuỗi PNG thay vì MP4 (render dừng giữa chừng thì chạy lại để tiếp tục)
  --frames <n>           giới hạn số frame (chỉ để thử nghiệm; không dùng khi xuất bản)

Đầu ra mặc định: <tập>/03_blender/renders/<shot>.mp4 (H.264, yuv420p, bt709).
File chỉ xuất hiện khi render xong; lần chạy sau ghi đè bản cũ.
Với --png: <tập>/03_blender/renders/<shot>/frame_0001.png …, không ghi đè frame đã có.
Với --still: <tập>/03_blender/renders/<shot>/_still.png.

Quy tắc: core/BLENDER_EEVEE_SPEC.md. Tên rig, cấp mannequin và chuyển động lấy đúng từ storyboard.
"""
import argparse
import json
import math
import os
import sys

import bpy
from mathutils import Vector

SAMPLES = 32  # khóa theo core/ERROR_PREVENTION_MATRIX.md
FOCUS = Vector((0.0, 0.0, 1.45))
CAM_HEIGHT = 1.5
START_DISTANCE = 2.2
START_ANGLE = 15.0  # độ, mặt trước lệch phải của mannequin
MANNEQUIN_COLORS = {"grey": "#8A8D90", "white": "#E6E6E3", "face": "#C8A285"}
ACCESSORY_COLOR = "#D92B2B"
RIG_NAMES = ("RIG_A_CHIAROSCURO", "RIG_B_RED_BLUE", "RIG_C_COLD_WAR")


def fail(message):
    print(f"LỖI build_shot: {message}")
    sys.exit(1)


def parse_args():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    parser = argparse.ArgumentParser(prog="build_shot.py")
    parser.add_argument("--episode", required=True)
    parser.add_argument("--shot", required=True)
    parser.add_argument("--still", action="store_true")
    parser.add_argument("--frames", type=int)
    parser.add_argument("--png", action="store_true")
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
    if shot.get("lighting_rig") not in RIG_NAMES:
        fail(f"{shot_id}: lighting_rig {shot.get('lighting_rig')!r} không hợp lệ, phải là một trong {RIG_NAMES}")
    if shot.get("character_level") not in (None, 1, 2, 3):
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
    def lin(c):
        return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
    return tuple(lin(int(hex_color[i:i + 2], 16) / 255) for i in (1, 3, 5))


def material(name, color, roughness=0.6):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    mat.use_backface_culling = True  # core/ERROR_PREVENTION_MATRIX.md mục 2
    bsdf = mat.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = (*color, 1)
    bsdf.inputs["Roughness"].default_value = roughness
    return mat


def add_object(kind, mat, name, **kwargs):
    kind(**kwargs)
    obj = bpy.context.object
    obj.name = name
    obj.data.materials.append(mat)
    return obj


def aim(obj, target):
    direction = Vector(target) - obj.location
    obj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()


def add_light(name, kind, location, energy, color=None, kelvin=None, size=0.5, target=(0, 0, 1.4)):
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


def add_fog(density):
    mat = bpy.data.materials.new("fog")
    mat.use_nodes = True
    nodes, links = mat.node_tree.nodes, mat.node_tree.links
    nodes.remove(nodes["Principled BSDF"])
    volume = nodes.new("ShaderNodeVolumePrincipled")
    volume.inputs["Density"].default_value = density
    links.new(volume.outputs["Volume"], nodes["Material Output"].inputs["Volume"])
    add_object(bpy.ops.mesh.primitive_cube_add, mat, "fog", size=4, location=(0, 0, 1.5))


def build_rig(name):
    if name == "RIG_A_CHIAROSCURO":
        add_light("key_hard", "SPOT", (-1.5, -0.8, 2.6), 80, kelvin=4300, target=(0, 0, 1.4))
        add_light("rim", "AREA", (0.9, 1.1, 2.1), 35, kelvin=7000, size=0.25)
        add_fog(0.05)
    elif name == "RIG_B_RED_BLUE":
        add_light("key_red", "AREA", (-1.4, -0.7, 2.3), 40, color=srgb("#FF1E2D"), size=0.5)
        add_light("counter_blue", "AREA", (1.4, -0.2, 1.9), 40, color=srgb("#0066FF"), size=0.5)
    elif name == "RIG_C_COLD_WAR":
        add_light("desk_warm", "POINT", (-0.55, -0.45, 1.25), 25, kelvin=2900)
        add_light("window_cold", "AREA", (1.3, 0.8, 2.0), 30, kelvin=7000, size=0.8)


def build_mannequin(level, tone, marker):
    """Cấp 1: trơn. Cấp 2: trơn + một dấu hiệu nhận diện. Cấp 3: gương mặt từ asset."""
    if level is None:
        return
    color = srgb(MANNEQUIN_COLORS["grey" if tone == "grey" else "white"])
    body = material(f"mannequin_{tone}", color, 0.55)
    add_object(bpy.ops.mesh.primitive_uv_sphere_add, body, "head", radius=0.13, location=(0, 0, 1.62))
    bpy.ops.object.shade_smooth()
    add_object(bpy.ops.mesh.primitive_cylinder_add, body, "neck", radius=0.05, depth=0.1, location=(0, 0, 1.47))
    add_object(bpy.ops.mesh.primitive_cone_add, body, "torso", radius1=0.17, radius2=0.25, depth=0.62, location=(0, 0, 1.11))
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
            # Thân là hình nón từ z 0.80 (r 0.17) đến z 1.42 (r 0.25). Ở z 1.22 bán kính ≈ 0.224,
            # nên cà vạt đặt ở y = -0.235 để nằm sát bề mặt trước, không bị thân che.
            add_object(bpy.ops.mesh.primitive_cube_add, accent, "tie", size=1, location=(0, -0.235, 1.22))
            bpy.context.object.scale = (0.035, 0.012, 0.22)
        elif marker == "blur_strip":
            dark = material("blur_strip", srgb("#111315"), 0.9)
            add_object(bpy.ops.mesh.primitive_plane_add, dark, "blur_strip", size=0.24,
                       location=(0, -0.13, 1.64), rotation=(math.radians(90), 0, 0))
            bpy.context.object.scale = (1.0, 0.2, 1.0)

    if level == 3:
        here = os.path.dirname(os.path.abspath(__file__))
        face_blend = os.path.normpath(os.path.join(here, "..", "characters", "face_closeup.blend"))
        if not os.path.isfile(face_blend):
            fail(f"cấp 3 cần asset gương mặt, chưa có {face_blend}. Dựng asset trước khi render shot cấp 3.")
        with bpy.data.libraries.load(face_blend, link=False) as (src, dst):
            dst.objects = [name for name in src.objects if name == "Face"]
        for obj in dst.objects:
            bpy.context.collection.objects.link(obj)


def build_camera(move, amount, lens_mm, fstop, frames):
    if not 24 <= lens_mm <= 85:
        fail(f"lens_mm {lens_mm} ngoài dải 24–85 mm")
    if not 1.8 <= fstop <= 2.8:
        fail(f"fstop {fstop} ngoài dải 1.8–2.8")
    if move["type"] == "dolly_in":
        if not 0.1 <= amount <= 0.3:
            fail(f"dolly_in amount {amount} m ngoài dải 0.1–0.3 m")
        distances = (START_DISTANCE, START_DISTANCE - amount)
        angles = (START_ANGLE, START_ANGLE)
    elif move["type"] == "dolly_out":
        if not 0.1 <= amount <= 0.3:
            fail(f"dolly_out amount {amount} m ngoài dải 0.1–0.3 m")
        distances = (START_DISTANCE, START_DISTANCE + amount)
        angles = (START_ANGLE, START_ANGLE)
    elif move["type"] == "orbit":
        if not 3 <= amount <= 8:
            fail(f"orbit amount {amount}° ngoài dải 3–8°")
        distances = (START_DISTANCE, START_DISTANCE)
        angles = (START_ANGLE - amount / 2, START_ANGLE + amount / 2)
    else:
        fail(f"camera_motion.type {move['type']!r} không hợp lệ")

    scene = bpy.context.scene
    focus = bpy.data.objects.new("focus", None)
    focus.location = FOCUS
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
        cam.location = (dist * math.sin(a), -dist * math.cos(a), CAM_HEIGHT)
        cam.keyframe_insert("location", frame=i + 1)


def configure_scene(frames):
    scene = bpy.context.scene
    scene.render.engine = "BLENDER_EEVEE"
    scene.render.resolution_x = 1920
    scene.render.resolution_y = 1080
    scene.render.resolution_percentage = 100
    scene.render.fps = 30
    scene.frame_start, scene.frame_end = 1, frames
    scene.eevee.taa_render_samples = SAMPLES
    scene.eevee.volumetric_tile_size = "8"
    scene.eevee.volumetric_samples = 32
    scene.eevee.volumetric_end = 6.0
    scene.display_settings.display_device = "sRGB"
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "AgX - Medium High Contrast"
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_depth = "8"
    return scene


def configure_video(scene):
    """MP4 H.264 yuv420p không tiếng; AgX đã được áp vào hình trước khi encode."""
    settings = scene.render.image_settings
    settings.media_type = "VIDEO"  # Blender 5.x: phải đặt trước file_format = "FFMPEG"
    settings.file_format = "FFMPEG"
    settings.color_mode = "RGB"
    video = scene.render.ffmpeg
    video.format = "MPEG4"
    video.codec = "H264"
    video.constant_rate_factor = "PERC_LOSSLESS"
    video.ffmpeg_preset = "GOOD"
    video.audio_codec = "NONE"


def render_mp4(scene, renders_dir, shot_id):
    """Render ra file tạm rồi đổi tên, để Remotion không bao giờ đọc phải file dở dang."""
    final = os.path.join(renders_dir, f"{shot_id}.mp4")
    partial = os.path.join(renders_dir, f"{shot_id}.part.mp4")
    configure_video(scene)
    scene.render.filepath = partial
    bpy.ops.render.render(animation=True)
    if not os.path.isfile(partial):
        fail(f"Blender không tạo ra {partial}")
    os.replace(partial, final)
    return final


def main():
    args = parse_args()
    shot, fps, frames = load_shot(args.episode, args.shot)
    if args.frames:
        frames = min(frames, args.frames)
    cam = shot.get("camera_motion")
    if not cam:
        fail(f"{args.shot} thiếu camera_motion")

    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = configure_scene(frames)
    scene.world = bpy.data.worlds.new("world")
    scene.world.use_nodes = True
    background = scene.world.node_tree.nodes["Background"]
    background.inputs["Color"].default_value = (*srgb("#0B1418"), 1)
    background.inputs["Strength"].default_value = 0.3

    add_object(bpy.ops.mesh.primitive_plane_add, material("floor", srgb("#1B1E20"), 0.8), "floor", size=2)
    add_object(bpy.ops.mesh.primitive_plane_add, material("wall", srgb("#15191C"), 0.9), "wall", size=2,
               location=(0, 1, 1), rotation=(math.radians(90), 0, 0))

    tone = shot.get("mannequin_tone") or ("white" if shot.get("character_level") in (2, 3) else "grey")
    if tone not in ("grey", "white"):
        fail(f"{args.shot}: mannequin_tone phải là grey hoặc white")
    build_mannequin(shot.get("character_level"), tone, shot.get("identity_marker"))
    build_rig(shot["lighting_rig"])
    build_camera(cam, float(cam["amount"]), float(cam["lens_mm"]), float(cam["fstop"]), frames)

    renders_dir = os.path.abspath(os.path.join(args.episode, "03_blender", "renders"))
    out = os.path.join(renders_dir, args.shot)
    os.makedirs(out if args.still or args.png else renders_dir, exist_ok=True)
    if args.still:
        scene.frame_set(max(1, frames // 2))
        scene.render.filepath = os.path.join(out, "_still.png")
        bpy.ops.render.render(write_still=True)
        print(f"Đã render still {scene.render.filepath}")
    elif args.png:
        scene.render.filepath = os.path.join(out, "frame_")
        scene.render.use_overwrite = False
        scene.render.use_placeholder = False
        bpy.ops.render.render(animation=True)
        print(f"Đã render {frames} frame vào {out}")
    else:
        final = render_mp4(scene, renders_dir, args.shot)
        print(f"Đã render {frames} frame vào {final}")


main()
