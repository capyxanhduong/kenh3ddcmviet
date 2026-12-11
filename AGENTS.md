# AGENTS.md — kenh3ddcmviet

File này dành cho mọi phiên AI (Antigravity, Claude Code, và các công cụ khác). Đọc trước khi làm bất cứ việc gì trong repo.

1. **Luật vận hành:** đọc đầy đủ `CLAUDE.md` ở thư mục gốc. Đây là nguồn luật chính, bắt buộc.
2. **Thước đo hình ảnh duy nhất:** 17 Master Keyframes tại `research/ref_frames/master_bible/`. Cấm trích thêm frame từ `research/ref_videos/`. Không đưa ảnh, clip hay âm thanh từ hai thư mục này vào video xuất bản, thumbnail hoặc `episodes/`.
3. **Không commit** hai thư mục `research/ref_videos/` và `research/ref_frames/`. Chúng đã nằm trong `.gitignore`.
4. **Máy quay và chuyển cảnh:** trước khi khai `camera_move` hoặc `transition_out`, đọc [`core/CAMERA_AND_TRANSITION_BIBLE.md`](core/CAMERA_AND_TRANSITION_BIBLE.md). Thông số trong đó bị khóa.
5. **Kiến trúc 2 Tầng:** chọn loại cảnh theo `core/DIRECTOR_REASONING_PLAYBOOK.md`; hình ảnh theo `look.py`, `camera_rig.py`, `theme.ts` và `master_bible/`. Luật Zero Primitive Hero và săn asset Topic-First: `CLAUDE.md` mục 10–12.
6. **Xung đột giữa yêu cầu và luật:** nếu yêu cầu của chủ kênh mâu thuẫn với `CLAUDE.md` hoặc `core/`, hỏi lại trước khi làm.
