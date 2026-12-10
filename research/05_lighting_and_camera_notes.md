# Ánh sáng, camera, chuyển cảnh

## 3 Lighting Rig

| Rig ID | Nguồn | Màu | Dùng khi |
| --- | --- | --- | --- |
| `RIG_A_RED_BLUE` | El Mencho | Đỏ `#FF1E2D` vs xanh dương `#0066FF` | Xung đột, truy bắt, hai phe |
| `RIG_B_WARM_COLD` | Biggest Nuke | Đèn bàn `2700K–3200K` vs ánh lạnh `6500K+` | Phòng họp, quyết định chính trị, phòng thí nghiệm |
| `RIG_C_CHIAROSCURO` | Heydrich | Một nguồn cứng, rim sắc, volumetric fog | Lịch sử, âm mưu, khoảnh khắc cá nhân |

Thông số dựng cụ thể nằm ở `core/BLENDER_EEVEE_SPEC.md`.

## Camera

- **Luôn chuyển động chậm**: dolly hoặc orbit. Không có shot 3D đứng yên.
- Depth of field `f/1.8–f/2.8`, lấy nét vào đạo cụ hoặc đầu nhân vật.

| Chuyển động | Biên độ cho shot 4–7s | Dùng khi |
| --- | --- | --- |
| Dolly in | Tiến 5–12% khoảng cách tới chủ thể | Tăng căng thẳng, lộ chi tiết |
| Dolly out | Lùi 5–12% | Lộ quy mô, cô lập nhân vật |
| Orbit | Xoay 6–15° quanh chủ thể | Cảnh đối thoại, đạo cụ |

Biên độ trong bảng là giá trị khởi điểm của repo, chỉnh sau khi xem render thử.

## Physical 3D Wipes

Chuyển cảnh bằng **vật thể có thật trong cảnh**, không dùng hiệu ứng wipe phẳng.

| `transition_in` | Mô tả | Nguồn |
| --- | --- | --- |
| `double_door` | Cửa đôi xanh đóng ngang che hangar | Biggest Nuke |
| `tv_zoom` | Zoom vào TV cổ, sang đoạn `AD` | Biggest Nuke |
| `studio_zoom` | Zoom vào phòng thu âm, sang đoạn `AD` | El Mencho |
| `light_slat` | Thanh chắn ánh sáng quét ngang khung | Heydrich |
| `map_to_street` | Zoom từ bản đồ đen trắng xuống đường phố | Heydrich |
| `cut` | Cắt thẳng (mặc định) | — |

Asset dùng lại đặt trong `blender_kit/transitions/`.
