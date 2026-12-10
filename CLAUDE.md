# CLAUDE.md — quy tắc vận hành repo kenh3ddcmviet

Hệ thống sản xuất phim tài liệu điều tra 3D tiếng Việt, 12–18 phút mỗi tập.
Máy: i5-14400F, RTX 5060 Ti **8GB VRAM**, **16GB RAM**, Windows.

## Bắt buộc

1. **Đọc `core/STYLE_BIBLE.md` trước** mọi việc sản xuất.
2. **Chỉ load đúng skill của khâu đang làm** để tiết kiệm quota. Không đọc cả 5 skill, không đọc cả `research/` nếu việc không cần.
3. **Không render Cycles.** Chỉ Eevee. Máy 8GB VRAM.
4. **Mọi asset và tư liệu phải có entry trong `sources.json`** trước khi đưa vào cảnh. Thiếu giấy phép thì ghi `"license": "TODO"` và báo cho người dùng, không đoán.
5. Không hạ samples, độ phân giải hay fps để render nhanh hơn nếu chưa hỏi.
6. Không bịa số liệu, trích dẫn, ngày tháng. Chưa có nguồn thì đánh dấu `[CẦN NGUỒN]`.

## Chọn skill theo khâu

| Khâu | Skill | Chỉ cần đọc thêm |
| --- | --- | --- |
| Viết kịch bản, storyboard | `script-architect` | `research/04_pacing_and_script_patterns.md` |
| Dựng cảnh `[3D]` | `blender-shot-builder` | `core/BLENDER_EEVEE_SPEC.md` |
| Làm cảnh `[2.5D]`, overlay | `remotion-25d-composer` | `core/REMOTION_25D_SPEC.md` |
| Đồng bộ giọng, SFX | `audio-whisper-sync` | `core/AUDIO_AND_SYNC_SPEC.md` |
| Ghép bản master | `master-assembler` | `core/AUDIO_AND_SYNC_SPEC.md` mục 5 |

Làm việc với tư liệu thì đọc `core/COMPLIANCE_AND_CITATIONS.md`.

## Quy trình một tập

```powershell
Copy-Item -Recurse episodes/ep00_template episodes/ep01_ten_tap
```

Sau đó sửa `episode_id` trong 3 file JSON, rồi:

1. `01_script/`: `script.md`, `storyboard.json`, `sources.json`, `credits.json`
2. Thu giọng → `02_audio/vo.wav`
3. `python pipeline/whisper_to_sync.py episodes/ep01_ten_tap`
4. Render 3D → `03_blender/renders/<scene_id>/`
5. Render 2.5D → `04_remotion/<scene_id>.mp4`, overlay → `04_remotion/overlay.mov`
6. `python pipeline/archival_prep.py episodes/ep01_ten_tap`
7. `python pipeline/master_assemble.py episodes/ep01_ten_tap` → `05_master/`

## Quy ước

- Scene id: `s001`, `s002`… không đổi sau khi đã render.
- Đường dẫn trong JSON là tương đối so với thư mục tập.
- File media và đầu ra render không commit (đã có trong `.gitignore`).
