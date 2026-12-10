---
name: master-assembler
description: Use when all scene renders of a kenh3ddcmviet episode are ready and the final video must be assembled — runs pipeline/master_assemble.py to join Blender and Remotion renders, mix the four audio stems with ducking and normalize to -14 LUFS.
---

# Master Assembler

## Cần có

| File | Bắt buộc |
| --- | --- |
| `01_script/storyboard.json` | Có |
| `02_audio/transcript_sync.json` | Có |
| `02_audio/vo.wav` | Có |
| `03_blender/renders/<scene_id>/frame_*.png` (hoặc `<scene_id>.mp4`) | Mỗi cảnh `3D` |
| `04_remotion/<scene_id>.mp4` | Mỗi cảnh `2.5D` |
| `archival/prepared/<scene_id>.mp4` | Mỗi cảnh `ARCHIVAL` (chạy `pipeline/archival_prep.py`) |
| `04_remotion/overlay.mov` | Không |
| `02_audio/stems/{ambience,music,sfx}.wav` | Không |

## Chạy

Kiểm tra trước, không encode:

```powershell
python pipeline/master_assemble.py episodes/<tập> --dry-run
```

Ghép thật:

```powershell
python pipeline/master_assemble.py episodes/<tập>
```

| Cờ | Tác dụng |
| --- | --- |
| `--allow-missing` | Cảnh thiếu thành khung đen. **Chỉ để duyệt nháp** |
| `--nvenc` | Encode bằng GPU, nhanh hơn; bản phát hành nên dùng mặc định (x264) |
| `--out <file>` | Đổi nơi xuất |

Đầu ra: `05_master/<tập>_master.mp4`.

## Sau khi ghép
1. Đọc dòng loudness cuối: phải trong `-14 ± 1 LUFS`.
2. Đọc cảnh báo "đứng hình": render ngắn hơn cảnh, cần render lại.
3. Xem lại các đoạn có vùng che và đoạn đầu mỗi chương.
4. Chạy checklist mục 7 của `core/COMPLIANCE_AND_CITATIONS.md`.

Không tự đăng video lên đâu cả.
