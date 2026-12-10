# Benchmark 3 — The Only Nazi Hitler Feared

| Mục | Giá trị |
| --- | --- |
| Kênh | `@fern-tv` |
| Thời lượng | `18:50` |
| Số đoạn đã xem | 10 / 10 |
| Vai trò trong công thức | Khối **25% Điện ảnh cổ điển** |

Quy ước: mục **Quan sát** là dữ liệu từ video. Mục **Áp dụng** là cách kênh mình dùng lại.
Mốc thời gian từng đoạn chưa được ghi lại trong dữ liệu nguồn.

## Quan sát

### Tạo hình nhân vật
Nhân vật 3D **có gương mặt biểu cảm**, mặc trang phục đúng thời kỳ. Cận cảnh đạo cụ kể chuyện:
- Radio cổ dưới bóng lá cây.
- Viên thuốc xyanua.
- Giày chạy.

### 2.5D tối giản
| Yếu tố | Chi tiết |
| --- | --- |
| Mặt bàn | Gỗ tối, đặt ảnh Polaroid |
| Con dấu | Dấu mộc Gestapo |
| Bản đồ | Tiệp Khắc cổ, chấm và mũi tên đỏ |
| Lưới số liệu | `503` chấm đỏ |
| Audio gốc | Bong bóng chữ máy đánh chữ phát sáng cho đoạn phát thanh tiếng Đức |

### Ánh sáng và chuyển cảnh
- Chiaroscuro đậm, rim light sắc nét, volumetric fog.
- Chuyển cảnh bằng thanh chắn ánh sáng (`light-slat wipe`).
- Zoom từ bản đồ đen trắng xuống đường phố Prague.

## Áp dụng

| Quan sát | Component / Rig trong repo |
| --- | --- |
| Bàn gỗ, Polaroid, dấu mộc | `PolaroidDeskScene` |
| Phụ đề phát thanh gốc | `PolaroidDeskScene.radioSubtitle` |
| Bản đồ cổ | `TacticalVectorMap` (`variant: "vintage"`) |
| `503` chấm đỏ | `UnitScaleGrid` (`unitValue: 1`, `symbol: "dot"`) |
| Chiaroscuro | `RIG_C_CHIAROSCURO` |
| Light-slat | `transition_in: "light_slat"` |
| Bản đồ xuống đường phố | `transition_in: "map_to_street"` |
| Gương mặt biểu cảm | `character_mode: "face_closeup"`, tối đa 2–3 shot mỗi tập |

Bài học chính: một đạo cụ quay cận (viên thuốc, đôi giày) kể được một bước ngoặt mà không cần dựng cả bối cảnh. Đây là cách rẻ nhất để có cảm giác điện ảnh trên máy 8GB VRAM.
