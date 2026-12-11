"""17 loại cảnh của Đạo diễn Tầng 1 (core/DIRECTOR_REASONING_PLAYBOOK.md) và luật Zero Primitive Hero.

Không import bpy: kiểm tra được storyboard bằng Python thường.
build_shot.py gọi validate_shot() trước khi dựng bất kỳ thứ gì.
"""

TABLEAU = "16_3D_ACTION_TABLEAU"

# mode: scene_mode bắt buộc; looks: look_preset được phép (cái đầu là chuẩn theo master_bible);
# roles: mỗi role phải có ít nhất một asset; env: khối "environment" được phép dùng;
# moves: giới hạn camera_move (None = một trong sáu cú máy, theo gợi ý của playbook).
SCENE_TYPES_3D = {
    "01_3D_INTERIOR_ROOM": {"mode": "closeup_glb", "looks": ("council_green", "warm_investigation"),
                            "roles": ("architecture", "character"), "env": (), "moves": None},
    "02_3D_CROWD_SILHOUETTE": {"mode": "closeup_glb", "looks": ("concrete_crowd", "red_blue_tension"),
                               "roles": ("architecture", "character"), "env": (), "moves": None},
    "03_3D_CHARACTER_PORTRAIT": {"mode": "closeup_glb", "looks": ("portrait_spot", "warm_investigation"),
                                 "roles": ("character",), "env": ("backdrop",), "moves": None},
    "04_3D_HERO_PROP_MACRO": {"mode": "closeup_glb", "looks": ("macro_ember", "warm_investigation"),
                              "roles": ("hero",), "env": ("floor", "backdrop"), "moves": None},
    "05_3D_EXTERIOR_SCENE": {"mode": "closeup_glb", "looks": ("overcast_street",),
                             "roles": ("architecture",), "env": (), "moves": None},
    "06_3D_CUTAWAY_EXPLAINER": {"mode": "closeup_glb", "looks": ("slate_studio",),
                                "roles": ("hero",), "env": (), "moves": None},
    "07_3D_DIORAMA_MAQUETTE": {"mode": "diorama_maquette", "looks": ("diorama_maquette",),
                               "roles": (), "env": (), "moves": ("OVERHEAD_TILT_SHIFT",)},
    TABLEAU: {"mode": "closeup_glb", "looks": ("tableau_dusk", "red_blue_tension", "warm_investigation"),
              "roles": ("architecture", "character"), "env": (),
              "moves": ("LONG_CONTINUOUS_SWEEP", "CREEPING_ORBIT", "LOW_ANGLE_DREAD")},
}

MIN_CROWD = 6  # số người tối thiểu của cảnh đám đông
MIN_CHARACTER_VERTS = 1500  # dưới mức này coi là người nặn bằng khối, không phải mô hình giải phẫu

# Cảnh 2.5D -> component Remotion
SCENE_TYPES_25D = {
    "08_25D_TACTICAL_MAP": "TacticalVectorMap",
    "09_25D_VINTAGE_MAP_PINS": "VintageMapPins",
    "10_25D_DOCUMENT_HIGHLIGHT": "DocumentHighlight",
    "11_25D_TESTIMONY_QUOTE_CARD": "TestimonyQuoteCard",
    "12_25D_RELATIONSHIP_BOARD": "RelationshipBoard",
    "13_25D_DATA_CHART_STAT": "DataChartStat",
    "14_25D_ARCHIVAL_MEDIA_FRAME": "ArchivalMediaFrame",
    "15_25D_SPLIT_AND_POV_HUD": "SplitScreenComparison",
    "17_25D_EVIDENCE_BOARD_PAN": "EvidenceBoardPan",
}


def character_count(items):
    return sum(1 + len(it.get("instances", [])) for it in items if it.get("role") == "character")


def validate_shot(shot, allow_legacy=False):
    """Trả về danh sách lỗi (rỗng là đạt) của một shot 3D."""
    sid = shot.get("id", "?")
    name = shot.get("scene_type") or shot.get("archetype")  # AGENTS.md gọi trường này là archetype
    if name is None:
        if allow_legacy:
            return []
        return [f"{sid}: thiếu scene_type (01–07 hoặc 16). Shot thử cũ của ep00_template thì thêm --allow-legacy."]
    if name not in SCENE_TYPES_3D:
        return [f"{sid}: scene_type {name!r} không phải loại cảnh 3D, phải là một trong {tuple(SCENE_TYPES_3D)}"]

    rule = SCENE_TYPES_3D[name]
    errors = []
    if shot.get("scene_mode") != rule["mode"]:
        errors.append(f"{sid}: {name} cần scene_mode {rule['mode']}")
    if shot.get("look_preset") not in rule["looks"]:
        errors.append(f"{sid}: {name} chỉ dùng look_preset {rule['looks']}")
    move = shot.get("camera_move")
    if not move:
        errors.append(f"{sid}: thiếu camera_move")
    elif rule["moves"] and move not in rule["moves"]:
        errors.append(f"{sid}: {name} chỉ dùng camera_move {rule['moves']}")

    # Zero Primitive Hero
    if "patient" in shot:
        errors.append(f"{sid}: cấm 'patient' (người và khăn nặn bằng code). Dùng mô hình thật.")
    for key in shot.get("environment") or {}:
        if key not in rule["env"]:
            errors.append(f"{sid}: {name} cấm environment.{key} (tấm phẳng thay kiến trúc). Dùng asset thật.")

    items = shot.get("assets") or []
    for role in rule["roles"]:
        if not any(it.get("role") == role for it in items):
            errors.append(f"{sid}: {name} cần ít nhất một asset có \"role\": \"{role}\"")
    if name == "02_3D_CROWD_SILHOUETTE" and character_count(items) < MIN_CROWD:
        errors.append(f"{sid}: đám đông cần ít nhất {MIN_CROWD} người (asset 'character' + instances)")

    freezes = [it.get("freeze_pose_frame", shot.get("freeze_pose_frame"))
               for it in items if it.get("role") == "character"]
    if name == TABLEAU and any(f is None for f in freezes):
        errors.append(f"{sid}: Action Tableau cần freeze_pose_frame cho mọi nhân vật (ở shot hoặc ở asset)")
    for value in freezes + [it.get("freeze_pose_frame") for it in items if it.get("role") != "character"]:
        if value is not None and (not isinstance(value, int) or value < 0):
            errors.append(f"{sid}: freeze_pose_frame phải là số nguyên không âm, đang là {value!r}")
    return errors
