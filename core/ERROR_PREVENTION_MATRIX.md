# Error Prevention Matrix

**Bắt buộc đọc trước khi sinh hoặc sửa code Blender / Remotion.**

Máy: Windows 11, RTX 5060 Ti **8 GB VRAM**, i5-14400F, **16 GB RAM**.
Stack: Blender 5.3 Eevee → Remotion → FFmpeg.

Các giá trị dưới đây bị khóa. Muốn đổi thì hỏi chủ kênh. Khi file khác ghi khác về một thông số kỹ thuật trong bảng này, file này thắng.

---

## 0. Bảng khóa nhanh

| Thông số | Giá trị khóa |
| --- | --- |
| Khung hình | `1920x1080 @ 30fps` ở mọi khâu |
| Blender view transform | `AgX`, look `AgX - Medium High Contrast`, display `sRGB` |
| Roughness vật liệu không phải kim loại, kính, phát sáng | Tối thiểu `0.72`, `Coat Weight = 0.0` |
| Đèn `Area`, `Point`, `Spot` | `visible_camera = False`, `visible_glossy = False` |
| Keyframe camera | `BEZIER`, hai tay nắm `AUTO_CLAMPED` |
| Eevee samples | `32` |
| Volumetric tile size / samples | `8px` / `32` |
| Texture trong Micro-Set | Tối đa `2K` (2048 px) |
| Backface culling | Bật cho mọi material bề mặt |
| `UnitScaleGrid` | `<canvas>`; cấm render DOM khi quá 100 phần tử |
| Remotion concurrency | `2` (tối đa `3`) |
| Tiến trình Blender cùng lúc | Tối đa `2` |
| Font | `Inter`, `Montserrat`, `JetBrains Mono`, `Merriweather` |
| Trước khi render full | Smoke Test 10 giây phải đạt |

---

## 1. Khung hình và màu: Blender → Remotion → FFmpeg

| Lỗi | Nguyên nhân | Phòng tránh | Cách kiểm tra |
| --- | --- | --- | --- |
| Hình giật, lệch tiếng | Trộn 24, 25 và 30 fps | `render.fps = 30`; composition `fps={30}`; archival qua `fps=30` | `ffprobe` ra `r_frame_rate=30/1` |
| Viền đen, mờ do scale | Sai độ phân giải | `1920x1080`, `resolution_percentage = 100` | `ffprobe` ra `1920x1080` |
| Bệt màu, xám nhạt | Áp view transform hai lần, hoặc đưa EXR linear vào Remotion | Blender xuất **MP4 H.264 `yuv420p` bt709** (hoặc **PNG 8-bit** với `--png`), đã áp AgX + sRGB. Remotion chỉ hiển thị, không thêm filter màu hay tone map | So still Blender với still Remotion cùng frame |
| Sáng hơn hoặc tối hơn sau khi encode | Lệch ma trận màu hoặc dải màu | Remotion render với `--color-space=bt709`; đầu ra `yuv420p`, dải `tv` | `ffprobe -show_entries stream=pix_fmt,color_range,color_space` |
| Ảnh JPG ra `yuvj420p` | JPG dùng dải `pc` | `archival_prep.py` đã có `setrange=tv` | `pix_fmt=yuv420p` |

```python
scene.display_settings.display_device = "sRGB"
scene.view_settings.view_transform = "AgX"
scene.view_settings.look = "AgX - Medium High Contrast"
scene.render.image_settings.file_format = "PNG"
scene.render.image_settings.color_depth = "8"
```

Trong Remotion, đặt shot 3D bằng `<Img>` (chuỗi PNG) hoặc `<OffthreadVideo>`, không bọc `filter: brightness/contrast/saturate`.

---

## 2. Chống tràn 8 GB VRAM (Blender Eevee)

| Lỗi | Phòng tránh |
| --- | --- |
| `Out of GPU memory`, render ra khung đen hoặc hồng | Texture tối đa `2K` cho mọi thứ trong Micro-Set, kể cả đạo cụ cận cảnh |
| VRAM tăng vì volumetric | `volumetric_tile_size = '8'`, `volumetric_samples = 32`, `volumetric_end = 6.0` |
| Render chậm, tốn bộ nhớ vì mặt khuất | `material.use_backface_culling = True` cho mọi material bề mặt (không áp cho material volume) |
| Mesh thừa vẫn chiếm bộ nhớ | **Xóa** (không chỉ ẩn) mesh nằm ngoài góc camera suốt cả shot. Giữ lại vật ngoài khung chỉ khi bóng của nó lọt vào khung |
| Dữ liệu mồ côi sau khi xóa | `bpy.data.orphans_purge(do_recursive=True)` |
| Hai tiến trình tranh VRAM | Tối đa 2 tiến trình Blender; gặp lỗi bộ nhớ thì về 1 |

```python
scene.eevee.taa_render_samples = 32
scene.eevee.volumetric_tile_size = "8"
scene.eevee.volumetric_samples = 32
material.use_backface_culling = True
bpy.data.orphans_purge(do_recursive=True)
```

Cycles bị cấm.

---

## 3. Chống treo 16 GB RAM (Remotion)

| Lỗi | Phòng tránh |
| --- | --- |
| Chrome headless ngốn hết RAM, máy đơ | `--concurrency=2`; chỉ dùng `3` khi không chạy gì khác |
| `UnitScaleGrid` hàng nghìn node DOM làm treo tab | Vẽ bằng `<canvas>`. Bắt buộc khi quá 100 phần tử; component này luôn dùng canvas |
| `delayRender` timeout khi tải video | Dùng `<OffthreadVideo>` thay `<Video>` |
| Chạy Remotion cùng lúc với Blender hoặc Whisper `large-v3` | Không chạy song song |

```powershell
npx remotion render <CompositionId> out.mp4 --concurrency=2 --codec=h264 --crf=16 --color-space=bt709
```

---

## 4. Chống lỗi font tiếng Việt

Lỗi thường gặp: chữ có dấu (`ệ`, `ữ`, `ặ`) hiện thành ô vuông, hoặc dấu nhảy sang font khác nhìn lệch.

Quy tắc:
1. Font được nạp **một chỗ duy nhất**: `remotion_kit/src/styles/fonts.ts`. Component không tự khai `font-family` bằng chuỗi.
2. Chỉ dùng bốn font: `Inter` (chữ thường), `Montserrat` (tiêu đề lớn), `JetBrains Mono` (HUD, số), `Merriweather` (serif, trích dẫn).
3. Luôn nạp subset `vietnamese` và `latin`.

```ts
import {loadFont as loadInter} from '@remotion/google-fonts/Inter';
import {loadFont as loadMontserrat} from '@remotion/google-fonts/Montserrat';
import {loadFont as loadMono} from '@remotion/google-fonts/JetBrainsMono';
import {loadFont as loadMerriweather} from '@remotion/google-fonts/Merriweather';

const subsets = ['vietnamese', 'latin'] as const;

export const fonts = {
  sans: loadInter('normal', {subsets: [...subsets]}).fontFamily,
  display: loadMontserrat('normal', {subsets: [...subsets]}).fontFamily,
  mono: loadMono('normal', {subsets: [...subsets]}).fontFamily,
  serif: loadMerriweather('normal', {subsets: [...subsets]}).fontFamily,
};
```

Chuỗi kiểm tra, phải hiển thị đúng ở cả bốn font: `Đường phố Nghệ Tĩnh — ẳ ẵ ặ ệ ữ ợ ỵ`.

---

## 5. Lỗi FFmpeg và Windows

| Lỗi | Phòng tránh |
| --- | --- |
| Lệnh quá dài | Ghi filter graph ra file, dùng `-/filter_complex <file>` |
| Chữ tiếng Việt in ra console bị lỗi mã hóa | Script pipeline đã `reconfigure(encoding="utf-8")`; khi tự viết lệnh, đặt `$env:PYTHONUTF8='1'` |
| Âm lượng tụt sau `amix` | `normalize=0` |
| Ghi đè bản thu gốc | `vo_prep.py` đọc `vo_raw.wav`, ghi `vo.wav`, không ghi đè nếu không có `--force` |
| Đường dẫn có dấu cách | Luôn đặt trong dấu nháy kép |

---

## 6. Smoke Test 10 giây

**Bắt buộc trước khi render full tập 12–18 phút.** Mẫu gồm: 1 shot 3D (3 s) + 1 card 2.5D (3 s) + 1 archival (4 s) + VO.

Ví dụ với `ep01`, shot 3D `s001`, card `s003`, archival `src003`. Chạy từ thư mục gốc repo.

**Bước 1.** Shot 3D, 90 frame:

```powershell
& "C:\Program Files\Blender Foundation\Blender 5.3\blender.exe" -b --factory-startup --python blender_kit/scripts/build_shot.py -- --episode episodes/ep01 --shot s001 --frames 90 --png
```

```powershell
ffmpeg -y -framerate 30 -i episodes/ep01/03_blender/renders/s001/frame_%04d.png -frames:v 90 -c:v libx264 -crf 16 -pix_fmt yuv420p episodes/ep01/05_master/smoke_a.mp4
```

**Bước 2.** Card 2.5D, 90 frame (cần composition Remotion đã code; chạy trong `remotion_kit/`):

```powershell
npx remotion render s003 ../episodes/ep01/05_master/smoke_b.mp4 --frames=0-89 --concurrency=2 --color-space=bt709
```

**Bước 3.** Archival:

```powershell
python pipeline/archival_prep.py --sources episodes/ep01/01_script/sources.json --input-dir episodes/ep01 --output-dir episodes/ep01/archival/prepared
```

**Bước 4.** Nối ba đoạn:

```powershell
ffmpeg -y -i episodes/ep01/05_master/smoke_a.mp4 -i episodes/ep01/05_master/smoke_b.mp4 -i episodes/ep01/archival/prepared/src003.mp4 -filter_complex "[0:v][1:v][2:v]concat=n=3:v=1:a=0[v]" -map "[v]" -r 30 -c:v libx264 -crf 16 -pix_fmt yuv420p episodes/ep01/05_master/smoke_video.mp4
```

**Bước 5.** Ghép với VO và các stem:

```powershell
python pipeline/master_assemble.py --video episodes/ep01/05_master/smoke_video.mp4 --vo episodes/ep01/02_audio/vo.wav --ambience episodes/ep01/02_audio/stems/ambience.wav --music episodes/ep01/02_audio/stems/music.wav --transcript episodes/ep01/02_audio/transcript_sync.json --output episodes/ep01/05_master/smoke_test.mp4
```

Ở bước này script sẽ cảnh báo VO và transcript dài hơn video. Đó là bình thường: audio được cắt về 10 giây.

**Tiêu chí đạt** (xem `smoke_test.mp4` từ đầu đến cuối):

- [ ] `1920x1080`, 30 fps, dài khoảng 10 giây.
- [ ] Màu shot 3D giống still Blender, không bệt, không cháy.
- [ ] Chữ tiếng Việt trên card đủ dấu, đúng font.
- [ ] Vùng che của archival đúng chỗ.
- [ ] Nghe rõ giọng, nhạc hạ xuống khi có lời.
- [ ] Không lỗi bộ nhớ trong log.

Không đạt mục nào thì sửa và chạy lại. Chưa đạt thì không render full.

---

## 7. Bản quyền asset 3D

Chi tiết đầy đủ: `blender_kit/ASSET_POLICY.md`. Danh sách đã né: `blender_kit/NONCOMMERCIAL_BLOCKLIST.md`.

| Lỗi | Phòng tránh | Cách kiểm tra |
| --- | --- | --- |
| Asset `NonCommercial` đưa vào video thương mại, kênh bị khiếu nại hoặc gỡ | Chỉ dùng CC0 (Poly Haven), Mixamo, CC BY (Sketchfab cho phép thương mại). Gặp `NC` thì không tải | Đối chiếu `license` trong `sources.json` và trang nguồn trước khi tải |
| Tải nhầm rồi vẫn dùng | Xóa file ngay, ghi vào blocklist, báo chủ kênh | `blender_kit/` không còn file nào có tên hoặc ID trong blocklist |
| Thiếu ghi công CC BY khi đăng | Mỗi asset CC BY có một dòng trong `blender_kit/CREDITS.md`; copy vào mô tả YouTube cuối tập | So số dòng CC BY đang dùng trong tập với `CREDITS.md` |

---

## 8. Lỗi Blender 5.3 (look và build)

| Lỗi | Phòng tránh | Cách kiểm tra |
| --- | --- | --- |
| Hình đục, sọc khi bật glare | Glare mặc định trong 5.3 là `Streaks`. Đặt `Type = Bloom`, threshold 1.2, size 6, cường độ 0.2 (xấp xỉ `mix` -0.6) | Still có viền sáng mềm quanh điểm đỏ, không có sọc |
| Hình đen xám hoặc cháy do AgX | Exposure 0.0. World `#0D171C` strength 0.10–0.15, không dùng `#000000` | Histogram không bị kẹp ở 0 hoặc 255 |
| Asset `.glb` quay sai hướng | Đặt `face: [x, y, z]` trong storyboard; `face_yaw()` xoay mặt trước (mặc định -Y) về điểm đó | Mặt nhân vật nhìn đúng hướng camera trong still |
| Tràn 8 GB VRAM sau nhiều shot | `bpy.ops.outliner.orphans_purge(do_recursive=True)` sau mỗi shot; tối đa 2 tiến trình Blender | Log không có `Out of GPU memory`; purge không báo lỗi |

API Blender 5.3 khác 4.x, không dùng lại các tên cũ:
- Engine chỉ có `BLENDER_EEVEE`.
- Compositor: `scene.compositing_node_group`, output bằng `NodeGroupOutput`, không dùng node `Composite`.
- Không còn `CompositorNodeMixRGB`, `CompositorNodeMix`, và không còn `Glare.mix`.
- Material và world mặc định đã bật `use_nodes`, không cần gán lại (tránh cảnh báo DeprecationWarning).

---

## 9. Chuẩn hóa kích thước và dàn dựng asset (bài học s001, áp dụng từ s002)

| Lỗi | Phòng tránh | Cách kiểm tra |
| --- | --- | --- |
| Asset to hoặc nhỏ gấp nhiều lần (GLB dùng đơn vị khác mét) | Mọi asset tải ngoài phải khai `height_m` trong storyboard | Log `chiều cao gốc` và `mặt trên z` của từng asset hợp lý |
| Nhân vật ngồi bị phóng to khoảng 35% | `height_m` là chiều cao thật **ở tư thế đó**: người ngồi `1.30`, không dùng `1.75` của người đứng | Đầu người ngồi cao hơn mặt bàn 0.8 m khoảng 0.4–0.5 m |
| Đạo cụ nhỏ phình to (gạt tàn như cái chậu) | Đo theo vật thật: gạt tàn `0.04`, điện thoại bàn `0.2`, đèn bàn `0.45` | So với bàn tay và đạo cụ bên cạnh trong still |
| Nhân vật lơ lửng vì khối cầu ẩn của rig | Xóa mesh hình xương (`Icosphere`) trước khi đo bounding box; `build_shot.py` đã làm trong `remove_bone_shapes()` | Đế giày chạm sàn, `z` thấp nhất của nhân vật xấp xỉ 0 |
| Ngồi không có ghế, hoặc chân xuyên bàn | Mọi dáng ngồi phải có ghế đỡ; chỉnh theo lưới đã biến dạng bởi rig, không theo lưới gốc | Mặt ngồi khớp mặt dưới mông; nhân vật không giao với bàn |
| Bóng đèn hiện xuyên chao đèn | Asset xuất vật liệu `BLENDED` thì đặt `"opaque": true` | Still không thấy vật bên trong chao |
| Vệt sáng cắt khúc trên mặt bàn | Nguồn sáng của đèn bàn đặt **dưới** chao, không đặt trên đỉnh chao | Mặt bàn không có mảng sáng hình lạ |

Ngoại lệ chủ kênh đã duyệt cho `s001` (2026-12-10), không tự áp dụng cho shot khác:
- Spot trong đèn bàn `6 W`, góc `120°`.
- Tắt backface culling riêng cho chao đèn (ngoại lệ của mục 2).
- Camera đi `0.51 m` trong 5.5 s (vượt mức ở `BLENDER_EEVEE_SPEC.md` mục 5.2).

---

## 10. Ba lỗi cứng: bóng nhựa, đèn hiện cục trắng, camera vọt lố

Đã vá trong code. Không gỡ các bản vá này.

| Lỗi | Phòng tránh | Nơi thực thi | Cách kiểm tra |
| --- | --- | --- | --- |
| Mannequin, gỗ, đất sét bóng như nhựa | **Anti-Plastic Pass:** quét mọi material nhập vào; không phải kim loại, kính hoặc emission thì `Roughness = max(current, 0.72)`, `Coat Weight = 0.0`. Riêng đầu và tay mannequin ép `#585E64`, `Roughness = 0.82` | `look.anti_plastic()`, gọi trong `build_shot.place_assets()` | Still không có vệt bóng gắt trên da, gỗ |
| Đèn phụ trợ hiện thành cục trắng trong khung hoặc trên mặt bóng | **Anti-White-Blob:** mọi đèn `Area`, `Point`, `Spot` đặt `obj.visible_camera = False`, `obj.visible_glossy = False` | `look.shield_light()`, gọi trong `look.make_light()` và đèn đỏ sa bàn | Still không thấy hình vuông hoặc đốm trắng của đèn |
| Camera vọt lố qua điểm đích rồi giật lại | **AUTO_CLAMPED:** mọi f-curve camera dùng `BEZIER` với `handle_left_type` và `handle_right_type` là `AUTO_CLAMPED` | `camera_rig.clamp_fcurves()` | Phát shot, camera không dội ở đầu hoặc cuối |

Luật máy quay đầy đủ: `core/CAMERA_AND_TRANSITION_BIBLE.md`.

---

## 11. Zero Primitive Hero và 17 loại cảnh

| Lỗi | Phòng tránh | Nơi thực thi |
| --- | --- | --- |
| Phòng trống một tấm plane | `01`, `02`, `05`, `16` bắt buộc asset `"role": "architecture"`; cấm `environment.wall` | `scene_types.validate_shot()` |
| Người, vải nặn bằng khối | Cấm `patient`; asset `"role": "character"` phải có ít nhất 1500 đỉnh | `scene_types.validate_shot()`, `build_shot.place_assets()` |
| Animation đi lại bị trượt chân, xuyên vật | `16` bắt buộc `freeze_pose_frame`; rig được nướng thành mesh tĩnh | `build_shot.freeze_pose()` |
| Vật liệu tạo sau bước import vẫn bóng nhựa | `enforce_anti_plastic_pass()` là bước cuối mọi shot 3D. Không gỡ | `build_shot.main()` |
| Hai shot 3D liền nhau lặp máy | `validate_camera_sequence()` | `build_shot.load_shot()` |
| Hình lệch chuẩn kênh | So still với đúng tấm trong `research/ref_frames/master_bible/` | Bước `--still` |

Cú pháp đủ của shot 3D: phần đầu `blender_kit/scripts/build_shot.py`.
