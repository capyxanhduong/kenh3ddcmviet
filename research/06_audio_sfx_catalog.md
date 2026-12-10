# Danh mục âm thanh và SFX

Thông số kỹ thuật (filter, mức dB, loudness) nằm ở `core/AUDIO_AND_SYNC_SPEC.md`.

## 1. Bốn stem

| Stem | File trong tập | Nội dung | Tần số / vai trò | Khi có lời |
| --- | --- | --- | --- | --- |
| `VO` | `02_audio/vo.wav` | Giọng đọc tiếng Việt | Trung tâm, cắt dưới 80Hz | — |
| `Ambience` | `02_audio/stems/ambience.wav` | Phòng, đường phố, gió, máy móc | Nền không gian, liên tục | Gain `-6 dB`, bị duck khi có VO |
| `Foley/UI SFX` | `02_audio/stems/sfx.wav` (hoặc dựng từ `sfx_cues`) | Giấy, dấu mộc, bíp, cửa | Điểm xuyết, khớp frame | Giữ nguyên, không duck |
| `Music Pulse/Drone` | `02_audio/stems/music.wav` | Nhịp trầm, drone | Căng thẳng, dẫn nhịp | Gain `-8 dB`, bị duck khi có VO |

## 2. Ambience theo bối cảnh

| Bối cảnh | Lớp ambience |
| --- | --- |
| Văn phòng quyền lực | Room tone dày, đồng hồ, giấy xa |
| Phòng điều khiển | Quạt máy, nhiễu bộ đàm xa |
| Đường phố lịch sử | Gió, bước chân xa, xe cũ |
| Rừng, núi | Côn trùng, gió lá |
| Hangar, phòng thí nghiệm | Ù điện, vang rộng |

## 3. SFX theo component

File đặt tại `audio_kit/sfx/<tên>.mp3`. Repo chưa kèm file âm thanh; file nào thêm vào phải có entry trong `sources.json` ghi giấy phép.

| Component | SFX | Thời điểm | Mô tả tiếng |
| --- | --- | --- | --- |
| `ChapterSplatterCard` | `sfx_paper_tear`, `sfx_paint_splat` | Giấy vào; sơn nở | Xé giấy khô, vết ướt đập |
| `PressHighlightCard` | `sfx_paper_rustle`, `sfx_marker_stroke` | Tờ báo vào; cọ quét | Giấy sột soạt, bút dạ rít |
| `TacticalVectorMap` | `sfx_whoosh_soft`, `sfx_map_ping` | Bản đồ vào; marker bật | Lướt khí, ping ngắn |
| `PhosphorCrtHud` | `sfx_crt_hum`, `sfx_digital_clicks` | Suốt cảnh; số chạy | Ù đèn hình, lách cách số |
| `UnitScaleGrid` | `sfx_digital_clicks`, `sfx_low_thud` | Lưới đếm; zoom-out xong | Tích dồn dập, nốt trầm sâu |
| `LaserEvidenceBoard` | `sfx_photo_pin`, `sfx_laser_zap` | Ghim ảnh; nối tia | Ghim cắm gỗ, tia điện nhẹ |
| `DroneInfraredHud` | `sfx_radio_static`, `sfx_target_lock` | Suốt cảnh; khóa mục tiêu | Nhiễu bộ đàm, bíp kép |
| `PolaroidDeskScene` | `sfx_photo_pin`, `sfx_heavy_stamp`, `sfx_low_thud` | Ảnh rơi; đóng dấu; khung rung | Giấy cứng chạm gỗ, dấu nện, rung trầm |

## 4. SFX theo loại cảnh và chuyển cảnh

| Cảnh / chuyển cảnh | SFX |
| --- | --- |
| Shot `ARCHIVAL` | `sfx_projector_click` |
| `door_wipe` (3D Door Wipe) | `sfx_door_slam` |
| `light_slat` | `sfx_whoosh_soft` |
| `zoom_into_object` | `sfx_tv_static` |
| `map_to_3d` | `sfx_whoosh_deep` |

Shot 3D thường không có SFX tự động: tiếng của nó (bước chân, ly đặt xuống) ghi tay vào mảng `extra_sfx` của shot.

## 5. Nhạc

- Hook: pulse nhanh dần, dừng hẳn ngay trước thẻ tiêu đề.
- Chương thông tin: drone thấp, ít nốt, không giai điệu nổi.
- Cao trào: pulse chậm và nặng.
- Khoảng lặng: nhạc rút xuống, chỉ còn ambience.
- Không dùng nhạc có lời.

## 6. Audio ngoại ngữ gốc và bong bóng chữ

Tham chiếu: tiếng Tây Ban Nha (El Mencho), tiếng Nga của Khrushchev (Biggest Nuke, `part_003`–`part_004`), phát thanh tiếng Đức (Heydrich, `part_006`).

1. **Giữ nguyên audio gốc.** Không lồng tiếng đè.
2. VO tiếng Việt nghỉ trong suốt đoạn trích; nhạc rút nhỏ.
3. Hiện `ForeignQuoteBubble`: bản dịch tiếng Việt là dòng chính; nguyên văn là dòng phụ nếu chép lại được chính xác.
4. Tư liệu phát thanh dùng kiểu chữ máy đánh chữ phát sáng; phỏng vấn hiện đại dùng phụ đề sạch.
5. Ghi tên người nói và năm.
6. Bản dịch phải được người biết ngôn ngữ đó hoặc nguồn đã công bố xác nhận.
7. File audio có entry trong `sources.json`.
