# STYLE BIBLE — kenh3ddcmviet

Phim tài liệu điều tra 3D tiếng Việt, 12–18 phút, xem "giờ cơm". File này là nguồn chuẩn cho mọi quyết định phong cách. Khi file khác mâu thuẫn với file này, file này thắng và file kia phải được sửa.

Nguồn tham chiếu: 3 video của `@fern-tv` đã phân tích trong `research/01`–`03`.

---

## 1. Công thức chốt cứng: 75% / 25%

| Khối | Tỷ trọng | Tham chiếu | Đặc trưng nhận dạng |
| --- | --- | --- | --- |
| Hệ thống / Hiện đại | **75%** | `El Mencho` + `Biggest Nuke` | Rim đỏ/xanh (`red_blue_tension`) hoặc đèn ấm/lạnh (`modern_teal`); collage hồ sơ; CRT số liệu; lưới đơn vị; bản đồ tối |
| Điện ảnh cổ điển | **25%** | `Heydrich` | Chiaroscuro (`warm_investigation`); bàn gỗ và Polaroid; bản đồ cổ; đạo cụ cận cảnh; volumetric fog |

**Cách đo:** tổng thời lượng shot dùng `warm_investigation` chia cho tổng thời lượng shot 3D trong tập, trong khoảng `22–28%`. Đây là kiểm tra bắt buộc trong `script-architect`.

**Ghi chú:** shot 2.5D không có look preset. Khi đo 75/25, chỉ tính shot 3D.

---

## 2. Nhân vật: 85% mannequin, 15% cận mặt

Mannequin có 3 cấp, khai báo bằng `character_level` trong `storyboard.json`:

| Cấp | Tên | Mô tả | Tỷ trọng mục tiêu | Ví dụ |
| --- | --- | --- | --- | --- |
| 1 | Mannequin trơn | Không mặt, màu xám (lính, nạn nhân, đám đông) hoặc trắng (nhân vật có tên) | ~60% | Lính trong hangar, đám đông |
| 2 | Mannequin nhận diện | Không mặt, có một dấu hiệu nhận diện: kính, tóc, cà vạt đỏ, dải làm mờ mắt | ~25% | `Sakharov` (tóc + kính), `Khrushchev` (cà vạt đỏ), El Mencho (dải mờ) |
| 3 | Cận mặt biểu cảm | Gương mặt đầy đủ, cận cảnh, không che | **15%, tối đa 2–3 shot mỗi tập** | Bị bắt, bước ngoặt, cao trào |

Quy tắc:
- Cấp 1 + 2 chiếm **85%** thời lượng nhân vật 3D. Cấp 3 chiếm **15%**, và **không quá 3 shot** mỗi tập.
- Ba shot cấp 3 được chọn theo thứ tự: **Hook** (nếu có gương mặt quan trọng), **bước ngoặt**, **cao trào kết**. Shot thứ tư không được thêm.
- Mỗi tập chỉ có một nhân vật trung tâm được giấu mặt. Gương mặt đó được lộ ở shot cấp 3 cuối cùng.
- Không dựng gương mặt biểu cảm của người có thật đã chết hoặc của nạn nhân. Nạn nhân luôn ở cấp 1.
- Cấp 2 dùng cùng một mesh thân với cấp 1; chỉ khác phụ kiện. Giữ đúng một dấu hiệu cho mỗi nhân vật suốt tập.

---

## 3. Hai skin 2.5D

Mỗi shot 2.5D thuộc đúng một skin, khai báo trong `style_skin` của storyboard (mức tập) hoặc trong `props.skin` (mức shot, khi cần đổi).

### 3.1 Skin `investigation` — Điều tra / Hiện đại

| Token | Giá trị |
| --- | --- |
| Nền | `#0B1418` |
| Panel | `#111315` |
| Đỏ nhấn | `#D92B2B` (nét cọ, tia laser) |
| Xanh nhấn | `#0066FF` |
| Teal phụ | `#1E6B7B` |
| Chất liệu | Giấy xé, vết sơn, báo nghiêng, bản đồ tối, ảnh mugshot |

Component: `ChapterSplatterCard`, `PressHighlightCard`, `TacticalVectorMap` (`variant: "modern-dark"`), `LaserEvidenceBoard`, `DroneInfraredHud`.

### 3.2 Skin `science_history` — Khoa học / Lịch sử

| Token | Giá trị |
| --- | --- |
| Nền CRT | `#050A06` |
| Phosphor xanh | `#39FF14` |
| Phosphor vàng | `#FFB000` |
| Gỗ tối (bàn) | `#2A1E16` |
| Chất liệu | Scanline, glow, chữ monospace; gỗ, Polaroid, dấu mộc, bản đồ giấy cổ |

Component: `PhosphorCrtHud`, `UnitScaleGrid`, `PolaroidDeskScene`, `TacticalVectorMap` (`variant: "vintage"`).

**Quy tắc:** một màn hình CRT chỉ dùng một màu phosphor. Không trộn `investigation` và `science_history` trong cùng một shot.

---

## 4. Nhịp xem "giờ cơm"

| Thông số | Giá trị |
| --- | --- |
| Thời lượng tập | `12–18 phút` |
| Số từ | `1.800–2.500` |
| Nhịp đọc | `135–145 từ/phút` |
| Hook | `0:00–0:50`, `10–15` shot, đổi góc mỗi `3–4s` |
| Shot 3D | `4–7s` |
| Shot 2.5D | `3–6s` |
| Shot archival | `2.5–5s` (trần `6s`) |
| Khoảng lặng | `1.5–3s`, cứ mỗi `2–3 phút` một lần, luôn sau con số lớn hoặc trước cú lật |

Người xem đang ăn phải hiểu câu chuyện khi không nhìn màn hình. Hình bổ trợ lời, không thay lời.

Chi tiết: `research/04_pacing_and_script_patterns.md`.

---

## 5. Ánh sáng và chuyển cảnh

Các look preset trong `blender_kit/look.py`, không tự thêm preset ngoài danh sách:

| Rig | Dùng khi |
| --- | --- |
| `warm_investigation` | Một người một mình, đạo cụ định mệnh, khoảnh khắc cá nhân |
| `red_blue_tension` | Đột kích, đối đầu, hai phe, phòng điều khiển |
| `modern_teal` | Họp kín, quyết định, phòng thí nghiệm, số liệu |

Chuyển cảnh vào (`transition_in`) chỉ dùng năm loại: `cut`, `door_wipe`, `light_slat`, `zoom_into_object`, `map_to_3d`. Mặc định là `cut`. Không quá một chuyển cảnh không phải `cut` mỗi phút.

Chuyển cảnh che khung (`transition_out`: `BLACK_BEAT`, `FOG_WIPE`, `FLASH_STING`, `MATCH_MOTION`) và sáu cú máy chuẩn: `core/CAMERA_AND_TRANSITION_BIBLE.md`.

---

Preset theo loại cảnh của `master_bible/` (cũng thuộc danh sách hợp lệ): `council_green`, `concrete_crowd`, `portrait_spot`, `macro_ember`, `overcast_street`, `slate_studio`, `tableau_dusk`, `diorama_maquette`. Chọn loại cảnh và thời lượng: `core/DIRECTOR_REASONING_PLAYBOOK.md` (thắng bảng nhịp ở mục 4 khi lệch). Chín component 2.5D hiện hành thay danh sách ở mục 3.

---

## 6. Camera

- Mọi shot 3D có chuyển động: `dolly_in`, `dolly_out` hoặc `orbit`. Không có shot đứng yên.
- Lens `50–85mm` cho cận cảnh, `24–35mm` cho cảnh phòng.
- Khẩu `f/1.8–f/2.8`.

Chi tiết: `core/BLENDER_EEVEE_SPEC.md` mục 5.

---

## 7. Dấu hiệu cố định trên màn hình

| Vị trí | Thành phần | Nội dung |
| --- | --- | --- |
| Dưới trái | `SourceCitation` | Nguồn ngắn, lấy từ `source_label` |
| Trên phải | `TopRightBadge` | `Simplified visualization` cho bản đồ, mô phỏng, dựng lại; `AD` cho đoạn tài trợ |
| Khung dọc bán trong suốt bên trái | `EndCreditsPanel` | 10 vai trò, cuối video |
| Ngoại ngữ gốc | `ForeignQuoteBubble` | Phụ đề bong bóng, giữ nguyên audio gốc |

---

## 8. Chất lượng render

Không hạ mẫu, độ phân giải, fps hay số bước để render nhanh hơn. Muốn đánh đổi chất lượng thì hỏi chủ kênh trước. Tăng tốc bằng cách chạy song song (tối đa 2 tiến trình Blender), không bằng cách giảm chất lượng.
