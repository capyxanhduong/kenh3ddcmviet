# Blender Eevee Spec

Máy đích: Intel i5-14400F, RTX 5060 Ti **8GB VRAM**, **16GB** DDR4-3200.
Tên thuộc tính dưới đây đã kiểm tra trên **Blender 5.3.0** (engine id `BLENDER_EEVEE`; bản 4.2–4.5 dùng `BLENDER_EEVEE_NEXT`).

## 1. Cấu hình render

| Thông số | Giá trị | Thuộc tính |
| --- | --- | --- |
| Engine | Eevee. **Cấm Cycles** | `scene.render.engine = 'BLENDER_EEVEE'` |
| Độ phân giải | `1920x1080` | `render.resolution_x / y` |
| FPS | `30` | `render.fps` |
| Samples | `32–64` (mặc định 48; shot volumetric hoặc cận mặt dùng 64) | `eevee.taa_render_samples` |
| View transform | `AgX` | `view_settings.view_transform` |
| Volumetric tile | `8px` | `eevee.volumetric_tile_size = '8'` |
| Volumetric samples | `32` | `eevee.volumetric_samples` |
| Output | PNG sequence | `03_blender/renders/<scene_id>/frame_0001.png` |

Xuất PNG sequence để render đứt giữa chừng thì chạy tiếp được, không mất cả shot.

```python
import bpy

scene = bpy.context.scene
scene.render.engine = 'BLENDER_EEVEE'
scene.render.resolution_x, scene.render.resolution_y = 1920, 1080
scene.render.resolution_percentage = 100
scene.render.fps = 30
scene.eevee.taa_render_samples = 48
scene.eevee.volumetric_tile_size = '8'
scene.eevee.volumetric_samples = 32
scene.view_settings.view_transform = 'AgX'
scene.render.image_settings.file_format = 'PNG'
```

## 2. Ngân sách bộ nhớ

Các mức sau là giới hạn làm việc của repo để còn dư VRAM:

| Hạng mục | Giới hạn mỗi shot |
| --- | --- |
| Texture | Tối đa 2048px; chỉ đạo cụ cận cảnh mới dùng 4096px |
| Tam giác | Khoảng 1 triệu |
| Đèn đổ bóng | Tối đa 4 |
| Tiến trình Blender song song | Tối đa 2, và chỉ 1 nếu RAM trống dưới 6GB |

Hết VRAM: giảm texture ngoài vùng nét và dọn dữ liệu thừa trước. Không tự hạ samples.

## 3. Micro-Set `1–2m²`

Chỉ dựng những gì ống kính thấy.

```
MicroSet_<scene_id>/
├── SET      sàn hoặc mặt bàn (1–2m²) + tối đa 2 mảng tường
├── HERO     1 mannequin hoặc 1 đạo cụ chính, đặt tại gốc tọa độ
├── PROPS    3–7 đạo cụ phụ, phần lớn nằm ngoài vùng nét
├── LIGHTS   đúng 1 rig
└── CAM      camera + empty làm điểm lấy nét
```

- Đơn vị mét, mannequin cao 1.75.
- Asset dùng lại: `blender_kit/characters/`, `blender_kit/micro_sets/`.

## 4. 3 Lighting Rig

Công suất đèn là giá trị khởi điểm cho set 1–2m, đèn cách chủ thể khoảng 1.5m.

### `RIG_A_RED_BLUE`
| Đèn | Loại | Màu | Công suất | Vị trí |
| --- | --- | --- | --- | --- |
| Key | Area | `#FF1E2D` | 40 W | Trái, cao 45° |
| Counter | Area | `#0066FF` | 40 W | Phải, đối diện |
| World | — | Đen xanh | rất thấp | — |

### `RIG_B_WARM_COLD`
| Đèn | Loại | Nhiệt độ | Công suất | Vị trí |
| --- | --- | --- | --- | --- |
| Desk | Point | `2700K–3200K` | 25 W | Đèn bàn trong khung hình |
| Window | Area | `6500K+` | 30 W | Phía sau, một bên |

Blender 5.3 đặt nhiệt độ màu trực tiếp: `light.use_temperature = True; light.temperature = 2900`.

### `RIG_C_CHIAROSCURO`
| Đèn | Loại | Màu | Công suất | Vị trí |
| --- | --- | --- | --- | --- |
| Key | Spot hẹp | `4300K` | 80 W | Một bên, cao |
| Rim | Area nhỏ | `7000K` | 35 W | Sau chủ thể |
| Fog | Volume cube | density `0.04–0.08` | — | Bao quanh set |

Không có fill. Vùng tối được phép đen hẳn.

## 5. Camera

- Ống kính 50–85mm.
- DOF bật, `aperture_fstop` trong `1.8–2.8`.
- Luôn có keyframe dolly hoặc orbit trải hết thời lượng shot, nội suy tuyến tính.
- Số frame của shot lấy từ `durationInFrames` trong `02_audio/transcript_sync.json`.
