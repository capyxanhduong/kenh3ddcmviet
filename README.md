# kenh3ddcmviet

Hệ thống sản xuất phim tài liệu điều tra 3D tiếng Việt.

## Stack

- **Blender Eevee** – dựng và render cảnh 3D
- **Remotion** – compositing 2.5D, đồ họa và overlay
- **Whisper** – tạo timestamp, đồng bộ lời đọc và phụ đề
- **FFmpeg** – ghép và xuất bản master

## Cấu trúc

| Thư mục | Nội dung |
| --- | --- |
| `research/` | Tư liệu điều tra |
| `core/` | Thành phần lõi dùng chung |
| `.claude/skills/` | Skill cho từng công đoạn sản xuất |
| `blender_kit/` | Nhân vật, micro set, ánh sáng, chuyển cảnh, script |
| `remotion_kit/` | Component, overlay, style, texture |
| `audio_kit/` | SFX, ambience, nhạc, preset |
| `pipeline/` | Script tự động hóa |
| `episodes/` | Mỗi tập một thư mục, sao chép từ `ep00_template/` |

File media nặng và đầu ra render không được đưa lên Git (xem `.gitignore`).
