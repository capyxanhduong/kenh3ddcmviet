# Nguồn, bản quyền, an toàn nội dung

**Mọi asset và tư liệu đều phải có entry trong `01_script/sources.json`**: báo, tài liệu, ảnh, video, audio, model 3D, texture, SFX, nhạc, font.

Quy tắc ở đây là quy tắc biên tập của kênh, không phải tư vấn pháp lý. Cắt ngắn một đoạn tư liệu không tự động làm việc dùng nó trở nên hợp pháp.

## 1. Schema `sources.json`

| Trường | Bắt buộc | Mô tả |
| --- | --- | --- |
| `id` | Có | `src001`, duy nhất trong tập |
| `type` | Có | `press`, `official_document`, `book`, `dataset`, `archival_video`, `archival_photo`, `audio`, `3d_asset`, `texture`, `sfx`, `music`, `font` |
| `title` | Có | Tiêu đề nguyên văn |
| `publisher` | Có | Cơ quan phát hành hoặc tác giả |
| `date` | Không | Ngày phát hành `YYYY-MM-DD` |
| `url` | Có nếu có bản online | |
| `accessed` | Có | Ngày truy cập |
| `license` | Có | Ví dụ `public-domain`, `CC-BY-4.0`, `licensed`, `fair-use-quote`. Để `TODO` thì pipeline từ chối |
| `citation_short` | Có | Dòng hiện ở `SourceCitation` |
| `local_file` | Với tư liệu | Đường dẫn tương đối trong thư mục tập, ví dụ `archival/raw/x.mp4` |
| `sensitivity` | Có | `none`, `graphic_violence`, `victim_identity`, `minor` |
| `clips` | Với `archival_*` | Danh sách đoạn cắt, xem dưới |

Mỗi `clips[]`: `scene_id`, `in_sec`, `duration_sec`, `censor` (mảng `{x, y, w, h, start, end}`; tọa độ 0–1 theo khung 1920x1080, thời gian tính từ đầu đoạn cắt).

## 2. Tư liệu archival

- Mỗi đoạn dài `2.5–6s`. Nhắm `2.5–5s` theo nhịp dựng; `6s` là trần.
- Chỉ cắt đúng phần minh họa cho câu đang đọc, luôn có lời bình đi kèm.
- Khung lệch tỷ lệ được lót nền mờ, không kéo méo.
- **Khớp grain**: thêm nhiễu để tư liệu hòa với `FilmGrainOverlay` của cảnh dựng.

```powershell
python pipeline/archival_prep.py episodes/<tập>
```

Đầu ra: `archival/prepared/<scene_id>.mp4`.

## 3. Auto `CensorPixelMask`

| `sensitivity` | Có khai `censor` | Kết quả |
| --- | --- | --- |
| `none` | Không | Giữ nguyên |
| bất kỳ | Có | Pixelate đúng các vùng đã khai |
| khác `none` | Không | **Pixelate toàn khung** |

Pipeline không tự nhận diện khuôn mặt hay máu. Người dựng khai vùng che rồi **xem lại từng đoạn** trước khi xuất bản.

## 4. `SourceCitation`

- Góc dưới trái, chữ nhỏ, hiện suốt thời gian cảnh dùng nguồn đó.
- Nội dung lấy từ `citation_short`.
- Cảnh liệt kê nguồn qua `source_ids` trong storyboard.

## 5. Nhãn góc trên phải

- `Simplified visualization`: mọi bản đồ, mô phỏng, dựng lại sự kiện.
- `AD`: toàn bộ đoạn tài trợ.

## 6. `EndCreditsPanel`

Khung dọc bán trong suốt bên trái, cuối video, đúng thứ tự: `Script`, `Fact-Checking`, `Voice-Over`, `Art Direction`, `3D Animation`, `2D Animation`, `Sound Design`, `Sound Mix`. Dữ liệu từ `01_script/credits.json`.

## 7. Trước khi xuất bản

- [ ] Mỗi con số và trích dẫn trong `script.md` trỏ tới một `source_id`.
- [ ] Không còn `license: "TODO"`.
- [ ] Đã xem lại toàn bộ vùng che.
- [ ] Cáo buộc chưa được tòa kết luận được nói rõ là cáo buộc, kèm ai cáo buộc.
