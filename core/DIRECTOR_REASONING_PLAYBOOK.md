# DIRECTOR_REASONING_PLAYBOOK.md — Sổ Tay Suy Luận Đạo Diễn Tầng 1 (`script-architect`)

Tài liệu khóa cứng cho **Tầng 1 (Đạo diễn Kịch bản — Quyết định VẼ CÁI GÌ)** của kênh `kenh3ddcmviet`, đúc kết trực tiếp từ việc phân tích trọn bộ 3 video `@fern-tv` (`El Mencho`, `Tsar Bomba`, `Reinhard Heydrich`), 10 keyframe LEMMiNO và các phân đoạn Pink Panthers.

## 1. Nguyên Tắc Tối Thượng Của Đạo Diễn Tầng 1
1. **Kể chuyện trước, chọn hình sau**: Đọc từng câu thoại/nhịp cảm xúc của kịch bản rồi suy luận *"Khán giả cần thấy gì để hiểu ngay trong 1 giây và bị cuốn tiếp?"*.
2. **Đa dạng như `@fern-tv`, tối giản và sang**: Một video 12–18 phút (~100 shot) phải đan xen nhịp nhàng **~50% 3D Blender** (8 loại) và **~50% 2.5D Remotion** (9 loại). Tuyệt đối không chạy liên tục quá 3 shot cùng 1 loại cảnh.
3. **Ưu tiên 2 kỹ thuật "Lia máy dài không cắt vụn"**:
   - Hành động / hiện trường nhiều người → dùng **`16_3D_ACTION_TABLEAU`** (đóng băng pose, máy bay xuyên cảnh).
   - Mạng lưới 4+ nhân vật / địa điểm / manh mối dễ rối → dùng **`17_25D_EVIDENCE_BOARD_PAN`** (1 bảng nỉ đen dây đỏ, lia camera mượt theo giọng đọc).
4. **Không giới hạn đạo cụ (Topic-First)**: Chọn cảnh đắt nhất cho đề tài trước; thiếu asset nào thì Tầng 2 tự động săn bản `CC0`/`CC BY` (cấm `CC BY-NC`) và lưu vĩnh viễn vào `blender_kit/assets/`.

## 2. Ma Trận Suy Luận: Câu Thoại Kiểu Nào → Chọn Đúng Loại Cảnh Nào (17 Loại)

| Nhóm nội dung trong câu thoại | Mã loại cảnh chuẩn (`master_bible/`) | Cú máy / Chuyển động mặc định | Nhịp thời lượng |
| :--- | :--- | :--- | :--- |
| Thương lượng, họp kín, thẩm vấn, quyết định trong phòng | `01_3D_INTERIOR_ROOM` | `SLOW_PUSH_IN` hoặc `CREEPING_ORBIT` | 5–9s |
| Áp lực tập thể, tổ chức ngầm, 1 người nổi bật giữa đám đông | `02_3D_CROWD_SILHOUETTE` | `SLOW_PUSH_IN` xuyên hàng người | 4–7s |
| Giới thiệu nhân vật trung tâm, nghi phạm chính, cú twist danh tính | `03_3D_CHARACTER_PORTRAIT` | `SLOW_PUSH_IN` chậm (50mm) | 4–6s |
| Nhắc tên vật chứng, chất độc, hung khí, lá thư, món đồ định mệnh | `04_3D_HERO_PROP_MACRO` | `RACK_FOCUS_REVEAL` (65mm) | 3–6s |
| Mở đầu chương mới, chuyển địa điểm, thiết lập không gian/thời đại | `05_3D_EXTERIOR_SCENE` | `LONG_CONTINUOUS_SWEEP` | 5–8s |
| Giải thích nguyên lý khoa học, độc tố, vũ khí, cơ chế kỹ thuật | `06_3D_CUTAWAY_EXPLAINER` | `CREEPING_ORBIT` chậm quanh lõi | 6–12s |
| Tái hiện toàn cảnh diễn biến địa lý, đường đi nhân vật trong khu vực | `07_3D_DIORAMA_MAQUETTE` | `OVERHEAD_TILT_SHIFT` (85mm `f/1.2`) | 8–16s |
| Đánh dấu vùng ảnh hưởng, địa bàn, quy mô lãnh thổ, lộ trình xa | `08_25D_TACTICAL_MAP` | Zoom cận + loang mực đỏ mềm | 5–9s |
| Bối cảnh lịch sử cổ (trước 1980), nối 2 nhân vật qua địa điểm | `09_25D_VINTAGE_MAP_PINS` | Pan chậm trên mặt bàn bản đồ | 5–8s |
| Trích báo chí, hồ sơ mật, biên bản chính thức có 1 câu gây sốc | `10_25D_DOCUMENT_HIGHLIGHT` | Zoom nhẹ + bôi đỏ từng chữ | 4–7s |
| Lời khai trực tiếp của nhân chứng thật (có tên + mốc thời gian) | `11_25D_TESTIMONY_QUOTE_CARD` | Hiện ảnh giấy rách + sáng glow đỏ | 5–9s |
| So sánh đối đầu đúng 2 nhân vật (nạn nhân vs thủ phạm, 2 phe) | `12_25D_RELATIONSHIP_BOARD` | Hiện 2 khung ảnh + nối đường đỏ | 4–7s |
| Con số tăng vọt, thống kê nạn nhân, mốc thời gian leo thang | `13_25D_DATA_CHART_STAT` | Vẽ đường đỏ chạy từ trái sang phải | 4–7s |
| Nhấn mạnh 1 bức ảnh lịch sử thật, 1 cột mốc ngày tháng quan trọng | `14_25D_ARCHIVAL_MEDIA_FRAME` | Ken Burns siêu chậm trên bàn gỗ | 4–6s |
| Đối chiếu lời khai 3D với ảnh hiện trường thật để chứng minh góc nhìn | `15_25D_SPLIT_AND_POV_HUD` | Hiện song song 3D (FOV xanh) vs ảnh thật | 6–10s |
| Cảnh hành động, rượt đuổi, giằng co, phủ khăn, đối đầu kịch tính | `16_3D_ACTION_TABLEAU` | `LONG_CONTINUOUS_SWEEP` / `LOW_ANGLE_DREAD` | 6–14s |
| Tổng hợp mạng lưới 4+ nghi phạm, nhiều thành phố, chuỗi manh mối | `17_25D_EVIDENCE_BOARD_PAN` | Lia camera liên tục theo dây đỏ (0 cắt) | 10–20s |

## 3. Luật Nhịp Chuyển Cảnh Theo Mạch Kể
- **Mở chương mới / cú twist nặng**: `BLACK_BEAT` (`12f` + `sfx_low_thud.mp3`).
- **Chuyển giữa 3D (`01–07, 16`) và 2.5D (`08–15, 17`)**: `FOG_WIPE` (`14f` + `sfx_whoosh_soft.mp3`).
- **Chuyển sang ảnh tư liệu / hồ sơ / lời khai (`10, 11, 14`)**: `FLASH_STING` (`4f` + `sfx_projector_click.mp3`).
- **Trong cùng một cụm bối cảnh**: `HARD_CUT` (`0f`) hoặc giữ **1 cú máy liên tục (`LONG_CONTINUOUS_SWEEP`)** kéo dài `10–18s`.

## 4. Quy Trình Suy Luận Bắt Buộc Khi Tạo `storyboard.json` Cho Tập Mới
Trước khi xuất JSON, Đạo diễn Tầng 1 bắt buộc tự kiểm tra 4 câu hỏi:
1. Có đoạn nào > 15s bị lặp cùng 1 loại cảnh hoặc 2 shot 3D liên tiếp trùng `camera_move` không?
2. Đoạn nào nhiều nhân vật/manh mối có thể gom vào 1 cú lia dài `17_25D_EVIDENCE_BOARD_PAN` thay vì cắt vụn 5–6 shot?
3. Đoạn hành động cao trào đã chuyển sang `16_3D_ACTION_TABLEAU` (đóng băng pose + bay camera) chưa?
4. Mọi shot 3D đều có bối cảnh kiến trúc thật (cấm tường phẳng/khối hộp primitive) và đã liệt kê đủ danh sách asset cần săn chưa?
