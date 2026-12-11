---
name: script-architect
description: Use when writing or revising an episode script for kenh3ddcmviet (Vietnamese 3D investigative documentary, 12–18 minutes, "giờ cơm" pacing). Produces script.md, storyboard.json with a scene_type per shot (17 types from core/DIRECTOR_REASONING_PLAYBOOK.md) and the sources.json skeleton, following the 5-act structure, 75/25 style split and pattern-interrupt timing.
---

# Script Architect

## Khi nào kích hoạt

- Người dùng nhờ viết kịch bản mới, viết lại chương, hoặc chuyển một chủ đề và ghi chú nghiên cứu thành kịch bản.
- Cần sinh hoặc sửa `storyboard.json` của một tập.
- Cần kiểm tra nhịp, tỷ lệ 75/25, hoặc số từ của một kịch bản đã có.

Không kích hoạt cho việc dựng hình, căn giọng hay master. Các việc đó có skill riêng.

## File cần đọc trước

0. **`core/DIRECTOR_REASONING_PLAYBOOK.md`: bắt buộc, khóa cứng.** Bạn là Tầng 1: quyết định VẼ CÁI GÌ. Không đụng tới màu, đèn, ống kính (Tầng 2). Mở `research/ref_frames/master_bible/` để biết mỗi loại cảnh trông ra sao.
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

4. **Chia shot theo 17 loại cảnh.** Mỗi shot một ý. Với từng câu thoại, tra ma trận ở playbook mục 2 và ghi `scene_type`.
   - Khoảng `50%` shot 3D (`01`–`07`, `16`), `50%` shot 2.5D (`08`–`15`, `17`).
   - Không quá 3 shot liên tiếp cùng loại; không đoạn nào hơn 15 s lặp cùng loại cảnh.
   - Thời lượng theo cột "Nhịp thời lượng" của playbook. `LONG_CONTINUOUS_SWEEP` cần `10–18 s`.
   - Từ 4 nhân vật, địa điểm hoặc manh mối trở lên: gom vào một shot `17`. Cao trào hành động: `16`.
   - `transition_out` theo playbook mục 3.
   - `ARCHIVAL` vẫn dùng cho đoạn phim tư liệu thật (`2.5–6 s`). Mỗi 2–3 phút có một khoảng lặng (`vo_cue: ""`).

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

   Trường theo loại (ví dụ JSON ở trên là khung chung; các trường dưới đây là bắt buộc và thay cho `character_level`, `camera_motion`):
   - Mọi shot: `scene_type`.
   - `3D`: `scene_mode`, `look_preset` (đúng cặp trong `blender_kit/scene_types.py`), `camera_move`, `camera_path`, `assets` có `role`, thêm `freeze_pose_frame` cho `16`.
   - `2.5D`: `component` đúng với `scene_type` (`SCENE_TYPES_25D`), `skin`, `props` (`core/REMOTION_25D_SPEC.md` mục 8).
   - `ARCHIVAL`: `source_id` trỏ tới `src` có `archival_*`.
   - `top_right_badge`: `null`, `"Simplified visualization"` hoặc `"AD"`.

   **Liệt kê asset cần săn** cho mọi shot 3D (Topic-First, không giới hạn số lượng) ở cuối `script.md`: tên, loại `CC0` / `CC BY` / Mixamo, shot dùng. Cấm `CC BY-NC`.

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
- [ ] Mọi shot có `scene_type`; shot 3D có `camera_move` và `look_preset` hợp lệ, không lặp 2 cú máy liên tiếp.
- [ ] Đã trả lời đủ 4 câu hỏi ở playbook mục 4.
- [ ] Đã liệt kê asset cần săn; không cảnh nào dựa vào tường phẳng hay khối primitive.
- [ ] Không có `[CẦN NGUỒN]` nằm trong `vo_cue`.
- [ ] Cả hai file JSON qua `python -m json.tool`.
