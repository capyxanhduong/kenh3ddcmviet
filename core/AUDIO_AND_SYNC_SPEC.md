# Audio & Sync Spec

## 1. 4 stem

| Stem | Đường dẫn (trong thư mục tập) | Bắt buộc | Gain trước mix | Duck |
| --- | --- | --- | --- | --- |
| VO | `02_audio/vo.wav` | Có | Chuẩn hóa về `-18 LUFS` | Là tín hiệu điều khiển |
| Ambience | `02_audio/stems/ambience.wav` | Không | `-6 dB` | Có |
| Foley/UI SFX | `02_audio/stems/sfx.wav` | Không, tự dựng từ cue nếu thiếu | theo từng cue | Không |
| Music Pulse/Drone | `02_audio/stems/music.wav` | Không | `-8 dB` | Có |

Định dạng làm việc: WAV 48kHz stereo.

## 2. SFX mặc định theo component

`offset` tính bằng giây từ đầu cảnh. Bảng này khớp `SFX_MAP` và `TRANSITION_SFX` trong `pipeline/whisper_to_sync.py`; sửa một nơi thì sửa cả hai.

| Cảnh | SFX 1 (offset, gain) | SFX 2 (offset, gain) |
| --- | --- | --- |
| `ChapterSplatterCard` | `paper_tear` 0.0, -10 dB | `paint_splat` 0.3, -12 dB |
| `PressHighlightCard` | `paper_slide` 0.0, -14 dB | `marker_stroke` 0.6, -12 dB |
| `TacticalVectorMap` | `map_whoosh` 0.0, -14 dB | `ping_marker` 0.8, -16 dB |
| `PhosphorCrtHud` | `crt_power_on` 0.0, -12 dB | `data_beeps` 0.5, -18 dB |
| `UnitScaleGrid` | `counter_ticks` 0.0, -18 dB | `sub_boom` 1.5, -8 dB |
| `LaserEvidenceBoard` | `photo_pin` 0.0, -12 dB | `laser_zap` 0.5, -16 dB |
| `DroneInfraredHud` | `radio_static` 0.0, -20 dB | `target_lock` 1.0, -12 dB |
| `PolaroidDeskScene` | `polaroid_drop` 0.0, -12 dB | `stamp_thud` 1.2, -8 dB |
| `ARCHIVAL` | `projector_click` 0.0, -16 dB | — |

| `transition_in` | SFX (gain) |
| --- | --- |
| `double_door` | `door_slam` -8 dB |
| `light_slat` | `slat_whoosh` -14 dB |
| `tv_zoom` | `tv_static_zoom` -14 dB |
| `studio_zoom` | `studio_whoosh` -14 dB |
| `map_to_street` | `dive_whoosh` -12 dB |

## 3. Quy trình Whisper

1. Thu giọng đọc theo `script.md`, **giữ nguyên khoảng lặng**, lưu `02_audio/vo.wav`.
2. Chạy:
   ```powershell
   python pipeline/whisper_to_sync.py episodes/<tập>
   ```
   Script gọi Whisper CLI với `--language vi --word_timestamps True` (tương đương `word_timestamps=True` trong Python API).
3. Script căn `vo_text` của từng cảnh với từ Whisper nghe được, ghi `02_audio/transcript_sync.json`.
4. Đọc phần cảnh báo: cảnh khớp dưới 60%, cảnh dài ngoài dải nhịp, tốc độ đọc.

Model mặc định `medium`, vừa với 8GB VRAM. Cài một lần: `pip install -U openai-whisper`.

## 4. `transcript_sync.json`

```json
{
  "schema_version": "1.0",
  "episode_id": "ep00_template",
  "audio_file": "02_audio/vo.wav",
  "language": "vi",
  "fps": 30,
  "duration_sec": 912.4,
  "words": [{"word": "Đêm", "start": 0.12, "end": 0.38, "startFrame": 4, "endFrame": 11, "probability": 0.97}],
  "scenes": [{"id": "s001", "type": "3D", "component": null, "start": 0.0, "end": 5.2, "startFrame": 0, "durationInFrames": 156, "match_ratio": 0.93}],
  "sfx_cues": [{"scene_id": "s002", "file": "paper_tear.wav", "time": 5.2, "frame": 156, "gain_db": -10, "event": "ChapterSplatterCard"}],
  "warnings": []
}
```

Các cảnh nối liền nhau, tổng `durationInFrames` bằng độ dài video.

## 5. Mix và master (FFmpeg)

### Sidechain ducking `-12 dB` đến `-18 dB`

```
sidechaincompress=threshold=0.02:ratio=8:attack=20:release=400
```

`threshold=0.02` là khoảng `-34 dBFS`. Với VO đã chuẩn hóa về `-18 LUFS`, mức vượt ngưỡng khoảng 16 dB, ratio 8 cho giảm khoảng `16 × 7/8 = 14 dB`. Muốn duck sâu hơn thì hạ `threshold`, nông hơn thì nâng.

### Loudness

`loudnorm` hai lượt, đích `I=-14 LUFS`, `TP=-1.5 dBTP`, `LRA=11`, sau đó `aresample=48000`. Lượt 1 đo, lượt 2 áp số đo. `pipeline/master_assemble.py` đo lại file cuối và báo lỗi nếu lệch quá 1 LU.
