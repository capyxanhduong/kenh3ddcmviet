# AGENTS.md — Single Source of Truth (`kenh3ddcmviet`)

Repository: `capyxanhduong/kenh3ddcmviet` | PC: Windows (`i5-14400F`, `RTX 5060 Ti 8GB VRAM`, `16GB RAM`)
Stack: **Blender 5.3.0** (`BLENDER_EEVEE`), **Remotion 4.0.234**, **faster-whisper** (GPU), **FFmpeg** (`-14 LUFS`, `-7 dB` music ducking).
Format: Vietnamese investigative 3D documentary (`12–18 min`, dinner-time viewing), blending `@fern-tv` minimalism, `LEMMiNO` maquettes, and `Kreelux` production discipline.

---
## 1. AI Team Split & Token Discipline (READ THIS FIRST)

- **Gemini Pro (External — Layer 1 Director & Visual QA)**: Writes scripts (`script.md`), selects shot archetypes (`01–17`), authors `storyboard.json`, and reviews `--still` PNGs / rough cuts (replaces multi-round self-review subagents).
- **Claude Code — 2× Claude Pro Accounts (Layer 2 — Tech Lead & Main Builder)**: Handles 100% of Blender 5.3 look-dev and shot building (`s001..sN`), `remotion_kit/` (TypeScript), `pipeline/*.py`, and syntax/typecheck fixes. Rotate between Account #1 and Account #2 when approaching 5-hour/weekly limits; open a fresh short session per 1–2 shots or per single task to save tokens.
- **DeepSeek (`$100` Deploy.com / Python scripts)**: Runs fixed deterministic scripts only (Whisper, FFmpeg). NEVER use to reason or debug Blender/Remotion code.

**Token-Saving Rule**: Do **NOT** eagerly read `core/*.md`, `research/`, or `episodes/` at session start. Only open a referenced spec file when your current task directly modifies that subsystem.

---
## 2. Two-Layer Architecture & Layer-1 Lock

1. **Layer 1 (`script-architect` — WHAT to draw)**:
   - Designed 100% from topic & VO narration using the 17-archetype matrix (`core/DIRECTOR_REASONING_PLAYBOOK.md`).
   - **LAYER-1 LOCK**: When `script.md` or `storyboard.json` is supplied by Gemini/User, **NEVER alter `archetype`, `camera_move`, transitions, or script structure**. Only run Whisper to align `start_sec`/`end_sec` to the real VO `.mp3`, source assets, or fall back to the declared `fallback_archetype` if no `CC0`/`CC BY` model exists.
2. **Layer 2 (`blender-shot-builder` & `remotion-25d-composer` — HOW it looks)**:
   - **FORBIDDEN** from inventing colors, lighting rigs, roughness values, or extracting new frames from `research/ref_videos/`.
   - Always call `blender_kit/look.py`, `blender_kit/camera_rig.py`, and `remotion_kit/src/theme.ts`.

---
## 3. Visual Standard: 17 Master Keyframes (`master_bible/`)

Only visual QA reference in the repo: `research/ref_frames/master_bible/01_*.png` .. `17_*.png` (do NOT use `research/ref_videos/`).

- **8 Blender 3D Archetypes**:
  - `01_3D_INTERIOR_ROOM` — Real architectural room (symmetrical/motivated light)
  - `02_3D_CROWD_SILHOUETTE` — Anatomical mannequin crowd with dramatic backlight + crimson key
  - `03_3D_CHARACTER_PORTRAIT` — Single mannequin portrait on clean dark void
  - `04_3D_HERO_PROP_MACRO` — Isolated evidence prop macro with vast negative space
  - `05_3D_EXTERIOR_SCENE` — Clean dry exterior street/architecture, natural directional light
  - `06_3D_CUTAWAY_EXPLAINER` — Clean technical/anatomical model on plain dark background (zero HUD)
  - `07_3D_DIORAMA_MAQUETTE` — LEMMiNO plaster maquette (`85mm`, `f/1.2+`, `create_lemmino_figure()`, red hero spill)
  - `16_3D_ACTION_TABLEAU` — **Freeze-Frame Tableau**: freeze characters at 1 dramatic Mixamo/pose frame (`freeze_pose_frame`) in a real environment; animate **ONLY the camera** (`LONG_CONTINUOUS_SWEEP`, `CREEPING_ORBIT`, `LOW_ANGLE_DREAD`)
- **9 Remotion 2.5D Archetypes**:
  - `08_25D_TACTICAL_MAP` — Ocean `#032123`, land `#9FAD92` + hillshade, soft watercolor crimson stain `#B01515` (NO hard vector border)
  - `09_25D_VINTAGE_MAP_PINS` — Pale olive-cream topo map (`#C2D3AD`) on dark walnut desk + 2 archival portraits + thin crimson route
  - `10_25D_DOCUMENT_HIGHLIGHT` — Dark teal report page (`#0C1820`), blurred body, 1 sharp crimson-glowing line
  - `11_25D_TESTIMONY_QUOTE_CARD` — Torn-paper B&W portrait left + monospaced quote between two `2px` white rules + red glow bar
  - `12_25D_RELATIONSHIP_BOARD` — 2 framed portraits + thin crimson link + year marker on clean dark backdrop
  - `13_25D_DATA_CHART_STAT` — Flat 2D crimson area curve on obsidian-charcoal (NO 3D isometric, NO grid clutter)
  - `14_25D_ARCHIVAL_MEDIA_FRAME` — Single archival photo on dark wood table
  - `15_25D_SPLIT_AND_POV_HUD` — Left torn-paper 3D maquette (blue FOV cone `#2E7DFF`) vs right B&W real photo
  - `17_25D_EVIDENCE_BOARD_PAN` — `EvidenceBoardPan.tsx`: single matte black felt board (`#0A0C0F`) with torn photos, yellow tape labels, red yarn strings; continuous camera pan/zoom across `waypoints` with **zero cuts**

---
## 4. Non-Negotiable Production Rules

1. **Zero Primitive Hero**: Never build empty flat-plane rooms or sculpt hero humans/cloth from primitive spheres/cylinders. Always use real architectural environments and anatomical/Mixamo meshes.
2. **Topic-First Unrestricted Asset Sourcing**: Never cap `.glb` props per episode. Source everything the script needs from `blender_kit/assets/` first, then Poly Haven (`CC0`), Sketchfab (**`CC BY` ONLY — STRICTLY FORBID `CC BY-NC` / NonCommercial**), or Mixamo. Log every external asset in `CREDITS.md` and save permanently in `blender_kit/assets/`.
3. **Scale Normalization (`height_m`)**:
   - Normalize imported assets by real-world `height_m` (e.g., seated character `1.30 m`, standing `1.72 m`, ashtray `0.04 m`).
   - **CRITICAL**: When measuring bounding-box `height_m` of rigged/Mixamo characters, **ignore hidden rig helper spheres/empties/icospheres** so scale is never distorted.
4. **Still-First Rule**: Always render `--still` PNGs first and wait for User + Gemini approval before rendering any MP4 sequence.
5. **Blender 5.3 Hard Locks (`look.py` + `camera_rig.py`)**:
   - Render engine MUST be `BLENDER_EEVEE` (never `BLENDER_EEVEE_NEXT`).
   - Always call `enforce_anti_plastic_pass()` (`Roughness >= 0.72`, `Coat Weight = 0.0`, mannequin matte `#585E64`) at the end of every 3D shot script.
   - All auxiliary lights must use `configure_light_visibility()` (`visible_camera = False`, `visible_glossy = False`).
   - Camera keyframes MUST use `AUTO_CLAMPED` Bezier (`lock_monotone_bezier()`) + `0.004m / 45f` Noise micro-drift.
   - Never repeat the same `camera_move` on two consecutive 3D shots (`validate_camera_sequence()` must pass with 0 warnings).
   - `diorama_maquette` minimum `aperture_fstop = 1.2`.
6. **Remotion Hard Locks (`remotion_kit/`)**:
   - Use Vietnamese-safe fonts from `theme.ts` (`Inter`, `Montserrat`, `JetBrainsMono`, `Merriweather`).
   - `TopRightBadge` ONLY accepts `"Simplified visualization"` or `"AD"`.
   - Transitions (`TransitionOverlay.tsx`): `HARD_CUT` (`0f`), `BLACK_BEAT` (`12f` + `sfx_low_thud.mp3`), `FOG_WIPE` (`14f` + `sfx_whoosh_soft.mp3`), `FLASH_STING` (`4f` + `sfx_projector_click.mp3`).
   - Run `npm run typecheck` after any `remotion_kit/` edit (must pass with 0 errors).

---
## 5. On-Demand Reference Index (Read ONLY When Needed)

- Editing Blender lighting/materials/figures -> `blender_kit/look.py`
- Editing camera moves/sequences -> `blender_kit/camera_rig.py`
- Editing shot builder / Mixamo / `freeze_pose_frame` -> `blender_kit/scripts/build_shot.py`
- Designing new episode storyboard -> `core/DIRECTOR_REASONING_PLAYBOOK.md`
- Checking known Blender/Remotion pitfalls -> `core/ERROR_PREVENTION_MATRIX.md`
- Checking commercial license rules -> `blender_kit/ASSET_POLICY.md` & `blender_kit/NONCOMMERCIAL_BLOCKLIST.md`

---
## 6. Luật cứng bổ sung (từ bản CLAUDE.md cũ)

1. **Render**: không render Cycles, chỉ `BLENDER_EEVEE`. Samples khóa ở `32`, không hạ độ phân giải, fps hay tile size. Tối đa 2 tiến trình Blender cùng lúc. Mỗi shot 3D có chuyển động camera, không tạo shot đứng yên; hai shot 3D liên tiếp không cùng `camera_move`. Mỗi shot 3D có đúng một `look_preset` khớp `scene_mode`. Bắt buộc `--still` trước; render full chỉ sau khi chạy Smoke Test 10 giây đạt mọi tiêu chí (`core/ERROR_PREVENTION_MATRIX.md` mục 6).
2. **Tư liệu và giấy phép**: mọi asset và tư liệu phải có entry trong `sources.json` trước khi đưa vào cảnh, kể cả SFX, nhạc, font, texture. `license` không được là `TODO`, `UNKNOWN` hoặc rỗng; chưa rõ thì hỏi chủ kênh, không đoán. Số liệu, trích dẫn, ngày tháng phải có `source_id`; chưa có nguồn thì ghi `[CẦN NGUỒN]` và không dùng. Tư liệu bạo lực hoặc người chưa đồng ý: `needs_censor: true` và `censor_boxes` không rỗng. Gặp `CC BY-NC` hoặc `NC` thì không tải, báo chủ kênh; đã tải nhầm thì xóa và ghi vào `blender_kit/NONCOMMERCIAL_BLOCKLIST.md`.
3. **Quy ước**: id shot `s001`, id nguồn `src001`, không đổi sau khi đã render. Đường dẫn trong JSON tương đối với `episodes/<tập>/`. Tên look, chuyển cảnh, component dùng đúng tên trong `core/` và `blender_kit/look.py`. Tập mới chỉ tạo bằng `python pipeline/new_episode.py ep01`.
4. **Thứ tự một tập**: `new_episode` → `topic-researcher` → `script-architect` → `youtube-packaging` → thu VO, `vo_prep.py`, `audio-whisper-sync` → Smoke Test → `blender-shot-builder` và `remotion-25d-composer` → `master-assembler`. Mỗi lần chỉ load đúng một skill ứng với khâu đang làm.
5. **Spec theo khâu**: phong cách `core/STYLE_BIBLE.md`; camera và chuyển cảnh `core/CAMERA_AND_TRANSITION_BIBLE.md`; Remotion `core/REMOTION_25D_SPEC.md`; audio `core/AUDIO_AND_SYNC_SPEC.md`; nguồn và credits `core/COMPLIANCE_AND_CITATIONS.md`; nhịp kịch bản `research/04_pacing_and_script_patterns.md`. Trước khi sinh hoặc sửa code Blender/Remotion, đọc `core/ERROR_PREVENTION_MATRIX.md`.
6. **Săn asset (Topic-First)**: chọn cảnh cho đề tài trước rồi mới liệt kê asset; không giới hạn số đạo cụ. Asset thiếu thì tìm `CC0` (Poly Haven) hoặc `CC BY` (Sketchfab), lưu vĩnh viễn trong `blender_kit/assets/` và ghi `blender_kit/CREDITS.md`. Mixamo cần đăng nhập Adobe; nếu không đăng nhập được thì liệt kê tên nhân vật và animation để chủ kênh tải.
7. **Trước khi commit**: JSON hợp lệ (`python -m json.tool`); `python -m py_compile pipeline/*.py` pass; skill có frontmatter `name` trùng tên thư mục và có `description`; không còn `TODO`, `TBD` hay `...` trong file đã xong; `git status` không có `.mp4`, `.wav`, `.mov`, `.blend1`, `.exr`.
8. **Hỏi lại khi mâu thuẫn**: nếu yêu cầu của người dùng mâu thuẫn với luật này, hỏi lại trước khi làm.
