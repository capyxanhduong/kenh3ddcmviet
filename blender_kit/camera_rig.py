"""Sáu cú máy chuẩn và các luật máy quay. Thông số khóa: core/CAMERA_AND_TRANSITION_BIBLE.md.

Được build_shot.py import. Không chạy trực tiếp.
"""
import math

import bpy
from mathutils import Vector

FPS = 30
MOVES = {
    "SLOW_PUSH_IN": {"lens": 55, "fstop": 2.8, "speed": 0.05},
    "CREEPING_ORBIT": {"lens": 55, "fstop": 2.8, "deg_per_sec": 5.0, "total": (15.0, 25.0), "lens_range": (50, 55)},
    "RACK_FOCUS_REVEAL": {"lens": 65, "fstop": 2.0, "speed": 0.03, "rack_sec": 1.2},
    "LONG_CONTINUOUS_SWEEP": {"lens": 50, "fstop": 2.4, "speed": 0.07, "speed_range": (0.06, 0.08), "sec": (10.0, 18.0)},
    "LOW_ANGLE_DREAD": {"lens": 65, "fstop": 2.2, "speed": 0.04, "z": (0.65, 0.85), "pitch": 12.0,
                        "pitch_range": (10.0, 15.0)},
    "OVERHEAD_TILT_SHIFT": {"lens": 85, "fstop": 1.2, "speed": 0.06, "deg_per_sec": 3.0, "pitch": -40.0,
                            "pitch_range": (-42.0, -38.0)},
}
MICRO_DRIFT = {"scale": 45.0, "strength": 0.004, "depth": 1}


class CameraError(ValueError):
    pass


def validate_camera_sequence(shots, shot_id):
    """Anti-Repetition: hai shot 3D liên tiếp không được cùng camera_move hoặc cùng góc máy."""
    threed = [s for s in shots if s.get("type") == "3D"]
    index = next(i for i, s in enumerate(threed) if s["id"] == shot_id)
    current = threed[index]
    if not current.get("camera_move"):
        return
    for other in threed[max(index - 1, 0):index] + threed[index + 1:index + 2]:
        if not other.get("camera_move"):
            continue
        if other["camera_move"] == current["camera_move"]:
            raise CameraError(f"{shot_id} và {other['id']} liên tiếp cùng camera_move {current['camera_move']}")
        a, b = current.get("camera_path", {}), other.get("camera_path", {})
        if a.get("from") == b.get("from") and a.get("focus") == b.get("focus"):
            raise CameraError(f"{shot_id} và {other['id']} liên tiếp cùng góc máy")


def iter_fcurves(datablock):
    """F-curve của một datablock, theo cấu trúc action phân lớp của Blender 5."""
    data = datablock.animation_data
    if not data or not data.action:
        return
    for layer in data.action.layers:
        for strip in layer.strips:
            for bag in strip.channelbags:
                if data.action_slot is None or bag.slot_handle == data.action_slot.handle:
                    yield from bag.fcurves


def clamp_fcurves(*datablocks):
    """Anti-Overshoot: mọi keyframe BEZIER với tay nắm AUTO_CLAMPED."""
    for block in datablocks:
        for curve in iter_fcurves(block):
            for key in curve.keyframe_points:
                key.interpolation = "BEZIER"
                key.handle_left_type = "AUTO_CLAMPED"
                key.handle_right_type = "AUTO_CLAMPED"
            curve.update()


def add_micro_drift(camera):
    """Máy "thở": nhiễu 4 mm, khoảng 0.25 Hz trên X và Z. Chỉ dùng cho closeup_glb."""
    found = 0
    for curve in iter_fcurves(camera):
        if curve.data_path == "location" and curve.array_index in (0, 2):
            noise = curve.modifiers.new("NOISE")
            noise.scale = MICRO_DRIFT["scale"]
            noise.strength = MICRO_DRIFT["strength"]
            noise.depth = MICRO_DRIFT["depth"]
            noise.phase = 13.7 * (curve.array_index + 1)  # X và Z lệch pha để không rung chéo
            found += 1
    if found != 2:
        raise CameraError("micro-drift cần keyframe vị trí X và Z của camera")


def _empty(name, location):
    obj = bpy.data.objects.new(name, None)
    obj.location = Vector(location)
    bpy.context.scene.collection.objects.link(obj)
    return obj


def make_camera(lens, fstop, target):
    """Camera luôn nhìn vào empty `target`, DOF bật."""
    data = bpy.data.cameras.new("cam")
    data.lens = lens
    data.dof.use_dof = True
    data.dof.aperture_fstop = fstop
    cam = bpy.data.objects.new("cam", data)
    bpy.context.scene.collection.objects.link(cam)
    bpy.context.scene.camera = cam
    track = cam.constraints.new("TRACK_TO")
    track.target = target
    track.track_axis, track.up_axis = "TRACK_NEGATIVE_Z", "UP_Y"
    return cam


def _key(obj, frame, location):
    obj.location = Vector(location)
    obj.keyframe_insert("location", frame=frame)


def build_move(shot, frames, resolve, scale=1.0, diorama=False):
    """Dựng camera cho shot có camera_move. resolve(value) đổi toạ độ hoặc tên asset thành Vector.

    scale: tỷ lệ sa bàn (diorama.model_scale). Trả về (camera, danh sách datablock có keyframe).
    """
    name = shot["camera_move"]
    if name not in MOVES:
        raise CameraError(f"camera_move {name!r} không hợp lệ, phải là một trong {tuple(MOVES)}")
    if (name == "OVERHEAD_TILT_SHIFT") != diorama:
        raise CameraError("OVERHEAD_TILT_SHIFT dành riêng cho diorama_maquette, và sa bàn chỉ dùng cú máy này")
    move = MOVES[name]
    params = shot.get("camera_params", {})
    path = shot.get("camera_path") or {}
    if "focus" not in path or "from" not in path:
        raise CameraError(f"{shot['id']}: camera_move cần camera_path.from và camera_path.focus")
    seconds = frames / FPS
    start = resolve(path["from"])
    subject = resolve(path["focus"])
    lens = move["lens"]
    target = _empty("focus", subject)
    animated = []

    if name == "CREEPING_ORBIT":
        lens = float(params.get("lens_mm", lens))
        low, high = move["lens_range"]
        if not low <= lens <= high:
            raise CameraError(f"CREEPING_ORBIT: lens_mm {lens} ngoài dải {low}–{high}")
    cam = make_camera(lens, move["fstop"], target)
    cam.data.dof.focus_object = target

    if name == "SLOW_PUSH_IN":
        direction = (subject - start).normalized()
        _key(cam, 1, start)
        _key(cam, frames, start + direction * move["speed"] * seconds * scale)

    elif name == "CREEPING_ORBIT":
        low, high = move["total"]
        angle = math.radians(min(max(move["deg_per_sec"] * seconds, low), high)) * params.get("direction", 1)
        pivot = _empty("orbit_pivot", subject)
        cam.parent = pivot
        _key(cam, 1, start - subject)
        _key(cam, frames, start - subject)
        pivot.rotation_euler.z = -angle / 2
        pivot.keyframe_insert("rotation_euler", frame=1)
        pivot.rotation_euler.z = angle / 2
        pivot.keyframe_insert("rotation_euler", frame=frames)
        animated.append(pivot)

    elif name == "RACK_FOCUS_REVEAL":
        if "rack_from" not in params or "rack_to" not in params:
            raise CameraError("RACK_FOCUS_REVEAL cần camera_params.rack_from và rack_to")
        first, second = resolve(params["rack_from"]), resolve(params["rack_to"])
        direction = (subject - start).normalized()
        end = start + direction * move["speed"] * seconds * scale
        _key(cam, 1, start)
        _key(cam, frames, end)
        begin_sec = params.get("rack_start_sec", max((seconds - move["rack_sec"]) / 2, 0.0))
        begin = max(1, round(begin_sec * FPS))
        finish = min(frames, begin + round(move["rack_sec"] * FPS))
        cam.data.dof.focus_object = None
        for frame, point in ((begin, first), (finish, second)):
            position = start.lerp(end, (frame - 1) / max(frames - 1, 1))
            cam.data.dof.focus_distance = (point - position).length
            cam.data.dof.keyframe_insert("focus_distance", frame=frame)
        animated.append(cam.data)

    elif name == "LONG_CONTINUOUS_SWEEP":
        low, high = move["sec"]
        if not low <= seconds <= high:
            raise CameraError(f"LONG_CONTINUOUS_SWEEP cần shot dài {low}–{high} s, shot này {seconds:.1f} s")
        points = [resolve(p) for p in params.get("points", [])]
        if not 2 <= len(points) <= 3:
            raise CameraError("LONG_CONTINUOUS_SWEEP cần camera_params.points gồm 2–3 điểm")
        speed = float(params.get("speed", move["speed"]))
        low, high = move["speed_range"]
        if not low <= speed <= high:
            raise CameraError(f"LONG_CONTINUOUS_SWEEP: speed {speed} ngoài dải {low}–{high} m/s")
        legs = [(b - a).length for a, b in zip(points, points[1:])]
        total = sum(legs)
        if total <= 0:
            raise CameraError("LONG_CONTINUOUS_SWEEP: các điểm trùng nhau")
        travel = speed * seconds * scale
        done = 0.0
        for i, point in enumerate(points):
            frame = 1 + round((frames - 1) * done / total)
            _key(target, frame, point)
            _key(cam, frame, start + (point - points[0]) * (travel / total))
            if i < len(legs):
                done += legs[i]
        animated.append(target)

    elif name == "LOW_ANGLE_DREAD":
        pitch = float(params.get("pitch_deg", move["pitch"]))
        low, high = move["pitch_range"]
        if not low <= pitch <= high:
            raise CameraError(f"LOW_ANGLE_DREAD: pitch_deg {pitch} ngoài dải {low}–{high}")
        position = start.copy()
        position.z = min(max(position.z, move["z"][0]), move["z"][1])
        forward = Vector((subject.x - position.x, subject.y - position.y, 0.0))
        flat = forward.length
        forward.normalize()
        step = forward * move["speed"] * seconds * scale
        rise = Vector((0, 0, flat * math.tan(math.radians(pitch))))
        aim_point = position + forward * flat + rise
        _key(cam, 1, position)
        _key(cam, frames, position + step)
        _key(target, 1, aim_point)
        _key(target, frames, aim_point + step)
        # Nét khóa vào chủ thể, không vào điểm ngắm phía trên.
        cam.data.dof.focus_object = _empty("subject_focus", subject)
        animated.append(target)

    else:  # OVERHEAD_TILT_SHIFT
        pitch = float(params.get("pitch_deg", move["pitch"]))
        low, high = move["pitch_range"]
        if not low <= pitch <= high:
            raise CameraError(f"OVERHEAD_TILT_SHIFT: pitch_deg {pitch} ngoài dải {low}…{high}")
        offset = start - subject
        distance = offset.length
        flat = Vector((offset.x, offset.y, 0.0)).normalized()
        elevation = math.radians(-pitch)
        position = subject + flat * distance * math.cos(elevation) + Vector((0, 0, distance * math.sin(elevation)))
        mode = params.get("mode", "slide")
        if mode == "orbit":
            angle = math.radians(move["deg_per_sec"] * seconds)
            pivot = _empty("orbit_pivot", subject)
            cam.parent = pivot
            _key(cam, 1, position - subject)
            _key(cam, frames, position - subject)
            pivot.rotation_euler.z = -angle / 2
            pivot.keyframe_insert("rotation_euler", frame=1)
            pivot.rotation_euler.z = angle / 2
            pivot.keyframe_insert("rotation_euler", frame=frames)
            animated.append(pivot)
        elif mode == "slide":
            side = Vector((-flat.y, flat.x, 0.0))
            half = side * move["speed"] * seconds * scale / 2
            # Trượt cả máy lẫn điểm ngắm để giữ nguyên góc nghiêng; nét khóa ở điểm đỏ.
            _key(cam, 1, position - half)
            _key(cam, frames, position + half)
            _key(target, 1, subject - half)
            _key(target, frames, subject + half)
            cam.data.dof.focus_object = _empty("subject_focus", subject)
            animated.append(target)
        else:
            raise CameraError(f"OVERHEAD_TILT_SHIFT: mode {mode!r} phải là slide hoặc orbit")

    return cam, [cam, *animated]


def finish(cam, animated, drift):
    """Gọi sau khi đặt keyframe: ép AUTO_CLAMPED, thêm micro-drift cho closeup."""
    clamp_fcurves(*animated)
    if drift:
        add_micro_drift(cam)
