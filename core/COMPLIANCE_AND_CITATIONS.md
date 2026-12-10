# Nguồn, bản quyền và an toàn nội dung

**Mọi asset và tư liệu đều phải có entry trong `01_script/sources.json`**: báo chí, tài liệu, ảnh, video, audio, model 3D, texture, SFX, nhạc, font.

Đây là quy tắc biên tập của kênh, không phải tư vấn pháp lý.

---

## 1. Schema `sources.json`

Schema đầy đủ. Mọi trường bắt buộc trừ khi ghi "tùy chọn".

```json
{
  "schema_version": "1.0",
  "episode_id": "ep00_template",
  "sources": [
    {
      "id": "src001",
      "type": "archival_video",
      "file": "archival/raw/clip01.mp4",
      "source_label": "Kho lưu trữ [Tên], 1961",
      "url": "https://example.org/archive/clip01",
      "accessed": "2026-12-01",
      "license": "public-domain",
      "needs_censor": true,
      "censor_boxes": [
        {"x": 0.40, "y": 0.20, "w": 0.20, "h": 0.25, "start": 0.0, "end": 5.0}
      ],
      "top_right_badge": null,
      "used_in": ["s002"],
      "clip_in_sec": 12.4,
      "clip_duration_sec": 4.0,
      "sensitivity": "victim_identity",
      "notes": "Tùy chọn. Ghi chú nội bộ, không hiển thị."
    }
  ]
}
```

| Trường | Kiểu | Bắt buộc | Quy tắc |
| --- | --- | --- | --- |
| `id` | chuỗi | Có | `src` + 3 chữ số, duy nhất trong tập |
| `type` | chuỗi | Có | `archival_video`, `archival_photo`, `press`, `official_document`, `book`, `dataset`, `audio`, `3d_asset`, `texture`, `sfx`, `music`, `font` |
| `file` | chuỗi hoặc `null` | Có | Đường dẫn tương đối trong thư mục tập. `null` nếu chỉ dẫn trên web |
| `source_label` | chuỗi | Có | Nhãn hiển thị ở `SourceCitation`, tối đa `60` ký tự |
| `url` | chuỗi | Có nếu có bản online | |
| `accessed` | `YYYY-MM-DD` | Có | Ngày truy cập |
| `license` | chuỗi | Có | Không được là `TODO`, `UNKNOWN` hoặc rỗng. Pipeline từ chối |
| `needs_censor` | boolean | Có | `true` nếu có bạo lực, máu, người chưa đồng ý, trẻ em |
| `censor_boxes` | mảng | Có (có thể rỗng) | Bắt buộc không rỗng nếu `needs_censor: true` |
| `top_right_badge` | `null`, `"Simplified visualization"` hoặc `"AD"` | Có | Nhãn góc trên phải |
| `used_in` | mảng chuỗi | Với `archival_*` | Các `shot_id` dùng đoạn này |
| `clip_in_sec` | số | Với `archival_*` | Điểm bắt đầu cắt trong file gốc |
| `clip_duration_sec` | số | Với `archival_*` | Trong khoảng `2.5–6.0` |
| `sensitivity` | chuỗi | Có | `none`, `graphic_violence`, `victim_identity`, `minor`, `private_person` |
| `notes` | chuỗi | Không | Chỉ dùng nội bộ |

### 1.1 Mỗi `censor_boxes[]`

| Trường | Kiểu | Quy tắc |
| --- | --- | --- |
| `x`, `y`, `w`, `h` | số | Chuẩn hóa `0–1` theo khung 1920 x 1080. `x + w ≤ 1` và `y + h ≤ 1` |
| `start`, `end` | số | Giây, tính từ đầu clip đã cắt (không phải file gốc) |

---

## 2. Tư liệu archival

- **Độ dài:** `2.5–6.0 s`. Nhịp mục tiêu `2.5–5 s`; `6 s` là trần, không vượt.
- **Chỉ cắt đúng phần minh họa** cho câu đang đọc. Luôn có VO đi kèm.
- **Khung lệch tỷ lệ:** lót nền mờ (`boxblur`), không kéo méo.
- **Khớp màu và grain:** áp `noise` với `alls=8` để tư liệu hòa với `FilmGrainOverlay` (opacity `0.05`).
- **Chuẩn hóa:** `1920 x 1080`, `30 fps`, `yuv420p`, không có tiếng (`-an`).

Lệnh:

```powershell
python pipeline/archival_prep.py --sources episodes/<tập>/01_script/sources.json --input-dir episodes/<tập> --output-dir episodes/<tập>/archival/prepared
```

`--input-dir` là thư mục gốc để nối với trường `file` (ví dụ `archival/raw/clip01.mp4`), thường là thư mục tập. `--dry-run` kiểm tra toàn bộ mà không gọi FFmpeg.

Đầu ra: `archival/prepared/<source_id>.mp4`.

---

## 3. Che nội dung nhạy cảm

| `needs_censor` | `censor_boxes` | Kết quả |
| --- | --- | --- |
| `false` | rỗng | Không che |
| `false` | không rỗng | Vẫn che theo hộp (cho phép, nhưng ghi lý do trong `notes`) |
| `true` | không rỗng | Pixelate đúng các hộp, ô `32 px` |
| `true` | rỗng | **Từ chối** và báo lỗi `CENSOR_BOXES_EMPTY` |

Pipeline không tự nhận diện khuôn mặt, máu hay vũ khí. Người dựng khai hộp và **xem lại từng đoạn** trước khi xuất bản.

Pixelate dùng `pixelize` của FFmpeg trên vùng crop, rồi `overlay` đúng khoảng thời gian `start`–`end`.

---

## 4. Hiển thị trên màn hình

| Thành phần | Vị trí | Kích thước và độ mờ | Nội dung |
| --- | --- | --- | --- |
| `SourceCitation` | Dưới trái, cách mép `48 px` | Chữ `13 px` (trên khung 1920), opacity `0.75` | `source_label` |
| `TopRightBadge` | Trên phải, cách mép `48 px` | Chữ `13 px`, nền đen opacity `0.6` | `Simplified visualization` hoặc `AD` |
| `EndCreditsPanel` | Khung dọc bên trái, rộng `32%` | Nền đen opacity `0.6`, chữ trắng | 10 vai trò, mục 5 |

`SourceCitation` hiện suốt thời gian shot dùng nguồn đó. Một shot dùng nhiều nguồn thì hiện nguồn đầu tiên trong `source_ids`.

---

## 5. `EndCreditsPanel`

Cuối video, 40 frame cuối, khung dọc bán trong suốt bên trái. 10 vai trò, đúng thứ tự:

| # | Tiếng Anh | Tiếng Việt |
| --- | --- | --- |
| 1 | Editorial Supervision | Giám sát biên tập |
| 2 | Script | Kịch bản |
| 3 | Fact-Checking | Kiểm chứng |
| 4 | Voice-Over | Lời đọc |
| 5 | Art Direction | Chỉ đạo mỹ thuật |
| 6 | 3D Animation | Hoạt hình 3D |
| 7 | 2D Animation | Hoạt hình 2D |
| 8 | Sound Design | Thiết kế âm thanh |
| 9 | Sound Mix | Hòa âm |
| 10 | Production Coordination | Điều phối sản xuất |

Dữ liệu từ `01_script/credits.json`. Vai trò không dùng thì để `"names": []`, không xóa dòng.

---

## 6. Nội dung chưa được kết luận

- Cáo buộc chưa có phán quyết: nói rõ là cáo buộc, ghi ai cáo buộc, và nguồn.
- Số người chết, số tiền, số liệu: có `source_id` tương ứng trong `sources.json`.
- Bản dịch lời ngoại ngữ: phải có người biết ngôn ngữ đó xác nhận, hoặc nguồn đã công bố bản dịch.
- Người có thật không liên quan đến sự kiện: không dùng hình, không dùng tên.

---

## 7. Checklist trước khi xuất bản

- [ ] Mọi số liệu và trích dẫn trong `script.md` trỏ tới một `source_id`.
- [ ] Không còn `license` là `TODO`, `UNKNOWN` hoặc rỗng.
- [ ] Mọi nguồn `needs_censor: true` có ít nhất một hộp che, và đã xem lại từng hộp.
- [ ] Mọi clip archival có độ dài trong `2.5–6.0 s`.
- [ ] Mọi shot `Simplified visualization` có `top_right_badge` đúng.
- [ ] `credits.json` đủ 10 vai trò.
- [ ] `python pipeline/archival_prep.py --dry-run` không báo lỗi.
