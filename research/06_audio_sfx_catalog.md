# Âm thanh và danh mục SFX

## 4 stem

| Stem | File trong tập | Nội dung | Hành vi |
| --- | --- | --- | --- |
| `VO` | `02_audio/vo.wav` | Giọng đọc tiếng Việt | Chủ đạo, quyết định timeline |
| `Ambience` | `02_audio/stems/ambience.wav` | Phòng, đường phố, gió, hangar | Chạy liên tục, bị duck khi có VO |
| `Foley/UI SFX` | `02_audio/stems/sfx.wav` hoặc tự dựng từ cue | Tiếng gắn theo component | Nổ đúng frame |
| `Music Pulse/Drone` | `02_audio/stems/music.wav` | Nhịp đập trầm, drone | Bị duck khi có VO |

## Danh mục SFX theo component

Tên file đặt trong `audio_kit/sfx/`. Repo chưa kèm file âm thanh; mỗi file thêm vào phải có entry giấy phép trong `sources.json`.

| Component / sự kiện | File | Mô tả tiếng |
| --- | --- | --- |
| `ChapterSplatterCard` | `paper_tear.wav`, `paint_splat.wav` | Xé giấy, vết sơn đập |
| `PressHighlightCard` | `paper_slide.wav`, `marker_stroke.wav` | Trượt tờ báo, quét bút |
| `TacticalVectorMap` | `map_whoosh.wav`, `ping_marker.wav` | Lướt bản đồ, ping điểm |
| `PhosphorCrtHud` | `crt_power_on.wav`, `data_beeps.wav` | Bật CRT, bíp dữ liệu |
| `UnitScaleGrid` | `counter_ticks.wav`, `sub_boom.wav` | Đếm tăng dần, nốt trầm khi zoom-out |
| `LaserEvidenceBoard` | `photo_pin.wav`, `laser_zap.wav` | Ghim ảnh, tia nối |
| `DroneInfraredHud` | `radio_static.wav`, `target_lock.wav` | Nhiễu bộ đàm, khóa mục tiêu |
| `PolaroidDeskScene` | `polaroid_drop.wav`, `stamp_thud.wav` | Ảnh rơi xuống gỗ, đóng dấu |
| Cảnh `ARCHIVAL` | `projector_click.wav` | Tiếng máy chiếu |
| `double_door` | `door_slam.wav` | Cửa nặng đóng |
| `light_slat` | `slat_whoosh.wav` | Lướt ánh sáng |
| `tv_zoom` | `tv_static_zoom.wav` | Nhiễu TV cổ |
| `studio_zoom` | `studio_whoosh.wav` | Lướt vào phòng thu |
| `map_to_street` | `dive_whoosh.wav` | Lao xuống |

## Audio gốc tiếng nước ngoài

- Giữ audio gốc (ví dụ phát thanh tiếng Đức) làm bằng chứng, kèm bong bóng chữ máy đánh chữ phát sáng.
- Hiện bản dịch tiếng Việt cùng lúc với nguyên văn.
- Trong đoạn đó, VO tiếng Việt ngừng để hai giọng không đè nhau.
- File gốc phải có entry trong `sources.json`.
