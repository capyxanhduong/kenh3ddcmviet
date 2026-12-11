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
5. **Trước khi chỉnh look, dựng cảnh 3D, vẽ bản đồ hoặc chia storyboard: bắt buộc mở xem `research/ref_frames/master_bible/`** (mục 9).
6. **Chia storyboard hoặc viết kịch bản: bắt buộc đọc `core/DIRECTOR_REASONING_PLAYBOOK.md`** (mục 10).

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
| Chọn loại cảnh (17 loại) | `core/DIRECTOR_REASONING_PLAYBOOK.md` |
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

## 9. Thước đo hình ảnh duy nhất (chỉ dùng nội bộ)

Áp dụng cho **mọi phiên mới**, kể cả Antigravity và Claude Code.

1. **17 Master Keyframes** trong `research/ref_frames/master_bible/` (`01_*.png` … `17_*.png`) là thước đo kỹ thuật **DUY NHẤT** của toàn kênh. Trước khi chỉnh look, dựng cảnh 3D, vẽ bản đồ hoặc chia storyboard, mở đúng tấm của loại cảnh đang làm. Chưa xem thì chưa làm.
2. **Cấm trích xuất thêm frame mới từ `research/ref_videos/`.** Không dùng ảnh tham chiếu nào khác để đặt chuẩn.
3. Đây là ảnh tham chiếu. **Tuyệt đối không đưa frame, clip hay âm thanh từ `research/ref_frames/` và `research/ref_videos/` vào video xuất bản**, thumbnail, hoặc thư mục `episodes/`. Chỉ học ánh sáng, hậu cảnh và bố cục.
4. Hai thư mục nằm trong `.gitignore`. Không commit, không `git add -f`.
5. Máy mới clone repo sẽ không có hai thư mục này. Khi thiếu `master_bible/`, báo chủ kênh và xin file; không đoán phong cách.

## 10. Kiến trúc 2 Tầng độc lập

| Tầng | Quyết định | Nguồn khóa |
| --- | --- | --- |
| 1: Đạo diễn kịch bản | **VẼ CÁI GÌ**: chọn một trong 17 loại cảnh (`scene_type`) cho từng câu thoại | `core/DIRECTOR_REASONING_PLAYBOOK.md` |
| 2: Thi công hình | **NHÌN NHƯ THẾ NÀO** | `blender_kit/look.py`, `blender_kit/camera_rig.py`, `remotion_kit/src/styles/theme.ts`, `research/ref_frames/master_bible/` |

- Tầng 1 không đổi màu, đèn, ống kính. Tầng 2 không đổi loại cảnh. Cảnh không dựng được thì trả về Tầng 1, không tự hạ cấp.
- Loại 3D: `01`–`07`, `16` (`blender_kit/scene_types.py`). Loại 2.5D: `08`–`15`, `17` (`remotion_kit/src/components/fern/`).
- Component cũ ngoài 9 loại này (`ChapterSplatterCard`, `PressHighlightCard`, `PhosphorCrtHud`, `UnitScaleGrid`, `LaserEvidenceBoard`, `DroneInfraredHud`, `PolaroidDeskScene`) được giữ để tương thích, không chọn cho tập mới.
- Thời lượng và cú máy: playbook gợi ý, `core/CAMERA_AND_TRANSITION_BIBLE.md` khóa. `LONG_CONTINUOUS_SWEEP` chỉ chạy được với shot `10–18 s`; shot ngắn hơn chọn cú máy khác.

## 11. Zero Primitive Hero

1. Cấm dựng phòng hoặc phố bằng một tấm plane. Cảnh `01`, `02`, `05`, `16` phải có asset kiến trúc thật (`"role": "architecture"`).
2. Cấm nặn nhân vật hoặc vải của cảnh cận và Action Tableau bằng khối cầu, trụ, hộp. Dùng mô hình giải phẫu trơn thật (`CC0`, `CC BY`, Mixamo) với `"role": "character"`.
3. Sa bàn `07` là mô hình thu nhỏ, được dùng khối và người của `blender_kit/figures.py`.
4. `scene_mode: legacy_primitives` và shot thiếu `scene_type` chỉ chạy được với `--allow-legacy`, dành cho shot thử của `ep00_template`.
5. Thiếu asset thì đi săn (mục 12) hoặc báo chủ kênh. Không thay bằng hình khối.

## 12. Săn asset theo đề tài (Topic-First)

1. Chọn cảnh đắt nhất cho đề tài trước, rồi mới liệt kê asset. **Không giới hạn số lượng đạo cụ.**
2. Asset thiếu thì tự tìm và tải: `CC0` (Poly Haven), `CC BY` (Sketchfab). **Tuyệt đối cấm `CC BY-NC`** và mọi biến thể `NC`.
3. Mixamo cần đăng nhập Adobe: nếu phiên không đăng nhập được, liệt kê tên nhân vật và animation để chủ kênh tải.
4. Lưu vĩnh viễn vào `blender_kit/assets/` (không commit, giữ trên máy sản xuất) và ghi `blender_kit/CREDITS.md`.
5. Quy trình giấy phép ở mục 5 và `blender_kit/ASSET_POLICY.md` vẫn áp dụng đầy đủ.
