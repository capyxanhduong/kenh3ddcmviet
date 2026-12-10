# Benchmark 2 — The Biggest Nuke in History

| Mục | Giá trị |
| --- | --- |
| Kênh | `@fern-tv` |
| Thời lượng | `20:55` |
| Số đoạn đã xem | 10 / 10 |
| Vai trò trong công thức | Thuộc khối **75% Hệ thống/Hiện đại** |

Quy ước: mục **Quan sát** là dữ liệu từ video. Mục **Áp dụng** là cách kênh mình dùng lại.
Mốc thời gian từng đoạn chưa được ghi lại trong dữ liệu nguồn.

## Quan sát

### Tạo hình nhân vật
**Mannequin trắng không mặt.** Phân biệt người chỉ bằng một dấu hiệu:

| Nhân vật | Dấu hiệu |
| --- | --- |
| Sakharov | Tóc / kính |
| Khrushchev | Vest / cà vạt đỏ |

### 2.5D CRT HUD
Nền `#050A06`, phosphor xanh lá `#39FF14` và vàng `#FFB000`.

| Màn hình | Nội dung |
| --- | --- |
| Biểu đồ sức nổ | `EXPLOSIVE FORCES` |
| Biểu đồ mây nấm | `HEIGHTS OF MUSHROOM CLOUDS` |
| Công thức | `[EXPLOSIVE POWER]^1/3 ∝ [BLAST RADIUS]` |
| Lưới thương vong | `† = 100 deaths`, zoom-out từ **6.600** lên **660.000** người chết |
| Quả cầu 3D | Sóng xung kích chạy **3 vòng** |
| Mô phỏng | Vụ nổ đặt lên bản đồ NYC |

### Ánh sáng
Đèn bàn vàng ấm `2700K–3200K` trong Kremlin đối lập ánh sáng xanh lạnh `6500K+`.

### Chuyển cảnh
- Cửa đôi màu xanh đóng ngang, che hangar.
- Zoom vào TV cổ để sang đoạn tài trợ (`AD`).

## Áp dụng

| Quan sát | Component / Rig trong repo |
| --- | --- |
| Biểu đồ, công thức, quả cầu, NYC | `PhosphorCrtHud` (`mode: "bars" \| "columns" \| "formula" \| "globe" \| "blast"`) |
| Lưới `†` | `UnitScaleGrid` (`unitValue: 100`) |
| Ấm vs lạnh | `RIG_B_WARM_COLD` |
| Cửa đôi | `transition_in: "double_door"` |
| Zoom TV | `transition_in: "tv_zoom"` |
| Phân biệt mannequin bằng phụ kiện | Bộ phụ kiện trong `blender_kit/characters/` |

Bài học chính: con số trừu tượng trở nên nặng khi người xem **nhìn thấy từng đơn vị**, rồi camera lùi ra và số đơn vị tăng 100 lần. Đặt cảnh này ngay trước một khoảng lặng.

Quy mô ví dụ: `6.600 / 100 = 66` ký hiệu, `660.000 / 100 = 6.600` ký hiệu. Vẽ bằng `<canvas>`, không tạo 6.600 node DOM.
