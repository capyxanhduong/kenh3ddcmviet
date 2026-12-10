# Chính sách asset 3D — kenh3ddcmviet

Áp dụng cho mọi file trong `blender_kit/` (nhân vật, micro-set, rig, chuyển cảnh, texture, HDRI, animation) và mọi asset 3D tải từ ngoài.

Kênh kiếm tiền, nên mọi asset phải cho phép dùng thương mại. Đây là luật bắt buộc, không phải gợi ý.

## 1. Giấy phép được phép

| Nguồn / giấy phép | Trạng thái | Ghi chú |
| --- | --- | --- |
| Poly Haven (CC0) | Được dùng | Không cần ghi công, vẫn ghi vào `sources.json` |
| Mixamo | Được dùng | Chỉ dùng trong Blender và video, không bán lại asset thô |
| Sketchfab, giấy phép `CC BY` hoặc `CC Attribution` | Được dùng | Phải ghi công trong `blender_kit/CREDITS.md` |
| Sketchfab, giấy phép `CC0` | Được dùng | Không cần ghi công |
| Bất kỳ giấy phép có `NonCommercial`, `CC BY-NC`, `CC BY-NC-SA`, `CC BY-NC-ND`, `NC` | **Cấm tuyệt đối** | Xem mục 2 và 3 |
| Giấy phép `TODO`, `UNKNOWN`, rỗng, hoặc không đọc được | **Cấm** | Theo CLAUDE.md mục 5.2: dừng và hỏi chủ kênh, không đoán |
| Giấy phép "free to use", "for personal use", "editorial only" | **Cấm** | Không rõ thương mại, coi như cấm |

## 2. Quy trình trước khi tải

1. Mở `blender_kit/NONCOMMERCIAL_BLOCKLIST.md`. Nếu asset có tên hoặc ID trùng dòng nào trong đó, không tải.
2. Đọc giấy phép trên trang nguồn, không đọc từ tên file hay mô tả bên thứ ba.
3. Nếu giấy phép có `NonCommercial` hoặc `NC`: không tải. Báo chủ kênh ngay với tên asset và URL.
4. Nếu giấy phép không rõ: dừng, hỏi chủ kênh.
5. Nếu hợp lệ: ghi entry vào `episodes/<tập>/01_script/sources.json` với `license` thật, rồi mới tải.

## 3. Xử lý khi đã tải nhầm

1. Xóa file khỏi `blender_kit/` ngay lập tức.
2. Thêm một dòng vào `blender_kit/NONCOMMERCIAL_BLOCKLIST.md`: tên, URL hoặc ID, giấy phép, ngày phát hiện.
3. Kiểm tra mọi `.blend` và tập đã dùng asset đó. Nếu asset đã vào cảnh, thay bằng asset hợp lệ trước khi render.
4. Báo chủ kênh về việc đã xóa và thay thế.

## 4. Ghi công

- Mọi asset CC BY đang dùng trong một tập phải có một dòng trong `blender_kit/CREDITS.md`.
- Cuối tập, copy các dòng của tập đó vào mô tả YouTube.
- Asset CC0 không cần ghi công nhưng vẫn ghi trong `sources.json`.

## 5. Ràng buộc kỹ thuật

- Không commit file asset nặng (`.blend`, `.fbx`, `.glb`, texture lớn). `.gitignore` đã chặn media; asset `.blend` dùng lại được commit khi đã qua kiểm tra giấy phép.
- Không đưa asset vào `blender_kit/` trước khi có entry trong `sources.json`.
