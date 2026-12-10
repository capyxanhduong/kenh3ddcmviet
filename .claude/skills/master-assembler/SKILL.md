---
name: master-assembler
description: Use when all visual renders of a kenh3ddcmviet episode are ready and the final master must be produced. Chuẩn hóa archival clips with pipeline/archival_prep.py, verifies the four audio stems (VO, Ambience, SFX, Music), then runs pipeline/master_assemble.py to mix with sidechain ducking, normalize to -14 LUFS (true peak -1.0 dBTP) and export 05_master/final_epXX.mp4.
---

# Master Assembler

## Khi nào kích hoạt

- Mọi shot đã có hình: 3D trong `03_blender/renders/`, 2.5D trong `04_remotion/`, và `04_remotion/out.mp4` đã được ghép.
- Cần chuẩn hóa tư liệu archival trước khi ghép.
- Cần xuất bản master cuối hoặc bản nháp để duyệt.

Không kích hoạt khi còn shot thiếu hình. Kiểm tra trước, không đoán.

## File cần đọc trước

1. `core/AUDIO_AND_SYNC_SPEC.md` mục 1 và 6: bốn stem, mix, loudness.
2. `core/COMPLIANCE_AND_CITATIONS.md` mục 2–3: quy tắc archival và che nội dung.
3. `audio_kit/presets/ffmpeg_master.md`: lệnh và filter graph khi cần debug.

## Quy trình thực hiện từng bước

1. **Chuẩn hóa tư liệu archival.** Kiểm tra trước, không encode:

   ```powershell
   python pipeline/archival_prep.py --sources episodes/<tập>/01_script/sources.json --input-dir episodes/<tập> --output-dir episodes/<tập>/archival/prepared --dry-run
   ```

   Nếu báo lỗi, sửa `sources.json` hoặc thêm file gốc vào `archival/raw/`, rồi chạy lại. Khi không còn lỗi:

   ```powershell
   python pipeline/archival_prep.py --sources episodes/<tập>/01_script/sources.json --input-dir episodes/<tập> --output-dir episodes/<tập>/archival/prepared
   ```

   Mở từng file `archival/prepared/<source_id>.mp4` và xem lại vùng che trước khi đi tiếp.

2. **Kiểm tra bốn stem.** Mỗi stem phải tồn tại:

   | Stem | Đường dẫn | Bắt buộc |
   | --- | --- | --- |
   | VO | `02_audio/vo.wav` | Có |
   | Ambience | `02_audio/stems/ambience.wav` | Có |
   | Music | `02_audio/stems/music.wav` | Có |
   | SFX | Truyền bằng `--sfx <file>` nếu đã render; nếu không thì script dựng từ `sfx_cues` của `--transcript` | Có (một trong hai) |

   Script không tự dò `02_audio/stems/`: mọi stem phải được truyền bằng tham số. Thiếu stem nào thì dừng và báo người dùng. Script cũng dừng nếu thiếu VO, Ambience hoặc Music.

3. **Kiểm tra đầu vào master.** Chạy dry-run:

   ```powershell
   python pipeline/master_assemble.py --video episodes/<tập>/04_remotion/out.mp4 --vo episodes/<tập>/02_audio/vo.wav --ambience episodes/<tập>/02_audio/stems/ambience.wav --music episodes/<tập>/02_audio/stems/music.wav --transcript episodes/<tập>/02_audio/transcript_sync.json --output episodes/<tập>/05_master/final_epXX.mp4 --dry-run
   ```

   Script báo thời lượng video, và cảnh báo nếu VO hoặc transcript lệch video quá 0.5 s hoặc 0.1 s.

4. **Xuất master.** Bỏ `--dry-run`. Đặt `--output` theo quy ước `05_master/final_epXX.mp4`, với `XX` là số tập (ví dụ `final_ep01.mp4`). Thêm `--sfx <file>` nếu đã có stem SFX render sẵn; không có thì script dựng SFX từ cue trong `--transcript`.

   Dùng `--nvenc` chỉ để xem bản nháp nhanh. Bản phát hành dùng encoder mặc định (libx264, CRF 16).

5. **Đọc kết quả.** Script in loudness đo lại trên file cuối. Phải nằm trong `-14 ± 1 LUFS`. Lệch hơn thì script báo lỗi, không bỏ qua.

6. **Kiểm tra cuối.** Xem lại:
   - Đoạn đầu mỗi chương, và đoạn có `top_right_badge`.
   - Các vùng che của tư liệu nhạy cảm.
   - Đoạn có lời ngoại ngữ: VO tiếng Việt phải đã nghỉ.
   - Checklist mục 7 của `core/COMPLIANCE_AND_CITATIONS.md`.

**Lưu ý về `out.mp4`:** master chỉ ghép hình có sẵn. Bước ghép 3D và 2.5D thành `04_remotion/out.mp4` chưa có script trong repo, cần làm riêng qua composition master của Remotion. Nếu chưa có file này, dừng và báo người dùng.

## Định dạng đầu ra

- `episodes/<tập>/archival/prepared/<source_id>.mp4`: 1920 x 1080, 30 fps, không tiếng.
- `episodes/<tập>/05_master/final_epXX.mp4`: H.264 CRF 16, AAC 320 kbps 48 kHz stereo, loudness −14 LUFS, true peak ≤ −1.0 dBTP.

Báo cho người dùng: đường dẫn master, loudness đo được, true peak, và mọi cảnh báo của script.

## Checklist tự kiểm tra

- [ ] `archival_prep.py --dry-run` không lỗi, và mọi `archival/prepared/<source_id>.mp4` đã được tạo.
- [ ] Đã xem lại vùng che của từng tư liệu có `needs_censor: true`.
- [ ] Đủ bốn stem, hoặc SFX đã dựng từ cue.
- [ ] `master_assemble.py --dry-run` không lỗi trước khi xuất.
- [ ] Loudness đo lại nằm trong `-14 ± 1 LUFS`; true peak ≤ −1.0 dBTP.
- [ ] Thời lượng master khớp `duration_sec` trong `transcript_sync.json`.
- [ ] Tên file đúng `final_epXX.mp4`, nằm trong `05_master/`.
- [ ] Không có file trung gian lẫn vào `05_master/` (script dùng thư mục tạm và tự dọn).
