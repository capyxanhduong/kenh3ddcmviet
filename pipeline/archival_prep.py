#!/usr/bin/env python3
"""Cắt tư liệu theo sources.json: 2.5–6s, 1920x1080@30, che pixel, thêm grain.

    python pipeline/archival_prep.py episodes/<tập> [--dry-run]

Đầu ra: <tập>/archival/prepared/<scene_id>.mp4 (không có tiếng).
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
IMAGE_SUFFIXES = {".jpg", ".jpeg", ".png", ".webp", ".bmp", ".tif", ".tiff"}


def check(source, clip, episode):
    """Trả về danh sách lỗi của một đoạn cắt."""
    errors = []
    where = f"{source['id']} → {clip.get('scene_id', '?')}"
    if str(source.get("license", "")).strip().upper() in ("", "TODO", "UNKNOWN"):
        errors.append(f"{where}: chưa khai giấy phép (license)")
    duration = clip.get("duration_sec", 0)
    if not MIN_SEC <= duration <= MAX_SEC:
        errors.append(f"{where}: duration_sec={duration}, phải trong {MIN_SEC}–{MAX_SEC}s")
    local = source.get("local_file")
    if not local or not (episode / local).is_file():
        errors.append(f"{where}: không thấy file {local}")
    for box in clip.get("censor", []):
        x, y, w, h = (box.get(k, -1) for k in ("x", "y", "w", "h"))
        if not (0 <= x < 1 and 0 <= y < 1 and 0 < w <= 1 - x + 1e-9 and 0 < h <= 1 - y + 1e-9):
            errors.append(f"{where}: vùng che ngoài khung {box}")
    return errors


def video_filter(source, clip):
    chain = [
        f"[0:v]fps={FPS},split[a][b]",
        f"[a]scale={WIDTH}:{HEIGHT}:force_original_aspect_ratio=increase,crop={WIDTH}:{HEIGHT},"
        f"boxblur=20:2,eq=brightness=-0.25[bg]",
        f"[b]scale={WIDTH}:{HEIGHT}:force_original_aspect_ratio=decrease[fg]",
        "[bg][fg]overlay=(W-w)/2:(H-h)/2,setsar=1[v0]",
    ]
    last = "v0"
    boxes = clip.get("censor", [])
    full_frame = not boxes and source.get("sensitivity", "none") != "none"
    if full_frame:
        chain.append(f"[{last}]pixelize=w={PIXEL * 2}:h={PIXEL * 2}[vfull]")
        last = "vfull"
    for i, box in enumerate(boxes):
        x, y = int(box["x"] * WIDTH) // 2 * 2, int(box["y"] * HEIGHT) // 2 * 2
        w = max(int(box["w"] * WIDTH) // 2 * 2, PIXEL)
        h = max(int(box["h"] * HEIGHT) // 2 * 2, PIXEL)
        start, end = box.get("start", 0), box.get("end", clip["duration_sec"])
        chain.append(f"[{last}]split[base{i}][cut{i}]")
        chain.append(f"[cut{i}]crop={w}:{h}:{x}:{y},pixelize=w={PIXEL}:h={PIXEL}[pix{i}]")
        chain.append(f"[base{i}][pix{i}]overlay={x}:{y}:enable='between(t,{start},{end})'[v{i + 1}]")
        last = f"v{i + 1}"
    chain.append(f"[{last}]noise=alls={GRAIN}:allf=t+u,format=yuv420p[out]")
    return ";".join(chain), full_frame


def command(episode, source, clip, out):
    path = episode / source["local_file"]
    if path.suffix.lower() in IMAGE_SUFFIXES:
        input_args = ["-loop", "1", "-i", str(path)]
    else:
        input_args = ["-ss", str(clip.get("in_sec", 0)), "-i", str(path)]
    graph, full_frame = video_filter(source, clip)
    return ["ffmpeg", "-y", "-v", "error", *input_args, "-filter_complex", graph, "-map", "[out]",
            "-t", str(clip["duration_sec"]), "-an", "-c:v", "libx264", "-crf", "14",
            "-preset", "slow", str(out)], full_frame


def main():
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("episode", type=Path)
    parser.add_argument("--dry-run", action="store_true", help="chỉ kiểm tra, không encode")
    args = parser.parse_args()

    path = args.episode / "01_script" / "sources.json"
    try:
        sources = json.loads(path.read_text(encoding="utf-8-sig"))["sources"]
    except (OSError, json.JSONDecodeError, KeyError) as error:
        sys.exit(f"LỖI: không đọc được {path}: {error}")

    jobs = [(s, c) for s in sources if s.get("type", "").startswith("archival_")
            for c in s.get("clips", [])]
    if not jobs:
        print("Không có đoạn archival nào trong sources.json")
        return

    errors = [e for s, c in jobs for e in check(s, c, args.episode)]
    if errors:
        sys.exit("LỖI:\n  " + "\n  ".join(errors))
    if not args.dry_run and not shutil.which("ffmpeg"):
        sys.exit("LỖI: không thấy ffmpeg trong PATH")

    out_dir = args.episode / "archival" / "prepared"
    if not args.dry_run:
        out_dir.mkdir(parents=True, exist_ok=True)
    for source, clip in jobs:
        out = out_dir / f"{clip['scene_id']}.mp4"
        cmd, full_frame = command(args.episode, source, clip, out)
        if full_frame:
            print(f"  CẢNH BÁO {clip['scene_id']}: nguồn nhạy cảm không khai vùng che → pixelate toàn khung")
        if args.dry_run:
            print(f"[dry-run] {source['id']} → {out}")
            continue
        if subprocess.run(cmd).returncode:
            sys.exit(f"LỖI: ffmpeg thất bại ở {clip['scene_id']}")
        print(f"Đã tạo {out}")


if __name__ == "__main__":
    main()
