# Manifest âm thanh Pixabay — 25 file

Danh sách âm thanh cần tải từ [Pixabay](https://pixabay.com/sound-effects/) (SFX, ambience) và [Pixabay Music](https://pixabay.com/music/) (nhạc). Đặt **đúng tên file** ở cột đầu: `pipeline/whisper_to_sync.py` sinh cue theo tên này, sai tên thì `master_assemble.py` bỏ qua cue và in cảnh báo.

## Cách tải

1. Gõ nguyên **từ khóa tiếng Anh** vào ô tìm kiếm Pixabay.
2. Nghe thử, chọn bản khớp cột "Cần nghe thế nào".
3. Tải MP3, đổi tên đúng như manifest, đặt vào đúng thư mục.
4. Ghi một entry vào `sources.json` của tập dùng file đó (mẫu ở cuối trang): URL trang của chính file đã tải, tác giả, ngày tải.
5. Đọc điều khoản giấy phép hiển thị trên trang của file tại thời điểm tải. Không dùng file có ghi chú hạn chế (ví dụ nhận diện Content ID) mà chưa kiểm tra.

File âm thanh bị `.gitignore` chặn (`*.mp3`), nên chỉ nằm trên máy, không lên GitHub. Hãy sao lưu thư mục `audio_kit/`.

## Nhóm 1 — `audio_kit/sfx/` (19 file)

| # | Tên file | Từ khóa Pixabay | Cần nghe thế nào | Dùng ở |
| --- | --- | --- | --- | --- |
| 1 | `sfx_paper_rustle.mp3` | `paper rustle` | Giấy báo sột soạt, ngắn, dưới 1 s | `PressHighlightCard` (tờ báo trượt vào) |
| 2 | `sfx_paper_tear.mp3` | `paper tear` | Một đường xé khô, dứt khoát | `ChapterSplatterCard` (giấy xé mở chương) |
| 3 | `sfx_marker_stroke.mp3` | `marker pen stroke` | Bút dạ quét một nét | `PressHighlightCard` (nét cọ đỏ) |
| 4 | `sfx_paint_splat.mp3` | `paint splat` | Vết ướt đập một lần, không kéo dài | `ChapterSplatterCard` (vết sơn nở) |
| 5 | `sfx_heavy_stamp.mp3` | `rubber stamp heavy` | Dấu mộc nện xuống gỗ, nặng | `PolaroidDeskScene` (đóng dấu) |
| 6 | `sfx_low_thud.mp3` | `deep low thud impact` | Một tiếng trầm, đuôi ngắn | `UnitScaleGrid` (zoom-out xong), `PolaroidDeskScene` (rung bàn) |
| 7 | `sfx_crt_hum.mp3` | `crt monitor hum` | Ù đèn hình đều, **dài ít nhất 7 s**, vì pipeline không lặp file | `PhosphorCrtHud` (nền suốt cảnh) |
| 8 | `sfx_digital_clicks.mp3` | `digital data clicks` | Chuỗi lách cách điện tử, 1–3 s | `PhosphorCrtHud` (số chạy), `UnitScaleGrid` (đếm) |
| 9 | `sfx_door_slam.mp3` | `heavy door slam` | Cửa gỗ nặng đóng, có vang phòng | Chuyển cảnh 3D `door_wipe` |
| 10 | `sfx_whoosh_soft.mp3` | `soft whoosh transition` | Lướt khí nhẹ, dưới 1 s | `TacticalVectorMap`, chuyển cảnh `light_slat` |
| 11 | `sfx_whoosh_deep.mp3` | `deep cinematic whoosh` | Lướt trầm, cảm giác lao xuống | Chuyển cảnh 3D `map_to_3d` |
| 12 | `sfx_map_ping.mp3` | `radar ping` | Một tiếng ping trong, ngắn | `TacticalVectorMap` (marker bật) |
| 13 | `sfx_photo_pin.mp3` | `push pin cork board` | Ghim cắm vào bảng, khô | `LaserEvidenceBoard` (ghim ảnh), `PolaroidDeskScene` (ảnh rơi) |
| 14 | `sfx_laser_zap.mp3` | `subtle laser zap` | Tia điện nhẹ, không giống game bắn súng | `LaserEvidenceBoard` (nối tia) |
| 15 | `sfx_radio_static.mp3` | `radio static military` | Nhiễu bộ đàm, **dài ít nhất 6 s** | `DroneInfraredHud` (nền) |
| 16 | `sfx_target_lock.mp3` | `target lock beep` | Hai bíp nhanh | `DroneInfraredHud` (khóa mục tiêu) |
| 17 | `sfx_tv_static.mp3` | `old tv static` | Nhiễu TV cổ, 1 s | Chuyển cảnh 3D `zoom_into_object` |
| 18 | `sfx_projector_click.mp3` | `film projector click` | Tiếng máy chiếu bấm khung | Mọi shot `ARCHIVAL` |
| 19 | `sfx_typewriter_key.mp3` | `typewriter single key` | Đúng một phím gõ | `ForeignQuoteBubble` kiểu `typewriter` (thêm qua `extra_sfx`) |

## Nhóm 2 — `audio_kit/ambience/` (3 file)

Chọn bản dài từ 1 phút trở lên, không có giọng người nghe rõ.

| # | Tên file | Từ khóa Pixabay | Cần nghe thế nào | Dùng ở |
| --- | --- | --- | --- | --- |
| 20 | `amb_dark_room.mp3` | `dark room tone ambience` | Tiếng phòng kín, trầm, đều | Cảnh 3D `warm_investigation`, `modern_teal` trong nhà |
| 21 | `amb_night_wind.mp3` | `night wind ambience` | Gió đêm, thỉnh thoảng côn trùng | Cảnh 3D ngoài trời, rừng núi, đường phố vắng |
| 22 | `amb_control_room.mp3` | `control room ambience` | Quạt máy, thiết bị, bộ đàm rất xa | Cảnh 3D `red_blue_tension` phòng điều khiển, `DroneInfraredHud` |

## Nhóm 3 — `audio_kit/music_stems/` (3 file)

Không chọn nhạc có lời. Chọn bản dài từ 2 phút trở lên.

| # | Tên file | Từ khóa Pixabay | Cần nghe thế nào | Dùng ở |
| --- | --- | --- | --- | --- |
| 23 | `mus_dark_pulse.mp3` | `dark pulse documentary` | Nhịp trầm đều, ít giai điệu | Hook và chương leo thang |
| 24 | `mus_tension_drone.mp3` | `tension drone` | Một lớp drone kéo dài, gần như không nhịp | Bối cảnh, chương nhiều số liệu |
| 25 | `mus_climax_build.mp3` | `suspense cinematic build` | Dồn dần, có đỉnh | Cao trào |

## Từ thư viện đến stem của tập

SFX được pipeline tự đặt đúng frame. Ambience và nhạc thì bạn ghép thành một file dài bằng tập, đặt tại `02_audio/stems/`. Lặp một file cho đủ độ dài (ví dụ 900 giây):

```powershell
ffmpeg -stream_loop -1 -i audio_kit/ambience/amb_dark_room.mp3 -t 900 -ar 48000 -ac 2 episodes/ep01/02_audio/stems/ambience.wav
```

```powershell
ffmpeg -stream_loop -1 -i audio_kit/music_stems/mus_dark_pulse.mp3 -t 900 -ar 48000 -ac 2 episodes/ep01/02_audio/stems/music.wav
```

## Mẫu entry trong `sources.json`

```json
{
  "id": "src010",
  "type": "sfx",
  "file": "../../audio_kit/sfx/sfx_paper_rustle.mp3",
  "source_label": "Pixabay: tên tác giả",
  "url": "https://pixabay.com/sound-effects/",
  "accessed": "2026-12-10",
  "license": "Pixabay Content License",
  "needs_censor": false,
  "censor_boxes": [],
  "top_right_badge": null,
  "sensitivity": "none",
  "notes": "Thay url bằng trang của đúng file đã tải."
}
```

Nhạc dùng `"type": "music"`, ambience dùng `"type": "audio"`.
