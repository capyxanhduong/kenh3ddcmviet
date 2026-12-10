---
name: youtube-packaging
description: Use when preparing the YouTube title, thumbnail brief, description, chapters or source list of a kenh3ddcmviet episode. Writes 00_packaging/packaging.md with 5 Vietnamese titles under 65 characters, a 3D thumbnail brief with at most 3 elements, an SEO description, chapters matching Chapters 1–4 and the cited sources.
---

# YouTube Packaging

## Khi nào kích hoạt

- Cần tiêu đề, thumbnail, mô tả, chapters cho một tập.
- Đã có `storyboard.json` (soạn trước title/thumbnail để kịch bản mở đầu đúng lời hứa), hoặc đã có `transcript_sync.json` (chốt mốc chapters).

Skill này chỉ soạn nội dung. **Không tự đăng video, không tự đổi gì trên YouTube.**

## File cần đọc trước

1. `core/STYLE_BIBLE.md`: màu, rig, mannequin.
2. `episodes/epXX/01_script/research_dossier.md` và `sources.json`: sự thật được phép hứa.
3. `episodes/epXX/01_script/storyboard.json` và, nếu có, `02_audio/transcript_sync.json`.
4. Khuôn: `episodes/ep00_template/00_packaging/packaging.md`.

## Quy trình thực hiện từng bước

### 1. Năm phương án Title

- Tiếng Việt, **dưới 65 ký tự** tính cả dấu cách.
- Cấu trúc kiểu `fern`: câu ngắn, đánh vào nghịch lý hoặc quy mô. Tham chiếu: "Why El Mencho Was So Hard to Catch", "The Biggest Nuke in History", "The Only Nazi Hitler Feared".

  | Khuôn | Ví dụ dạng |
  | --- | --- |
  | Vì sao + việc khó tin | Vì sao không ai bắt được <nhân vật>? |
  | So sánh nhất | Vụ <sự kiện> lớn nhất <phạm vi> |
  | Người duy nhất | Người duy nhất khiến <thế lực> phải sợ |
  | Quy mô cụ thể | <con số> <đơn vị> biến mất chỉ trong <thời gian> |
  | Nghịch lý | <chủ thể> càng <A> thì càng <B> |

- Mỗi phương án một khuôn khác nhau. Mọi con số và từ "nhất", "duy nhất" phải được dossier chứng minh.
- Đếm ký tự bằng máy, không đoán:

  ```powershell
  python -c "import sys,unicodedata; print(len(unicodedata.normalize('NFC', sys.argv[1])))" "Tiêu đề"
  ```

- Đánh dấu một phương án đề xuất, nói lý do trong một câu.

### 2. Thumbnail Brief 3D

- Tối đa **2–3 yếu tố**:
  1. **Một chủ thể**: mannequin hoặc vật thể, chiếm khoảng 40–60% khung.
  2. **Một chi tiết tương phản**: vật đỏ trên nền lạnh, cái bóng quá lớn, một điểm khoanh trên bản đồ.
  3. **Chữ (tùy chọn)**: tối đa **2–4 chữ** cỡ lớn, không lặp lại title.
- Phối màu chọn một: **Chiaroscuro** (`warm_investigation`, một nguồn sáng cứng, nền đen) hoặc **Đỏ/Xanh** (`red_blue_tension`, `#FF1E2D` và `#0066FF`).
- YouTube có nền trắng và nền gần đen: chủ thể phải có viền sáng (rim) để không chìm ở nền tối.
- Khung `1280x720`. Chừa góc dưới phải trống (YouTube đè thời lượng lên đó).
- Không dùng ảnh nạn nhân, máu, hay gương mặt người thật.
- Kiểm tra bằng cách thu ảnh về rộng 160 px: chủ thể và chữ vẫn nhận ra được.

### 3. Mô tả SEO tiếng Việt

- Hai dòng đầu chứa từ khóa chính và câu hỏi trung tâm (phần hiện trước nút "xem thêm").
- 2–3 đoạn ngắn tóm bối cảnh, không tiết lộ kết cục.
- Từ khóa viết tự nhiên trong câu. Tối đa 3 hashtag.
- Nếu có tài trợ: ghi rõ ở đầu mô tả.

### 4. YouTube Chapters

Khớp đúng `Chapters 1–4` của tập:

- Dòng đầu bắt buộc `00:00` (mở đầu). Ít nhất 3 mốc, mỗi đoạn dài từ 10 giây.
- Mốc của Chương N = thời điểm shot đầu tiên có `act: "chapter_N"`. Lấy `start` của shot đó trong `transcript_sync.json`.
- Tên chương trùng `title` trên `ChapterSplatterCard`.
- Chưa có `transcript_sync.json` thì ghi mốc là `ước tính` và cập nhật sau khi căn giọng.

Lệnh in mốc từ hai file:

```powershell
python -c "import json,sys; d=sys.argv[1]; sb=json.load(open(d+'/01_script/storyboard.json',encoding='utf-8')); sy=json.load(open(d+'/02_audio/transcript_sync.json',encoding='utf-8')); t={s['id']:s['start'] for s in sy['shots']}; seen=set(); [ (seen.add(s['act']), print('%02d:%02d' % divmod(int(t[s['id']]),60), s['act'])) for s in sb['shots'] if s['act'] not in seen ]" episodes/epXX
```

### 5. Nguồn cuối mô tả

Liệt kê mọi nguồn trong `sources.json` mà video thực sự dùng: `source_label` và `url`. Thêm dòng ghi công nhạc và âm thanh nếu giấy phép yêu cầu. Không liệt kê nguồn chưa dùng.

## Định dạng đầu ra

`episodes/epXX/00_packaging/packaging.md` theo đúng thứ tự mục của template: Title, Thumbnail Brief, Mô tả (khối văn bản dán thẳng vào YouTube, gồm Chapters và Nguồn), Checklist.

## Checklist tự kiểm tra

- [ ] Đủ 5 title, tất cả dưới 65 ký tự (đã đếm bằng lệnh).
- [ ] Không title hay thumbnail nào hứa điều dossier không chứng minh.
- [ ] Thumbnail không quá 3 yếu tố, chữ không quá 4 từ.
- [ ] Thumbnail dùng một trong hai phối màu quy định, đọc được ở 160 px.
- [ ] Chapters bắt đầu `00:00`, khớp Chương 1–4 và mốc thật.
- [ ] Mọi nguồn dùng trong video có trong danh sách cuối mô tả.
- [ ] Không còn nội dung mẫu của `ep00`.
