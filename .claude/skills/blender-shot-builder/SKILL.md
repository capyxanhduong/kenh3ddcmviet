---
name: blender-shot-builder
description: Use when building or rendering a [3D] shot of a kenh3ddcmviet episode from storyboard.json. Runs blender_kit/scripts/build_shot.py with Blender 5.3 Eevee to set up a 1–2 m² micro-set, mannequin levels 1–3, one of three lighting rigs and a dolly or orbit camera within the 8 GB VRAM budget.
---

# Blender Shot Builder

## Khi nào kích hoạt

- Cần render một shot có `type: "3D"` trong `storyboard.json`.
- Cần thử một shot 3D (still, hoặc vài frame) để kiểm tra ánh sáng, bố cục, chuyển động trước khi render đầy đủ.
- Cần thêm asset (nhân vật, đạo cụ) vào `blender_kit/`.

Không kích hoạt cho shot 2.5D (dùng `remotion-25d-composer`) hay việc ghép hình cuối (dùng `master-assembler`).

## File cần đọc trước

0. `core/ERROR_PREVENTION_MATRIX.md`: bắt buộc đọc trước khi sinh hoặc sửa code.
1. `core/BLENDER_EEVEE_SPEC.md`: cấu hình Eevee, ngân sách tài nguyên, micro-set, ba cấp mannequin, camera, look preset (`blender_kit/look.py`).
2. `research/05_lighting_and_camera_notes.md`: chọn look preset theo nội dung.
3. Shot cần dựng trong `episodes/<tập>/01_script/storyboard.json`.

## Quy trình thực hiện từng bước

1. **Đọc shot.** Mở `storyboard.json`, tìm shot có `type: "3D"`. Kiểm tra đủ các trường:
   - `look_preset`: một trong `warm_investigation`, `red_blue_tension`, `modern_teal`.
   - `character_level`: `1`, `2`, `3` hoặc `null`.
   - Nếu cấp 2: `identity_marker` là `glasses`, `hair`, `tie` hoặc `blur_strip`.
   - `camera_motion`: `type` là `dolly_in`, `dolly_out` hoặc `orbit`; `amount` là `0.1–0.3` (m) với dolly, `3–8` (độ) với orbit; `lens_mm` trong 24–85; `fstop` trong 1.8–2.8.
   - Nếu thiếu hoặc sai, sửa storyboard trước khi render. Script cũng sẽ từ chối.

2. **Kiểm tra ngân sách cấp 3.** Nếu `character_level: 3`:
   - Kiểm tra tập chưa có quá 3 shot cấp 3.
   - Asset `blender_kit/characters/face_closeup.blend` phải có object tên `Face`. Chưa có thì **dừng và báo người dùng**: script không thay bằng mannequin.

3. **Render still trước (bắt buộc).** Không render MP4 khi chưa duyệt still:

   ```powershell
   & "C:\Program Files\Blender Foundation\Blender 5.3\blender.exe" -b --factory-startup --python blender_kit/scripts/build_shot.py -- --episode episodes/<tập> --shot <shot_id> --still
   ```

   Mở `episodes/<tập>/03_blender/renders/<shot_id>/_still.png` và kiểm tra:
   - Chủ thể trong khung, không bị cắt mép.
   - Không có vật nào xuyên nhau.
   - Đúng một look_preset; màu đèn và world khớp preset.
   - Vùng nét nằm trên chủ thể.

4. **Render đầy đủ.** Chỉ khi still đạt:

   ```powershell
   & "C:\Program Files\Blender Foundation\Blender 5.3\blender.exe" -b --factory-startup --python blender_kit/scripts/build_shot.py -- --episode episodes/<tập> --shot <shot_id>
   ```

   - Số frame lấy từ `durationInFrames` trong `02_audio/transcript_sync.json`. Chưa có file này thì lấy `duration_sec × 30`.
   - Mặc định xuất thẳng `<shot_id>.mp4`. Thêm `--png` nếu cần chuỗi ảnh: chạy lại không ghi đè frame đã có nên render dừng giữa chừng tiếp tục được.
   - Tối đa **2** tiến trình Blender cùng lúc. Không chạy thêm.
   - Không giảm samples, độ phân giải hay fps để nhanh hơn.

5. **Thêm asset khi cần.** Đặt `.blend` vào `blender_kit/characters/`, `blender_kit/micro_sets/`, `blender_kit/transitions/` hoặc `blender_kit/look_presets/`. Ghi nguồn asset vào `sources.json` với `type: "3d_asset"` và `license` thật.

6. **Báo cáo.** Cho người dùng: shot nào đã render, số frame, đường dẫn file, cảnh báo nếu có.

## Định dạng đầu ra

- `episodes/<tập>/03_blender/renders/<shot_id>/_still.png` khi dùng `--still`.
- `episodes/<tập>/03_blender/renders/<shot_id>.mp4` (H.264, `yuv420p`) khi render đầy đủ. Số frame bằng `durationInFrames`.
- `episodes/<tập>/03_blender/renders/<shot_id>/frame_0001.png` … `frame_NNNN.png` khi dùng `--png`.
- Không ghi gì khác vào thư mục tập. Thư mục render bị `.gitignore` chặn, không commit.

## Checklist tự kiểm tra

- [ ] Shot có `type: "3D"`; `scene_mode` và `look_preset` hợp lệ và khớp nhau.
- [ ] `camera_motion` nằm trong dải; có chuyển động (không đứng yên).
- [ ] Cấp 2 có `identity_marker`; cấp 3 có asset `Face`.
- [ ] Đã xem still và đạt cả bốn điểm ở bước 3.
- [ ] Số frame khớp `durationInFrames` của shot.
- [ ] Render chạy với tối đa hai tiến trình Blender, không giảm samples.
- [ ] Không có file `.blend1` hoặc render nằm ngoài thư mục đúng.
