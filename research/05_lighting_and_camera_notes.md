# Ánh sáng, camera, chuyển cảnh

Thông số Blender cụ thể (công suất, vị trí đèn) nằm ở `core/BLENDER_EEVEE_SPEC.md`. File này giải thích **chọn cái gì và vì sao**.

## 1. Ba Lighting Rig

| ID | Tên | Nguồn tham chiếu | Công thức | Cảm giác |
| --- | --- | --- | --- | --- |
| `RIG_A_CHIAROSCURO` | Chiaroscuro | Heydrich | Một key cứng + rim sắc + volumetric fog, không fill | Bí mật, định mệnh, lịch sử |
| `RIG_B_RED_BLUE` | Dual-color | El Mencho (`part_005 00:08`, `part_011 01:01`) | Rim đỏ `#FF1E2D` đối xanh dương `#0066FF` | Xung đột, truy đuổi, hai phe |
| `RIG_C_COLD_WAR` | Cold War | Biggest Nuke (`part_003`) | Đèn bàn `2700K–3200K` đối ánh lạnh `6500K+` | Quyền lực, tính toán, phòng kín |

### Chọn rig theo nội dung

| Nội dung shot | Rig |
| --- | --- |
| Một người một mình trước quyết định | A |
| Đạo cụ định mệnh (thuốc, radio, thư) | A |
| Đột kích, đấu súng, đối đầu | B |
| Phòng điều khiển, giám sát | B |
| Họp kín, ra lệnh, ký văn bản | C |
| Phòng thí nghiệm, kỹ thuật | C |

Trong một tập, rig A là phần lớn của khối 25% cổ điển; rig B và C thuộc khối 75% hiện đại.

## 2. Micro-Set `1–2m²`

Chỉ dựng phần ống kính thấy: một góc bàn, một đoạn tường, một mảng đường.

Lý do:
- **VRAM.** 8GB chứa thoải mái một set nhỏ với texture tốt, không chứa nổi cả tòa nhà.
- **Tốc độ.** Ít hình học, ít bóng đổ.
- **Thẩm mỹ.** DOF nông xóa phần xa, nên chi tiết ở đó vô ích.

Công thức một set: 1 vật hero + 3–7 đạo cụ phụ + sàn + tối đa 2 mảng tường + 1 rig.

## 3. Ống kính và độ sâu trường ảnh

| Loại shot | Tiêu cự | Khẩu | Ghi chú |
| --- | --- | --- | --- |
| Cận mặt | 85mm | `f/1.8–f/2.0` | Lấy nét vào mắt |
| Cận đạo cụ / bàn tay | 65–85mm | `f/1.8–f/2.2` | Hậu cảnh tan hẳn |
| Bán thân | 50–65mm | `f/2.0–f/2.8` | |
| Cảnh phòng | 24–35mm | `f/2.8` | Thấy bố cục không gian |

Quy tắc: `50–85mm` cho cận cảnh, `24–35mm` cho cảnh phòng, khẩu luôn trong `f/1.8–f/2.8`.

## 4. Camera luôn chuyển động

Không có shot 3D đứng yên. Chuyển động chậm đến mức người xem cảm thấy chứ không để ý.

| Kiểu | Biên độ | Dùng khi |
| --- | --- | --- |
| `dolly_in` | `0.1–0.3m` trong 5 giây | Tăng căng thẳng, lộ chi tiết |
| `dolly_out` | `0.1–0.3m` trong 5 giây | Lộ bối cảnh, cô lập nhân vật |
| `orbit` | `3°–8°` | Đạo cụ, nhân vật ngồi, tạo parallax |

Shot dài hoặc ngắn hơn 5 giây thì co giãn biên độ dolly theo tỷ lệ để vận tốc giữ nguyên (`0.02–0.06 m/s`). Nội suy tuyến tính, chuyển động đã bắt đầu từ frame đầu và chưa dừng ở frame cuối, nên cắt cảnh không bị khựng.

## 5. Bốn kỹ thuật Physical 3D Wipe / Map-to-3D

Chuyển cảnh bằng **vật có thật trong thế giới phim**.

### 5.1 `door_wipe` — cửa đóng
- Tham chiếu: cửa đôi giấy tường xanh ở Kremlin che hangar tên lửa (Biggest Nuke, `part_001 00:02`–`00:04`).
- Cách dựng: hai mesh cửa sát camera, trượt hoặc khép vào giữa trong khoảng 2 giây. Shot sau mở đầu ở nơi mới.
- SFX: `sfx_door_slam`.

### 5.2 `light_slat` — thanh chắn ánh sáng
- Tham chiếu: Heydrich, `part_000`–`part_005`.
- Cách dựng: dải tối hoặc dải sáng quét ngang khung trong 10–15 frame; đổi cảnh lúc dải che kín nhất.
- SFX: `sfx_whoosh_soft`.

### 5.3 `zoom_into_object` — chui vào vật thể
- Tham chiếu: zoom vào TV cổ sang quảng cáo `odoo` (Biggest Nuke, `part_002 01:24`); zoom vào phòng thu sang quảng cáo `Zocdoc` (El Mencho, `part_002 01:15`).
- Cách dựng: dolly nhanh dần tới màn hình hoặc cửa kính cho đến khi nó lấp đầy khung, cắt vào nội dung bên trong.
- SFX: `sfx_tv_static`.

### 5.4 `map_to_3d` — từ bản đồ xuống mặt đất
- Tham chiếu: từ bản đồ đen trắng xuống đường phố Prague (Heydrich, `part_005`).
- Cách dựng: bản đồ 2.5D phóng vào tọa độ; shot 3D bắt đầu top-down, hạ và ngẩng camera. Khớp tâm khung giữa hai shot.
- SFX: `sfx_whoosh_deep`.

Ngoài bốn loại trên, mặc định là `cut`. Dùng tối đa khoảng một wipe mỗi phút để chúng còn gây chú ý.

Asset dùng lại đặt trong `blender_kit/transitions/`.
