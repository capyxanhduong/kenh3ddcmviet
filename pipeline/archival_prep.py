#!/usr/bin/env python3
"""Chuẩn hóa tư liệu archival theo sources.json.

Ví dụ (PowerShell, một dòng):
    python pipeline/archival_prep.py --sources episodes/ep01/01_script/sources.json --input-dir episodes/ep01 --output-dir episodes/ep01/archival/prepared

Với mỗi nguồn có type archival_*:
  1. Kiểm tra: giấy phép, độ dài clip 2.5–6.0 s, vùng che hợp lệ, file có tồn tại.
  2. Cắt clip từ clip_in_sec trong clip_duration_sec.
  3. Đưa về 1920x1080, 30 fps, yuv420p, nền mờ nếu lệch tỷ lệ.
  4. Pixelate đúng censor_boxes (nếu needs_censor), thêm grain nhẹ, bỏ tiếng.

Đầu ra: <output-dir>/<source_id>.mp4. Quy tắc: core/COMPLIANCE_AND_CITATIONS.md mục 2–3.
--dry-run chỉ kiểm tra và in kế hoạch, không gọi FFmpeg.
"""
import argparse
import json
import shutil
import subprocess
import sys
from pathlib import Path

WIDTH, HEIGHT, FPS = 1920, 1080, 30
MIN_SEC, MAX_SEC = 2.5, 6.0
PIXEL = 32
GRAIN = 8
BAD_LICENSE = {"", "TODO", "UNKNOWN"}
IMAGE_SUFFIXES = {".jpg", ".jpeg", ".png", ".webp", ".bmp", ".tif", ".tiff"}


def validate(source, input_dir):
    errors = []
    sid = source["id"]
    license_value = str(source.get("license", "")).strip()
    if license_value.upper() in BAD_LICENSE:
        errors.append(f"{sid}: license không hợp lệ ({license_value!r})")

    clip = source.get("clip_duration_sec")
    if not isinstance(clip, (int, float)) or not MIN_SEC <= clip <= MAX_SEC:
        errors.append(f"{sid}: clip_duration_sec={clip!r}, phải trong {MIN_SEC}–{MAX_SEC} s")
    if source.get("clip_in_sec", -1) < 0:
        errors.append(f"{sid}: clip_in_sec không được âm")
    if not source.get("used_in"):
        errors.append(f"{sid}: used_in trống, không biết tư liệu dùng cho shot nào")

    path = input_dir / str(source.get("file") or "")
    if not source.get("file") or not path.is_file():
        errors.append(f"{sid}: không thấy file {source.get('file')!r} trong {input_dir}")

    boxes = source.get("censor_boxes", [])
    if source.get("needs_censor") and not boxes:
        errors.append(f"{sid}: CENSOR_BOXES_EMPTY — needs_censor là true nhưng không có censor_boxes")
    for box in boxes:
        x, y, w, h = box["x"], box["y"], box["w"], box["h"]
        if min(x, y) < 0 or w <= 0 or h <= 0 or x + w > 1 + 1e-9 or y + h > 1 + 1e-9:
            errors.append(f"{sid}: censor_box ngoài khung 0–1: {box}")
        if box["start"] < 0 or box["end"] <= box["start"] or box["end"] > clip + 1e-9:
            errors.append(f"{sid}: censor_box có thời gian ngoài clip: {box}")
    return errors


def build_graph(source):
    """Trả về (chuỗi filter_complex, danh sách hộp che)."""
    boxes = source.get("censor_boxes", [])
    chain = [
        f"[0:v]fps={FPS},split[a][b]",
        f"[a]scale={WIDTH}:{HEIGHT}:force_original_aspect_ratio=increase,crop={WIDTH}:{HEIGHT},"
        f"boxblur=20:2,eq=brightness=-0.25[bg]",
        f"[b]scale={WIDTH}:{HEIGHT}:force_original_aspect_ratio=decrease[fg]",
        "[bg][fg]overlay=(W-w)/2:(H-h)/2,setsar=1[v0]",
    ]
    last = "v0"
    for i, box in enumerate(boxes):
        x = int(box["x"] * WIDTH) // 2 * 2
        y = int(box["y"] * HEIGHT) // 2 * 2
        w = max(int(box["w"] * WIDTH) // 2 * 2, PIXEL)
        h = max(int(box["h"] * HEIGHT) // 2 * 2, PIXEL)
        chain.append(f"[{last}]split[base{i}][cut{i}]")
        chain.append(f"[cut{i}]crop={w}:{h}:{x}:{y},pixelize=w={PIXEL}:h={PIXEL}[pix{i}]")
        chain.append(f"[base{i}][pix{i}]overlay={x}:{y}:enable='between(t,{box['start']},{box['end']})'[v{i + 1}]")
        last = f"v{i + 1}"
    chain.append(f"[{last}]noise=alls={GRAIN}:allf=t+u,format=yuv420p,setrange=tv[out]")
    return ";".join(chain)


def ffmpeg_command(source, input_dir, out):
    path = input_dir / source["file"]
    duration = str(source["clip_duration_sec"])
    if path.suffix.lower() in IMAGE_SUFFIXES:
        inputs = ["-loop", "1", "-framerate", str(FPS), "-i", str(path)]
    else:
        inputs = ["-ss", str(source["clip_in_sec"]), "-i", str(path)]
    return ["ffmpeg", "-y", "-v", "error", *inputs, "-t", duration,
            "-filter_complex", build_graph(source), "-map", "[out]", "-an",
            "-c:v", "libx264", "-crf", "16", "-preset", "slow", "-pix_fmt", "yuv420p", str(out)]


def main():
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--sources", type=Path, required=True, help="đường dẫn sources.json")
    parser.add_argument("--input-dir", type=Path, required=True,
                        help="thư mục gốc để nối với trường file, thường là thư mục tập")
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    try:
        data = json.loads(args.sources.read_text(encoding="utf-8-sig"))
    except (OSError, json.JSONDecodeError) as error:
        sys.exit(f"LỖI: không đọc được {args.sources}: {error}")
    sources = [s for s in data.get("sources", []) if s.get("type", "").startswith("archival_")]
    if not sources:
        print("Không có nguồn archival nào trong sources.json.")
        return

    errors = [e for s in sources for e in validate(s, args.input_dir)]
    if errors:
        sys.exit("LỖI:\n  " + "\n  ".join(errors))

    if not args.dry_run and not shutil.which("ffmpeg"):
        sys.exit("LỖI: không thấy ffmpeg trong PATH")
    if not args.dry_run:
        args.output_dir.mkdir(parents=True, exist_ok=True)

    for source in sources:
        out = args.output_dir / f"{source['id']}.mp4"
        boxes = len(source.get("censor_boxes", []))
        print(f"{source['id']} → {out.name}: clip {source['clip_duration_sec']} s, "
              f"{boxes} hộp che, dùng cho {', '.join(source['used_in'])}")
        if args.dry_run:
            continue
        result = subprocess.run(ffmpeg_command(source, args.input_dir, out))
        if result.returncode:
            sys.exit(f"LỖI: ffmpeg thất bại với {source['id']}")
    print("Dry-run: không lỗi." if args.dry_run else f"Đã tạo {len(sources)} file trong {args.output_dir}")


if __name__ == "__main__":
    main()
