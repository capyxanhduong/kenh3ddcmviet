---
name: topic-researcher
description: Use when choosing a topic for a new kenh3ddcmviet episode or fact-checking one before scripting. Scores topic ideas for a Vietnamese "giờ cơm" 3D investigative documentary and builds research_dossier.md and sources.json from at least 3 reputable sources, with no invented figures or quotes.
---

# Topic Researcher

## Khi nào kích hoạt

- Người dùng hỏi nên làm tập về chủ đề gì, hoặc đưa vài ý tưởng để chọn.
- Đã chọn chủ đề và cần gom nguồn, kiểm chứng sự kiện.
- Kịch bản có chỗ `[CẦN NGUỒN]` cần giải quyết.

Phải xong skill này (dossier đạt checklist) **trước khi** viết kịch bản bằng `script-architect`.

## File cần đọc trước

1. `core/STYLE_BIBLE.md`: giọng kênh, thời lượng, hai skin 2.5D.
2. `core/COMPLIANCE_AND_CITATIONS.md` mục 1 và 6: schema `sources.json`, nội dung chưa được kết luận.

## Quy trình thực hiện từng bước

### Phần A — Chọn chủ đề

1. **Đề xuất 3–5 ứng viên**, mỗi ứng viên một câu hỏi trung tâm (ví dụ dạng "Làm sao X xảy ra khi Y?").

2. **Chấm ba tiêu chí bắt buộc.** Mỗi tiêu chí 0–2 điểm. Ứng viên có bất kỳ tiêu chí nào 0 điểm thì loại.

   | Tiêu chí | 0 | 1 | 2 |
   | --- | --- | --- | --- |
   | **Nghịch lý / bí ẩn lớn** | Chỉ là thông tin | Có điểm lạ nhưng giải thích được trong một câu | Một câu hỏi người đang ăn cơm muốn nghe câu trả lời |
   | **Dữ liệu thật cho 2.5D / bản đồ** | Không có số liệu, địa điểm | Có vài số | Có địa điểm, mốc thời gian, con số và quan hệ giữa người với người, đủ cho ít nhất 4 loại component |
   | **Cao trào rõ** | Diễn biến phẳng | Có bước ngoặt mờ | Một sự kiện quyết định, kể được trong một shot |

3. **Xét thêm rủi ro**: nhân vật còn sống chưa bị kết án, nạn nhân là trẻ em, sự kiện đang được điều tra, thiếu tư liệu dùng được. Nêu rõ cho người dùng.

4. **Trình bảng điểm và một đề xuất.** Người dùng chọn.

### Phần B — Fact-Checking (bắt buộc)

5. **Gom tối thiểu 3 nguồn uy tín, độc lập với nhau**, thuộc các loại:
   - Báo chí có tòa soạn chịu trách nhiệm.
   - Tài liệu chính thức: bản án, báo cáo cơ quan nhà nước hoặc tổ chức quốc tế, kho lưu trữ.
   - Phỏng vấn gốc hoặc lời kể trực tiếp được công bố.

   Hai bài báo chép cùng một hãng tin tính là **một** nguồn. Wikipedia, bài đăng mạng xã hội, video YouTube tổng hợp chỉ dùng để lần ra nguồn gốc, không tính vào 3 nguồn.

6. **Mở và đọc từng nguồn.** Chỉ ghi điều đã đọc được trên trang. Trang không mở được thì ghi là không mở được, không suy đoán nội dung từ tiêu đề.

7. **Lập bảng khẳng định.** Mỗi con số, ngày, tên, trích dẫn là một dòng, kèm `source_id`. Con số then chốt (số người chết, số tiền, mốc cao trào) cần **ít nhất 2 nguồn**. Các nguồn lệch nhau thì ghi cả hai con số và chọn cách nói trung thực (ví dụ "từ X đến Y").

8. **Cấm bịa.** Không tạo số liệu, trích dẫn, URL, tên tài liệu. Không dịch thoáng rồi đặt trong dấu ngoặc kép. Chưa xác minh được thì ghi trạng thái `CHƯA XÁC MINH` và không đưa vào kịch bản.

9. **Ghi file** (định dạng ở mục dưới). Tạo thư mục tập trước nếu chưa có:

   ```powershell
   python pipeline/new_episode.py ep01
   ```

   Nội dung mẫu trong `sources.json` của tập mới phải được thay toàn bộ.

## Định dạng đầu ra

### `episodes/epXX/01_script/research_dossier.md`

```markdown
# Hồ sơ nghiên cứu — <tên đề tài>

## Câu hỏi trung tâm
## Vì sao chọn (bảng điểm 3 tiêu chí)
## Dòng thời gian
| Ngày | Sự kiện | source_id |
## Nhân vật
| Tên | Vai trò | Tình trạng pháp lý | source_id |
## Địa điểm (cho bản đồ)
## Bảng khẳng định
| # | Khẳng định | source_id | Trạng thái (ĐÃ XÁC MINH / LỆCH NGUỒN / CHƯA XÁC MINH) |
## Cao trào đề xuất
## Tư liệu hình có thể dùng
## Câu hỏi còn bỏ ngỏ
## Rủi ro
```

### `episodes/epXX/01_script/sources.json`

Đúng schema ở `core/COMPLIANCE_AND_CITATIONS.md` mục 1:

```json
{
  "id": "src001",
  "type": "official_document",
  "file": null,
  "source_label": "<cơ quan>, <năm>",
  "url": "<URL đã mở được>",
  "accessed": "<YYYY-MM-DD>",
  "license": "reference-only",
  "needs_censor": false,
  "censor_boxes": [],
  "top_right_badge": null,
  "sensitivity": "none"
}
```

`reference-only` dùng cho nguồn chỉ trích dẫn thông tin, không chép hình hay tiếng của họ. Tư liệu đưa lên màn hình cần giấy phép thật của tư liệu đó; chưa rõ thì dừng và hỏi người dùng.

## Checklist tự kiểm tra

- [ ] Chủ đề đạt cả ba tiêu chí, không tiêu chí nào 0 điểm.
- [ ] Ít nhất 3 nguồn uy tín độc lập, đã mở và đọc.
- [ ] Mỗi khẳng định trong bảng có `source_id` tồn tại trong `sources.json`.
- [ ] Con số then chốt có ít nhất 2 nguồn, hoặc ghi rõ là lệch nguồn.
- [ ] Không có URL, trích dẫn hay số liệu nào do suy đoán.
- [ ] Người chưa bị kết án được ghi là bị cáo buộc, kèm ai cáo buộc.
- [ ] `python -m json.tool episodes/epXX/01_script/sources.json` không lỗi.
