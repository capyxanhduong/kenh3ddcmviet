# Benchmark 1 — Why El Mencho Was So Hard to Catch

| Mục | Giá trị |
| --- | --- |
| Kênh | `@fern-tv` |
| Thời lượng | `25:50` |
| Số đoạn đã xem | 13 / 13 |
| Vai trò trong công thức | Thuộc khối **75% Hệ thống/Hiện đại** |

Quy ước: mục **Quan sát** là dữ liệu từ video. Mục **Áp dụng** là cách kênh mình dùng lại.
Mốc thời gian từng đoạn chưa được ghi lại trong dữ liệu nguồn.

## Quan sát

### Tạo hình nhân vật
- Lính và nạn nhân là **mannequin xám**.
- El Mencho bị **làm mờ mắt** trong suốt video.
- Biểu cảm cận mặt chỉ lộ ở **cảnh bị bắt / chết**: gương mặt được giữ lại làm phần thưởng cuối.

### 2.5D Collage
Nền xanh đen `#0B1418`.

| Yếu tố | Chi tiết |
| --- | --- |
| Thẻ chương | Giấy xé + vết sơn, `Chapters 1–4` |
| Danh sách chiến thuật | `6 Strategies`, mỗi mục một icon: `chess`, `skull`, `cash`, `flask` |
| Báo chí | Đặt nghiêng: `EL PAÍS`, `NYT`, `WSJ`, `DEA`; câu quan trọng tô bằng nét cọ đỏ |
| Bảng bằng chứng | Mugshot nối với nhau bằng tia laser đỏ / xanh |
| Bản đồ | Mexico tông tối, nhãn `Simplified visualization` góc trên phải |
| Drone | Màn hình hồng ngoại `MQ-Reaper` |
| Bạo lực | Che bằng pixelate |

### Ánh sáng
Tương phản mạnh giữa đỏ `#FF1E2D` và xanh dương `#0066FF`.

### Chuyển cảnh sang tài trợ
Zoom vào phòng thu âm, đoạn tài trợ gắn nhãn `AD` ở góc trên phải.

## Áp dụng

| Quan sát | Component / Rig trong repo |
| --- | --- |
| Thẻ chương giấy xé, 6 chiến thuật | `ChapterSplatterCard` |
| Báo nghiêng tô cọ đỏ | `PressHighlightCard` |
| Bản đồ tối | `TacticalVectorMap` (`variant: "modern-dark"`) |
| Mugshot nối laser | `LaserEvidenceBoard` |
| `MQ-Reaper` | `DroneInfraredHud` |
| Pixelate | `CensorPixelMask` |
| Đỏ vs xanh | `RIG_A_RED_BLUE` |
| Zoom phòng thu | `transition_in: "studio_zoom"` |

Bài học chính: giấu mặt nhân vật trung tâm tạo ra một câu hỏi treo kéo dài cả video. Khi viết kịch bản, chọn trước **một** gương mặt để dành cho cao trào.
