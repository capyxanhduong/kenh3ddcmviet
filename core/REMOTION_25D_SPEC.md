# Remotion 2.5D Spec

Composition `1920x1080 @ 30fps`. Component nằm trong `remotion_kit/src/components/fern/`, overlay trong `remotion_kit/src/overlays/`, token trong `remotion_kit/src/styles/`.

Đây là đặc tả; mã React chưa được viết.

## 1. Dữ liệu đầu vào

- `01_script/storyboard.json`: cảnh nào dùng component nào, `props` là gì.
- `02_audio/transcript_sync.json`: `scenes[].startFrame`, `scenes[].durationInFrames`, `words[]`.

Thời lượng luôn lấy từ `transcript_sync.json`. `est_sec` trong storyboard chỉ để lập kế hoạch.

## 2. Motion Tokens

```ts
export const motion = {
  push: {from: 1.0, to: 1.04},          // mọi cảnh phóng chậm suốt thời lượng
  enterFrames: 12,
  exitFrames: 8,
  staggerFrames: 4,
  spring: {damping: 200, stiffness: 120, mass: 0.8},
} as const;

export const skins = {
  dossier: {bg: '#0B1418', red: '#FF1E2D', blue: '#0066FF', paper: '#E8E0CF', ink: '#111111'},
  crt: {bg: '#050A06', green: '#39FF14', amber: '#FFB000'},
} as const;
```

```ts
const scale = interpolate(frame, [0, durationInFrames - 1], [motion.push.from, motion.push.to]);
```

Mọi animation tính từ `useCurrentFrame()`. Không dùng CSS transition. Ngẫu nhiên dùng `random(seed)` của Remotion để render lặp lại được.

## 3. Kiểu chung

```ts
export type SceneProps<T> = T & {
  sceneId: string;
  durationInFrames: number;
};
type Norm = number; // tọa độ chuẩn hóa 0..1 theo khung 1920x1080
type Frame = number; // tính từ đầu cảnh
```

## 4. 8 component

### 4.1 `ChapterSplatterCard` (dossier)
```ts
type Props = {
  chapterNumber: number;
  title: string;
  items?: {label: string; icon: 'chess' | 'skull' | 'cash' | 'flask'}[];
  activeIndex?: number;
};
```
Animation: giấy xé trượt vào trong 12 frame, vết sơn nở bằng mask, số chương dập xuống bằng spring. Các `items` vào lệch nhau 4 frame; mục `activeIndex` sáng đỏ, mục khác mờ 40%.

### 4.2 `PressHighlightCard` (dossier)
```ts
type Props = {
  outlet: string;
  headline: string;
  date: string;
  excerpt?: string;
  highlights: string[];      // chuỗi con nằm trong headline hoặc excerpt
  tiltDeg?: number;          // mặc định -4
  sourceId: string;
};
```
Animation: tờ báo trượt vào và xoay tới `tiltDeg`; từ frame 18, nét cọ đỏ quét trái sang phải (`clip-path`), mỗi highlight cách nhau 10 frame. Dựng lại tiêu đề bằng chữ, ghi đúng nguyên văn nguồn, không giả giao diện thật của tờ báo.

### 4.3 `TacticalVectorMap` (dossier)
```ts
type Props = {
  mapSrc: string;            // SVG trong public/
  variant: 'modern-dark' | 'vintage';
  markers: {id: string; label: string; x: Norm; y: Norm; appearAtFrame: Frame}[];
  routes?: {from: string; to: string; startFrame: Frame; endFrame: Frame}[];
};
```
Animation: marker bật bằng spring kèm vòng ping; route vẽ dần bằng `stroke-dashoffset`. Luôn đi kèm nhãn `Simplified visualization`.

### 4.4 `PhosphorCrtHud` (crt)
```ts
type Props = {
  phosphor: 'green' | 'amber';
  mode: 'bars' | 'columns' | 'formula' | 'globe' | 'blast';
  title: string;                         // ví dụ "EXPLOSIVE FORCES"
  data?: {label: string; value: number; unit: string}[];
  formula?: string;                      // "[EXPLOSIVE POWER]^1/3 ∝ [BLAST RADIUS]"
  shockwaveLaps?: number;                // mode "globe", mặc định 3
};
```
Animation: màn hình bật từ một đường ngang; cột mọc lệch nhau 4 frame, số đếm lên; công thức gõ từng ký tự; `globe` cho vòng sóng chạy đủ `shockwaveLaps`. Phủ scanline và glow.

### 4.5 `UnitScaleGrid` (crt) — **bắt buộc dùng `<canvas>`**
```ts
type Props = {
  unitValue: number;         // 100 → mỗi ký hiệu là 100 người
  symbol: 'cross' | 'dot';
  fromTotal: number;         // 6600
  toTotal: number;           // 660000
  legend: string;            // "† = 100 người chết"
  zoomStartFrame: Frame;
  zoomEndFrame: Frame;
};
```
Vẽ trong `useLayoutEffect` theo `frame`. Số ký hiệu = `Math.round(total / unitValue)`, nội suy `total` theo thang log trong khoảng zoom, ô lưới co lại để toàn bộ vừa khung. Bộ đếm hiển thị `total` làm tròn. Không tạo một node DOM cho mỗi ký hiệu.

### 4.6 `LaserEvidenceBoard` (dossier)
```ts
type Props = {
  nodes: {id: string; label: string; imageSrc: string; x: Norm; y: Norm; blurEyes?: boolean}[];
  links: {from: string; to: string; color: 'red' | 'blue'; startFrame: Frame}[];
  focusNodeId?: string;
};
```
Animation: ảnh ghim vào lệch nhau 4 frame; tia laser vẽ trong 10 frame, có glow; camera 2.5D lướt về `focusNodeId`.

### 4.7 `DroneInfraredHud` (crt)
```ts
type Props = {
  platformLabel: string;     // "MQ-Reaper"
  footageSrc: string;
  timecode: string;
  targets: {x: Norm; y: Norm; w: Norm; h: Norm; label: string; lockAtFrame: Frame}[];
};
```
Animation: ảnh đen trắng đảo kiểu hồng ngoại, rung nhẹ; khung ngắm co vào mục tiêu trong 12 frame rồi nhấp nháy. Dữ liệu dựng minh họa phải gắn `Simplified visualization`.

### 4.8 `PolaroidDeskScene` (dossier, biến thể bàn gỗ)
```ts
type Props = {
  photos: {src: string; caption: string; x: Norm; y: Norm; rotationDeg: number; dropAtFrame: Frame}[];
  stamps?: {text: string; photoIndex: number; atFrame: Frame}[];
  radioSubtitle?: {original: string; translation: string; startFrame: Frame; endFrame: Frame};
};
```
Animation: ảnh rơi xuống bàn bằng spring, bóng co lại; dấu mộc dập (scale 1.6 → 1.0) kèm rung khung 3 frame; `radioSubtitle` gõ kiểu máy chữ, phát sáng.

## 5. 5 lớp overlay toàn cục

Xếp từ dưới lên:

| # | Overlay | Vị trí | Props |
| --- | --- | --- | --- |
| 1 | `CensorPixelMask` | Vùng cần che | `{regions: {x,y,w,h: Norm; startFrame; endFrame}[]; pixelSize: number}` |
| 2 | `FilmGrainOverlay` | Toàn khung | `{opacity: number /* mặc định 0.07 */; seed: string}` |
| 3 | `SourceCitation` | Dưới trái, cách mép 48px, chữ 20px, opacity 0.75 | `{sourceId: string; text: string}` |
| 4 | `CornerLabel` | Trên phải, cách mép 48px | `{kind: 'Simplified visualization' \| 'AD'}` |
| 5 | `EndCreditsPanel` | Khung dọc trái, rộng 32%, nền đen 60% | `{credits: {role: string; names: string[]}[]}` |

`FilmGrainOverlay` đổi seed mỗi frame bằng `random(`${seed}-${frame}`)`.

## 6. Xuất file

| Đầu ra | Đường dẫn | Định dạng |
| --- | --- | --- |
| Cảnh 2.5D | `04_remotion/<scene_id>.mp4` | H.264, CRF 16 |
| Lớp overlay cả tập (nguồn, nhãn, credits) | `04_remotion/overlay.mov` | ProRes 4444 có alpha |

```powershell
npx remotion render <CompositionId> overlay.mov --codec=prores --prores-profile=4444 --image-format=png --pixel-format=yuva444p10le
```
