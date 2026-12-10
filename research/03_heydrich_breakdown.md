# Benchmark 3 — The Only Nazi Hitler Feared

| Mục | Giá trị |
| --- | --- |
| URL | https://www.youtube.com/watch?v=VKXQnBlzqzs |
| Kênh | `@fern-tv` |
| Thời lượng | `18:50` (1131 giây) |
| Lượt xem | `12,792,656` (số tại thời điểm thu thập; cao nhất trong 3 video) |
| Phạm vi đã xem | Đủ 10 đoạn, `part_000`–`part_009` |
| Vai trò trong công thức | Khối **25% Điện ảnh cổ điển** |
| Skin 2.5D tương ứng | `science_history` (biến thể bàn gỗ, hồ sơ lịch sử) |

**Cách đọc mốc thời gian:** `part_006 00:53` là giây thứ 53 bên trong đoạn `part_006`.

Mỗi mục tách **Quan sát** (có trong video) và **Dựng lại** (cách repo làm tương đương).

---

## 1. Nhân vật và đạo cụ 3D

### 1.1 Gương mặt biểu cảm, trang phục thời kỳ
**Quan sát.** Nhân vật 3D có gương mặt biểu cảm chi tiết, mặc trang phục Đệ nhị Thế chiến. Nhịp kể chậm và căng (`part_000`–`part_008`).

**Dựng lại.** Đây là mannequin cấp 3, tốn công nhất. Kênh chỉ dành 2–3 shot mỗi tập cho cấp này. Phần còn lại giữ trang phục thời kỳ trên mannequin không mặt, vẫn có không khí lịch sử.

### 1.2 Radio cổ dưới bóng lá
**Quan sát.** Chiếc radio cổ dưới bóng lá cây loang lổ, DOF nông (`part_006 00:53`, `part_007 00:11`).

**Dựng lại.** Radio là vật thể hero. Bóng lá tạo bằng một mặt phẳng có alpha hình lá đặt giữa đèn key và radio (gobo), cho lá đung đưa rất nhẹ. Ống 85mm, `f/1.8`.

Radio xuất hiện hai lần quanh đoạn phát thanh: đạo cụ trở thành "người nói".

### 1.3 Đôi giày chạy trốn
**Quan sát.** Cận cảnh đôi giày đang chạy trốn, DOF nông.

**Dựng lại.** Chỉ cần mannequin từ đầu gối xuống và mặt đường. Camera dolly ngang tầm mặt đất. Rẻ hơn nhiều so với cảnh rượt đuổi toàn thân.

### 1.4 Viên thuốc xyanua
**Quan sát.** Cận cảnh viên thuốc xyanua, DOF nông.

**Dựng lại.** Macro 85mm, một nguồn sáng cứng. Một vật nhỏ chiếm cả khung báo cho người xem biết đây là điểm không thể quay lại.

---

## 2. Đồ họa 2.5D và tư liệu

### 2.1 Bàn gỗ và ảnh Polaroid
**Quan sát.** Mặt bàn gỗ tối giản, đặt ảnh Polaroid.

**Dựng lại.** `PolaroidDeskScene`. Mỗi ảnh rơi xuống đúng lúc VO gọi tên người trong ảnh.

### 2.2 Dấu mộc Gestapo
**Quan sát.** Dấu mộc Gestapo đập xuống.

**Dựng lại.** `PolaroidDeskScene.stamps`, kèm rung khung và SFX `sfx_heavy_stamp`. Chỉ dùng như tư liệu lịch sử trong ngữ cảnh kể chuyện, không biến biểu tượng thành trang trí.

### 2.3 Bản đồ Tiệp Khắc cổ
**Quan sát.** Bản đồ cổ với chấm đỏ và mũi tên di chuyển.

**Dựng lại.** `TacticalVectorMap` với `variant: "vintage"`.

### 2.4 Lưới 503 chấm đỏ
**Quan sát.** Lưới `503` chấm đỏ (`part_006 01:35`).

**Dựng lại.** `UnitScaleGrid` với `unitValue: 1`, `symbol: "dot"`, `toTotal: 503`. Mỗi chấm là một đơn vị, không gộp: người xem cảm được từng cá nhân.

---

## 3. Ánh sáng và chuyển cảnh

### 3.1 Chiaroscuro
**Quan sát.** Tương phản sáng tối đậm, rim light sắc nét, volumetric fog.

**Dựng lại.** `RIG_A_CHIAROSCURO`.

### 3.2 Light-slat wipe
**Quan sát.** Thanh chắn ánh sáng quét qua khung để chuyển cảnh (`part_000`–`part_005`).

**Dựng lại.** `transition_in: "light_slat"`. Một dải mesh tối đi ngang trước camera hoặc mask sáng quét trong 10–15 frame. SFX `sfx_whoosh_soft`.

### 3.3 Map-to-3D: từ bản đồ xuống Prague
**Quan sát.** Zoom từ bản đồ đen trắng nhìn từ trên không, xuống thẳng đường phố Prague 3D (`part_005`).

**Dựng lại.** `transition_in: "map_to_3d"`. Shot trước là `TacticalVectorMap` phóng vào một điểm; shot 3D sau bắt đầu từ camera nhìn thẳng xuống rồi hạ độ cao và ngẩng lên. Khớp tâm khung và hướng đường phố giữa hai shot.

---

## 4. Âm thanh

**Quan sát.** Phát thanh tiếng Đức gốc được giữ nguyên audio, kèm bong bóng chữ máy đánh chữ phát sáng. Đoạn này bắt đầu ở `part_006`; mốc kết thúc trong ghi chép gốc là `00:7`, không đọc được chính xác, cần xem lại video nếu cần con số.

**Dựng lại.** `ForeignQuoteBubble` với `style: "typewriter"`. Gõ chữ theo tốc độ giọng gốc.

---

## 5. End Credits

**Quan sát.** Hộp dọc bán trong suốt bên trái (`part_009 00:38`–`00:49`), gồm 10 vai trò:

| # | Vai trò | Tiếng Việt dùng trong kênh |
| --- | --- | --- |
| 1 | `Editorial Supervision` | Giám sát biên tập |
| 2 | `Script` | Kịch bản |
| 3 | `Fact-Checking` | Kiểm chứng |
| 4 | `Voice-Over` | Lời đọc |
| 5 | `Art Direction` | Chỉ đạo mỹ thuật |
| 6 | `3D Animation` | Hoạt hình 3D |
| 7 | `2D Animation` | Hoạt hình 2D |
| 8 | `Sound Design` | Thiết kế âm thanh |
| 9 | `Sound Mix` | Hòa âm |
| 10 | `Production Coordination` | Điều phối sản xuất |

**Dựng lại.** `EndCreditsPanel` đọc `credits.json`. Đây là bộ vai trò chuẩn của kênh.

---

## 6. Bản đồ sang component

| Quan sát | Mốc | Component / thiết lập |
| --- | --- | --- |
| Light-slat wipe | `part_000`–`part_005` | `light_slat` |
| Bản đồ xuống Prague | `part_005` | `map_to_3d` |
| Radio dưới bóng lá | `part_006 00:53`, `part_007 00:11` | Shot 3D `RIG_A_CHIAROSCURO` + gobo |
| Phát thanh tiếng Đức | `part_006` | `ForeignQuoteBubble` |
| 503 chấm đỏ | `part_006 01:35` | `UnitScaleGrid` |
| End Credits 10 vai trò | `part_009 00:38`–`00:49` | `EndCreditsPanel` |

## 7. Bài học đem về

1. **Đạo cụ cận cảnh kể được bước ngoặt** mà không cần dựng toàn cảnh. Đây là cách rẻ nhất để có cảm giác điện ảnh trên 8GB VRAM.
2. **Chậm là một công cụ.** Khối cổ điển cho phép shot gần chạm trần 7 giây.
3. **Bóng đổ làm thay phần chi tiết.** Vùng tối che được những chỗ chưa dựng.
4. **Âm thanh gốc là bằng chứng**, giữ nguyên thay vì đọc đè.
