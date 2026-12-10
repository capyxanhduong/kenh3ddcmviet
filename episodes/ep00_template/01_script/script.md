# Kịch bản — Tập mẫu: Kho hàng ven sông

| Mục | Giá trị |
| --- | --- |
| Episode ID | `ep00_template` |
| Mục tiêu độ dài | `12–18 phút` |
| Mục tiêu số từ | `1.800–2.500` |
| Nhịp đọc | `135–145 từ/phút` |
| Câu hỏi trung tâm | Ai đã ký lệnh đóng cửa kho hàng ven sông? |
| Gương mặt để dành | Người ra lệnh (shot `s010`, `character_level: 3`) |

> **Đây là khung sườn để sao chép.** Các câu mẫu bên dưới là nội dung hư cấu, dùng để chạy thử pipeline. Khi viết tập thật, thay toàn bộ nội dung nhưng giữ nguyên cấu trúc 5 hồi và số từ mục tiêu.
>
> Mỗi câu đọc phải khớp với `vo_cue` của shot tương ứng trong `storyboard.json`. Mã shot (`[s001]`…) đặt ở đầu mỗi đoạn để đối chiếu.

---

## Hồi 1 — Hook (0:00–0:50)

**Mục tiêu từ:** `100–120` từ cho tập đầy đủ. Mở bằng một khoảnh khắc cụ thể, không mở bằng lời chào hay định nghĩa.

Cắt `10–15` shot, đổi góc mỗi `3–4 s`.

**[s001] 3D · 5.5 s**
Hai giờ sáng, một người đàn ông ngồi một mình dưới ngọn đèn bàn.

**[s002] ARCHIVAL · 4.0 s**
Cuốn sổ này được tìm thấy trong một nhà kho bỏ hoang.

**[s003] 2.5D · 5.0 s**
Trang đầu tiên chỉ ghi đúng một con số.

**[s004] 3D · 2.0 s · khoảng lặng**
*(không lời)*

---

## Hồi 2 — Bối cảnh

**Mục tiêu từ:** `250–280` từ cho tập đầy đủ. Đưa không gian và bản đồ vào để người xem định vị. Giới thiệu tối đa 3 nhân vật, mỗi người một dấu hiệu nhận diện.

**[s005] 2.5D · 4.5 s**
Chương một. Thị trấn Hòa Bình nằm giữa hai dãy núi.

**[s006] 2.5D · 5.5 s**
Mọi hồ sơ đều dẫn về một kho hàng ở ven sông.

---

## Chương 1 — Ai ngồi quanh bàn họp

**Mục tiêu từ:** `400–450` từ cho tập đầy đủ. Cơ chế: ai có quyền, ai biết, ai im lặng.

**[s007] 3D · 6.0 s**
Ba người đàn ông ngồi quanh bàn họp, không ai nhìn vào mắt ai.

**[s008] 2.5D · 6.0 s**
Con số trên giấy trông nhỏ, cho đến khi ta đếm từng người.

**[s009] 3D · 2.0 s · khoảng lặng**
*(không lời)*

---

## Chương 2 — (để trống cho tập đầy đủ)

**Mục tiêu từ:** `400–450` từ. Chương này thường dành cho sơ đồ và số liệu (2.5D nhiều nhất).

*(Khung sườn: chưa có shot. Thêm shot mới vào `storyboard.json` theo đúng thứ tự, đặt `act: "chapter_2"`.)*

---

## Cao trào

**Mục tiêu từ:** `330–360` từ cho tập đầy đủ. Dùng shot cấp 3 (gương mặt không che). Không quá 3 shot cấp 3 trong cả tập.

**[s010] 3D · 6.0 s**
Và lần đầu tiên, chúng ta nhìn thấy gương mặt của người ra lệnh.

---

## Kết mở

**Mục tiêu từ:** `150–180` từ cho tập đầy đủ. Nêu hậu quả đo được, rồi để lại một câu hỏi. Sau câu cuối là `EndCreditsPanel`.

**[s011] ARCHIVAL · 4.0 s**
Sáu tháng sau, cửa kho hàng vẫn bị niêm phong.

**[s012] 2.5D · 4.0 s**
Câu hỏi còn lại: ai đã ký lệnh đó?

---

## Ghi chú cho người viết

- Mỗi con số và trích dẫn phải có `source_id` trong `sources.json`. Chưa có nguồn thì ghi `[CẦN NGUỒN]` và không dùng đến khi có.
- Mỗi chương kết bằng một câu hỏi hoặc mối nguy chưa giải quyết.
- Khoảng lặng `1.5–3 s` đặt sau con số lớn, trước cú lật, và giữa các chương. Khoảng lặng này phải có sẵn trong file thu giọng.
- Sau khi viết xong, chạy `python -m json.tool episodes/<tập>/01_script/storyboard.json` và so số từ với mục tiêu.
