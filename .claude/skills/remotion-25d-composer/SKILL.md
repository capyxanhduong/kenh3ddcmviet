---
name: remotion-25d-composer
description: Use when coding, assembling or rendering [2.5D] scenes and global overlays in Remotion for kenh3ddcmviet — builds the 8 dossier/CRT components and 5 overlays from storyboard.json and transcript_sync.json.
---

# Remotion 2.5D Composer

## Đọc trước
1. `core/STYLE_BIBLE.md` mục 3 (hai skin)
2. `core/REMOTION_25D_SPEC.md`

## Component và overlay

| Component (`remotion_kit/src/components/fern/`) | Skin |
| --- | --- |
| `ChapterSplatterCard`, `PressHighlightCard`, `TacticalVectorMap`, `LaserEvidenceBoard`, `PolaroidDeskScene` | `dossier` |
| `PhosphorCrtHud`, `UnitScaleGrid` (canvas), `DroneInfraredHud` | `crt` |

Overlay (`remotion_kit/src/overlays/`): `CensorPixelMask`, `FilmGrainOverlay`, `SourceCitation`, `CornerLabel`, `EndCreditsPanel`.

## Quy trình

1. Nếu `remotion_kit/` chưa có `package.json`, khởi tạo project Remotion tại đó trước (dùng skill `remotion:remotion-create` nếu có), giữ nguyên cấu trúc `src/`.
2. Chỉ code component mà storyboard của tập này dùng. Component đã có thì tái sử dụng.
3. Token màu và motion đặt ở `remotion_kit/src/styles/tokens.ts`, không viết mã màu rải rác.
4. Đăng ký composition theo cảnh: với mỗi cảnh `2.5D`, `id = scene.id`, `durationInFrames` lấy từ `transcript_sync.json`, `defaultProps = scene.props`.
5. Composition `Overlay` dài bằng cả tập, nền trong suốt:
   - `SourceCitation` cho mỗi cảnh có `source_ids` (text = `citation_short`), đặt theo `startFrame`.
   - `CornerLabel` cho cảnh có `labels`.
   - `EndCreditsPanel` ở đoạn cuối, dữ liệu `credits.json`.
6. `FilmGrainOverlay` và `CensorPixelMask` gắn **bên trong** từng cảnh 2.5D, không đưa vào lớp overlay trong suốt.
7. Xem still ở frame đầu, giữa, cuối của mỗi cảnh trước khi render.

```powershell
npx remotion still <scene_id> check.png --frame=45
```

## Đầu ra
- `episodes/<tập>/04_remotion/<scene_id>.mp4`
- `episodes/<tập>/04_remotion/overlay.mov` (ProRes 4444 có alpha)

## Quy tắc code
- Animation chỉ từ `useCurrentFrame()` + `interpolate` / `spring`. Không CSS transition, không `Math.random()`.
- Mọi cảnh có push `scale 1.00 → 1.04`.
- `UnitScaleGrid` vẽ bằng `<canvas>`.
- Chữ tiếng Việt: chọn font đủ dấu, load qua `@remotion/google-fonts` với subset `vietnamese`.
