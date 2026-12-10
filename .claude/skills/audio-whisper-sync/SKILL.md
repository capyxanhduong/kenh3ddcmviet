---
name: audio-whisper-sync
description: Use when a Vietnamese voice-over has been recorded for a kenh3ddcmviet episode and scene timing, word-level timestamps or automatic SFX cues are needed — runs pipeline/whisper_to_sync.py to produce transcript_sync.json.
---

# Audio Whisper Sync

## Đọc trước
`core/AUDIO_AND_SYNC_SPEC.md`

## Cần có
- `episodes/<tập>/02_audio/vo.wav`
- `episodes/<tập>/01_script/storyboard.json`
- FFmpeg và Whisper CLI (`pip install -U openai-whisper`)

## Chạy

```powershell
python pipeline/whisper_to_sync.py episodes/<tập>
```

| Cờ | Dùng khi |
| --- | --- |
| `--model turbo` | Muốn đổi model (mặc định `medium`) |
| `--from-json <file>` | Đã có JSON của Whisper, không chạy lại |
| `--audio <file>` | File giọng ở chỗ khác |

## Đọc kết quả

| Cảnh báo | Cách xử lý |
| --- | --- |
| `khớp thấp` | Giọng đọc lệch `vo_text`. Sửa `vo_text` theo lời thật hoặc thu lại đoạn đó |
| `ngoài dải` | Cảnh quá dài thì tách đôi trong storyboard; quá ngắn thì gộp. Chạy lại |
| `khoảng lặng` | Giọng thu không đủ nghỉ. Thu lại hoặc bỏ cảnh lặng |
| `tốc độ đọc` | Ngoài 135–145 từ/phút. Báo người dùng |

## SFX tự động

Script gắn cue theo `component`, `type` và `transition_in`, theo bảng trong spec mục 2. File SFX đặt ở `audio_kit/sfx/<tên>.wav`; thiếu file nào thì bước master bỏ qua cue đó và in tên ra.

Muốn đổi map: sửa `SFX_MAP` trong script **và** bảng trong `core/AUDIO_AND_SYNC_SPEC.md`.

Mỗi file SFX dùng trong tập phải có entry `type: "sfx"` trong `sources.json`.
