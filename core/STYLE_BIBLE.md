# STYLE BIBLE — kenh3ddcmviet

Phim tài liệu điều tra 3D tiếng Việt, xem "giờ cơm". File này thắng mọi file khác khi có mâu thuẫn về phong cách.

## 1. Công thức chốt cứng: 75 / 25

| Tỷ lệ | Khối | Lấy từ | Gồm |
| --- | --- | --- | --- |
| **75%** | Hệ thống / Hiện đại | `El Mencho` + `Biggest Nuke` | Mannequin, collage hồ sơ, CRT HUD, bản đồ, số liệu, Rig A và B |
| **25%** | Điện ảnh cổ điển | `Heydrich` | Chiaroscuro, đạo cụ cận cảnh, bàn Polaroid, gương mặt, Rig C |

Tỷ lệ tính theo **thời lượng hình** của cả tập.

## 2. Nhân vật

| Chế độ (`character_mode`) | Hạn mức | Quy tắc |
| --- | --- | --- |
| `mannequin` | **85%** | Mannequin mô-đun, không mặt. Xám = lính, nạn nhân, đám đông. Trắng = nhân vật có tên. |
| `face_closeup` | **15%**, tập trung vào **2–3 shot đắt giá nhất mỗi tập** | Gương mặt biểu cảm cận cảnh. Không quá 3 shot. |

- Phân biệt mannequin bằng **một** dấu hiệu: tóc, kính, mũ, hoặc vest với cà vạt đỏ.
- Nhân vật trung tâm có thể bị làm mờ mắt cho tới cao trào.
- Không dựng gương mặt biểu cảm của nạn nhân có thật.

## 3. Hai skin 2.5D

Mỗi cảnh 2.5D thuộc đúng một skin.

### Skin 1: `dossier` (hồ sơ điều tra)
| Token | Giá trị |
| --- | --- |
| Nền | `#0B1418` |
| Nhấn đỏ | `#FF1E2D` |
| Nhấn xanh | `#0066FF` |
| Chất liệu | Giấy xé, vết sơn, báo nghiêng, Polaroid trên gỗ tối, dấu mộc |

Component: `ChapterSplatterCard`, `PressHighlightCard`, `TacticalVectorMap`, `LaserEvidenceBoard`, `PolaroidDeskScene`.

### Skin 2: `crt` (số liệu và quân sự)
| Token | Giá trị |
| --- | --- |
| Nền | `#050A06` |
| Phosphor xanh | `#39FF14` |
| Phosphor vàng | `#FFB000` |
| Chất liệu | Scanline, glow, chữ monospace |

Component: `PhosphorCrtHud`, `UnitScaleGrid`, `DroneInfraredHud`.

Mỗi màn hình CRT chỉ dùng **một** màu phosphor.

## 4. Nhịp xem giờ cơm

- Thời lượng `12–18 phút`, `1.800–2.500 từ`, đọc `135–145 từ/phút`.
- Hook `45–60s`.
- Đổi hình: 3D `4–7s`, 2.5D `3–6s`, Archival `2.5–5s`.
- Khoảng lặng `1.5–3s` sau con số lớn và trước cú lật.
- Người xem rời mắt khỏi màn hình vẫn hiểu được nhờ lời.

Chi tiết: `research/04_pacing_and_script_patterns.md`.

## 5. Hình ảnh 3D

- Micro-set `1–2m²`, không dựng toàn cảnh khi một góc bàn đủ kể.
- Camera luôn dolly hoặc orbit chậm, DOF `f/1.8–f/2.8`.
- Mỗi shot chọn một trong 3 rig ánh sáng.
- Chuyển cảnh bằng vật thể thật (cửa, thanh sáng, TV), không dùng wipe phẳng.

## 6. Dấu hiệu cố định trên màn hình

| Vị trí | Nội dung |
| --- | --- |
| Góc dưới trái | Trích nguồn nhỏ (`SourceCitation`) |
| Góc trên phải | `Simplified visualization` hoặc `AD` |
| Khung dọc bán trong suốt bên trái, cuối video | `EndCreditsPanel` |

## 7. Chất lượng render

Không hạ mẫu, độ phân giải hay fps để render nhanh hơn. Muốn đánh đổi chất lượng thì hỏi chủ kênh trước.
