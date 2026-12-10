#!/usr/bin/env python3
"""Làm sạch giọng đọc thô trước khi đưa vào whisper_to_sync.py.

Ví dụ (PowerShell, một dòng):
    python pipeline/vo_prep.py episodes/ep01
    python pipeline/vo_prep.py --input ban_thu.wav --output vo.wav

Dạng đầu đọc <tập>/02_audio/vo_raw.wav và ghi <tập>/02_audio/vo.wav.

Chuỗi xử lý FFmpeg:
    highpass 80 Hz        cắt ù trầm
    afftdn                khử ồn nền nhẹ
    acompressor           giữ giọng đều
    loudnorm (hai lượt)   -16 LUFS, true peak -1.5 dBTP

Không cắt bỏ khoảng lặng: độ dài file được giữ nguyên, vì khoảng lặng trong giọng thu
quyết định thời lượng các shot lặng.
"""
import argparse
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

TARGET_I, TARGET_TP, TARGET_LRA = -16.0, -1.5, 11.0
TOLERANCE = 1.0
CLEAN = ",".join([
    "highpass=f=80",
    "afftdn=nr=10:nf=-40:tn=1",
    "acompressor=threshold=-20dB:ratio=3:attack=15:release=200:knee=4",
])
LOUDNORM = f"loudnorm=I={TARGET_I}:TP={TARGET_TP}:LRA={TARGET_LRA}"


def fail(message):
    sys.exit(f"LỖI: {message}")


def ffmpeg(args):
    result = subprocess.run(["ffmpeg", "-y", "-hide_banner", "-nostats", *args],
                            capture_output=True, text=True, encoding="utf-8", errors="replace")
    if result.returncode:
        fail(f"ffmpeg thất bại:\n{result.stderr[-1500:]}")
    return result.stderr


def duration(path):
    result = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)],
        capture_output=True, text=True)
    try:
        return float(result.stdout.strip())
    except ValueError:
        fail(f"không đọc được {path}, file có phải âm thanh không?")


def measure(path, prefilter=""):
    chain = ",".join(f for f in (prefilter, f"{LOUDNORM}:print_format=json") if f)
    log = ffmpeg(["-i", str(path), "-vn", "-af", chain, "-f", "null", "-"])
    block = re.search(r"\{[^{}]*\"input_i\"[^{}]*\}", log)
    if not block:
        fail("không đo được loudness")
    return json.loads(block.group(0))


def process(source, target):
    stats = measure(source, CLEAN)
    if stats["input_i"] in ("-inf", "inf"):
        fail(f"{source} im lặng hoàn toàn")
    second_pass = (f"{LOUDNORM}:linear=true"
                   f":measured_I={stats['input_i']}:measured_TP={stats['input_tp']}"
                   f":measured_LRA={stats['input_lra']}:measured_thresh={stats['input_thresh']}"
                   f":offset={stats['target_offset']}")
    length = duration(source)
    target.parent.mkdir(parents=True, exist_ok=True)
    temp = target.with_name(target.stem + ".tmp.wav")
    ffmpeg(["-i", str(source), "-vn",
            "-af", f"{CLEAN},{second_pass},aresample=48000,apad=whole_dur={length:.3f},atrim=0:{length:.3f}",
            "-c:a", "pcm_s24le", str(temp)])
    temp.replace(target)


def main():
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("episode", type=Path, nargs="?", help="thư mục tập, ví dụ episodes/ep01")
    parser.add_argument("--input", type=Path, help="file giọng thô (thay cho <tập>/02_audio/vo_raw.wav)")
    parser.add_argument("--output", type=Path, help="file đầu ra (thay cho <tập>/02_audio/vo.wav)")
    parser.add_argument("--force", action="store_true", help="ghi đè file đầu ra đã có")
    args = parser.parse_args()

    if not args.episode and not (args.input and args.output):
        parser.error("cần thư mục tập, hoặc cả --input và --output")
    source = args.input or args.episode / "02_audio" / "vo_raw.wav"
    target = args.output or args.episode / "02_audio" / "vo.wav"

    if not shutil.which("ffmpeg") or not shutil.which("ffprobe"):
        fail("không thấy ffmpeg/ffprobe trong PATH")
    if not source.is_file():
        fail(f"không thấy file giọng thô {source}")
    if source.resolve() == target.resolve():
        fail("đầu vào và đầu ra trùng nhau; giữ bản thô riêng")
    if target.exists() and not args.force:
        fail(f"{target} đã tồn tại. Thêm --force nếu muốn ghi đè.")

    before = measure(source)
    process(source, target)
    after = measure(target)
    result = float(after["input_i"])
    print(f"Đã ghi {target}")
    print(f"  Loudness {before['input_i']} → {after['input_i']} LUFS, true peak {after['input_tp']} dBTP")
    print(f"  Thời lượng {duration(source):.2f}s → {duration(target):.2f}s")
    if abs(result - TARGET_I) > TOLERANCE:
        fail(f"loudness {result:.1f} LUFS lệch quá {TOLERANCE} LU so với {TARGET_I}. "
             "Bản thu có thể quá nhỏ hoặc có đỉnh đột biến.")


if __name__ == "__main__":
    main()
