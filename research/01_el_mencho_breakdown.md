# Benchmark 1 — Why El Mencho Was So Hard to Catch

| Mục | Giá trị |
| --- | --- |
| URL | https://www.youtube.com/watch?v=d61n1isTfeo |
| Kênh | `@fern-tv` |
| Thời lượng | `25:50` (1550 giây) |
| Lượt xem | `9,886,933` (số tại thời điểm thu thập) |
| Phạm vi đã xem | Đủ 13 đoạn, `part_000`–`part_012` |
| Vai trò trong công thức | Khối **75% Hệ thống/Hiện đại**, đại diện nhánh *điều tra tội phạm* |
| Skin 2.5D tương ứng | `investigation` |

**Cách đọc mốc thời gian:** `part_002 00:25` nghĩa là giây thứ 25 *bên trong* đoạn `part_002`, không phải mốc tuyệt đối của video.

Mỗi mục dưới đây tách hai phần: **Quan sát** (có trong video) và **Dựng lại** (cách repo này làm ra hiệu ứng tương đương).

---

## 1. Nhân vật 3D

### 1.1 Mannequin xám không mặt
**Quan sát.** Lính, thành viên cartel và nạn nhân đều là mannequin xám không có khuôn mặt.

**Dựng lại.** Mannequin cấp 1 (`character_level: 1`). Phân biệt vai bằng trang phục và đạo cụ (mũ, áo giáp, vũ khí, tư thế), không bằng gương mặt. Một mesh gốc dùng lại cho cả đám đông, tiết kiệm VRAM.

Tác dụng kể chuyện: người xem không bị phân tâm bởi hàng chục khuôn mặt, và nạn nhân có thật không bị gán một khuôn mặt tưởng tượng.

### 1.2 El Mencho với dải làm mờ mắt
**Quan sát.** El Mencho có tạo hình 3D riêng, khác hẳn mannequin, nhưng có **dải làm mờ chạy ngang mắt** (`part_002 00:25`).

**Dựng lại.** Mannequin cấp 2 có nhận diện riêng (tóc, ria, trang phục). Dải mờ là một mặt phẳng gắn con vào xương đầu, hoặc `CensorPixelMask` đặt ở tầng 2.5D. Giữ dải này trong mọi lần xuất hiện trước cao trào.

### 1.3 Cận mặt không che ở cảnh bị bắt / chết
**Quan sát.** Chỉ đến cảnh bị bắt/chết, video mới chuyển sang **cận mặt biểu cảm không che** (`part_011 01:38`–`01:46`), dài khoảng 8 giây.

**Dựng lại.** Đây là shot cấp 3 (`character_level: 3`). Cả video giấu mặt hơn 20 phút để 8 giây này có trọng lượng. Trong tập của kênh, tính nó vào hạn mức 2–3 shot cận mặt.

### 1.4 Ngoại lệ: nhân vật người tình
**Quan sát.** Nhân vật người tình **không bị làm mờ** (`part_010 01:54`).

**Ý nghĩa.** Việc làm mờ là lựa chọn kể chuyện dành riêng cho nhân vật trung tâm, không phải quy tắc áp cho mọi người có tên. Với kênh mình, quyết định che hay không che người có thật phải theo `core/COMPLIANCE_AND_CITATIONS.md`.

---

## 2. Đồ họa 2.5D Collage

Nền chủ đạo xanh đen `#0B1418`.

### 2.1 Thẻ mở chương
**Quan sát.** Mỗi chương (`Chapters 1–4`) mở bằng vết sơn và giấy xé.

**Dựng lại.** `ChapterSplatterCard` với `chapterNumber` từ 1 đến 4.

### 2.2 Huy hiệu `6 Strategies`
**Quan sát.** Danh sách 6 chiến lược trình bày bằng huy hiệu, kèm icon vector: `chess`, `skull`, `cash`, `flask`.

**Dựng lại.** `ChapterSplatterCard` với mảng `items`, mỗi mục một `icon`. Quay lại cùng bảng này mỗi khi sang chiến lược mới, chỉ đổi `activeIndex`, để người xem luôn biết mình đang ở đâu. Đây là thiết bị định vị rất hợp người xem giờ cơm.

### 2.3 Mạng lưới mugshot nối tia laser
**Quan sát.** Ảnh mugshot nối với nhau bằng tia laser đỏ và xanh phát sáng (`part_003 01:37`, `part_005 00:00`).

**Dựng lại.** `LaserEvidenceBoard`. Đỏ và xanh mang hai nghĩa khác nhau (ví dụ đỏ = thù địch, xanh = hợp tác); khai nghĩa này một lần trong tập và giữ nguyên.

### 2.4 Bản đồ địa hình Mexico
**Quan sát.** Bản đồ địa hình tối; vùng lãnh thổ phát sáng đỏ; có cung quỹ đạo thể hiện di chuyển; nhãn `Simplified visualization` ở góc trên phải.

**Dựng lại.** `TacticalVectorMap` với `regions` (vùng sáng đỏ), `arcs` (cung di chuyển), kèm `TopRightBadge`.

### 2.5 Thẻ báo chí nghiêng
**Quan sát.** Các thẻ `EL PAÍS`, `The New York Times`, thông cáo `DEA`, `WSJ` đặt nghiêng, nét cọ đỏ quét ngang từ khóa.

**Dựng lại.** `PressHighlightCard`. Chữ tiêu đề phải đúng nguyên văn bài thật và có entry trong `sources.json`.

---

## 3. 3D, ánh sáng, chuyển cảnh

### 3.1 Dải che mắt biến thành cửa sổ tư liệu
**Quan sát.** Dải che mắt của El Mencho mở rộng thành khung cửa sổ phát tư liệu (`part_004 01:14`).

**Dựng lại.** Trong Remotion: lấy tọa độ dải mờ trên render 3D, nội suy `clip-path` từ hình dải ra toàn khung trong khoảng 12–18 frame, bên trong phát clip archival. Chuyển cảnh này nối thẳng nhân vật giả lập với bằng chứng thật.

### 3.2 Zoom vào phòng thu → quảng cáo `Zocdoc`
**Quan sát.** Camera zoom vào diễn viên lồng tiếng đang bị cảm lạnh trong phòng thu 3D, rồi sang đoạn tài trợ `Zocdoc` gắn nhãn `AD` góc trên phải (`part_002 01:15`).

**Dựng lại.** `transition_in: "zoom_into_object"`, `top_right_badge: "AD"` trên mọi shot của đoạn tài trợ. Đoạn quảng cáo có lý do trong truyện (người kể bị ốm → cần bác sĩ), nên không giống bị cắt ngang.

### 3.3 Drone hồng ngoại → phòng điều khiển
**Quan sát.** Cảnh drone hồng ngoại `MQ-Reaper` kéo dài từ `part_010 01:57` đến `part_011 00:43`, sau đó chuyển sang phòng điều khiển đa màn hình của cảnh sát (`part_011 00:45`).

**Dựng lại.** `DroneInfraredHud` cho góc nhìn drone, sau đó một shot 3D micro-set phòng điều khiển, màn hình phát lại chính khung drone vừa thấy. Đoạn drone dài hơn một shot thường, nên chia thành nhiều shot đổi mức zoom, mỗi shot vẫn trong dải 3–6 giây.

### 3.4 Rim light Đỏ vs Xanh dương
**Quan sát.** Rim light tương phản đỏ và xanh dương (`part_005 00:08`, `part_011 01:01`).

**Dựng lại.** `RIG_B_RED_BLUE` (`#FF1E2D` vs `#0066FF`).

### 3.5 Cận cảnh DOF nông
**Quan sát.** Cận cảnh đôi tay cầm RPG với độ sâu trường ảnh nông.

**Dựng lại.** Ống 85mm, `f/1.8`, lấy nét vào bàn tay, hậu cảnh tan hẳn. Chỉ cần dựng tay, cẳng tay và đạo cụ.

### 3.6 Che bạo lực
**Quan sát.** Tư liệu bạo lực được che bằng pixelate hoặc blur (`part_004 00:45`, `part_007 01:56`, `part_008 00:23`).

**Dựng lại.** `needs_censor: true` và `censor_boxes[]` trong `sources.json`; `pipeline/archival_prep.py` áp filter khi chuẩn hóa clip.

---

## 4. Âm thanh

**Quan sát.** Lời tiếng Tây Ban Nha giữ audio gốc, kèm phụ đề sạch.

**Dựng lại.** `ForeignQuoteBubble`, VO tiếng Việt nghỉ trong suốt đoạn trích.

---

## 5. End Credits

**Quan sát.** Hộp dọc bán trong suốt bên trái (`part_012 01:42`–`01:47`), hình vẫn chạy phía sau. Có ghi `Adaptation` (bản Đức chuyển sang Anh) và `Studio Soma`.

**Dựng lại.** `EndCreditsPanel`. Nếu tập của kênh là bản chuyển thể từ nguồn khác ngôn ngữ, thêm dòng `Chuyển thể / Adaptation` và ghi đơn vị hợp tác.

---

## 6. Bản đồ sang component

| Quan sát | Mốc | Component / thiết lập |
| --- | --- | --- |
| Dải che mắt | `part_002 00:25` | Mannequin cấp 2 + `CensorPixelMask` |
| Quảng cáo qua phòng thu | `part_002 01:15` | `zoom_into_object` + `TopRightBadge: AD` |
| Lưới laser | `part_003 01:37`, `part_005 00:00` | `LaserEvidenceBoard` |
| Pixelate | `part_004 00:45`, `part_007 01:56`, `part_008 00:23` | `CensorPixelMask` |
| Dải mắt thành cửa sổ | `part_004 01:14` | Chuyển cảnh `clip-path` trong Remotion |
| Rim đỏ/xanh | `part_005 00:08`, `part_011 01:01` | `RIG_B_RED_BLUE` |
| Người tình không bị mờ | `part_010 01:54` | Không áp mask |
| Drone `MQ-Reaper` | `part_010 01:57` – `part_011 00:43` | `DroneInfraredHud` |
| Phòng điều khiển | `part_011 00:45` | Shot 3D micro-set |
| Cận mặt không che | `part_011 01:38`–`01:46` | Mannequin cấp 3 |
| End Credits | `part_012 01:42`–`01:47` | `EndCreditsPanel` |

## 7. Bài học đem về

1. **Giấu một gương mặt tạo ra câu hỏi treo.** Chọn trước gương mặt dành cho cao trào ngay từ khi viết kịch bản.
2. **Một bảng định vị lặp lại** (`6 Strategies`) giúp video 25 phút không bị lạc.
3. **Chuyển cảnh có nguyên nhân** (dải mắt mở ra tư liệu, giọng ốm dẫn sang quảng cáo bác sĩ) giữ người xem tốt hơn cắt thẳng.
4. **Bản đồ và mô phỏng luôn tự nhận là mô phỏng.**
