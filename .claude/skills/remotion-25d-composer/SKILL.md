---
name: remotion-25d-composer
description: Use when building or rendering the 2.5D shots and global overlays of a kenh3ddcmviet episode in Remotion. Implements the 8 components of the investigation and science_history skins (ChapterSplatterCard, PressHighlightCard, TacticalVectorMap, PhosphorCrtHud, UnitScaleGrid on canvas, LaserEvidenceBoard, DroneInfraredHud, PolaroidDeskScene), the 5 global overlays, and wraps every 2.5D shot in CameraRig and FilmGrainOverlay.
---

# Remotion 2.5D Composer

## Khi nào kích hoạt

- Cần render shot có `type: "2.5D"` trong `storyboard.json`.
- Cần code hoặc sửa một trong 8 component, hoặc một trong 5 overlay.
- Cần tạo lớp overlay toàn tập (nguồn, nhãn, credits) hoặc sửa token màu, font, motion.

Không kích hoạt cho shot 3D (dùng `blender-shot-builder`) hay ghép hình cuối (dùng `master-assembler`).

## File cần đọc trước

0. `core/ERROR_PREVENTION_MATRIX.md`: bắt buộc đọc trước khi sinh hoặc sửa code (font, concurrency, canvas, màu).
1. `core/REMOTION_25D_SPEC.md`: props, hành vi, token, overlay. Đây là nguồn chuẩn cho tên prop.
2. `core/COMPLIANCE_AND_CITATIONS.md` mục 3–4: che nội dung, vị trí nguồn và nhãn.
3. `core/STYLE_BIBLE.md` mục 3: hai skin `investigation` và `science_history`.
4. `01_script/storyboard.json`, `02_audio/transcript_sync.json`, `01_script/sources.json`, `01_script/credits.json` của tập.

## Quy trình thực hiện từng bước

1. **Kiểm tra môi trường Remotion.** `remotion_kit/` hiện chưa có `package.json`. Nếu chưa có, khởi tạo project Remotion trong `remotion_kit/` (dùng skill `remotion:remotion-create` nếu có), rồi cài `@remotion/google-fonts` cho font tiếng Việt. Không tạo thêm thư mục ngoài cấu trúc `src/components/fern/`, `src/overlays/`, `src/styles/`, `public/`.

2. **Token trước.** Đặt màu, font, motion ở `src/styles/` đúng như `core/REMOTION_25D_SPEC.md` mục 2. Không viết mã màu thẳng vào component.

3. **Component theo nhu cầu tập.** Chỉ viết component mà storyboard của tập dùng. Component đã có thì tái sử dụng, không sao chép. Danh sách và props ở `core/REMOTION_25D_SPEC.md` mục 5.

4. **Đăng ký composition theo shot.** Mỗi shot `2.5D` là một composition:
   - `id` bằng `shot_id` (ví dụ `s003`).
   - `durationInFrames` lấy từ `transcript_sync.json` theo `shots[].durationInFrames` của shot đó.
   - `defaultProps` lấy từ `props` trong storyboard, kèm `skin`.
   - Bọc trong `CameraRig`, và thêm `FilmGrainOverlay` (`opacity` 0.04–0.06, mặc định 0.05).

5. **Overlay toàn tập.** Composition `overlay` dài bằng tổng thời lượng tập, nền trong suốt:
   - `SourceCitation` cho mỗi shot có `source_id`, nội dung là `source_label` của nguồn đó, thời gian theo `startFrame`–`endFrame` của shot.
   - `TopRightBadge` cho shot có `top_right_badge` khác `null`.
   - `EndCreditsPanel` ở 40 frame cuối, dữ liệu từ `credits.json`, bỏ qua vai trò có `names` rỗng.
   - `CensorPixelMask` không đặt ở đây. Nó nằm trong shot archival, theo `censor_boxes` của nguồn.

6. **Xem still.** Trước khi render, xuất still ở đầu, giữa và cuối từng shot để kiểm tra:

   ```powershell
   npx remotion still <shot_id> still.png --frame=45
   ```

7. **Render.** Shot 2.5D:

   ```powershell
   npx remotion render <shot_id> ..\..\episodes\<tập>\04_remotion\<shot_id>.mp4 --codec=h264 --crf=16 --concurrency=2 --color-space=bt709
   ```

   Overlay có alpha:

   ```powershell
   npx remotion render overlay ..\..\episodes\<tập>\04_remotion\overlay.mov --codec=prores --prores-profile=4444 --pixel-format=yuva444p10le
   ```

8. **Ghi nguồn.** Mỗi file hình hoặc ảnh dùng trong component (`imageSrc`, `footageSrc`, `mapSrc`) phải có entry trong `sources.json`. Không đưa ảnh có tên người thật vào mà chưa có nguồn.

## Định dạng đầu ra

- `episodes/<tập>/04_remotion/<shot_id>.mp4`: H.264, CRF 16, `yuv420p`, 1920 x 1080, 30 fps.
- `episodes/<tập>/04_remotion/overlay.mov`: ProRes 4444 có alpha.
- Code trong `remotion_kit/src/`.

## Checklist tự kiểm tra

- [ ] Mỗi shot 2.5D có đúng một `component` trong danh sách 8 component và một `skin` hợp lệ.
- [ ] Props khớp tên trong `core/REMOTION_25D_SPEC.md`; `UnitScaleGrid` vẽ bằng `<canvas>`.
- [ ] Mọi shot được bọc trong `CameraRig` (scale 1.00 → 1.04) và có `FilmGrainOverlay`.
- [ ] Animation chỉ dùng `useCurrentFrame()`, `interpolate`, `spring`; không `Math.random()`, không CSS transition.
- [ ] Font tiếng Việt lấy từ `src/styles/fonts.ts`, subset `vietnamese`.
- [ ] Mọi `source_id` dùng trong component tồn tại trong `sources.json`.
- [ ] Đã xem still đầu, giữa, cuối của từng shot.
- [ ] `overlay.mov` có alpha; không có tiếng.
