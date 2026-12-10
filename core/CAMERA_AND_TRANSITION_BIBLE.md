# Camera & Transition Bible

Ngôn ngữ máy quay và chuyển cảnh của kênh. **Mọi con số dưới đây bị khóa.** Muốn đổi thì hỏi chủ kênh.

Code thực thi: `blender_kit/camera_rig.py` (máy quay 3D), `remotion_kit/src/overlays/TransitionOverlay.tsx` (chuyển cảnh), `pipeline/whisper_to_sync.py` (SFX chuyển cảnh trong bản master).

Khi file khác ghi khác về chuyển động camera hoặc chuyển cảnh, file này thắng.

---

## 1. Hai luật cứng

### 1.1 Chống lặp (`Anti-Repetition`)

**Tuyệt đối không để 2 shot 3D liên tiếp dùng cùng một `camera_move` hoặc cùng góc máy.** "Liên tiếp" là hai shot 3D kề nhau trong thứ tự các shot 3D, kể cả khi có shot 2.5D xen giữa. `build_shot.py` dừng và báo lỗi khi vi phạm.

### 1.2 Chống vọt lố (`Anti-Overshoot`)

Mọi keyframe vị trí, góc quay và DOF của camera bắt buộc:

```python
keyframe.interpolation = "BEZIER"
keyframe.handle_left_type = "AUTO_CLAMPED"
keyframe.handle_right_type = "AUTO_CLAMPED"
```

Cấm mọi spline vọt lố.

---

## 2. Sáu cú máy chuẩn (`camera_move`)

| # | `camera_move` | Chuyển động | Ống kính | Khẩu |
| --- | --- | --- | --- | --- |
| 1 | `SLOW_PUSH_IN` | Tiến thẳng vào chủ thể `0.05 m/s` (shot `5–6 s` đi `0.25–0.30 m`) | `55 mm` | `f/2.8` |
| 2 | `CREEPING_ORBIT` | Xoay quỹ đạo quanh chủ thể `5°/s`, tổng góc `15°–25°`, khoảng cách không đổi | `50–55 mm` | `f/2.8` |
| 3 | `RACK_FOCUS_REVEAL` | Đẩy cực nhẹ `0.03 m/s`; `focus_distance` chuyển mượt trong `1.2 s` từ vật tiền cảnh (giấy tờ, lọ thuốc) sang nhân vật hậu cảnh, hoặc ngược lại | `65 mm` | `f/2.0` |
| 4 | `LONG_CONTINUOUS_SWEEP` | Cú máy dài `10–18 s` (gộp 2–3 câu cùng bối cảnh), trượt qua `2–3` điểm quan trọng trên cùng một bàn hoặc phòng, `0.06–0.08 m/s`, `AUTO_CLAMPED` tại mỗi điểm dừng nhẹ | `50 mm` | `f/2.4` |
| 5 | `LOW_ANGLE_DREAD` | Máy thấp `Z = 0.65–0.85 m` hất lên `10°–15°`, đẩy chậm `0.04 m/s`. Dùng cho cảnh bất lực, bệnh viện, đe dọa | `65 mm` | `f/2.2` |
| 6 | `OVERHEAD_TILT_SHIFT` | Chỉ cho `diorama_maquette`: nghiêng `-38°` đến `-42°`, trượt ngang `0.06 m/s` hoặc xoay nhẹ `3°/s`; focus khóa đúng tâm điểm đỏ | `85 mm` | `f/1.2` |

## 3. Độ "thở" máy quay (`Micro-Drift`)

Chỉ áp cho `closeup_glb`. **Tắt ở `diorama_maquette`.**

F-Curve modifier `NOISE` trên vị trí `X` và `Z` của camera:

| Thông số | Giá trị |
| --- | --- |
| `scale` | `45.0` (frame ở 30 fps, khoảng `0.25 Hz`) |
| `strength` | `0.004` (`4 mm`) |
| `depth` | `1` |

---

## 4. Bốn chuyển cảnh (`transition_out`)

Khai ở shot **đứng trước** điểm cắt. Overlay nằm chồng lên điểm cắt.

| `transition_out` | Độ dài | Hình | SFX |
| --- | --- | --- | --- |
| `BLACK_BEAT` | `12 frame` (`0.40 s`) | Màu `#080C0E`: fade-in `3f` → giữ `6f` → fade-out `3f` | `audio_kit/sfx/sfx_low_thud.mp3`, `-6 dB` |
| `FOG_WIPE` | `14 frame` (`0.47 s`) | Làn khói tối `#0D171C → #1B2D36` lướt ngang, che kín khung ở frame `6–8`, opacity `0 → 0.98 → 0` | `audio_kit/sfx/sfx_whoosh_soft.mp3`, `-8 dB` |
| `FLASH_STING` | `4 frame` (`0.13 s`) | Lóe `#FFF6EB` (hoặc `#FF2A2A`), đỉnh opacity `0.85` tại frame `2` | `sfx_projector_click.mp3` (hoặc `sfx_whoosh_deep.mp3`) |
| `MATCH_MOTION` | `0 frame` | Cắt cứng, giữ cùng hướng chuyển động camera giữa shot trước và shot sau | Không |

`FLASH_STING` đỏ: thêm `"transition_out_variant": "red"` → màu `#FF2A2A`, SFX `sfx_whoosh_deep.mp3`. Mức âm lấy theo `AUDIO_AND_SYNC_SPEC.md` mục 2.2: `sfx_projector_click` `-16 dB`, `sfx_whoosh_deep` `-12 dB`.

Nhạc nền tự hạ `-7 dB` khi có giọng đọc (`AUDIO_AND_SYNC_SPEC.md` mục 6.2).

---

## 5. Khai báo trong `storyboard.json`

Shot không có `camera_move` chạy theo `camera_path.from → to` như cũ, vẫn áp luật chống vọt lố và micro-drift.

```json
{
  "id": "s025",
  "camera_move": "SLOW_PUSH_IN",
  "camera_path": {"from": [1.45, -2.8, 1.7], "focus": [0.0, 0.32, 0.74]},
  "transition_out": "BLACK_BEAT"
}
```

`camera_path.from` là vị trí máy lúc bắt đầu, `focus` là chủ thể (toạ độ hoặc tên asset). Quãng đường tính từ vận tốc khóa nhân thời lượng shot; `to` bị bỏ qua. Tham số riêng đặt trong `camera_params`:

| `camera_move` | `camera_params` |
| --- | --- |
| `SLOW_PUSH_IN` | không cần |
| `CREEPING_ORBIT` | `direction`: `1` hoặc `-1` (mặc định `1`); `lens_mm`: `50–55` |
| `RACK_FOCUS_REVEAL` | bắt buộc `rack_from`, `rack_to` (toạ độ hoặc tên asset); `rack_start_sec` (mặc định đặt đoạn chuyển nét ở giữa shot) |
| `LONG_CONTINUOUS_SWEEP` | bắt buộc `points`: 2–3 toạ độ hoặc tên asset; `speed`: `0.06–0.08` (mặc định `0.07`). Shot phải dài `10–18 s` |
| `LOW_ANGLE_DREAD` | `pitch_deg`: `10–15` (mặc định `12`). `Z` của `from` bị kẹp vào `0.65–0.85`. Chủ thể phải cao ngang hoặc hơn máy, nếu không sẽ lọt khỏi khung |
| `OVERHEAD_TILT_SHIFT` | `mode`: `slide` (mặc định) hoặc `orbit`; `pitch_deg`: `-38` đến `-42` (mặc định `-40`) |

Sa bàn dựng ở tỷ lệ nhỏ (`diorama.model_scale`) thì vận tốc trượt được nhân cùng tỷ lệ, để chuyển động trên màn hình không đổi.
