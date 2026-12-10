---
name: audio-whisper-sync
description: Use when a Vietnamese voice-over has been recorded for a kenh3ddcmviet episode and shot timing, word-level timestamps, or automatic SFX cues are needed. Runs pipeline/whisper_to_sync.py (faster-whisper or openai-whisper, word_timestamps=True) to produce 02_audio/transcript_sync.json, reads its warnings, and maps SFX to each component and transition.
---

# Audio Whisper Sync

## Khi nào kích hoạt

- Đã có `02_audio/vo.wav` và cần căn thời gian từng shot.
- Cần `transcript_sync.json` cho Remotion (`startFrame`, `durationInFrames`) hoặc cho bước master.
- Cần danh sách SFX cue theo component và chuyển cảnh.
- Cần kiểm tra tốc độ đọc và khoảng lặng của giọng thu.

## File cần đọc trước

1. `core/AUDIO_AND_SYNC_SPEC.md`: bốn stem, bảng SFX, schema `transcript_sync.json`, mã cảnh báo.
2. `research/06_audio_sfx_catalog.md`: danh mục SFX và ambience theo bối cảnh.
3. `01_script/storyboard.json` của tập, để biết `vo_cue` và `transition_in`.

## Quy trình thực hiện từng bước

0. **Làm sạch giọng thô.** Từ `02_audio/vo_raw.wav` ra `02_audio/vo.wav` (high-pass 80 Hz, khử ồn, nén, -16 LUFS):

   ```powershell
   python pipeline/vo_prep.py episodes/<tập>
   ```

   Thêm `--force` nếu muốn ghi đè `vo.wav` đã có.

1. **Kiểm tra đầu vào.**
   - `02_audio/vo.wav`: WAV 48 kHz, mono hoặc stereo, giọng đọc tiếng Việt, khoảng lặng đã thu sẵn (`core/AUDIO_AND_SYNC_SPEC.md` mục 1.1).
   - `storyboard.json` có `fps: 30` và mọi `vo_cue` khớp `script.md`.
   - Có `ffmpeg` trong PATH (script dùng để đọc file giọng).

2. **Chạy căn chỉnh.** Lệnh một dòng, PowerShell:

   ```powershell
   python pipeline/whisper_to_sync.py --audio episodes/<tập>/02_audio/vo.wav --output episodes/<tập>/02_audio/transcript_sync.json --fps 30 --model medium --storyboard episodes/<tập>/01_script/storyboard.json
   ```

   - Backend: `faster-whisper` nếu đã cài, không thì `openai-whisper`. Nếu cả hai đều thiếu, script báo lệnh cài.
   - Model mặc định `medium`. `large-v3` cho chất lượng cao hơn, chạy khi không render Blender.
   - Trên máy này, nếu thư viện CUDA (cuBLAS) thiếu, script tự chuyển sang CPU và in lý do.
   - Có thể chạy lại không cần model bằng `--from-json <file>` nếu đã có JSON của Whisper.

3. **Đọc cảnh báo.** Script in mọi cảnh báo. Xử lý từng loại:

   | Mã | Ý nghĩa | Cách xử lý |
   | --- | --- | --- |
   | `LOW_MATCH` | Dưới 60% từ của `vo_cue` khớp với lời Whisper nghe được | Sửa `vo_cue` theo lời thật, hoặc thu lại đoạn đó |
   | `OUT_OF_RANGE` | Shot dài ngoài dải loại shot (3D 4–7 s, 2.5D 3–6 s, ARCHIVAL 2.5–5 s, khoảng lặng 1.5–3 s) | Tách hoặc gộp shot trong storyboard, rồi chạy lại |
   | `SILENCE_SHORT` | Khoảng lặng thu được ngắn hơn nửa mục tiêu | Thu lại đoạn đó với khoảng nghỉ đủ |
   | `RATE` | Tốc độ ngoài 135–145 từ/phút | Báo người dùng; không tự sửa kịch bản |

   Chạy lại sau mỗi lần sửa, cho đến khi không còn cảnh báo `LOW_MATCH`.

4. **Kiểm tra kết quả.**
   - Shot liền nhau: `shots[i].end == shots[i+1].start`.
   - Tổng `durationInFrames` bằng `duration_frames`.
   - `words` có đủ số từ của tất cả `vo_cue`.

5. **Gắn SFX.** Script đã sinh `sfx_cues` từ component, loại shot và `transition_in`. Với mỗi cue, file nằm ở `audio_kit/sfx/<tên>.mp3`. Mapping mặc định:

   | Sự kiện | SFX |
   | --- | --- |
   | `PressHighlightCard` | `sfx_paper_rustle` + `sfx_marker_stroke` |
   | `PolaroidDeskScene` | `sfx_heavy_stamp` + `sfx_low_thud` (rung khung) |
   | `PhosphorCrtHud` | `sfx_crt_hum` (nền, cần file dài ít nhất bằng shot) + `sfx_digital_clicks` |
   | `transition_in: door_wipe` | `sfx_door_slam` |

   Đầy đủ: `core/AUDIO_AND_SYNC_SPEC.md` mục 2. File SFX thiếu thì bước master bỏ qua cue đó và in tên ra; nên bổ sung trước khi master.

   Mỗi file SFX dùng trong tập phải có entry `type: "sfx"` trong `sources.json`.

6. **Shot có lời ngoại ngữ.** Với `ForeignQuoteBubble`, VO tiếng Việt phải đã nghỉ trong file thu. Kiểm tra đoạn đó không có lời Việt chồng lên.

## Định dạng đầu ra

`episodes/<tập>/02_audio/transcript_sync.json`, đúng schema trong `core/AUDIO_AND_SYNC_SPEC.md` mục 4:

- `segments[]`: `start`, `end`, `text`, `startFrame`, `endFrame`.
- `words[]`: `text`, `start`, `end`, `probability`, `startFrame`, `endFrame`.
- `shots[]`: `id`, `type`, `component`, `start`, `end`, `startFrame`, `durationInFrames`, `match_ratio`.
- `sfx_cues[]`: `shot_id`, `file`, `time`, `frame`, `gain_db`, `event`.
- `warnings[]`, `words_per_minute`, `duration_sec`, `duration_frames`.

## Checklist tự kiểm tra

- [ ] `vo.wav` có đủ khoảng lặng theo `core/AUDIO_AND_SYNC_SPEC.md` mục 1.1.
- [ ] Script chạy không lỗi, và đã đọc hết cảnh báo.
- [ ] Không còn `LOW_MATCH` chưa xử lý.
- [ ] Shot liền nhau, tổng frame khớp `duration_frames`.
- [ ] Mỗi file trong `sfx_cues` đã có trong `audio_kit/sfx/`, hoặc đã báo người dùng thiếu file nào.
- [ ] Mỗi file SFX dùng trong tập có entry trong `sources.json`.
- [ ] `transcript_sync.json` qua `python -m json.tool`.
