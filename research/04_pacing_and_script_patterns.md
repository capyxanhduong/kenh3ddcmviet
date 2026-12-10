# Nhịp dựng và khuôn kịch bản

## Khung tổng

| Thông số | Giá trị |
| --- | --- |
| Thời lượng | `12–18 phút` |
| Số từ | `1.800–2.500` |
| Tốc độ đọc | `135–145 từ/phút` |
| Bối cảnh xem | "Giờ cơm": người xem vừa ăn vừa nghe, không dán mắt liên tục |

"Từ" trong repo được đếm theo **cụm cách nhau bằng dấu cách** (mỗi tiếng tiếng Việt là một từ), trùng cách Whisper trả về. Sau tập đầu, so tốc độ thật do `pipeline/whisper_to_sync.py` in ra với dải trên và chỉnh nếu giọng đọc khác.

## Hook (45–60 giây đầu)

| Mốc | Việc phải làm |
| --- | --- |
| 0–10s | Một hình ảnh cụ thể đang diễn ra: một người, một nơi, một giờ |
| 10–30s | Con số hoặc nghịch lý khiến câu chuyện đáng xem |
| 30–45s | Câu hỏi trung tâm mà cả video sẽ trả lời |
| 45–60s | Thẻ tiêu đề / chương 1 |

Ở 140 từ/phút, hook dài khoảng `105–140 từ`.

## Pattern Interrupt: thời lượng mỗi cảnh

| Loại cảnh | Thời lượng | Số từ tương ứng (140 từ/phút) |
| --- | --- | --- |
| `[3D]` | `4–7s` | 9–16 |
| `[2.5D]` | `3–6s` | 7–14 |
| `[ARCHIVAL]` | `2.5–5s` | 6–12 |
| Khoảng lặng | `1.5–3s` | 0 |

Archival nhắm `2.5–5s`; giới hạn cứng về trích dùng là `6s` (xem `core/COMPLIANCE_AND_CITATIONS.md`).

Một video 15 phút với trung bình 5 giây mỗi cảnh cần khoảng **180 cảnh**.

## Khoảng lặng

Dùng `1.5–3s` không lời, chỉ còn ambience, tại:
1. Ngay sau một con số lớn (ví dụ lưới thương vong zoom-out xong).
2. Trước khi lộ gương mặt hoặc kết cục.
3. Giữa hai chương.

Khoảng lặng phải **có sẵn trong file thu giọng**. Pipeline lấy thời gian cảnh từ giọng đọc, không tự chèn thêm.

## Khuôn cấu trúc 15 phút

| Phần | Thời lượng | Nội dung |
| --- | --- | --- |
| Hook | 0:00–1:00 | Như bảng trên |
| Chương 1 | 1:00–4:00 | Hệ thống hoặc con người này hình thành ra sao |
| Chương 2 | 4:00–7:30 | Cơ chế vận hành (2.5D nhiều nhất: sơ đồ, bản đồ, số liệu) |
| Chương 3 | 7:30–11:30 | Leo thang |
| Chương 4 | 11:30–14:30 | Kết cục, nơi dùng shot cận mặt |
| Credits | 14:30–15:00 | Khung dọc bên trái |

## Quy tắc câu chữ

- Một câu một ý, tối đa khoảng 20 từ để một câu không kéo qua quá hai cảnh.
- Con số đọc ra phải xuất hiện trên màn hình cùng lúc.
- Mỗi chương kết bằng một câu hỏi hoặc một mối nguy chưa giải quyết.
- Người ăn cơm nhìn đi chỗ khác vẫn phải hiểu: hình bổ trợ lời, không thay lời.
