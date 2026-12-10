# Audio & Sync Spec

Đặc tả này khớp với `pipeline/whisper_to_sync.py`, `pipeline/archival_prep.py`, `pipeline/master_assemble.py` và `audio_kit/presets/ffmpeg_master.md`.

---

## 1. Bốn stem

| Stem | File trong tập | Bắt buộc | Nội dung | Xử lý |
| --- | --- | --- | --- | --- |
| `VO` | `02_audio/vo.wav` | Có | Giọng đọc tiếng Việt | High-pass `80 Hz`, chuẩn hóa về `-18 LUFS` tích hợp |
| `Ambience` | `02_audio/stems/ambience.wav` | Có | Phòng, phố, gió, máy móc | Gain `-6 dB`, bị duck khi có VO |
| `SFX` | `02_audio/stems/sfx.wav` | Có | Foley và UI SFX, đặt đúng frame | Dựng từ `sfx_cues` nếu không có file (mục 5) |
| `Music` | `02_audio/stems/music.wav` | Có | Pulse và drone | Gain `-8 dB`, hạ thêm `-7 dB` khi có VO |

Định dạng làm việc: WAV `48 kHz`, stereo, 24-bit.

Kiểm tra bắt buộc: `master_assemble.py` từ chối chạy nếu thiếu VO, Ambience hoặc Music. SFX được tự dựng từ cue nếu không có file.

### 1.1 Khoảng lặng trong giọng thu

| Vị trí | Khoảng lặng |
| --- | --- |
| Giữa hai câu cùng đoạn | `0.3–0.5 s` |
| Giữa hai shot khác loại | `0.5–1.0 s` |
| Chuyển chương | `1.5–3.0 s` |
| Trước con số lớn hoặc cú lật | `1.5–3.0 s` |

Khoảng lặng phải có trong file thu, không do pipeline tự chèn. Pipeline đo khoảng lặng thực và báo nếu không đủ.

---

## 2. SFX mặc định

### 2.1 Theo component

Offset tính bằng giây từ đầu shot. Gain là dB.

| Component | Cue 1 | Cue 2 |
| --- | --- | --- |
| `ChapterSplatterCard` | `sfx_paper_tear` · 0.0 · −10 | `sfx_paint_splat` · 0.3 · −12 |
| `PressHighlightCard` | `sfx_paper_rustle` · 0.0 · −14 | `sfx_marker_stroke` · 0.6 · −12 |
| `TacticalVectorMap` | `sfx_whoosh_soft` · 0.0 · −14 | `sfx_map_ping` · 0.8 · −16 |
| `PhosphorCrtHud` | `sfx_crt_hum` · 0.0 · −20 (file phải dài ít nhất bằng shot; pipeline không lặp file) | `sfx_digital_clicks` · 0.5 · −18 |
| `UnitScaleGrid` | `sfx_digital_clicks` · 0.0 · −18 | `sfx_low_thud` · 1.5 · −8 (lúc zoom-out xong) |
| `LaserEvidenceBoard` | `sfx_photo_pin` · 0.0 · −12 | `sfx_laser_zap` · 0.5 · −16 |
| `DroneInfraredHud` | `sfx_radio_static` · 0.0 · −20 | `sfx_target_lock` · 1.0 · −12 |
| `PolaroidDeskScene` | `sfx_photo_pin` · 0.0 · −12 | `sfx_heavy_stamp` · 1.2 · −8, kèm `sfx_low_thud` · 1.2 · −14 |

### 2.2 Theo loại shot và chuyển cảnh

| Trường hợp | Cue | Gain |
| --- | --- | --- |
| `ARCHIVAL` | `sfx_projector_click` · 0.0 | −16 |
| `transition_in: door_wipe` | `sfx_door_slam` · 0.0 | −8 |
| `transition_in: light_slat` | `sfx_whoosh_soft` · 0.0 | −14 |
| `transition_in: zoom_into_object` | `sfx_tv_static` · 0.0 | −14 |
| `transition_in: map_to_3d` | `sfx_whoosh_deep` · 0.0 | −12 |
| `ForeignQuoteBubble` style `typewriter` | `sfx_typewriter_key` · mỗi ký tự | −22 |

Chuyển cảnh che khung (`transition_out`, đặt ở cuối shot) cũng sinh cue tự động. Thông số: `core/CAMERA_AND_TRANSITION_BIBLE.md` mục 4.

| `transition_out` | Cue | Gain |
| --- | --- | --- |
| `BLACK_BEAT` | `sfx_low_thud` | −6 |
| `FOG_WIPE` | `sfx_whoosh_soft` | −8 |
| `FLASH_STING` | `sfx_projector_click` (bản đỏ: `sfx_whoosh_deep`) | −16 (bản đỏ −12) |

Shot 3D không có cue tự động. Tiếng trong cảnh 3D (bước chân, ly đặt xuống) do người dựng thêm vào mục `extra_sfx` của shot.

### 2.3 Tên file

`audio_kit/sfx/<tên>.mp3`, không có khoảng trắng, chữ thường, tiền tố `sfx_`. Danh mục đầy đủ, từ khóa tìm trên Pixabay và nơi dùng: `audio_kit/PIXABAY_SFX_MANIFEST.md`. Mỗi file dùng trong tập phải có entry `type: "sfx"` trong `sources.json`.

---

## 3. Whisper

### 3.1 Quy trình

1. Thu giọng theo `01_script/script.md`, giữ khoảng lặng ở mục 1.1. Lưu bản thô `02_audio/vo_raw.wav`, rồi làm sạch thành `02_audio/vo.wav`:
   ```powershell
   python pipeline/vo_prep.py episodes/<tập>
   ```
   Chuỗi xử lý: high-pass `80 Hz` → khử ồn nhẹ `afftdn` → nén `acompressor` → `loudnorm` hai lượt về `-16 LUFS`. Bước master sau đó vẫn tự đưa VO về `-18 LUFS` trước khi trộn.
2. Chạy:
   ```powershell
   python pipeline/whisper_to_sync.py --audio episodes/<tập>/02_audio/vo.wav --output episodes/<tập>/02_audio/transcript_sync.json --fps 30 --model medium --storyboard episodes/<tập>/01_script/storyboard.json
   ```
3. Script dùng `faster-whisper` nếu có, nếu không thì `openai-whisper`. Cả hai đều chạy với `word_timestamps=True`, ngôn ngữ `vi`.
4. Script căn `vo_cue` của từng shot với các từ Whisper nghe được, rồi ghi `transcript_sync.json`.

### 3.2 Model

| Model | VRAM | Ghi chú |
| --- | --- | --- |
| `medium` | khoảng 2 GB | Mặc định. Đủ cho tiếng Việt trên 8 GB VRAM |
| `large-v3` | khoảng 5 GB | Dùng khi `medium` sai dấu nhiều; chạy khi không render Blender |

Cài đặt một lần:

```powershell
pip install -U faster-whisper
```

### 3.3 Tốc độ đọc

Tốc độ được đo trên toàn tập, tính cả khoảng lặng, và báo ra ngoài nếu ngoài `135–145 từ/phút` (tính trên từ có lời).

---

## 4. `transcript_sync.json`

Cấu trúc đầy đủ:

```json
{
  "schema_version": "1.0",
  "episode_id": "ep00_template",
  "audio_file": "02_audio/vo.wav",
  "language": "vi",
  "fps": 30,
  "duration_sec": 912.4,
  "duration_frames": 27372,
  "model": "medium",
  "words_per_minute": 139.2,
  "segments": [
    {"id": 0, "start": 0.12, "end": 4.80, "text": "Hai giờ sáng, một người đàn ông ngồi một mình dưới ánh đèn đỏ."}
  ],
  "words": [
    {"text": "Hai", "start": 0.12, "end": 0.38, "startFrame": 4, "endFrame": 11, "probability": 0.97}
  ],
  "shots": [
    {
      "id": "s001",
      "type": "3D",
      "start": 0.0,
      "end": 5.9,
      "startFrame": 0,
      "durationInFrames": 177,
      "match_ratio": 0.93
    }
  ],
  "sfx_cues": [
    {"shot_id": "s003", "file": "sfx_paper_rustle.mp3", "time": 5.9, "frame": 177, "gain_db": -14, "event": "PressHighlightCard"}
  ],
  "warnings": []
}
```

Quy tắc:
- `startFrame = round(start × fps)`; `endFrame = round(end × fps)`.
- Các shot nối liền nhau: `shots[i].end == shots[i+1].start`. `durationInFrames` của tất cả shot cộng lại bằng `duration_frames`.
- `match_ratio` là tỷ lệ từ của `vo_cue` khớp với từ Whisper nghe được.
- Mọi cảnh báo nằm trong `warnings` và được in ra màn hình.

### 4.1 Cảnh báo

| Mã | Điều kiện | Cách xử lý |
| --- | --- | --- |
| `LOW_MATCH` | `match_ratio < 0.6` | Sửa `vo_cue` theo lời thật, hoặc thu lại đoạn đó |
| `OUT_OF_RANGE` | Độ dài shot ngoài dải của loại shot (3D 4–7s, 2.5D 3–6s, ARCHIVAL 2.5–5s) | Tách hoặc gộp shot |
| `SILENCE_SHORT` | Khoảng lặng đo được ngắn hơn 50% mục tiêu | Thu lại |
| `RATE` | Tốc độ đọc ngoài 135–145 từ/phút | Báo người dùng |

---

## 5. Dựng stem SFX từ cue

Nếu không có `sfx.wav`, `master_assemble.py` dựng stem từ `sfx_cues`:

1. Với mỗi cue, lấy file trong `audio_kit/sfx/`. Thiếu file thì bỏ qua và in cảnh báo.
2. Cắt đoạn im lặng ở đầu file (đo bằng `silencedetect`, ví dụ `sfx_low_thud` lặng 2.08 s), rồi đặt đúng `time` bằng `adelay`, chỉnh gain bằng `volume`.
3. Trộn bằng `amix`, cắt về thời lượng video.

---

## 6. Mix và master

### 6.1 Sơ đồ

```
VO ─────────────────────────────────────────────┐
  └─ highpass 80 Hz ─ sidechain key ───────┐    │
Ambience ─ volume −6 dB ─ duck ◄───────────┤    ├─ amix ─ loudnorm −14 LUFS ─ AAC 320k
Music    ─ volume −8 dB ─ duck −7 dB ◄─────┤    │
SFX ───────────────────────────────────────────┘
```

### 6.2 Sidechain ducking

Ambience:

```
sidechaincompress=threshold=0.02:ratio=8:attack=20:release=400
```

Mục tiêu: khi có VO, Ambience giảm `12–18 dB`. Đo thực tế trên tín hiệu test: giảm `16,9 dB`.

Music (nhạc nền hạ `-7 dB` khi có giọng đọc):

```
sidechaincompress=threshold=0.003:ratio=20:attack=20:release=400:mix=0.553
```

Đo thực tế trên tín hiệu test: giảm `6,8 dB`.

Ambience và Music dùng cùng khóa là VO đã qua high-pass.

### 6.3 Chuẩn hóa loudness

Hai lượt `loudnorm`:

1. Đo: `loudnorm=I=-14:TP=-1.0:LRA=11:print_format=json`.
2. Áp: `loudnorm=I=-14:TP=-1.0:LRA=11:linear=true:measured_I=…:measured_TP=…:measured_LRA=…:measured_thresh=…:offset=…`.

Đích:
- Integrated loudness: `-14 LUFS`
- True peak: `-1.0 dBTP`
- Loudness range: `11 LU`

Sau khi xuất, script đo lại file cuối. Sai quá `±1 LU` thì báo lỗi.

Lệnh đầy đủ nằm trong `audio_kit/presets/ffmpeg_master.md`.

---

## 7. Ghi chú cho ngoại ngữ

- Đoạn có lời ngoại ngữ gốc (ví dụ phát thanh tiếng Đức): VO tiếng Việt **nghỉ thật trong file thu**. Pipeline không tự tắt VO, nên người thu phải chừa khoảng lặng đúng bằng thời lượng `ForeignQuoteBubble`.
- Audio gốc được giữ trong `02_audio/foreign/<shot_id>.wav`, có entry trong `sources.json`. Pipeline không đọc thư mục này; người dựng ghép nó vào `extra_sfx` của shot nếu cần.
