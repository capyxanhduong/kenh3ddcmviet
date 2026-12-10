# FFmpeg: lệnh và filter graph chuẩn

Tài liệu tra cứu nhanh khi debug âm thanh và hình. Cấu trúc filter khớp với `pipeline/archival_prep.py` và `pipeline/master_assemble.py`, và đã được kiểm chứng bằng FFmpeg **9.0.2** trên máy này. Các số liệu như tọa độ hộp che hay độ dài clip trong ví dụ chỉ để minh họa. Khi đổi thông số trong script, đổi cả ở đây.

Quy ước: đường dẫn ví dụ là tương đối từ thư mục gốc repo, lệnh viết cho PowerShell một dòng.

---

## 1. Thông số đích

| Thông số | Giá trị |
| --- | --- |
| Video | 1920 x 1080, 30 fps, `yuv420p`, dải màu `tv` |
| Video codec | H.264, CRF 16, preset `slow` |
| Audio | AAC, 320 kbps, 48 kHz, stereo |
| Loudness tích hợp | −14 LUFS (sai số ±1 LU) |
| True peak | −1.0 dBTP |
| Loudness range | 11 LU |

---

## 2. Đo loudness

```powershell
ffmpeg -hide_banner -nostats -i episodes/ep01/05_master/final_ep01.mp4 -vn -af loudnorm=I=-14:TP=-1.0:LRA=11:print_format=json -f null -
```

Đọc `input_i` (LUFS), `input_tp` (dBTP), `input_lra` (LU) trong khối JSON ở cuối log.

---

## 3. Tư liệu archival (`archival_prep.py`)

Với mỗi nguồn, script dựng filter graph sau. Ví dụ dưới đây có một hộp che, tương ứng `censor_boxes` với `x=0.4, y=0.2, w=0.2, h=0.25, start=0, end=4`:

```
[0:v]fps=30,split[a][b];
[a]scale=1920:1080:force_original_aspect_ratio=increase,crop=1920:1080,boxblur=20:2,eq=brightness=-0.25[bg];
[b]scale=1920:1080:force_original_aspect_ratio=decrease[fg];
[bg][fg]overlay=(W-w)/2:(H-h)/2,setsar=1[v0];
[v0]split[base0][cut0];
[cut0]crop=384:270:768:216,pixelize=w=32:h=32[pix0];
[base0][pix0]overlay=768:216:enable='between(t,0.0,4.0)'[v1];
[v1]noise=alls=8:allf=t+u,format=yuv420p,setrange=tv[out]
```

Lệnh đầy đủ cho một clip ảnh (ví dụ `src003`):

```powershell
ffmpeg -y -v error -ss 0 -i episodes/ep01/archival/raw/so_ghi_chep.jpg -t 4.0 -filter_complex "<graph ở trên>" -map "[out]" -an -c:v libx264 -crf 16 -preset slow -pix_fmt yuv420p episodes/ep01/archival/prepared/src003.mp4
```

Ghi chú:
- `setrange=tv` là bắt buộc với ảnh JPG. Không có nó, file ra `yuvj420p` (dải màu đầy đủ).
- `pixelize` tạo khối pixel; `w=32:h=32` là kích thước khối theo pixel của vùng crop.
- Hộp che phải nằm trong khung 0–1 và thời gian phải nằm trong `clip_duration_sec`. Script kiểm tra trước.

---

## 4. Dựng stem SFX từ cue (`master_assemble.py`)

Mỗi cue là một input riêng, đặt đúng thời điểm bằng `adelay` (mili giây), chỉnh gain bằng `volume`:

```
[0:a]aresample=48000,aformat=sample_fmts=fltp:channel_layouts=stereo,asplit=2[f0_0][f0_1];
[f0_0]volume=-10dB,adelay=0:all=1,asetpts=N/SR/TB[df0_0];
[f0_1]volume=-12dB,adelay=300:all=1,asetpts=N/SR/TB[df0_1];
[1:a]aresample=48000,aformat=sample_fmts=fltp:channel_layouts=stereo,asplit=1[f1_0];
[f1_0]volume=-14dB,adelay=5900:all=1,asetpts=N/SR/TB[df1_0];
[df0_0][df0_1][df1_0]amix=inputs=3:normalize=0:duration=longest,apad=whole_dur=56.700,atrim=0:56.700[out]
```

Ghi chú:
- Trước `asplit`, script cắt đoạn lặng đầu file bằng `atrim=start=<giây>,asetpts=PTS-STARTPTS`. Sau `adelay` bắt buộc có `asetpts=N/SR/TB`, nếu không độ trễ bị mất khi đã cắt bằng `atrim`.
- `normalize=0` giữ nguyên gain của từng cue. Nếu bật `normalize`, `amix` tự chia nhỏ theo số input và làm sai gain.
- Đồ thị dài được ghi ra file (`sfx_graph.txt`) và đọc bằng `-/filter_complex <file>`, tránh giới hạn độ dài dòng lệnh của Windows.

---

## 5. Trộn bốn stem (`master_assemble.py`)

Chuỗi trộn đầy đủ:

```
[0:a]aresample=48000,aformat=sample_fmts=fltp:channel_layouts=stereo,highpass=f=80,volume=-1.80dB,apad=whole_dur=56.700,atrim=0:56.700,asplit=3[vo][k1][k2];
[1:a]aresample=48000,aformat=sample_fmts=fltp:channel_layouts=stereo,volume=-6dB,apad=whole_dur=56.700,atrim=0:56.700[amb];
[2:a]aresample=48000,aformat=sample_fmts=fltp:channel_layouts=stereo,volume=-8dB,apad=whole_dur=56.700,atrim=0:56.700[mus];
[3:a]aresample=48000,aformat=sample_fmts=fltp:channel_layouts=stereo,apad=whole_dur=56.700,atrim=0:56.700[sfx];
[amb][k1]sidechaincompress=threshold=0.02:ratio=8:attack=20:release=400[ambd];
[mus][k2]sidechaincompress=threshold=0.003:ratio=20:attack=20:release=400:mix=0.553[musd];
[vo][ambd][musd][sfx]amix=inputs=4:normalize=0:duration=longest[mix]
```

- Input 0 là VO, 1 là Ambience, 2 là Music, 3 là SFX.
- `volume=-1.80dB` là ví dụ. Giá trị thật do script tính: đưa VO về −18 LUFS trước khi trộn.
- Sidechain khóa theo `k1` và `k2`, là hai nhánh của VO sau high-pass. Ambience bị nén sâu; Music hạ `-7 dB` (`mix=0.553`, đo được `6,8 dB`).

**Độ giảm đo được:** trên tín hiệu test (sóng sin 80 Hz làm nền, VO giả đưa về −18 LUFS), sidechain giảm `16,9 dB`. Mục tiêu trong spec là `12–18 dB`.

Kiểm tra độ giảm trên tín hiệu test:

```powershell
ffmpeg -f lavfi -i "sine=f=220:r=48000:d=10" -af "loudnorm=I=-18:TP=-1.5,aresample=48000" key.wav
ffmpeg -f lavfi -i "sine=f=80:r=48000:d=10" -i key.wav -filter_complex "[0:a][1:a]sidechaincompress=threshold=0.02:ratio=8:attack=20:release=400[o]" -map "[o]" ducked.wav
ffmpeg -f lavfi -i "sine=f=80:r=48000:d=10" dry.wav
```

Chênh mức trung bình (`volumedetect`) giữa `ducked.wav` và `dry.wav` cho độ giảm.

---

## 6. Chuẩn hóa loudness hai lượt (`master_assemble.py`)

Lượt 1 đo (trên premix):

```powershell
ffmpeg -hide_banner -nostats -i premix.wav -af loudnorm=I=-14:TP=-1.0:LRA=11:print_format=json -f null -
```

Lượt 2 áp kết quả đo (chạy tự động trong script, giá trị lấy từ lượt 1):

```
loudnorm=I=-14:TP=-1.0:LRA=11:linear=true:measured_I=<input_i>:measured_TP=<input_tp>:measured_LRA=<input_lra>:measured_thresh=<input_thresh>:offset=<target_offset>,aresample=48000
```

`linear=true` giữ độ động của tín hiệu. Không có nó, `loudnorm` nén động và làm đổi chất âm.

---

## 7. Ghép video và audio

```powershell
ffmpeg -y -v error -i episodes/ep01/04_remotion/out.mp4 -i mix.wav -map 0:v:0 -map 1:a:0 -c:v libx264 -crf 16 -preset slow -pix_fmt yuv420p -c:a aac -b:a 320k -ar 48000 -movflags +faststart -t 56.700 episodes/ep01/05_master/final_ep01.mp4
```

- `-map 0:v:0 -map 1:a:0` chỉ lấy video từ input 0 và audio từ input 1. Audio gốc của input 0 (nếu có) bị bỏ.
- `-movflags +faststart` đưa metadata lên đầu file để phát ngay khi tải.
- `-t` cắt đúng thời lượng transcript. Script ghi thời lượng này trong log.
- Bản nháp nhanh có thể dùng `-c:v h264_nvenc -preset p7 -rc vbr -cq 16 -b:v 0`. Không dùng cho bản phát hành mặc định.

---

## 8. Lỗi thường gặp

| Triệu chứng | Nguyên nhân | Cách sửa |
| --- | --- | --- |
| `Error reinitializing filters`, `Input 1 width ... does not match` khi `hstack` | Các input khác kích thước | Scale về cùng kích thước trước khi ghép |
| Ảnh ra `yuvj420p` | Dải màu `pc` từ JPG không được đổi | Thêm `setrange=tv` và `-pix_fmt yuv420p` |
| `Could not open encoder before EOF` | Filter graph lỗi, encoder không nhận frame | Chạy với `-v verbose`, đọc dòng đầu tiên báo lỗi |
| Âm thanh nhỏ bất thường sau `amix` | `normalize` mặc định đang bật | Đặt `normalize=0` |
| Lệnh quá dài trên Windows | Giới hạn độ dài dòng lệnh | Ghi đồ thị ra file, dùng `-/filter_complex <file>` |
| Loudness lệch sau master | Thiếu `linear=true` ở lượt 2 | Dùng đúng chuỗi ở mục 6 |
