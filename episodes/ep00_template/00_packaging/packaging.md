# Packaging — ep00_template

> File mẫu. Nội dung bên dưới thuộc tập mẫu hư cấu "Kho hàng ven sông". Giữ nguyên cấu trúc, thay toàn bộ nội dung. Quy chuẩn: `.claude/skills/youtube-packaging/SKILL.md`.

## 1. Title (5 phương án, dưới 65 ký tự)

| # | Khuôn | Title | Số ký tự | Chọn |
| --- | --- | --- | --- | --- |
| 1 | Vì sao | Vì sao kho hàng ven sông đóng cửa chỉ sau một đêm? | 50 | ✔ |
| 2 | Người duy nhất | Người duy nhất biết ai đã ký lệnh đóng kho | 42 | |
| 3 | Quy mô | Một con số trong sổ tay làm cả thị trấn im lặng | 47 | |
| 4 | Nghịch lý | Càng nhiều người biết, càng không ai dám nói | 44 | |
| 5 | Bí ẩn | Cuốn sổ bị bỏ quên trong nhà kho niêm phong | 43 | |

Lý do chọn: phương án 1 nêu đúng câu hỏi trung tâm mà video trả lời.

## 2. Thumbnail Brief 3D (1280x720)

| Yếu tố | Mô tả |
| --- | --- |
| Chủ thể | Mannequin trắng đứng quay lưng trước cửa kho đóng kín, chiếm 50% khung, lệch trái |
| Chi tiết tương phản | Dải niêm phong đỏ `#D92B2B` chạy chéo trên cánh cửa |
| Chữ (tối đa 2–4 chữ) | AI KÝ LỆNH? |

- Phối màu: Chiaroscuro (`warm_investigation`): một nguồn sáng cứng từ trái, rim sáng quanh mannequin, nền đen.
- Góc dưới phải để trống.
- Kiểm tra ở rộng 160 px: [ ] chủ thể rõ  [ ] chữ đọc được

## 3. Mô tả (dán vào YouTube)

```text
Vì sao một kho hàng ven sông đóng cửa chỉ sau một đêm, và ai là người ký lệnh?
Phim tài liệu điều tra 3D về cuốn sổ ghi chép bị bỏ lại trong nhà kho.

Thị trấn Hòa Bình nằm giữa hai dãy núi. Mọi hồ sơ đều dẫn về một kho hàng ở ven sông,
nơi ba người ngồi quanh một chiếc bàn và không ai nhìn vào mắt ai. Video lần theo
từng trang sổ, từng dấu vết trên bản đồ để dựng lại những gì đã xảy ra.

(Đây là nội dung mẫu hư cấu.)

CÁC CHƯƠNG
00:00 Mở đầu
00:50 Chương 1: Thị trấn giữa hai dãy núi
04:00 Chương 2: Những người quanh bàn họp
07:30 Chương 3: Con số trong sổ tay
11:00 Chương 4: Câu hỏi còn lại

NGUỒN
- Bản đồ mẫu: thị trấn Hòa Bình
- Bản tin mẫu, 15/01/2026: https://example.org/ban-tin-mau/kho-hang-ven-song
- Ảnh mẫu: sổ ghi chép, kho hàng
- Ảnh mẫu: cửa kho hàng niêm phong

ÂM THANH
Hiệu ứng và nhạc nền: Pixabay (ghi tên tác giả theo sources.json).

#taiLieu #dieuTra #3D
```

Mốc chương ở trên là **ước tính**. Sau khi chạy `whisper_to_sync.py`, thay bằng mốc thật từ `02_audio/transcript_sync.json`.

## 4. Checklist trước khi đăng

- [ ] Đã chọn một title, dưới 65 ký tự.
- [ ] Thumbnail không quá 3 yếu tố, đọc được ở 160 px.
- [ ] Chapters bắt đầu `00:00` và khớp mốc thật của Chương 1–4.
- [ ] Danh sách nguồn khớp `01_script/sources.json`.
- [ ] Không còn nội dung mẫu.
