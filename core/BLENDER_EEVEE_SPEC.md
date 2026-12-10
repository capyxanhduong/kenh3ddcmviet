# Blender Eevee Spec

Máy đích: Intel i5-14400F, RTX 5060 Ti **8GB VRAM**, **16GB** DDR4-3200.

Tên thuộc tính đã kiểm tra trên **Blender 5.3.0** (engine id `BLENDER_EEVEE`). Bản 4.2–4.5 dùng `BLENDER_EEVEE_NEXT`; repo này không dùng bản đó. Blender 5.3 chỉ có engine `BLENDER_EEVEE`.

---

## 1. Cấu hình render

| Thông số | Giá trị | Thuộc tính Python |
| --- | --- | --- |
| Engine | Eevee. **Không dùng Cycles** | `scene.render.engine = 'BLENDER_EEVEE'` |
| Độ phân giải | `1920 x 1080`, tỷ lệ 100% | `render.resolution_x`, `render.resolution_y`, `render.resolution_percentage` |
| FPS | `30` | `render.fps = 30` |
| Samples | `32` (khóa, xem `core/ERROR_PREVENTION_MATRIX.md`) | `eevee.taa_render_samples = 32` |
| Color management | `AgX`, look `AgX - Medium High Contrast` | `view_settings.view_transform = 'AgX'`, `view_settings.look = 'AgX - Medium High Contrast'` |
| Volumetric tile size | `8px` | `eevee.volumetric_tile_size = '8'` |
| Volumetric samples | `32` | `eevee.volumetric_samples = 32` |
| Volumetric end | `6.0` m, bao quanh micro-set | `eevee.volumetric_end = 6.0` |
| Định dạng xuất | MP4 H.264 `yuv420p` bt709, `<shot>.mp4` (mặc định); chuỗi PNG khi chạy `--png` | `image_settings.media_type = 'VIDEO'`, `file_format = 'FFMPEG'`, `ffmpeg.codec = 'H264'` |

MP4 khớp thẳng với `EpisodeComposition.tsx`. Shot dài hoặc hay bị dừng giữa chừng thì dùng `--png` để chạy lại tiếp tục được. Nếu có cả hai, Remotion ưu tiên `.mp4`.

Mẫu cấu hình (đã chạy được trên Blender 5.3):

```python
import bpy

scene = bpy.context.scene
scene.render.engine = "BLENDER_EEVEE"
scene.render.resolution_x = 1920
scene.render.resolution_y = 1080
scene.render.resolution_percentage = 100
scene.render.fps = 30
scene.eevee.taa_render_samples = 32
scene.eevee.volumetric_tile_size = "8"
scene.eevee.volumetric_samples = 32
scene.eevee.volumetric_end = 6.0
scene.view_settings.view_transform = "AgX"
scene.view_settings.look = "AgX - Medium High Contrast"
scene.render.image_settings.file_format = "PNG"
```

---

## 2. Ngân sách tài nguyên

| Hạng mục | Giới hạn mỗi shot |
| --- | --- |
| Texture | Tối đa `2048 px` (2K) cho mọi thứ trong Micro-Set |
| Backface culling | Bật `use_backface_culling` cho mọi material bề mặt |
| Mesh ngoài góc camera | Xóa, không chỉ ẩn |
| Đa giác | Khoảng `1 triệu` tam giác |
| Đèn | Tối đa `4` đèn và `1` volume |
| Tiến trình Blender song song | Tối đa `2` |

Hết VRAM: giảm texture ở vùng ngoài tiêu cự, xóa dữ liệu mồ côi (`bpy.data` không dùng), render lại. **Không giảm samples, không giảm độ phân giải.**

---

## 3. Micro-set `1–2 m²`

Chỉ dựng phần ống kính nhìn thấy.

```
MicroSet_<scene_id>/
├── SET      sàn hoặc mặt bàn 1–2 m² + tối đa 2 mảng tường
├── HERO     1 nhân vật (mannequin cấp 1/2/3) hoặc 1 đạo cụ chính, đặt tại gốc (0, 0, 0)
├── PROPS    3–7 đạo cụ phụ, phần lớn nằm ngoài vùng nét
├── LOOK     đúng 1 look_preset từ blender_kit/look.py
└── CAM      camera + empty làm điểm lấy nét
```

- Đơn vị mét. Mannequin cao `1.75 m`, đầu ở `z = 1.62`.
- Asset dùng lại đặt trong `blender_kit/characters/` và `blender_kit/micro_sets/`.
- Tên object: `<scene_id>_<thành_phần>`, ví dụ `s010_hero`.

---

## 4. Mannequin: 3 cấp

| Cấp | Hình học | Vật liệu | Dấu hiệu nhận diện |
| --- | --- | --- | --- |
| 1 — trơn | Đầu cầu, thân nón, tay và chân trụ | Xám `#8A8D90` (lính, nạn nhân, đám đông); trắng `#E6E6E3` (nhân vật có tên) | Không |
| 2 — nhận diện | Giống cấp 1 + một phụ kiện | Như cấp 1 | Một trong: kính (2 đĩa mỏng trước mặt), tóc (tấm phẳng trên đầu), cà vạt đỏ (dải `#D92B2B` trước thân), dải mờ (mặt phẳng ngang mắt, `CensorPixelMask` tầng 2.5D) |
| 3 — biểu cảm | Đầu có khuôn mặt, 4 blendshape: `brow_down`, `eye_squint`, `jaw_open`, `mouth_smile` | Da `#C8A285` | Không che, không mờ |

Quy tắc:
- Cấp 1 và cấp 2 dùng chung mesh thân. Phụ kiện là object con gắn vào xương đầu hoặc thân.
- Cấp 3 chỉ dùng trong shot có `character_level: 3` trong storyboard. Số shot cấp 3 tối đa `3` mỗi tập.
- Mỗi tập có tối đa `5` nhân vật có tên. Nhân vật thứ 6 phải là cấp 1 không tên.

Khai báo trong storyboard:

| Trường | Giá trị | Áp dụng |
| --- | --- | --- |
| `character_level` | `1`, `2`, `3` hoặc `null` (không có nhân vật) | Mọi shot 3D |
| `identity_marker` | `glasses`, `hair`, `tie`, `blur_strip` | Chỉ cấp 2 |
| `mannequin_tone` | `grey` hoặc `white` | Tùy chọn. Mặc định: cấp 1 là `grey`, cấp 2–3 là `white` |

Cấp 3 cần asset `blender_kit/characters/face_closeup.blend` chứa object tên `Face`. Thiếu asset thì script dừng với thông báo rõ, không render thay bằng mannequin.

---

## 5. Camera

### 5.1 Ống kính và khẩu

| Loại shot | Tiêu cự | Khẩu |
| --- | --- | --- |
| Cận mặt, cận đạo cụ | 65–85 mm | `f/1.8–f/2.2` |
| Bán thân | 50–65 mm | `f/2.0–f/2.8` |
| Cảnh phòng | 24–35 mm | `f/2.8` |

Depth of field luôn bật. Điểm lấy nét là một empty (`focus`) đặt tại chủ thể.

### 5.2 Chuyển động

> Sáu cú máy chuẩn (`camera_move`), luật chống lặp, chống vọt lố và micro-drift nằm ở `core/CAMERA_AND_TRANSITION_BIBLE.md`. File đó thắng mục này. Bảng dưới chỉ còn áp cho shot không khai `camera_move`.

| Kiểu | Biên độ | Vận tốc tương đương (5 s) | Ghi chú |
| --- | --- | --- | --- |
| `dolly_in` | `0.1–0.3 m` tiến về phía focus | `0.02–0.06 m/s` | Tăng căng thẳng |
| `dolly_out` | `0.1–0.3 m` lùi ra | `0.02–0.06 m/s` | Lộ bối cảnh |
| `orbit` | `3°–8°` quanh focus | `0.6–1.6 °/s` | Đạo cụ, nhân vật ngồi |

- Nội suy `BEZIER` với tay nắm `AUTO_CLAMPED`. Chuyển động bắt đầu ở frame 1 và kết thúc ở frame cuối.
- Shot dài hơn 5 giây: giữ nguyên vận tốc, tăng biên độ theo tỷ lệ (ví dụ 7 giây thì `0.14–0.42 m`); nhưng không vượt `0.3 m` mỗi 5 giây. Nếu cần chuyển động lớn hơn, chia thành hai shot.
- Shot ngắn hơn 4 giây không được dùng 3D (theo nhịp xem, 3D tối thiểu 4s).

### 5.3 Khai báo trong storyboard

`build_shot.py` đọc chuyển động từ storyboard, không đoán:

```json
"camera_motion": {"type": "dolly_in", "amount": 0.2, "lens_mm": 65, "fstop": 2.2}
```

| Trường | Đơn vị | Dải hợp lệ |
| --- | --- | --- |
| `type` | — | `dolly_in`, `dolly_out`, `orbit` |
| `amount` | m với dolly, độ với orbit | `0.1–0.3` với dolly; `3–8` với orbit |
| `lens_mm` | mm | `24–85` |
| `fstop` | — | `1.8–2.8` |

Script từ chối shot nếu `amount` nằm ngoài dải.

### 5.3 Mã khởi tạo

```python
cam_data = bpy.data.cameras.new("cam")
cam_data.lens = 65
cam_data.dof.use_dof = True
cam_data.dof.focus_object = focus_empty
cam_data.dof.aperture_fstop = 2.2
```

---

## 6. Look preset (thay thế ba rig cũ)

Nguồn duy nhất: `blender_kit/look.py` (`PRESETS`). Storyboard khai báo `scene_mode` và `look_preset` cho mỗi shot 3D. Mode của preset phải khớp `scene_mode`.

| Preset | Mode | Thay cho | World | Đèn chính |
| --- | --- | --- | --- | --- |
| `warm_investigation` (mặc định) | `closeup_glb` | `RIG_A_CHIAROSCURO` | `#0D171C`, strength 0.15, sương `#122026` density 0.015 | Key `#FFD9B3` ~3500 K 120 W; rim `#8EC5FC` 65 W; fill `#3A5A6B` 12 W |
| `modern_teal` | `closeup_glb` | `RIG_C_COLD_WAR` | `#162028` | Key `#E6F2FA` 120 W; rim `#58D5E8` 65 W |
| `vintage_amber` | `closeup_glb` | (mới) | `#14100C` | Key `#FFC987` 2800 K; rim `#D4894A` |
| `red_blue_tension` | `closeup_glb` | `RIG_B_RED_BLUE` | `#0B1418` | Key `#8EC5FC`; rim đỏ `#FF1E2D`, rim xanh `#0066FF` |
| `diorama_maquette` | `diorama_maquette` | (mới) | `#0D171C`, strength 0.10, không sương | Sun 3.2, góc 6°, nâng 35°; fill 40 W |

Chung cho mọi preset:
- Vật liệu asset giữ 40–55% màu gốc (`keep_natural`), phần còn lại nhuộm theo màu key.
- Compositor: Glare Bloom, threshold 1.2, size 6, cường độ 0.2 (xấp xỉ `mix` -0.6, xem ERROR_PREVENTION_MATRIX mục 8).
- Exposure 0.0, view AgX, look `AgX - Medium High Contrast`.

Chế độ `diorama_maquette` (kiểu LEMMiNO):
- Clay `#D8DCE0`, roughness 0.88, Specular IOR Level 0.25. Mục tiêu đỏ `Highlight_Red` `(1.0, 0.02, 0.02)` strength 1.8, kèm point light đỏ 18 W tại `Z = 0.5 m`. Người phụ `Highlight_White` `#D0D4D8` strength 1.1. Neon path 6.0.
- Người trơn mảnh cao 1.72 m, Subdivision level 2, shade smooth (`blender_kit/figures.py`). Không dùng Y Bot.
- Camera: `OVERHEAD_TILT_SHIFT` (nghiêng -38° đến -42°, lens 85 mm, f/1.2, nét khóa vào điểm đỏ).

Chế độ `closeup_glb`:
- Asset `.glb`, `.gltf` hoặc `.fbx` trong `blender_kit/assets/`. Thiếu file nào thì build dừng và báo tên file đó. Không dựng thay bằng khối.
- Căn đáy asset về z = 0 theo bounding box. `at` có thể là `"on:<tên asset>"` để đặt lên mặt trên asset khác.
- `face: [x, y, z]` xoay asset để mặt trước (mặc định hướng -Y) nhìn về điểm đó.

## 7. Kiểm tra trước khi render

Chạy trên frame giữa, mở still:

- [ ] Chủ thể trong khung, không bị cắt ở mép.
- [ ] Không vật nào xuyên nhau.
- [ ] Đúng một look_preset; màu đèn và world khớp preset.
- [ ] Vùng nét nằm trên chủ thể, phần nền mờ rõ.
- [ ] Có chuyển động camera (so sánh frame đầu và frame cuối).
