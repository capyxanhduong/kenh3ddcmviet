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
# Chống bóng nhựa (core/ERROR_PREVENTION_MATRIX.md mục 10)
MIN_ROUGHNESS = 0.72
MANNEQUIN_SKIN = {"hex": "#585E64", "roughness": 0.82}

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
    # ---- Preset theo master_bible (core/DIRECTOR_REASONING_PLAYBOOK.md). Chưa duyệt still: chỉnh theo --still.
    "council_green": {  # 01: phòng ốp gỗ xanh rêu, đèn trần ấm
        "mode": "closeup_glb", "world_hex": "#0C120F", "world_strength": 0.12, "fog": None,
        "lights": [
            {"name": "top", "type": "AREA", "hex": "#FFE6C4", "power": 110, "size": 1.4, "offset": (0.0, -0.4, 1.7)},
            {"name": "fill", "type": "AREA", "hex": "#7E9A8C", "power": 25, "size": 1.6, "offset": (0.0, -2.2, 0.2)},
        ],
        "keep_natural": 0.85, "tint_hex": "#FFE6C4", "lens_mm": 55, "fstop": 2.8,
    },
    "concrete_crowd": {  # 02: hầm bê tông xám lạnh, một người đỏ (đèn đỏ khai ở extra_lights)
        "mode": "closeup_glb", "world_hex": "#9AA6AE", "world_strength": 0.35,
        "fog": {"hex": "#9AA6AE", "density": 0.02, "anisotropy": 0.3},
        "lights": [
            {"name": "back", "type": "AREA", "hex": "#E4EEF5", "power": 220, "size": 3.0, "offset": (0.0, 3.0, 1.4)},
            {"name": "key", "type": "AREA", "hex": "#C9D6DF", "power": 60, "size": 1.5, "offset": (-1.8, -1.6, 1.0)},
        ],
        "keep_natural": 0.85, "tint_hex": "#C9D6DF", "lens_mm": 55, "fstop": 2.8,
    },
    "portrait_spot": {  # 03: nền xanh đen trống, một chùm sáng từ trên
        "mode": "closeup_glb", "world_hex": "#0B1316", "world_strength": 0.20,
        "fog": {"hex": "#16262B", "density": 0.03, "anisotropy": 0.6},
        "lights": [
            {"name": "spot", "type": "SPOT", "hex": "#DCEBF0", "power": 220, "spot_deg": 42,
             "offset": (0.0, 0.5, 2.2)},
            {"name": "face", "type": "AREA", "hex": "#B8C9D0", "power": 30, "size": 1.0, "offset": (-0.9, -1.5, 0.6)},
        ],
        "keep_natural": 0.85, "tint_hex": "#DCEBF0", "lens_mm": 55, "fstop": 2.8,
    },
    "macro_ember": {  # 04: gần đen, khoảng trống âm lớn, hắt đỏ sẫm một bên
        "mode": "closeup_glb", "world_hex": "#0E0B0C", "world_strength": 0.15, "fog": None,
        "lights": [
            {"name": "key", "type": "AREA", "hex": "#E8E2DA", "power": 55, "size": 0.7, "offset": (0.8, -0.9, 0.1)},
            {"name": "ember", "type": "AREA", "hex": "#8A1F17", "power": 40, "size": 1.0, "offset": (-1.6, 0.4, -0.5)},
        ],
        "keep_natural": 0.85, "tint_hex": "#E8E2DA", "lens_mm": 65, "fstop": 2.0,
    },
    "overcast_street": {  # 05: phố ban ngày, nắng nghiêng dịu
        "mode": "closeup_glb", "world_hex": "#C7D2DA", "world_strength": 0.70, "fog": None,
        "lights": [],
        "sun": {"hex": "#FFE9C9", "energy": 2.6, "angle_deg": 4, "elevation_deg": 32},
        "keep_natural": 0.95, "tint_hex": "#FFFFFF", "lens_mm": 50, "fstop": 2.8,
    },
    "slate_studio": {  # 06: một vật thể giữa nền xanh xám phẳng
        "mode": "closeup_glb", "world_hex": "#222831", "world_strength": 1.0, "fog": None,
        "lights": [
            {"name": "key", "type": "AREA", "hex": "#F2F4F7", "power": 80, "size": 2.0, "offset": (-0.8, -1.4, 1.1)},
            {"name": "rim", "type": "AREA", "hex": "#B7C4D1", "power": 40, "size": 1.0, "offset": (1.2, 0.8, 0.5)},
        ],
        "keep_natural": 0.95, "tint_hex": "#FFFFFF", "lens_mm": 55, "fstop": 2.8,
    },
    "tableau_dusk": {  # 16: phố chạng vạng, trời đục, đèn đường ấm (đèn đường khai ở extra_lights)
        "mode": "closeup_glb", "world_hex": "#6F7E8A", "world_strength": 0.45, "fog": None,
        "lights": [
            {"name": "key", "type": "AREA", "hex": "#D5E0E8", "power": 150, "size": 2.5, "offset": (-2.0, -2.0, 2.0)},
        ],
        "sun": {"hex": "#C8D4DE", "energy": 1.2, "angle_deg": 20, "elevation_deg": 45},
        "keep_natural": 0.90, "tint_hex": "#D5E0E8", "lens_mm": 50, "fstop": 2.8,
    },
    "diorama_maquette": {
        "mode": "diorama_maquette",
        "world_hex": "#0D171C",
        "world_strength": 0.10,
        "fog": None,
        "lens_mm": 85,
        "fstop": 1.2,
        "pitch_deg": -40,
        "materials": {
            "clay": {"hex": "#D8DCE0", "roughness": 0.88, "specular_ior": 0.25},
            "red": {"rgb": (1.0, 0.02, 0.02), "emission_rgb": (1.0, 0.02, 0.02), "emission": 1.8},
            "white": {"hex": "#D0D4D8", "emission_hex": "#D0D4D8", "emission": 1.1},
            "neon": {"hex": "#FF2A2A", "emission_hex": "#FF2A2A", "emission": 6.0},
        },
        "sun": {"hex": "#FFF5EA", "energy": 3.2, "angle_deg": 6, "elevation_deg": 35},
        "fill": {"hex": "#C9D6DF", "power": 40, "size": 2.0, "location": (0.0, 0.0, 4.0)},
        "red_point": {"rgb": (1.0, 0.02, 0.02), "energy": 18.0, "height": 0.5},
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


def shield_light(obj):
    """Anti-White-Blob: đèn phụ trợ không được hiện thành cục trắng trước máy hay trên mặt bóng."""
    obj.visible_camera = False
    obj.visible_glossy = False


def _is_metal(bsdf):
    metallic = bsdf.inputs["Metallic"]
    if not metallic.is_linked:
        return metallic.default_value > 0.5
    # Metallic lấy từ texture (thường là kênh B của map ARM): đo trung bình kênh đó.
    node = metallic.links[0].from_node
    channel = 2
    if node.type == "SEPARATE_COLOR" and node.inputs[0].is_linked:
        channel = list(node.outputs).index(metallic.links[0].from_socket)
        node = node.inputs[0].links[0].from_node
    image = getattr(node, "image", None)
    if image is None or not len(image.pixels):
        return False
    import numpy as np
    pixels = np.empty(len(image.pixels), dtype=np.float32)
    image.pixels.foreach_get(pixels)
    values = pixels.reshape(-1, image.channels)[::97, min(channel, image.channels - 1)]
    return float(values.mean()) > 0.5


def anti_plastic(mat, mannequin=False):
    """Anti-Plastic Pass: vật liệu không phải kim loại, kính hay phát sáng thì Roughness >= 0.72, Coat = 0.

    mannequin=True: đầu và tay (vật liệu "Skin") bị ép đúng màu và độ nhám đã khóa.
    """
    if mat is None or mat.get("anti_plastic"):
        return
    bsdf = next((n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
    if bsdf is None:
        return
    mat["anti_plastic"] = True
    tree = mat.node_tree

    def unlink(socket):
        for link in list(socket.links):
            tree.links.remove(link)

    if mannequin and mat.name.split(".")[0] == "Skin":
        for name in ("Base Color", "Roughness", "Coat Weight", "Metallic"):
            unlink(bsdf.inputs[name])
        bsdf.inputs["Base Color"].default_value = (*hex_linear(MANNEQUIN_SKIN["hex"]), 1.0)
        bsdf.inputs["Roughness"].default_value = MANNEQUIN_SKIN["roughness"]
        bsdf.inputs["Coat Weight"].default_value = 0.0
        bsdf.inputs["Metallic"].default_value = 0.0
        return

    transmission = bsdf.inputs["Transmission Weight"]
    glass = transmission.is_linked or transmission.default_value > 0 or "glass" in mat.name.lower()
    strength = bsdf.inputs["Emission Strength"]
    colour = bsdf.inputs["Emission Color"]
    emissive = (strength.is_linked or strength.default_value > 0) and (
        colour.is_linked or max(colour.default_value[:3]) > 0.001)
    if glass or emissive or _is_metal(bsdf):
        return

    rough = bsdf.inputs["Roughness"]
    if rough.is_linked:
        source = rough.links[0].from_socket
        maximum = tree.nodes.new("ShaderNodeMath")
        maximum.operation = "MAXIMUM"
        maximum.inputs[1].default_value = MIN_ROUGHNESS
        tree.links.new(source, maximum.inputs[0])
        tree.links.new(maximum.outputs["Value"], rough)
    else:
        rough.default_value = max(rough.default_value, MIN_ROUGHNESS)
    unlink(bsdf.inputs["Coat Weight"])
    bsdf.inputs["Coat Weight"].default_value = 0.0


def enforce_anti_plastic_pass():
    """Bước cuối bắt buộc của mọi shot 3D: quét toàn bộ material đang dùng, kể cả material tạo bằng code."""
    for mat in bpy.data.materials:
        if mat.users and mat.node_tree is not None:
            anti_plastic(mat)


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
    if light_type in ("AREA", "POINT", "SPOT"):
        shield_light(obj)
    return obj


def apply_look(scene, name, center, lights=True, world=None):
    """Dựng world và đèn cho preset cận cảnh. center là điểm chủ thể ở giữa khung.

    lights=False: shot tự khai toàn bộ đèn trong extra_lights. world: {"hex", "strength"} thay world của preset.
    """
    preset = PRESETS[name]
    world = world or {}
    build_world(scene, world.get("hex", preset["world_hex"]), world.get("strength", preset["world_strength"]),
                preset["fog"])
    for light in (preset["lights"] if lights else []):
        location = Vector(center) + Vector(light["offset"])
        make_light(f"LK_{light['name']}", light["type"], light["hex"], light["power"], location, center,
                   size=light.get("size", 1.0), kelvin=light.get("kelvin"), spot_deg=light.get("spot_deg"))
    if lights and preset.get("sun"):
        make_sun(scene, preset["sun"])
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

    if "wall" in spec:
        w = spec["wall"]
        mat = make_material("LK_wall", w["hex"], w.get("roughness", 0.9), specular_ior=0.2)
        mat.use_backface_culling = False
        if w.get("glow"):  # chút tự phát sáng để tường không chìm thành đen sau AgX
            bsdf = mat.node_tree.nodes["Principled BSDF"]
            bsdf.inputs["Emission Color"].default_value = (*hex_linear(w["hex"]), 1.0)
            bsdf.inputs["Emission Strength"].default_value = w["glow"]
        add_plane("LK_wall", [(-6, w["y"], 0), (6, w["y"], 0), (6, w["y"], 5), (-6, w["y"], 5)], mat)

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


def make_material(name, hex_color=None, roughness=0.6, emission_hex=None, emission=0.0,
                  specular_ior=None, rgb=None, emission_rgb=None):
    mat = bpy.data.materials.new(name)
    mat.use_backface_culling = True
    bsdf = mat.node_tree.nodes["Principled BSDF"]
    base_rgb = rgb if rgb is not None else hex_linear(hex_color)
    bsdf.inputs["Base Color"].default_value = (*base_rgb, 1.0)
    bsdf.inputs["Roughness"].default_value = roughness
    if specular_ior is not None:
        bsdf.inputs["Specular IOR Level"].default_value = specular_ior
    if emission_rgb is not None or emission_hex:
        em_col = emission_rgb if emission_rgb is not None else hex_linear(emission_hex)
        bsdf.inputs["Emission Color"].default_value = (*em_col, 1.0)
        bsdf.inputs["Emission Strength"].default_value = emission
    return mat


def diorama_materials(preset):
    m = preset["materials"]
    return {
        "clay": make_material("Clay_Maquette", m["clay"]["hex"], m["clay"]["roughness"],
                              specular_ior=m["clay"]["specular_ior"]),
        "red": make_material("Highlight_Red", roughness=0.5,
                             emission=m["red"]["emission"],
                             rgb=m["red"].get("rgb"), hex_color=m["red"].get("hex"),
                             emission_rgb=m["red"].get("emission_rgb"),
                             emission_hex=m["red"].get("emission_hex")),
        "white": make_material("Highlight_White", m["white"]["hex"], 0.5, m["white"]["emission_hex"],
                               m["white"]["emission"]),
        "neon": make_material("Neon_Path", m["neon"]["hex"], 0.5, m["neon"]["emission_hex"], m["neon"]["emission"]),
    }


def make_sun(scene, sun_p):
    sun = bpy.data.lights.new("LK_sun", "SUN")
    sun.color = hex_linear(sun_p["hex"])
    sun.energy = sun_p["energy"]
    sun.angle = math.radians(sun_p["angle_deg"])
    sun_obj = bpy.data.objects.new("LK_sun", sun)
    scene.collection.objects.link(sun_obj)
    # elevation so với mặt phẳng ngang; đèn Sun hướng xuống -Z nên rotation X = 90 - elevation
    sun_obj.rotation_euler = (math.radians(90 - sun_p["elevation_deg"]), 0.0, math.radians(-30))


def apply_diorama_light(scene, preset):
    make_sun(scene, preset["sun"])

    fill_p = preset["fill"]
    fill = make_light("LK_fill", "AREA", fill_p["hex"], fill_p["power"], fill_p["location"], (0, 0, 0),
                      size=fill_p["size"])
    return fill


def build_diorama(scene, spec, mats, figure_fn=None):
    """Sa bàn: đế, khối kiến trúc, kệ hở tầng, đường neon, điểm đỏ, người trắng phát sáng.

    spec (storyboard.json, mục "diorama"):
      plate: [w, d]                       đế sa bàn (m)
      blocks: [{"at": [x, y], "size": [w, d, h]}]
      shelves: [{"at": [x, y], "size": [w, d, h], "tiers": 3}]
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

    def add_open_shelf(idx, sh):
        cx, cy = sh["at"]
        sw, sd, sh_h = sh["size"]
        tiers = int(sh.get("tiers", 3))
        post = 0.045
        board_t = 0.035
        for px in (cx - sw / 2 + post / 2, cx + sw / 2 - post / 2):
            for py in (cy - sd / 2 + post / 2, cy + sd / 2 - post / 2):
                add_box(f"shelf_{idx:02d}_post", (post, post, sh_h), (px, py, sh_h / 2), mats["clay"])
        tier_zs = [0.22 + t * (sh_h - 0.22 - board_t) / max(tiers - 1, 1) for t in range(tiers)]
        box_patterns = [
            [(-0.95, 0.42, 0.36, 0.28), (-0.25, 0.52, 0.38, 0.34), (0.55, 0.36, 0.32, 0.24), (1.10, 0.44, 0.36, 0.30)],
            [(-1.05, 0.34, 0.32, 0.24), (-0.30, 0.48, 0.38, 0.32), (0.35, 0.30, 0.28, 0.22), (0.95, 0.50, 0.36, 0.28)],
            [(-0.85, 0.48, 0.36, 0.30), (0.05, 0.40, 0.34, 0.26), (0.85, 0.44, 0.34, 0.28)],
        ]
        for t, tz in enumerate(tier_zs):
            add_box(f"shelf_{idx:02d}_tier_{t}", (sw, sd, board_t), (cx, cy, tz + board_t / 2), mats["clay"])
            if t < tiers - 1:
                pattern = box_patterns[(idx + t) % len(box_patterns)]
                for b_i, (ox, bw, bd, bh) in enumerate(pattern):
                    if abs(ox) + bw / 2 < sw / 2 - post:
                        add_box(f"shelf_{idx:02d}_box_{t}_{b_i}", (bw, bd, bh),
                                (cx + ox, cy, tz + board_t + bh / 2), mats["clay"])

    def add_figure(name, xy, height, material):
        x, y = xy
        s = height / 1.7
        bpy.ops.mesh.primitive_cone_add(
            radius1=0.14 * s, radius2=0.20 * s, depth=1.34 * s,
            location=(x, y, 0.67 * s),
        )
        body = bpy.context.object
        body.name = f"{name}_body"
        bpy.ops.object.shade_smooth()
        body.data.materials.append(material)

        bpy.ops.mesh.primitive_uv_sphere_add(
            radius=0.12 * s, location=(x, y, 1.54 * s),
        )
        head = bpy.context.object
        head.name = f"{name}_head"
        bpy.ops.object.shade_smooth()
        head.data.materials.append(material)

    w, d = spec.get("plate", [4.0, 3.0])
    add_box("maquette_plate", (w, d, 0.1), (0, 0, -0.05), mats["clay"])
    for i, block in enumerate(spec.get("blocks", [])):
        x, y = block["at"]
        bw, bd, bh = block["size"]
        add_box(f"block_{i:02d}", (bw, bd, bh), (x, y, bh / 2), mats["clay"])
    for i, sh in enumerate(spec.get("shelves", [])):
        add_open_shelf(i, sh)

    path_radius = float(spec.get("path_radius", 0.012))
    for i, (a, b) in enumerate(zip(spec.get("path", []), spec.get("path", [])[1:])):
        start, end = Vector(a), Vector(b)
        length = (end - start).length
        if length < 1e-6:
            continue
        bpy.ops.mesh.primitive_cylinder_add(radius=path_radius, depth=length)
        seg = bpy.context.object
        seg.name = f"neon_{i:02d}"
        seg.location = (start + end) / 2
        seg.rotation_mode = "QUATERNION"
        seg.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(end - start)
        seg.data.materials.append(mats["neon"])

    highlight = Vector(spec.get("highlight", [0.0, 0.0, 0.3]))
    fig_h = float(spec.get("figure_height", 0.12))
    for i, (x, y) in enumerate(spec.get("figures", [])):
        if figure_fn is not None:
            figure_fn(f"figure_{i:02d}", (x, y, 0.0), "Highlight_White", highlight)
        elif fig_h >= 0.5:
            add_figure(f"figure_{i:02d}", (x, y), fig_h, mats["white"])
        else:
            bpy.ops.mesh.primitive_cylinder_add(radius=0.025, depth=fig_h, location=(x, y, fig_h / 2))
            fig = bpy.context.object
            fig.name = f"figure_{i:02d}"
            fig.data.materials.append(mats["white"])

    if spec.get("highlight_type") == "figure":
        if figure_fn is not None:
            figure_fn("highlight", (highlight.x, highlight.y, 0.0), "Highlight_Red", None)
        else:
            add_figure("highlight", (highlight.x, highlight.y), fig_h if fig_h >= 0.5 else 1.7, mats["red"])
    else:
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.05, location=highlight)
        bpy.context.object.name = "highlight"
        bpy.context.object.data.materials.append(mats["red"])
    return highlight
