# AGENTS.md — kenh3ddcmviet

File này dành cho mọi phiên AI (Antigravity, Claude Code, và các công cụ khác). Đọc trước khi làm bất cứ việc gì trong repo.

1. **Luật vận hành:** đọc đầy đủ `CLAUDE.md` ở thư mục gốc. Đây là nguồn luật chính, bắt buộc.
2. **Tham chiếu hình ảnh:** trước khi chỉnh look, dựng cảnh 3D, vẽ bản đồ hoặc chia storyboard, mở `research/ref_frames/` và đọc `research/ref_frames/README.md`. Chỉ dùng để học ánh sáng, hậu cảnh và bố cục. Không đưa frame, clip hay âm thanh từ `research/ref_videos/` và `research/ref_frames/` vào video xuất bản, thumbnail hoặc `episodes/`.
3. **Không commit** hai thư mục `research/ref_videos/` và `research/ref_frames/`. Chúng đã nằm trong `.gitignore`.
4. **Máy quay và chuyển cảnh:** trước khi khai `camera_move` hoặc `transition_out`, đọc [`core/CAMERA_AND_TRANSITION_BIBLE.md`](core/CAMERA_AND_TRANSITION_BIBLE.md). Thông số trong đó bị khóa.
5. **Xung đột giữa yêu cầu và luật:** nếu yêu cầu của chủ kênh mâu thuẫn với `CLAUDE.md` hoặc `core/`, hỏi lại trước khi làm.
