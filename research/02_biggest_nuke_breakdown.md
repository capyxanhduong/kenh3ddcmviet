# Benchmark 2 — The Biggest Nuke in History

| Mục | Giá trị |
| --- | --- |
| URL | https://www.youtube.com/watch?v=pc8V5wxAXGk |
| Kênh | `@fern-tv` |
| Thời lượng | `20:55` (1255 giây) |
| Lượt xem | `11,304,124` (số tại thời điểm thu thập) |
| Phạm vi đã xem | Đủ 10 đoạn, `part_000`–`part_009` |
| Vai trò trong công thức | Khối **75% Hệ thống/Hiện đại**, đại diện nhánh *khoa học, quân sự, số liệu* |
| Skin 2.5D tương ứng | `science_history` (CRT phosphor) |

**Cách đọc mốc thời gian:** `part_003 01:15` là 1 phút 15 giây bên trong đoạn `part_003`.

Mỗi mục tách **Quan sát** (có trong video) và **Dựng lại** (cách repo làm tương đương).

---

## 1. Nhân vật 3D

### 1.1 Mannequin trắng không mặt
**Quan sát.** Mannequin trắng không mặt được dùng xuyên suốt từ `part_001` đến `part_009`.

**Dựng lại.** Mannequin cấp 1 và cấp 2 màu trắng. Video không có gương mặt nào được dựng và vẫn đạt `11,304,124` lượt xem. Đây là cơ sở để giữ tỷ lệ mannequin cấp 1–2 ở mức 85% trong `core/STYLE_BIBLE.md`.

### 1.2 Phân biệt nhân vật bằng đúng một dấu hiệu

| Nhân vật | Dấu hiệu duy nhất |
| --- | --- |
| `Sakharov` (nhà vật lý) | Tóc + kính |
| `Khrushchev` (lãnh đạo Liên Xô) | Vest + cà vạt đỏ |

**Dựng lại.** Mannequin cấp 2: cùng mesh thân, gắn thêm phụ kiện. Chọn dấu hiệu đọc được ở khung nhỏ (điện thoại): kính, cà vạt màu bão hòa, kiểu tóc có silhouette rõ. Giữ nguyên dấu hiệu suốt tập.

---

## 2. Đồ họa 2.5D CRT Phosphor

| Token | Màu |
| --- | --- |
| Nền | `#050A06` |
| Phosphor xanh lá | `#39FF14` |
| Phosphor vàng | `#FFB000` |

### 2.1 Biểu đồ `EXPLOSIVE FORCES`
**Quan sát.** Biểu đồ so sánh sức nổ trên màn hình phosphor.

**Dựng lại.** `PhosphorCrtHud` với `mode: "bars"`. Cột nhỏ mọc trước, cột Tsar Bomba mọc sau cùng và vượt khỏi khung, buộc camera lùi ra.

### 2.2 Biểu đồ `HEIGHTS OF MUSHROOM CLOUDS`
**Quan sát.** So sánh chiều cao các đám mây nấm.

**Dựng lại.** `PhosphorCrtHud` với `mode: "columns"`, kèm một mốc quen thuộc làm thước đo.

### 2.3 Công thức bán kính nổ
**Quan sát.** `[EXPLOSIVE POWER]^1/3 ∝ [BLAST RADIUS]`

**Dựng lại.** `PhosphorCrtHud` với `mode: "formula"`, gõ từng ký tự. Ý nghĩa cần đọc ra trong VO: sức nổ tăng 1000 lần thì bán kính chỉ tăng 10 lần, vì căn bậc ba của 1000 là 10.

### 2.4 Lưới `† = 100 deaths`
**Quan sát.** Lưới biểu tượng thập tự, mỗi ký hiệu là 100 người chết, zoom-out từ `6,600` lên `660,000` (`part_003 01:15`, `part_006 00:13`).

**Dựng lại.** `UnitScaleGrid` với `unitValue: 100`.

| Tổng số người | Số ký hiệu cần vẽ |
| --- | --- |
| 6.600 | 66 |
| 660.000 | 6.600 |

Vẽ bằng `<canvas>`. 6.600 node DOM sẽ làm render rất chậm.

Kỹ thuật này xuất hiện hai lần: người xem đã học cách đọc ký hiệu ở lần đầu, nên lần sau hiểu ngay quy mô.

---

## 3. 3D, ánh sáng, chuyển cảnh

### 3.1 Mô hình cắt lớp Tsar Bomba
**Quan sát.** Mô hình 3D `cutaway` của Tsar Bomba (`part_006 00:00`).

**Dựng lại.** Một vật thể đơn trên nền tối, cắt bằng Boolean hoặc tách sẵn thành các lớp. Camera orbit 3°–8°. Nhãn chỉ dẫn thêm ở tầng Remotion, không nướng chữ vào render.

### 3.2 Quả cầu và sóng xung kích 3 vòng
**Quan sát.** Trái Đất 3D với vòng sóng xung kích đỏ phát sáng chạy quanh địa cầu **3 vòng** (`part_008 00:34`).

**Dựng lại.** Torus phát sáng (emission) đổi bán kính theo vị trí trên mặt cầu, lặp 3 lần; hoặc `PhosphorCrtHud` với `mode: "globe"`, `shockwaveLaps: 3`. VO đọc số vòng đúng lúc vòng chạy.

### 3.3 Mô phỏng nổ Manhattan / NYC
**Quan sát.** Vụ nổ mô phỏng trên Manhattan, có mannequin chạy trốn (`part_006 00:57`, `part_008 01:20`).

**Dựng lại.** Đặt thảm họa lên một địa danh quen thuộc để người xem đo được bằng trực giác. Với khán giả Việt, cân nhắc thay bằng bản đồ Hà Nội hoặc TP.HCM, và luôn gắn `Simplified visualization`. Thành phố dựng bằng khối hộp low-poly dùng instance.

### 3.4 Physical 3D Wipe: cửa đôi Kremlin
**Quan sát.** Cửa đôi dán giấy tường xanh lá ở điện Kremlin đóng lại, che mất hangar tên lửa (`part_001 00:02`–`00:04`).

**Dựng lại.** `transition_in: "door_wipe"`. Hai cánh cửa là mesh thật nằm trước camera, đóng trong khoảng 2 giây; shot sau bắt đầu phía sau cửa. SFX `heavy_door_slam`.

### 3.5 Zoom vào TV cổ → quảng cáo `odoo`
**Quan sát.** Camera zoom vào TV cổ 3D, đi vào sân khấu voxel tím của `odoo`, gắn nhãn `AD` (`part_002 01:24`).

**Dựng lại.** `transition_in: "zoom_into_object"`, `top_right_badge: "AD"`. Đoạn tài trợ đổi hẳn bảng màu (tím) để người xem biết đã rời câu chuyện.

### 3.6 Ánh sáng ấm đối lạnh
**Quan sát.** Đèn bàn vàng ấm trong điện Kremlin (`part_003`) đối lập ánh sáng xanh lạnh của phòng thí nghiệm và bản đồ.

**Dựng lại.** `RIG_C_COLD_WAR`: đèn bàn `2700K–3200K`, ánh lạnh `6500K+`. Ấm = nơi quyền lực ra quyết định. Lạnh = nơi hậu quả được tính toán.

---

## 4. Âm thanh

**Quan sát.** Giọng Nga gốc của Khrushchev (`part_003`–`part_004`) được giữ lại, kèm phụ đề.

**Dựng lại.** `ForeignQuoteBubble`. Nguồn audio phải có entry trong `sources.json`.

---

## 5. Bản đồ sang component

| Quan sát | Mốc | Component / thiết lập |
| --- | --- | --- |
| Cửa đôi đóng | `part_001 00:02`–`00:04` | `door_wipe` |
| Quảng cáo qua TV | `part_002 01:24` | `zoom_into_object` + `AD` |
| Đèn bàn Kremlin | `part_003` | `RIG_C_COLD_WAR` |
| Lưới thập tự | `part_003 01:15`, `part_006 00:13` | `UnitScaleGrid` |
| Giọng Nga | `part_003`–`part_004` | `ForeignQuoteBubble` |
| Cutaway | `part_006 00:00` | Shot 3D vật thể đơn |
| Nổ NYC | `part_006 00:57`, `part_008 01:20` | Shot 3D thành phố / `PhosphorCrtHud: blast` |
| Sóng xung kích | `part_008 00:34` | `PhosphorCrtHud: globe` |

## 6. Bài học đem về

1. **Số lớn phải nhìn thấy được.** Cho người xem đếm 66 ký hiệu trước, rồi nhân lên 100 lần.
2. **Công thức vẫn giữ được người xem** nếu VO dịch nó thành một câu đời thường.
3. **Một phụ kiện đủ định danh một người.**
4. **Khoảng lặng sau con số.** Đặt `1.5–3s` im lặng ngay sau khi lưới zoom-out xong (đề xuất của repo).
