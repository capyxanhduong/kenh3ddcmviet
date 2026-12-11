# Remotion 2.5D Spec

Composition `1920 x 1080 @ 30 fps`. Code nằm trong `remotion_kit/src/`:
- `components/fern/` — 8 component 2.5D
- `overlays/` — 5 lớp overlay
- `styles/` — token màu, font, motion

Đặc tả này là nguồn chuẩn. Tên prop, tên file và giá trị phải khớp với `.claude/skills/remotion-25d-composer/SKILL.md`.

---

## 1. Dữ liệu đầu vào

| File | Dùng cho |
| --- | --- |
| `01_script/storyboard.json` | Component, props, skin, transition, SFX cue |
| `02_audio/transcript_sync.json` | `startFrame`, `durationInFrames` của từng shot |
| `01_script/sources.json` | `SourceCitation`, `TopRightBadge`, `CensorPixelMask` |
| `01_script/credits.json` | `EndCreditsPanel` |
| `03_blender/renders/<shot_id>/` | Shot 3D (chuỗi PNG, Remotion đọc qua `OffthreadVideo` sau khi đóng gói thành mp4) |

**Thời lượng luôn lấy từ `transcript_sync.json`.** `duration_sec` trong storyboard chỉ là ước lượng để lập kế hoạch.

---

## 2. Token

### 2.1 Màu

```ts
// remotion_kit/src/styles/tokens.ts
export const color = {
  investigation: {
    bg: '#0B1418',
    panel: '#111315',
    red: '#D92B2B',
    blue: '#0066FF',
    teal: '#1E6B7B',
    paper: '#E8E0CF',
    ink: '#111111',
  },
  scienceHistory: {
    crtBg: '#050A06',
    phosphorGreen: '#39FF14',
    phosphorAmber: '#FFB000',
    woodDark: '#2A1E16',
    paper: '#D9CBB0',
  },
  rig: {
    redAccent: '#FF1E2D',
    blueAccent: '#0066FF',
  },
} as const;
```

### 2.2 Font (hỗ trợ đủ dấu tiếng Việt)

```ts
// remotion_kit/src/styles/fonts.ts
import {loadFont as loadInter} from '@remotion/google-fonts/Inter';
import {loadFont as loadMontserrat} from '@remotion/google-fonts/Montserrat';
import {loadFont as loadMono} from '@remotion/google-fonts/JetBrainsMono';
import {loadFont as loadSerif} from '@remotion/google-fonts/Merriweather';

export const fonts = {
  sans: loadInter('normal', {subsets: ['vietnamese', 'latin']}).fontFamily,
  display: loadMontserrat('normal', {subsets: ['vietnamese', 'latin']}).fontFamily,
  mono: loadMono('normal', {subsets: ['vietnamese', 'latin']}).fontFamily,
  serif: loadSerif('normal', {subsets: ['vietnamese', 'latin']}).fontFamily,
};
```

| Vai trò | Font | Dùng cho |
| --- | --- | --- |
| Sans | Inter | Tiêu đề thẻ, nhãn bản đồ, chữ trên báo |
| Display | Montserrat | Tiêu đề lớn, số chương |
| Mono | JetBrains Mono | HUD, số liệu, công thức, timecode |
| Serif | Merriweather | Trích dẫn, tiêu đề chương, Polaroid caption |

Không dùng font ngoài bộ này để giữ hệ thống thống nhất.

### 2.3 Motion

```ts
// remotion_kit/src/styles/motion.ts
import {Easing} from 'remotion';

export const motion = {
  push: {from: 1.0, to: 1.04},                       // CameraRig
  ease: Easing.bezier(0.22, 1, 0.36, 1),              // cubic-bezier(0.22, 1, 0.36, 1)
  enterFrames: 12,
  exitFrames: 8,
  staggerFrames: 4,
  spring: {damping: 200, stiffness: 120, mass: 0.8},
  grain: {opacity: 0.05, min: 0.04, max: 0.06},
} as const;
```

Quy tắc animation:
- Mọi giá trị tính từ `useCurrentFrame()` và `interpolate` hoặc `spring`. Không dùng CSS transition hay animation thời gian thực.
- Không dùng `Math.random()`. Ngẫu nhiên dùng `random(seed)` của Remotion để render lại ra cùng kết quả.

---

## 3. Kiểu chung

```ts
export type Norm = number;   // tọa độ chuẩn hóa 0..1 theo khung 1920 x 1080
export type Frame = number;  // frame tính từ đầu shot

export type ShotProps<T> = T & {
  shotId: string;
  durationInFrames: number;
  skin: 'investigation' | 'science_history';
};
```

---

## 4. Shell chung: `CameraRig`

Mọi shot 2.5D nằm trong `CameraRig`, để không có khung nào đứng yên.

```ts
type CameraRigProps = {
  children: React.ReactNode;
  durationInFrames: number;
};
```

Hành vi: `scale` từ `1.00` đến `1.04` trong suốt `durationInFrames`, easing `motion.ease`. Không xoay, không dịch chuyển.

---

## 5. Tám component

### 5.1 `ChapterSplatterCard` — skin `investigation`

```ts
type ChapterSplatterCardProps = {
  chapterNumber: 1 | 2 | 3 | 4;
  title: string;
  items?: {label: string; icon: 'chess' | 'skull' | 'cash' | 'flask'}[];
  activeIndex?: number;
};
```

Hành vi:
- Giấy xé trượt vào trong `enterFrames`.
- Vết sơn nở bằng mask hình tròn lệch, `0 → 100%` trong 14 frame.
- Số chương dập xuống bằng `spring`.
- Các mục `items` vào lệch nhau `staggerFrames`. Mục `activeIndex` sáng đỏ `#D92B2B`; các mục khác mờ `40%`.

### 5.2 `PressHighlightCard` — skin `investigation`

```ts
type PressHighlightCardProps = {
  outlet: string;                 // "EL PAÍS", "The New York Times", "DEA", "WSJ"
  headline: string;
  date: string;                   // YYYY-MM-DD
  excerpt?: string;
  highlights: string[];           // chuỗi con phải nằm trong headline hoặc excerpt
  tiltDeg?: number;               // mặc định -4
  sourceId: string;               // khớp id trong sources.json
};
```

Hành vi:
- Tờ báo trượt vào và xoay tới `tiltDeg`.
- Từ frame 18, nét cọ đỏ quét trái sang phải bằng `clip-path`. Mỗi highlight cách nhau 10 frame.
- Chữ được dựng lại bằng text thật, không chụp ảnh tờ báo thật.

### 5.3 `TacticalVectorMap` — skin `investigation` (`modern-dark`) hoặc `science_history` (`vintage`)

```ts
type TacticalVectorMapProps = {
  mapSrc: string;                                  // SVG trong public/maps/
  variant: 'modern-dark' | 'vintage';
  regions?: {id: string; path: string; startFrame: Frame}[];   // vùng sáng đỏ
  markers: {id: string; label: string; x: Norm; y: Norm; appearAtFrame: Frame}[];
  arcs?: {from: string; to: string; startFrame: Frame; endFrame: Frame}[];  // cung di chuyển
  sourceId: string;
};
```

Hành vi:
- `modern-dark`: nền tối, vùng sáng đỏ fade-in, cung vẽ bằng `stroke-dashoffset`.
- `vintage`: nền giấy cũ, chấm đỏ và mũi tên, không glow.
- Marker bật bằng `spring`, kèm vòng ping `scale 1 → 2.2`, opacity `0.6 → 0`.
- Luôn kèm `TopRightBadge` = `Simplified visualization`.

### 5.4 `PhosphorCrtHud` — skin `science_history`

```ts
type PhosphorCrtHudProps = {
  phosphor: 'green' | 'amber';
  mode: 'bars' | 'columns' | 'formula' | 'globe' | 'blast';
  title: string;                                        // "EXPLOSIVE FORCES"
  data?: {label: string; value: number; unit: string}[];// bars, columns
  formula?: string;                                     // "[EXPLOSIVE POWER]^1/3 ∝ [BLAST RADIUS]"
  shockwaveLaps?: number;                               // mode globe, mặc định 3
  sourceId: string;
};
```

Hành vi:
- Màn hình bật từ một đường ngang sáng (`scaleY 0.01 → 1` trong 10 frame).
- `bars` và `columns`: cột mọc lệch `staggerFrames`, số đếm lên bằng `interpolate`.
- `formula`: gõ từng ký tự, mỗi ký tự 1 frame.
- `globe`: vòng sóng chạy đúng `shockwaveLaps` vòng quanh địa cầu.
- `blast`: vòng tròn bán kính tăng theo `^(1/3)` của sức nổ, dùng cho đối chiếu bán kính.
- Phủ scanline (`repeating-linear-gradient`, chu kỳ 3 px) và glow (`text-shadow` 0 0 8 px cùng màu phosphor).

### 5.5 `UnitScaleGrid` — skin `science_history` — **bắt buộc dùng `<canvas>`**

```ts
type UnitScaleGridProps = {
  unitValue: number;          // 100 → mỗi ký hiệu là 100 người; 1 → mỗi chấm là một đơn vị
  symbol: 'cross' | 'dot';    // † hoặc •
  fromTotal: number;          // ví dụ 6600
  toTotal: number;            // ví dụ 660000
  legend: string;             // "† = 100 người chết"
  zoomStartFrame: Frame;
  zoomEndFrame: Frame;
  sourceId: string;
};
```

Quy tắc chịu tải:
- Số ký hiệu hiển thị = `Math.round(total / unitValue)`. Với `660000 / 100` là `6600` ký hiệu, với `503` là `503` chấm.
- Tổng số ký hiệu tối đa vẽ trong một frame: `20000`. Quá thì gộp: mỗi ô vẽ một ký hiệu đại diện cho `ceil(n / 20000)` đơn vị, và ghi chú legend.
- Vẽ trong `useLayoutEffect` theo `frame`, một lần `ctx.clearRect` + vẽ lại mỗi frame. Không tạo node DOM cho từng ký hiệu.
- `total` nội suy theo thang log từ `fromTotal` đến `toTotal` trong `[zoomStartFrame, zoomEndFrame]`.
- Ô lưới co lại để toàn bộ lưới vừa khung (`cellSize = floor(min(W/cols, H/rows))`).
- Bộ đếm hiển thị `total` làm tròn theo `toLocaleString('vi-VN')`.

### 5.6 `LaserEvidenceBoard` — skin `investigation`

```ts
type LaserEvidenceBoardProps = {
  nodes: {id: string; label: string; imageSrc: string; x: Norm; y: Norm; blurEyes?: boolean}[];
  links: {from: string; to: string; color: 'red' | 'blue'; startFrame: Frame}[];
  focusNodeId?: string;
  sourceId: string;
};
```

Hành vi:
- Ảnh ghim vào lệch nhau `staggerFrames`, bóng đổ nhỏ.
- Tia laser vẽ trong 10 frame bằng `stroke-dashoffset`, glow `drop-shadow` cùng màu.
- Đỏ và xanh mang nghĩa theo `color`; khai nghĩa đó trong script trước khi dùng.
- `blurEyes: true` đặt dải mờ ngang mắt (cấp mannequin 2 như El Mencho).
- Camera 2.5D (`CameraRig`) lướt về `focusNodeId` trong 24 frame.

### 5.7 `DroneInfraredHud` — skin `investigation`

```ts
type DroneInfraredHudProps = {
  platformLabel: string;      // "MQ-Reaper"
  footageSrc: string;
  timecode: string;           // "00:00:00:00"
  targets: {x: Norm; y: Norm; w: Norm; h: Norm; label: string; lockAtFrame: Frame}[];
  sourceId: string;
};
```

Hành vi:
- Ảnh đen trắng đảo kiểu hồng ngoại (`filter: grayscale(1) invert(1)` kết hợp tint).
- Rung nhẹ `±1 px`, nhịp ngẫu nhiên có seed.
- Khung ngắm co vào mục tiêu trong 12 frame rồi nhấp nháy `2 Hz` sau `lockAtFrame`.
- Luôn kèm `TopRightBadge` = `Simplified visualization` nếu footage là dựng lại.

### 5.8 `PolaroidDeskScene` — skin `science_history`

```ts
type PolaroidDeskSceneProps = {
  photos: {src: string; caption: string; x: Norm; y: Norm; rotationDeg: number; dropAtFrame: Frame; sourceId: string}[];
  stamps?: {text: string; photoIndex: number; atFrame: Frame}[];
  radioSubtitle?: {original: string; translation: string; startFrame: Frame; endFrame: Frame; language: string};
};
```

Hành vi:
- Ảnh rơi xuống bàn bằng `spring`, bóng đổ co lại khi chạm.
- Dấu mộc `stamps`: `scale 1.6 → 1.0` trong 6 frame, rồi rung khung `±4 px` trong 3 frame.
- `radioSubtitle`: chữ gõ kiểu máy đánh chữ, phát sáng amber. Dòng `original` là nguyên văn; dòng `translation` tiếng Việt hiện bên dưới.
- Nền bàn gỗ `#2A1E16` với vân gỗ bằng gradient.

---

### 5.9 `TestimonyQuoteCard` — skin `investigation`

```ts
type TestimonyQuoteCardProps = {
  photoSrc: string;      // chân dung trong thư mục tập; hiển thị đen trắng
  name: string;          // nhãn giấy xé dưới ảnh
  quote: string;         // đúng nguyên văn hoặc bản dịch đã xác nhận
  highlight?: string;    // cụm từ khóa nằm trong quote
  attribution: string;   // lời khai của ai
  date: string;
  sourceId: string;
};
```

Hành vi: chân dung viền giấy xé bên trái; bên phải là lời khai kẹp giữa hai gạch ngang trắng `2px`; thanh sáng đỏ `rgba(217, 56, 41, 0.45)`, `blur(8px)` chạy sau cụm `highlight`; tên và ngày bên dưới. Bố cục hiện hành: mục 8.

### 5.10 `TornNameTag` — nhãn trên shot sa bàn

Khai trong shot (thường là shot 3D `diorama_maquette`), không phải component riêng:

```json
"name_tags": [{"label": "Clairvius Narcisse", "x": 0.5, "y": 0.34, "appearAtFrame": 5}]
```

Nền đen `#111111`, viền giấy xé trắng, mũi nhọn trỏ xuống. `x`, `y` (0–1) là đầu mũi nhọn, đặt ngay trên đầu nhân vật.

### 5.11 `TransitionOverlay`

Đọc `transition_out` (`BLACK_BEAT`, `FOG_WIPE`, `FLASH_STING`, `MATCH_MOTION`) và `transition_out_variant` của shot đứng trước điểm cắt, phát SFX từ `audio_kit/sfx/` (`npm run render:episode` tự chép vào thư mục tập). Thông số: `core/CAMERA_AND_TRANSITION_BIBLE.md` mục 4.

---

## 6. Năm lớp overlay toàn cục

Xếp từ dưới lên. Đặt trong `remotion_kit/src/overlays/`.

| # | Overlay | Vị trí | Props |
| --- | --- | --- | --- |
| 1 | `CensorPixelMask` | Vùng khai trong `sources.json` (`censor_boxes`) | `{boxes: {x,y,w,h: Norm; start: Frame; end: Frame}[]; pixelSize: number}` |
| 2 | `FilmGrainOverlay` | Toàn khung | `{opacity: number; seed: string}` |
| 3 | `SourceCitation` | Dưới trái, cách mép `48 px`, chữ `13 px`, opacity `0.75` | `{text: string; startFrame: Frame; endFrame: Frame}` |
| 4 | `TopRightBadge` | Trên phải, cách mép `48 px` | `{kind: 'Simplified visualization' \| 'AD'; startFrame: Frame; endFrame: Frame}` |
| 5 | `EndCreditsPanel` | Khung dọc bên trái, rộng `32%`, nền đen `60%` | `{roles: {role: string; roleVi: string; names: string[]}[]}` |

Ngoài năm lớp trên còn có `ForeignQuoteBubble` (mục 7), đặt trong từng shot có lời ngoại ngữ, không phải lớp toàn cục.

Chi tiết:

- **`CensorPixelMask`:** pixelate bằng `ctx.drawImage` thu nhỏ rồi phóng lại với `imageSmoothingEnabled = false`, kích thước ô `32 px`. Bật trong khoảng `start`–`end` của từng hộp.
- **`FilmGrainOverlay`:** nhiễu tĩnh, `opacity` trong khoảng `0.04–0.06`, mặc định `0.05`. Đổi hạt mỗi frame bằng `random(`${seed}-${frame}`)`.
- **`SourceCitation`:** lấy `source_label` từ `sources.json`. Chữ `Inter`, màu `#FFFFFF`.
- **`TopRightBadge`:** nền `#000000` opacity `0.6`, chữ `#FFFFFF` `13 px`, bo góc `4 px`.
- **`EndCreditsPanel`:** hiện trong 40 frame cuối, trượt từ phải vào. Vai trò bằng `serif` tiếng Anh, tên bằng `sans`.

---

## 7. `ForeignQuoteBubble`

Dùng khi shot có lời gốc không phải tiếng Việt.

```ts
type ForeignQuoteBubbleProps = {
  original: string;
  translation: string;
  language: 'de' | 'ru' | 'es' | 'en' | string;
  speaker: string;
  year?: string;
  style: 'typewriter' | 'subtitle';
  startFrame: Frame;
  endFrame: Frame;
};
```

- `style: 'typewriter'`: gõ theo tốc độ giọng gốc (từ `transcript_sync` nếu có), chữ `mono`, phát sáng amber.
- `style: 'subtitle'`: phụ đề sạch, hiện song song nguyên văn và bản dịch.
- Khi bubble đang hiện, VO tiếng Việt đã nghỉ sẵn trong file thu. Pipeline không xử lý VO riêng cho bubble (xem `core/AUDIO_AND_SYNC_SPEC.md` mục 7).

---

## 8. Xuất file

| Đầu ra | Đường dẫn | Định dạng |
| --- | --- | --- |
| Shot 2.5D | `04_remotion/<shot_id>.mp4` | H.264, CRF 16, `yuv420p` |
| Lớp overlay toàn tập | `04_remotion/overlay.mov` | ProRes 4444, có alpha |
| Video đã ghép cho master | `04_remotion/out.mp4` | H.264, CRF 16 (đầu vào `master_assemble.py`) |

Lệnh render overlay có alpha:

```powershell
npx remotion render overlay overlay.mov --codec=prores --prores-profile=4444 --pixel-format=yuva444p10le
```

Lệnh render một shot 2.5D:

```powershell
npx remotion render <CompositionId> ..\..\episodes\<tập>\04_remotion\<shot_id>.mp4 --codec=h264 --crf=16
```

Composition id bằng `shot_id` (ví dụ `s003`).

---

## 8. Chín cảnh 2.5D theo master_bible (thay hành vi cũ khi mâu thuẫn)

Màu nằm ở `BIBLE` trong `src/styles/theme.ts`. Tên prop chuẩn là type trong từng file `src/components/fern/`. Mọi cảnh cần `sourceId`.

| `scene_type` | Component | Props chính (dấu `?` là tùy chọn) |
| --- | --- | --- |
| `08` | `TacticalVectorMap` | `mapSrc`, `variant`, `markers` (có thể rỗng), `regions?`, `arcs?`, `zoomTo?` |
| `09` | `VintageMapPins` | `mapSrc`, `photos`, `route?`, `routeStartFrame?`, `textureSrc?` |
| `10` | `DocumentHighlight` | `before`, `keyPhrase`, `after`, `highlightStartFrame?` |
| `11` | `TestimonyQuoteCard` | `photoSrc`, `name`, `quote`, `attribution`, `date`, `highlight?`, `recordLabel?` |
| `12` | `RelationshipBoard` | `left`, `right` (`photoSrc`, `name`, `role`), `linkLabel` |
| `13` | `DataChartStat` | `points`, `markers?`, `xTicks?`, `yMax?`, `unit?` |
| `14` | `ArchivalMediaFrame` | `photoSrc`, `caption?`, `rotationDeg?`, `textureSrc?` |
| `15` | `SplitScreenComparison` | `leftSrc` (still 3D), `rightSrc` (ảnh thật), `leftLabel?`, `rightLabel?` |
| `17` | `EvidenceBoardPan` | `items`, `links`, `waypoints` (`atFrame`, `x`, `y`, `zoom`), `boardScale?` |

Chữ trong `DocumentHighlight`, lời khai và số liệu phải lấy từ nguồn thật; không dùng chữ giả lấp chỗ.
