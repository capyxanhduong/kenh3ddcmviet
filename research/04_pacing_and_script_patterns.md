# Nhịp dựng và khuôn kịch bản

Tổng hợp từ ba benchmark, quy đổi cho kênh tiếng Việt xem **"giờ cơm"**: người xem vừa ăn vừa nghe, mắt không dán liên tục vào màn hình.

## 1. Khung tổng

| Thông số | Giá trị |
| --- | --- |
| Thời lượng | `12–18 phút` |
| Số từ | `1.800–2.500` |
| Nhịp đọc | `135–145 từ/phút` |
| Độ phân giải thời gian | 30 fps |

**Định nghĩa "từ":** một cụm cách nhau bằng dấu cách (mỗi tiếng tiếng Việt là một từ), trùng với cách đếm của script pipeline. Sau tập đầu, so nhịp thật của giọng đọc với dải trên.

Bảng quy đổi ở 140 từ/phút:

| Thời lượng | Số từ |
| --- | --- |
| 3 giây | 7 |
| 5 giây | 12 |
| 7 giây | 16 |
| 1 phút | 140 |
| 12 phút | 1.680 |
| 15 phút | 2.100 |
| 18 phút | 2.520 |

Số từ tính trên thời lượng **có lời**; khoảng lặng và đoạn trích ngoại ngữ nằm ngoài. Vì vậy 1.800–2.500 từ cho ra video 13–18 phút.

## 2. Cấu trúc 5 hồi

Mẫu cho tập 15 phút, khoảng 2.100 từ:

| Hồi | `act` trong storyboard | Mốc | Số từ mục tiêu | Nhiệm vụ |
| --- | --- | --- | --- | --- |
| 1. Hook | `hook` | 0:00–0:50 | 100–120 | Ném người xem vào khoảnh khắc căng nhất, đặt câu hỏi trung tâm |
| 2. Bối cảnh | `context` | 0:50–2:50 | 250–280 | Ai, ở đâu, khi nào, vì sao đáng quan tâm |
| 3. Chương | `chapter_1` … `chapter_4` | 2:50–11:20 | 1.150–1.200 | 3–4 chương, mỗi chương một bước leo thang |
| 4. Cao trào | `climax` | 11:20–13:50 | 330–360 | Sự kiện quyết định, nơi dùng shot cận mặt |
| 5. Hệ quả / Kết mở | `aftermath` | 13:50–15:00 | 150–180 | Điều gì thay đổi, câu hỏi nào còn bỏ ngỏ |

### 2.1 Hook `0:00–0:50`

Cắt **10–15 shot, đổi mỗi 3–4 giây**. Đây là ngoại lệ: shot 3D trong Hook được ngắn hơn dải 4–7 giây thông thường.

| Mốc | Nội dung | Hình |
| --- | --- | --- |
| 0:00–0:07 | Một khoảnh khắc cụ thể đang diễn ra: giờ, nơi, người | 2 shot 3D, có thể có cận mặt |
| 0:07–0:20 | Leo thang: điều gì sắp xảy ra | 3–4 shot xen 3D và archival |
| 0:20–0:35 | Con số hoặc nghịch lý | Báo chí, lưới số liệu |
| 0:35–0:45 | Câu hỏi trung tâm | 3D chậm lại |
| 0:45–0:50 | Thẻ tiêu đề, khoảng lặng ngắn | `ChapterSplatterCard` |

### 2.2 Bối cảnh
Chậm lại sau Hook. Đưa bản đồ vào sớm để người xem định vị. Giới thiệu tối đa 3 nhân vật, mỗi người một dấu hiệu nhận diện.

### 2.3 Chương (`Chapters 1–4`)
- Mỗi chương mở bằng `ChapterSplatterCard`.
- Cấu trúc trong chương: đặt vấn đề → cơ chế → bằng chứng → móc sang chương sau.
- Nếu tập có bộ khung đếm được (như `6 Strategies`), chiếu lại bảng đó mỗi khi sang mục mới.
- Số liệu và sơ đồ dồn vào chương giữa.

### 2.4 Cao trào
Shot dài hơn, ít chữ hơn, ánh sáng chuyển sang chiaroscuro. Gương mặt đã giấu được lộ ra ở đây.

### 2.5 Hệ quả / Kết mở
Nêu hậu quả đo được, rồi để lại một câu hỏi. Sau câu cuối là `EndCreditsPanel` trên hình vẫn chuyển động.

## 3. Pattern Interrupt

Mỗi shot đổi một thứ người xem nhận ra: loại hình, góc máy, bảng màu hoặc nguồn âm.

| Loại | Thời lượng | Số từ | Mạnh ở |
| --- | --- | --- | --- |
| `3D` | `4–7s` | 9–16 | Cảm xúc, không gian, con người |
| `2.5D` (Remotion) | `3–6s` | 7–14 | Thông tin, quan hệ, con số |
| `ARCHIVAL` | `2.5–5s` | 6–12 | Bằng chứng rằng chuyện có thật |

Quy tắc phối:
- Không quá 3 shot cùng loại liên tiếp.
- Sau một đoạn 2.5D dày thông tin, trả về một shot 3D chậm.
- Archival đặt ngay sau câu khẳng định gây nghi ngờ nhất.

Tập 15 phút, trung bình 5 giây một shot, cần khoảng **180 shot**.

## 4. Khoảng lặng chiến lược

**`1.5–3s`, cứ mỗi 2–3 phút một lần.** Tập 15 phút cần 5–7 khoảng lặng.

Đặt tại:
1. Sau một con số lớn.
2. Trước khi lộ gương mặt hoặc kết cục.
3. Chuyển chương.

Trong khoảng lặng, VO ngừng; ambience và drone vẫn chạy; camera vẫn di chuyển. Khoảng lặng phải **có sẵn trong file thu giọng**.

Với người ăn cơm, khoảng lặng là tín hiệu "ngẩng lên nhìn".

## 5. Viết câu cho người đang ăn

- Một câu một ý, tối đa khoảng 20 từ.
- Nhắc lại tên nhân vật thay vì dùng đại từ mơ hồ.
- Làm tròn số khi đọc, hiện số chính xác trên hình.
- Giải thích thuật ngữ ngay trong câu đầu tiên dùng nó.
- Cuối mỗi chương tóm một câu trước khi sang chương mới.
- Hình bổ trợ lời, không thay lời: tắt hình vẫn phải hiểu câu chuyện.

## 6. Dấu hiệu kịch bản có vấn đề

| Dấu hiệu | Sửa |
| --- | --- |
| Hook mở bằng lời chào hoặc định nghĩa | Mở bằng một khoảnh khắc |
| Một đoạn quá 40 từ không đổi hình được | Tách câu |
| Quá 3 phút không có khoảng lặng | Chèn sau con số gần nhất |
| Chương không kết bằng móc | Thêm câu hỏi chưa trả lời |
| Con số không có nguồn | Đánh dấu `[CẦN NGUỒN]`, không dùng đến khi có |
