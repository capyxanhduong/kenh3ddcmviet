"""Nguồn Look chung cho mọi shot 3D của kenh3ddcmviet (Blender 5.3, Eevee).

Được build_shot.py import. Không chạy trực tiếp.
Thông số khóa: core/ERROR_PREVENTION_MATRIX.md. Chi tiết kỹ thuật: core/BLENDER_EEVEE_SPEC.md.

Hai chế độ cảnh (scene_mode trong storyboard.json):
- closeup_glb: nhân vật và đạo cụ .glb/.gltf/.fbx từ blender_kit/assets/, ánh sáng theo preset.
- diorama_maquette: sa bàn toàn cảnh kiểu LEMMiNO (clay xám-trắng, mục tiêu đỏ phát sáng, tilt-shift).

Preset thay thế hoàn toàn ba rig RIG_A/B/C cũ.
"""
import math

import bpy
from mathutils import Vector

ENGINE = "BLENDER_EEVEE"  # Blender 5.3 chỉ có id này; BLENDER_EEVEE_NEXT là bản 4.2–4.5
SAMPLES = 32  # khóa, core/ERROR_PREVENTION_MATRIX.md mục 0
BLOOM = {"threshold": 1.2, "size": 6, "mix": -0.6}  # mix -0.6 = 80% ảnh gốc + 20% glare

PRESETS = {
    "warm_investigation": {
        "mode": "closeup_glb",
        "world_hex": "#0D171C",
        "world_strength": 0.15,
        "fog": {"hex": "#122026", "density": 0.015, "anisotropy": 0.6},
        "lights": [
            {"name": "key", "type": "AREA", "hex": "#FFD9B3", "kelvin": 3500, "power": 120, "size": 1.2,
             "offset": (-1.2, -1.2, 0.9)},
            {"name": "rim", "type": "AREA", "hex": "#8EC5FC", "power": 65, "size": 0.8, "offset": (1.1, 1.1, 0.8)},
            {"name": "fill", "type": "AREA", "hex": "#3A5A6B", "power": 12, "size": 1.0,
             "offset": (0.9, -1.4, -0.2)},
        ],
        "keep_natural": 0.45,
        "tint_hex": "#FFD9B3",
        "lens_mm": 55,
        "fstop": 2.8,
    },
    "modern_teal": {
        "mode": "closeup_glb",
        "world_hex": "#162028",
        "world_strength": 0.15,
        "fog": None,
        "lights": [
            {"name": "key", "type": "AREA", "hex": "#E6F2FA", "power": 120, "size": 1.2, "offset": (-1.2, -1.2, 0.9)},
            {"name": "rim", "type": "AREA", "hex": "#58D5E8", "power": 65, "size": 0.8, "offset": (1.1, 1.1, 0.8)},
        ],
        "keep_natural": 0.55,
        "tint_hex": "#E6F2FA",
        "lens_mm": 55,
        "fstop": 2.8,
    },
    "vintage_amber": {
        "mode": "closeup_glb",
        "world_hex": "#14100C",
        "world_strength": 0.15,
        "fog": None,
        "lights": [
            {"name": "key", "type": "AREA", "hex": "#FFC987", "kelvin": 2800, "power": 120, "size": 1.2,
             "offset": (-1.2, -1.2, 0.9)},
            {"name": "rim", "type": "AREA", "hex": "#D4894A", "power": 65, "size": 0.8, "offset": (1.1, 1.1, 0.8)},
        ],
        "keep_natural": 0.45,
        "tint_hex": "#FFC987",
        "lens_mm": 55,
        "fstop": 2.8,
    },
    "red_blue_tension": {
        "mode": "closeup_glb",
        "world_hex": "#0B1418",
        "world_strength": 0.15,
        "fog": None,
        "lights": [
            {"name": "key", "type": "AREA", "hex": "#8EC5FC", "power": 120, "size": 1.2, "offset": (-1.2, -1.2, 0.9)},
            {"name": "rim_red", "type": "AREA", "hex": "#FF1E2D", "power": 65, "size": 0.8,
             "offset": (1.1, 1.1, 0.8)},
            {"name": "rim_blue", "type": "AREA", "hex": "#0066FF", "power": 65, "size": 0.8,
             "offset": (-1.2, 1.1, 0.8)},
        ],
        "keep_natural": 0.45,
        "tint_hex": "#8EC5FC",
        "lens_mm": 55,
        "fstop": 2.8,
    },
    "diorama_maquette": {
        "mode": "diorama_maquette",
        "world_hex": "#0D171C",
        "world_strength": 0.10,
        "fog": None,
        "lens_mm": 75,
        "fstop": 1.8,
        "pitch_deg": -40,
        "materials": {
            "clay": {"hex": "#D8DCE0", "roughness": 0.88, "specular_ior": 0.25},
            "red": {"hex": "#FF2A2A", "emission_hex": "#FF2A2A", "emission": 4.5},
            "white": {"hex": "#F2F2F2", "emission_hex": "#F2F2F2", "emission": 2.0},
            "neon": {"hex": "#FF2A2A", "emission_hex": "#FF2A2A", "emission": 6.0},
        },
        "sun": {"hex": "#FFF5EA", "energy": 3.2, "angle_deg": 6, "elevation_deg": 35},
        "fill": {"hex": "#C9D6DF", "power": 40, "size": 2.0, "location": (0.0, 0.0, 4.0)},
    },
}


def srgb_to_linear(c):
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def hex_linear(hex_color):
    h = hex_color.lstrip("#")
    return tuple(srgb_to_linear(int(h[i:i + 2], 16) / 255) for i in (0, 2, 4))


def aim(obj, target):
    direction = Vector(target) - obj.location
    obj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()


def configure_render(scene, frames):
    scene.render.engine = ENGINE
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
    scene.view_settings.exposure = 0.0


def configure_output(scene, png):
    """png=True: chuỗi/still PNG 8-bit. png=False: MP4 H.264 yuv420p, bt709, không tiếng."""
    settings = scene.render.image_settings
    if png:
        settings.media_type = "IMAGE"
        settings.file_format = "PNG"
        settings.color_depth = "8"
        return
    settings.media_type = "VIDEO"  # phải đặt trước file_format = "FFMPEG" trong Blender 5.x
    settings.file_format = "FFMPEG"
    settings.color_mode = "RGB"
    video = scene.render.ffmpeg
    video.format = "MPEG4"
    video.codec = "H264"
    video.constant_rate_factor = "PERC_LOSSLESS"
    video.ffmpeg_preset = "GOOD"
    video.audio_codec = "NONE"


def configure_bloom(scene):
    """Compositor: Render Layers -> Glare (Bloom) -> Composite.

    Blender 5.3 không còn Glare.mix và không có node Mix trong compositor. Glare cộng ánh sáng
    vào ảnh gốc, nên mix -0.6 (20% glare) được xấp xỉ bằng Strength = (mix + 1) / 2 = 0.2.
    """
    tree = bpy.data.node_groups.new("LK_Compositor", "CompositorNodeTree")
    scene.compositing_node_group = tree
    rl = tree.nodes.new("CompositorNodeRLayers")
    glare = tree.nodes.new("CompositorNodeGlare")
    glare.inputs["Type"].default_value = "Bloom"
    glare.inputs["Threshold"].default_value = BLOOM["threshold"]
    glare.inputs["Size"].default_value = BLOOM["size"]
    glare.inputs["Strength"].default_value = (BLOOM["mix"] + 1) / 2
    tree.interface.new_socket(name="Image", in_out="OUTPUT", socket_type="NodeSocketColor")
    out = tree.nodes.new("NodeGroupOutput")
    tree.links.new(rl.outputs["Image"], glare.inputs["Image"])
    tree.links.new(glare.outputs["Image"], out.inputs["Image"])


def build_world(scene, hex_color, strength, fog):
    world = bpy.data.worlds.new("LK_World")
    scene.world = world
    nodes = world.node_tree.nodes
    links = world.node_tree.links
    background = nodes["Background"]
    background.inputs["Color"].default_value = (*hex_linear(hex_color), 1)
    background.inputs["Strength"].default_value = strength
    if fog and fog["density"] > 0:
        volume = nodes.new("ShaderNodeVolumePrincipled")
        volume.inputs["Color"].default_value = (*hex_linear(fog["hex"]), 1)
        volume.inputs["Density"].default_value = fog["density"]
        volume.inputs["Anisotropy"].default_value = fog["anisotropy"]
        links.new(volume.outputs["Volume"], nodes["World Output"].inputs["Volume"])


def make_light(name, light_type, hex_color, power, location, aim_at, size=1.0, kelvin=None, spot_deg=None):
    data = bpy.data.lights.new(name, light_type)
    data.color = hex_linear(hex_color)
    data.energy = power
    if kelvin:
        data.use_temperature = True
        data.temperature = kelvin
    if light_type == "AREA":
        data.size = size
    if light_type == "SPOT" and spot_deg:
        data.spot_size = math.radians(spot_deg)
        data.spot_blend = 0.3
    obj = bpy.data.objects.new(name, data)
    bpy.context.scene.collection.objects.link(obj)
    obj.location = Vector(location)
    aim(obj, aim_at)
    return obj


def apply_look(scene, name, center):
    """Dựng world và đèn cho preset cận cảnh. center là điểm chủ thể ở giữa khung."""
    preset = PRESETS[name]
    build_world(scene, preset["world_hex"], preset["world_strength"], preset["fog"])
    for light in preset["lights"]:
        location = Vector(center) + Vector(light["offset"])
        make_light(f"LK_{light['name']}", light["type"], light["hex"], light["power"], location, center,
                   size=light.get("size", 1.0), kelvin=light.get("kelvin"))
    return preset


def add_environment(scene, spec):
    """Sàn tối và phông sau có quầng sáng mờ để tách chủ thể khỏi nền. Không tốn thêm đèn.

    spec (storyboard.json, mục "environment"):
      floor:    {"hex": "#..", "roughness": 0.8}
      backdrop: {"hex": "#..", "strength": 0.5, "y": 3.0, "center": [x, z], "width": 10, "height": 5}
    """
    if not spec:
        return

    def add_plane(name, vertices, material):
        mesh = bpy.data.meshes.new(name)
        mesh.from_pydata(vertices, [], [(0, 1, 2, 3)])
        obj = bpy.data.objects.new(name, mesh)
        mesh.materials.append(material)
        scene.collection.objects.link(obj)
        return obj

    if "floor" in spec:
        f = spec["floor"]
        mat = make_material("LK_floor", f["hex"], f.get("roughness", 0.8))
        add_plane("LK_floor", [(-10, -10, 0), (10, -10, 0), (10, 10, 0), (-10, 10, 0)], mat)

    if "backdrop" in spec:
        b = spec["backdrop"]
        y, (cx, cz) = b["y"], b["center"]
        half_w, half_h = b.get("width", 10) / 2, b.get("height", 5) / 2
        mat = bpy.data.materials.new("LK_backdrop")
        nodes, links = mat.node_tree.nodes, mat.node_tree.links
        nodes.remove(nodes["Principled BSDF"])
        coord = nodes.new("ShaderNodeTexCoord")
        mapping = nodes.new("ShaderNodeMapping")
        mapping.vector_type = "TEXTURE"  # (toạ độ - location) / scale: quầng sáng elip quanh tâm
        mapping.inputs["Location"].default_value = (cx, y, cz)
        mapping.inputs["Scale"].default_value = (half_w * 0.65, 1.0, half_h * 0.75)
        gradient = nodes.new("ShaderNodeTexGradient")
        gradient.gradient_type = "QUADRATIC_SPHERE"
        strength = nodes.new("ShaderNodeMath")
        strength.operation = "MULTIPLY"
        strength.inputs[1].default_value = b["strength"]
        emission = nodes.new("ShaderNodeEmission")
        emission.inputs["Color"].default_value = (*hex_linear(b["hex"]), 1.0)
        links.new(coord.outputs["Object"], mapping.inputs["Vector"])
        links.new(mapping.outputs["Vector"], gradient.inputs["Vector"])
        links.new(gradient.outputs["Fac"], strength.inputs[0])
        links.new(strength.outputs["Value"], emission.inputs["Strength"])
        links.new(emission.outputs["Emission"], nodes["Material Output"].inputs["Surface"])
        add_plane("LK_backdrop", [(cx - half_w * 2, y, -0.5), (cx + half_w * 2, y, -0.5),
                                  (cx + half_w * 2, y, cz + half_h * 2), (cx - half_w * 2, y, cz + half_h * 2)], mat)


def tint_material(mat, hex_color, keep_natural):
    """Giữ keep_natural màu gốc của vật liệu, phần còn lại nhuộm theo hex_color.

    Dùng nhân màu: base = base * lerp(trắng, tint, 1 - keep_natural). Hoạt động cả khi base là texture.
    """
    bsdf = next((n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
    if bsdf is None:
        return
    target = hex_linear(hex_color)
    weight = 1.0 - keep_natural
    factor = tuple(1.0 + (t - 1.0) * weight for t in target)
    socket = bsdf.inputs["Base Color"]
    if socket.is_linked:
        mix = mat.node_tree.nodes.new("ShaderNodeMix")
        mix.data_type = "RGBA"
        mix.blend_type = "MULTIPLY"
        mix.inputs["Factor"].default_value = 1.0
        color_a = [i for i in mix.inputs if i.name == "A" and i.type == "RGBA"][0]
        color_b = [i for i in mix.inputs if i.name == "B" and i.type == "RGBA"][0]
        color_b.default_value = (*factor, 1.0)
        source = socket.links[0].from_socket
        mat.node_tree.links.new(source, color_a)
        mat.node_tree.links.new(mix.outputs["Result"], socket)
    else:
        base = socket.default_value
        socket.default_value = (base[0] * factor[0], base[1] * factor[1], base[2] * factor[2], 1.0)
    mat.use_backface_culling = True  # core/ERROR_PREVENTION_MATRIX.md mục 2


def make_material(name, hex_color, roughness=0.6, emission_hex=None, emission=0.0, specular_ior=None):
    mat = bpy.data.materials.new(name)
    mat.use_backface_culling = True
    bsdf = mat.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = (*hex_linear(hex_color), 1.0)
    bsdf.inputs["Roughness"].default_value = roughness
    if specular_ior is not None:
        bsdf.inputs["Specular IOR Level"].default_value = specular_ior
    if emission_hex:
        bsdf.inputs["Emission Color"].default_value = (*hex_linear(emission_hex), 1.0)
        bsdf.inputs["Emission Strength"].default_value = emission
    return mat


def diorama_materials(preset):
    m = preset["materials"]
    return {
        "clay": make_material("Clay_Maquette", m["clay"]["hex"], m["clay"]["roughness"],
                              specular_ior=m["clay"]["specular_ior"]),
        "red": make_material("Highlight_Red", m["red"]["hex"], 0.5, m["red"]["emission_hex"], m["red"]["emission"]),
        "white": make_material("Highlight_White", m["white"]["hex"], 0.5, m["white"]["emission_hex"],
                               m["white"]["emission"]),
        "neon": make_material("Neon_Path", m["neon"]["hex"], 0.5, m["neon"]["emission_hex"], m["neon"]["emission"]),
    }


def apply_diorama_light(scene, preset):
    sun_p = preset["sun"]
    sun = bpy.data.lights.new("LK_sun", "SUN")
    sun.color = hex_linear(sun_p["hex"])
    sun.energy = sun_p["energy"]
    sun.angle = math.radians(sun_p["angle_deg"])
    sun_obj = bpy.data.objects.new("LK_sun", sun)
    scene.collection.objects.link(sun_obj)
    # elevation 35° so với mặt phẳng ngang; đèn Sun hướng xuống -Z nên rotation X = 90 - 35
    sun_obj.rotation_euler = (math.radians(90 - sun_p["elevation_deg"]), 0.0, math.radians(-30))

    fill_p = preset["fill"]
    fill = make_light("LK_fill", "AREA", fill_p["hex"], fill_p["power"], fill_p["location"], (0, 0, 0),
                      size=fill_p["size"])
    return fill


def build_diorama(scene, spec, mats):
    """Sa bàn: đế, khối kiến trúc, đường neon, điểm đỏ, người trắng phát sáng.

    spec (storyboard.json, mục "diorama"):
      plate: [w, d]                       đế sa bàn (m)
      blocks: [{"at": [x, y], "size": [w, d, h]}]
      path: [[x, y, z], ...]              đường neon nối các điểm
      highlight: [x, y, z]                mục tiêu đỏ, cũng là tâm lấy nét
      figures: [[x, y], ...]              người trắng nhỏ
    Trả về vị trí highlight (tâm lấy nét).
    """
    def add_box(name, size, location, material):
        bpy.ops.mesh.primitive_cube_add(size=1)
        obj = bpy.context.object
        obj.name = name
        obj.scale = size
        obj.location = location
        obj.data.materials.append(material)
        return obj

    w, d = spec.get("plate", [4.0, 3.0])
    add_box("maquette_plate", (w, d, 0.1), (0, 0, -0.05), mats["clay"])
    for i, block in enumerate(spec.get("blocks", [])):
        x, y = block["at"]
        bw, bd, bh = block["size"]
        add_box(f"block_{i:02d}", (bw, bd, bh), (x, y, bh / 2), mats["clay"])

    for i, (a, b) in enumerate(zip(spec.get("path", []), spec.get("path", [])[1:])):
        start, end = Vector(a), Vector(b)
        length = (end - start).length
        bpy.ops.mesh.primitive_cylinder_add(radius=0.012, depth=length)
        seg = bpy.context.object
        seg.name = f"neon_{i:02d}"
        seg.location = (start + end) / 2
        seg.rotation_mode = "QUATERNION"
        seg.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(end - start)
        seg.data.materials.append(mats["neon"])

    for i, (x, y) in enumerate(spec.get("figures", [])):
        bpy.ops.mesh.primitive_cylinder_add(radius=0.025, depth=0.12, location=(x, y, 0.06))
        fig = bpy.context.object
        fig.name = f"figure_{i:02d}"
        fig.data.materials.append(mats["white"])

    highlight = Vector(spec.get("highlight", [0.0, 0.0, 0.3]))
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.05, location=highlight)
    bpy.context.object.name = "highlight"
    bpy.context.object.data.materials.append(mats["red"])
    return highlight
