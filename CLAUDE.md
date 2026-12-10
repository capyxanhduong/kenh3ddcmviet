# CLAUDE.md — luật vận hành repo kenh3ddcmviet

Hệ thống sản xuất phim tài liệu điều tra 3D tiếng Việt, 12–18 phút mỗi tập, xem "giờ cơm".
Máy: Intel i5-14400F, RTX 5060 Ti **8 GB VRAM**, **16 GB RAM**, Windows 11.
Stack: Blender 5.3 (Eevee), Remotion (2.5D), Whisper (word timestamps), FFmpeg (mix và master).

Các luật dưới đây là bắt buộc. Nếu yêu cầu của người dùng mâu thuẫn với luật, hỏi lại trước khi làm.

---

## 1. Đọc trước khi làm

1. **Luôn đọc `core/STYLE_BIBLE.md` trước** mọi việc sản xuất (kịch bản, dựng cảnh, đồ họa, âm thanh, master).
2. Đọc thêm đúng file spec của khâu đang làm. Bảng ở mục 3.
3. **Trước khi sinh hoặc sửa bất kỳ code Blender hay Remotion nào, bắt buộc đọc `core/ERROR_PREVENTION_MATRIX.md`.** Thông số trong file đó bị khóa.
4. Không đọc toàn bộ `research/` nếu không cần. Các file research là tham chiếu, không phải đầu vào của pipeline.
5. **Trước khi chỉnh look, dựng cảnh 3D, vẽ bản đồ hoặc chia storyboard: bắt buộc mở xem `research/ref_frames/`** (mục 9).

## 2. Tiết kiệm quota: chỉ load một skill

Mỗi lần chỉ load **đúng một** skill trong `.claude/skills/` ứng với khâu đang làm. Không load nhiều skill cùng lúc. Khi chuyển khâu, load skill mới; không cần giữ skill cũ trong ngữ cảnh.

| Khâu | Skill |
| --- | --- |
| Chọn chủ đề, kiểm chứng sự kiện | `topic-researcher` |
| Viết kịch bản, storyboard, sources | `script-architect` |
| Dựng shot 3D | `blender-shot-builder` |
| Dựng shot 2.5D và overlay | `remotion-25d-composer` |
| Căn giọng, SFX cue | `audio-whisper-sync` |
| Chuẩn hóa tư liệu, ghép master | `master-assembler` |
| Title, thumbnail, mô tả, chapters | `youtube-packaging` |

## 3. Spec theo khâu

| Khâu | File spec |
| --- | --- |
| Phong cách, tỷ lệ 75/25, nhân vật | `core/STYLE_BIBLE.md` |
| Thông số khóa chống lỗi, Smoke Test | `core/ERROR_PREVENTION_MATRIX.md` |
| Blender, Eevee, look preset, camera | `core/BLENDER_EEVEE_SPEC.md` |
| Cú máy, chuyển cảnh (thông số khóa) | `core/CAMERA_AND_TRANSITION_BIBLE.md` |
| Remotion, component, overlay | `core/REMOTION_25D_SPEC.md` |
| Audio, Whisper, SFX, loudness | `core/AUDIO_AND_SYNC_SPEC.md` |
| Nguồn, che nội dung, credits | `core/COMPLIANCE_AND_CITATIONS.md` |
| Nhịp kịch bản | `research/04_pacing_and_script_patterns.md` |
| Âm thanh cần tải | `audio_kit/PIXABAY_SFX_MANIFEST.md` |

## 4. Quy tắc render

1. **Không render Cycles.** Chỉ Eevee (`BLENDER_EEVEE`). Cycles làm tràn 8 GB VRAM.
2. **Không hạ chất lượng để nhanh hơn.** Samples khóa ở `32`; không giảm thấp hơn, không giảm độ phân giải, fps, hay tile size đã ghi trong spec. Muốn đánh đổi thì hỏi chủ kênh trước.
3. Tăng tốc bằng cách chạy song song, tối đa **2 tiến trình Blender** cùng lúc.
4. Mỗi shot 3D phải có **chuyển động camera**. Không tạo shot đứng yên. Dùng sáu cú máy trong [`core/CAMERA_AND_TRANSITION_BIBLE.md`](core/CAMERA_AND_TRANSITION_BIBLE.md); hai shot 3D liên tiếp không được cùng cú máy hoặc cùng góc.
5. Mỗi shot 3D phải có đúng **một** `look_preset` (định nghĩa trong `blender_kit/look.py`) và một `scene_mode` khớp với mode của preset. Ba rig cũ `RIG_A/B/C` đã bỏ, không dùng lại.
6. **Bắt buộc `--still` trước.** Render still frame giữa, xem và báo người dùng. Chưa duyệt still thì không render MP4 đầy đủ.
7. Trước khi render full tập, chạy **Smoke Test 10 giây** (`core/ERROR_PREVENTION_MATRIX.md` mục 6) và đạt mọi tiêu chí.

## 5. Tư liệu và nguồn

1. **Mọi asset và tư liệu phải có entry trong `sources.json`** trước khi đưa vào cảnh. Kể cả SFX, nhạc, font, texture.
2. Không để `license` là `TODO`, `UNKNOWN` hoặc rỗng. Nếu chưa biết giấy phép, ghi rõ với người dùng và dừng việc đó; không đoán.
3. Số liệu, trích dẫn, ngày tháng phải có `source_id`. Chưa có nguồn thì ghi `[CẦN NGUỒN]` trong kịch bản và không dùng đến khi có nguồn.
4. Tư liệu có bạo lực hoặc người chưa đồng ý: `needs_censor: true` và phải có `censor_boxes` không rỗng. Pipeline từ chối nếu thiếu.
5. **Asset 3D (`blender_kit/`) chỉ dùng giấy phép thương mại.** Chi tiết và danh sách cấm: `blender_kit/ASSET_POLICY.md`. Gặp `NonCommercial` (`CC BY-NC`, `NC`) thì không tải, báo chủ kênh ngay. Đã tải nhầm thì xóa và ghi vào `blender_kit/NONCOMMERCIAL_BLOCKLIST.md`. Đọc blocklist trước mỗi lần tải asset.

## 6. Kiểm tra trước khi commit

Mỗi khâu kết thúc phải kiểm tra trước khi commit:

1. JSON hợp lệ: `python -m json.tool <file>` không báo lỗi.
2. Python biên dịch được: `python -m py_compile pipeline/*.py`.
3. Skill có frontmatter `name` trùng tên thư mục và có `description`.
4. Không có placeholder sơ sài (`TODO`, `TBD`, `...`) trong file đã hoàn thành.
5. `git status` không có file media nặng (`.mp4`, `.wav`, `.mov`, `.blend1`, `.exr`); `.gitignore` đã chặn.

## 7. Quy ước

- Scene (shot) id: `s001`, `s002`… Không đổi sau khi đã render.
- Source id: `src001`, `src002`… Duy nhất trong tập.
- Mọi đường dẫn trong JSON là tương đối so với thư mục tập (`episodes/<tập>/`).
- Tên skin, look preset, chuyển cảnh, component: dùng đúng tên trong `core/` và `blender_kit/look.py`. Không tự đặt tên mới.
- Tập mới: `python pipeline/new_episode.py ep01` (hoặc `ep01_<tên>`). Không sao chép tay.

## 8. Thứ tự làm một tập

1. `python pipeline/new_episode.py ep01`
2. `topic-researcher` → `01_script/research_dossier.md`, `sources.json`
3. `script-architect` → `script.md`, `storyboard.json`
4. `youtube-packaging` → `00_packaging/packaging.md` (title và thumbnail trước, mốc chapters sau bước 5)
5. Thu giọng `02_audio/vo_raw.wav` → `python pipeline/vo_prep.py episodes/ep01` → `audio-whisper-sync`
6. Smoke Test 10 giây
7. `blender-shot-builder`, `remotion-25d-composer`
8. `master-assembler`

## 9. Tham chiếu hình ảnh bắt buộc (chỉ dùng nội bộ)

Áp dụng cho **mọi phiên mới**, kể cả Antigravity và Claude Code.

1. Trước khi **chỉnh look, dựng cảnh 3D, vẽ bản đồ hoặc chia storyboard**, phải mở xem ảnh trong `research/ref_frames/`. `research/ref_frames/README.md` ghi ảnh nào dùng cho việc nào. Chưa xem thì chưa làm.
2. Cần thêm góc máy, ánh sáng hoặc nhịp cắt chưa có trong đó thì trích thêm frame từ `research/ref_videos/` (`01_el_mencho`, `02_biggest_nuke`, `03_heydrich`) bằng `ffmpeg`.
3. Đây là hình của kênh khác. **Tuyệt đối không đưa frame, clip hay âm thanh từ hai thư mục này vào video xuất bản**, thumbnail, hoặc thư mục `episodes/`. Chỉ học ánh sáng, hậu cảnh, bản đồ và bố cục.
4. Hai thư mục nằm trong `.gitignore`. Không commit, không `git add -f`.
5. Máy mới clone repo sẽ không có hai thư mục này. Khi thiếu, báo chủ kênh và xin file; không đoán phong cách.
