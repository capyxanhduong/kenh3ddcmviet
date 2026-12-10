---
name: script-architect
description: Use when writing or revising an episode script for kenh3ddcmviet, or turning a topic or research notes into script.md (12–18 minutes, Vietnamese) and storyboard.json with [3D] / [2.5D] / [ARCHIVAL] scene tags and pattern-interrupt timing.
---

# Script Architect

## Đọc trước
1. `core/STYLE_BIBLE.md`
2. `research/04_pacing_and_script_patterns.md`
3. Mẫu: `episodes/ep00_template/01_script/`

## Đầu ra
Trong `episodes/<tập>/01_script/`: `script.md`, `storyboard.json`, `sources.json`.

## Quy trình

1. **Nguồn trước, câu chữ sau.** Lập `sources.json` cho mọi sự kiện, con số, trích dẫn. Chỗ chưa có nguồn ghi `[CẦN NGUỒN]` trong script và liệt kê cho người dùng. Không bịa.
2. **Dàn ý**: hook 45–60s, 4 chương, mỗi chương kết bằng câu hỏi treo.
3. **Viết `script.md`**: 1.800–2.500 từ. Mỗi đoạn mở bằng id và tag, ví dụ `**s014 [2.5D]**`.
4. **Chia cảnh**: mỗi cảnh một ý, độ dài theo bảng dưới.
5. **Sinh `storyboard.json`**. `vo_text` của các cảnh nối lại phải đúng bằng lời đọc trong `script.md`.
6. **Tự kiểm** theo checklist.

## Nhịp Pattern Interrupt (140 từ/phút)

| Tag | `type` | Thời lượng | Số từ mỗi cảnh |
| --- | --- | --- | --- |
| `[3D]` | `"3D"` | 4–7s | 9–16 |
| `[2.5D]` | `"2.5D"` | 3–6s | 7–14 |
| `[ARCHIVAL]` | `"ARCHIVAL"` | 2.5–5s | 6–12 |
| `[LẶNG]` | bất kỳ, `vo_text: ""` | 1.5–3s | 0 |

Không để quá 3 cảnh cùng `type` liên tiếp.

## Trường của một cảnh

| Trường | Áp dụng | Giá trị |
| --- | --- | --- |
| `id`, `chapter`, `type`, `vo_text`, `est_sec` | mọi cảnh | `chapter` 0 là hook |
| `source_ids` | mọi cảnh có sự kiện | id trong `sources.json` |
| `transition_in` | mọi cảnh | `cut`, `double_door`, `light_slat`, `tv_zoom`, `studio_zoom`, `map_to_street` |
| `labels` | khi cần | `Simplified visualization`, `AD` |
| `shot_description`, `lighting_rig`, `character_mode`, `camera` | `3D` | rig: `RIG_A_RED_BLUE`, `RIG_B_WARM_COLD`, `RIG_C_CHIAROSCURO`; mode: `mannequin`, `face_closeup`, `none`; camera: `{move, lens_mm, fstop}` với move `dolly_in`, `dolly_out`, `orbit` |
| `component`, `props` | `2.5D` | một trong 8 component, props theo `core/REMOTION_25D_SPEC.md` |

## Checklist
- [ ] Tổng 1.800–2.500 từ
- [ ] Khối hiện đại ≈ 75%, cổ điển (`RIG_C`, `PolaroidDeskScene`, bản đồ `vintage`) ≈ 25%
- [ ] `face_closeup` từ 2 đến 3 cảnh
- [ ] Có khoảng lặng sau mỗi con số lớn
- [ ] Mỗi `source_ids` tồn tại trong `sources.json`
- [ ] Mỗi đoạn `ARCHIVAL` có `clips[]` tương ứng trong nguồn của nó
- [ ] JSON hợp lệ: `python -m json.tool storyboard.json`
