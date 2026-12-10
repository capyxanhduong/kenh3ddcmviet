---
name: script-architect
description: Use when writing or revising an episode script for kenh3ddcmviet (Vietnamese 3D investigative documentary, 12–18 minutes, "giờ cơm" pacing). Produces script.md, storyboard.json with [3D]/[2.5D]/[ARCHIVAL] shots and the sources.json skeleton, following the 5-act structure, 75/25 style split and pattern-interrupt timing.
---

# Script Architect

## Khi nào kích hoạt

- Người dùng nhờ viết kịch bản mới, viết lại chương, hoặc chuyển một chủ đề và ghi chú nghiên cứu thành kịch bản.
- Cần sinh hoặc sửa `storyboard.json` của một tập.
- Cần kiểm tra nhịp, tỷ lệ 75/25, hoặc số từ của một kịch bản đã có.

Không kích hoạt cho việc dựng hình, căn giọng hay master. Các việc đó có skill riêng.

## File cần đọc trước

1. `core/STYLE_BIBLE.md`: tỷ lệ 75/25, giới hạn mannequin cấp 3, hai skin, nhịp giờ cơm.
2. `research/04_pacing_and_script_patterns.md`: cấu trúc 5 hồi, Hook, Pattern Interrupt, khoảng lặng.
3. `core/COMPLIANCE_AND_CITATIONS.md` mục 1: schema `sources.json`.
4. Khuôn mẫu: `episodes/ep00_template/01_script/`, đặc biệt `storyboard.json` để sao chép đúng trường.

## Quy trình thực hiện từng bước

1. **Nguồn trước, câu chữ sau.** Liệt kê mọi sự kiện, con số, trích dẫn cần dùng. Mỗi mục là một `src`: tạo entry trong `sources.json` với `license` thật. Không biết giấy phép thì ghi lại với người dùng và dừng mục đó; không ghi `TODO` rồi tiếp tục. Chưa có nguồn cho một con số: viết `[CẦN NGUỒN]` trong `script.md` và không đưa vào `vo_cue` cho đến khi có.

2. **Dàn ý theo 5 hồi.** Bảng số từ, tính cho tập 15 phút (~2.100 từ):

   | Hồi | `act` | Mốc | Số từ |
   | --- | --- | --- | --- |
   | Hook | `hook` | 0:00–0:50 | 100–120 |
   | Bối cảnh | `context` | 0:50–2:50 | 250–280 |
   | Chương | `chapter_1` … `chapter_4` | 2:50–11:20 | 1.150–1.200 |
   | Cao trào | `climax` | 11:20–13:50 | 330–360 |
   | Kết mở | `aftermath` | 13:50–15:00 | 150–180 |

   Mỗi chương kết bằng một câu hỏi hoặc mối nguy chưa giải quyết.

3. **Hook.** `0:00–0:50`, 10–15 shot, đổi góc mỗi 3–4 giây. Mở bằng một khoảnh khắc cụ thể, không mở bằng định nghĩa.

4. **Chia shot.** Mỗi shot là một ý. Chọn loại theo nhịp:

   | Tag | `type` | Thời lượng | Số từ (140 từ/phút) |
   | --- | --- | --- | --- |
   | `[3D]` | `3D` | 4–7 s | 9–16 |
   | `[2.5D]` | `2.5D` | 3–6 s | 7–14 |
   | `[ARCHIVAL]` | `ARCHIVAL` | 2.5–5 s (trần 6 s) | 6–12 |
   | khoảng lặng | `3D` hoặc `2.5D`, `vo_cue: ""` | 1.5–3 s | 0 |

   - Không quá 3 shot cùng loại liên tiếp.
   - Mỗi 2–3 phút có một khoảng lặng, đặt sau con số lớn hoặc trước cú lật.
   - Shot 2.5D chọn `component` trong 8 component của `core/REMOTION_25D_SPEC.md` mục 5 và `skin` (`investigation` hoặc `science_history`).
   - Shot 3D khai báo `look_preset`, `character_level`, `camera_motion` đúng dải trong `core/BLENDER_EEVEE_SPEC.md`.

5. **Ràng buộc tỷ lệ.**
   - Mannequin cấp 3 (`character_level: 3`): tối đa 3 shot mỗi tập. Chọn: Hook (nếu có), bước ngoặt, cao trào kết.
   - Tỷ lệ `warm_investigation` trên tổng thời lượng shot 3D: trong khoảng 22–28%.
   - Chuyển cảnh không phải `cut`: không quá một cái mỗi phút.

6. **Viết `script.md`.** Mỗi đoạn mở bằng `**[sXXX] TAG · thời lượng**`, rồi lời đọc. Lời đọc của shot có `vo_cue` phải **giống hệt** `vo_cue` trong storyboard. Dùng đúng tên nhân vật và tên địa danh giống nhau xuyên suốt.

7. **Sinh `storyboard.json`.** Cấu trúc:

   ```json
   {
     "schema_version": "1.0",
     "episode_id": "ep01_<tên>",
     "title": "…",
     "language": "vi",
     "fps": 30,
     "width": 1920,
     "height": 1080,
     "style_skin": "investigation",
     "shots": [
       {
         "id": "s001",
         "act": "hook",
         "type": "3D",
         "duration_sec": 5.5,
         "vo_cue": "…",
         "shot_description": "…",
         "look_preset": "warm_investigation",
         "character_level": 1,
         "mannequin_tone": "grey",
         "camera_motion": {"type": "dolly_in", "amount": 0.2, "lens_mm": 65, "fstop": 2.2},
         "transition_in": "cut",
         "top_right_badge": null,
         "source_id": null,
         "extra_sfx": []
       }
     ]
   }
   ```

   Trường theo loại:
   - `3D`: `look_preset`, `character_level` (1, 2, 3 hoặc `null`), `camera_motion`. Cấp 2 thêm `identity_marker` (`glasses`, `hair`, `tie`, `blur_strip`).
   - `2.5D`: `component`, `skin`, `props`.
   - `ARCHIVAL`: `source_id` trỏ tới `src` có `archival_*` trong `sources.json`.
   - `transition_in`: `cut`, `door_wipe`, `light_slat`, `zoom_into_object`, `map_to_3d`.
   - `top_right_badge`: `null`, `"Simplified visualization"` hoặc `"AD"`.

8. **Sinh `sources.json`.** Mỗi `source_id` trong storyboard phải có entry. Schema đầy đủ: `core/COMPLIANCE_AND_CITATIONS.md` mục 1. Với `archival_*`, điền `used_in`, `clip_in_sec`, `clip_duration_sec` (2.5–6.0). Với `needs_censor: true`, điền `censor_boxes` không rỗng.

9. **Kiểm tra máy.** Chạy:

   ```powershell
   python -m json.tool episodes/<tập>/01_script/storyboard.json
   python -m json.tool episodes/<tập>/01_script/sources.json
   ```

   Sau đó so `vo_cue` với `script.md` bằng cách đọc lại, vì chưa có script tự động cho việc này.

## Định dạng đầu ra

Trong `episodes/<tập>/01_script/`:

- `script.md`: tiêu đề, bảng thông số, năm hồi, mỗi shot một đoạn có mã.
- `storyboard.json`: đúng cấu trúc ở bước 7.
- `sources.json`: đúng schema ở `core/COMPLIANCE_AND_CITATIONS.md` mục 1.

Báo cho người dùng: tổng số từ, tổng số shot theo loại, tỷ lệ `warm_investigation` và số shot cấp 3, và danh sách `[CẦN NGUỒN]` còn lại.

## Checklist tự kiểm tra

- [ ] Tổng số từ trong khoảng 1.800–2.500 (hoặc đúng mục tiêu của tập ngắn hơn đã thống nhất).
- [ ] Hook từ `0:00` đến `0:50`, 10–15 shot, đổi góc mỗi 3–4 giây.
- [ ] Mỗi `vo_cue` khớp chính xác đoạn trong `script.md`.
- [ ] Mỗi `source_id` trong storyboard có entry trong `sources.json`, và không còn `license` là `TODO`, `UNKNOWN` hoặc rỗng.
- [ ] `character_level: 3` không quá 3 shot.
- [ ] Tỷ lệ `warm_investigation` trong khoảng 22–28% thời lượng shot 3D.
- [ ] Mỗi 2–3 phút có khoảng lặng; khoảng lặng là shot có `vo_cue: ""`.
- [ ] Mọi shot 3D có `camera_motion` và `look_preset` hợp lệ.
- [ ] Không có `[CẦN NGUỒN]` nằm trong `vo_cue`.
- [ ] Cả hai file JSON qua `python -m json.tool`.
