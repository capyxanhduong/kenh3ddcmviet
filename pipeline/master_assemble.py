#!/usr/bin/env python3
"""Ghép video đã dựng với 4 stem âm thanh, chuẩn hóa -14 LUFS, xuất MP4 H.264 + AAC 320 kbps.

Ví dụ (PowerShell, một dòng):
    python pipeline/master_assemble.py --video episodes/ep01/04_remotion/out.mp4 --vo episodes/ep01/02_audio/vo.wav --ambience episodes/ep01/02_audio/stems/ambience.wav --music episodes/ep01/02_audio/stems/music.wav --transcript episodes/ep01/02_audio/transcript_sync.json --output episodes/ep01/05_master/final_ep01.mp4

Bốn stem: VO, Ambience, SFX, Music. VO, Ambience và Music bắt buộc. SFX lấy từ --sfx; nếu không có
thì dựng từ sfx_cues của --transcript. Thiếu cả hai thì dừng.

Chuỗi xử lý (chi tiết: core/AUDIO_AND_SYNC_SPEC.md mục 6, audio_kit/presets/ffmpeg_master.md):
  VO: highpass 80 Hz, đưa về -18 LUFS
  Ambience -6 dB, Music -8 dB. Khi có VO: Ambience duck sâu, Music hạ -7 dB
  Trộn 4 stem, chuẩn hóa hai lượt loudnorm I=-14, TP=-1.0, LRA=11
  Ghép với video, encode H.264 CRF 16 và AAC 320k

--dry-run chỉ kiểm tra đầu vào và in kế hoạch.
"""
import argparse
import json
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SFX_DIR = ROOT / "audio_kit" / "sfx"
TARGET_I, TARGET_TP, TARGET_LRA = -14.0, -1.0, 11.0
LOUDNESS_TOLERANCE = 1.0
VO_TARGET_LUFS = -18.0
AMBIENCE_DB, MUSIC_DB = -6, -8
DUCK = "sidechaincompress=threshold=0.02:ratio=8:attack=20:release=400"
# Nhạc nền hạ đúng -7 dB khi có giọng: nén gần hết phần "ướt", rồi trộn 55.3% với tín hiệu gốc
# (1 - 0.553 = 0.447 = -7 dB).
MUSIC_DUCK = "sidechaincompress=threshold=0.003:ratio=20:attack=20:release=400:mix=0.553"
NORMALIZE_IN = "aresample=48000,aformat=sample_fmts=fltp:channel_layouts=stereo"


def fail(message):
    sys.exit(f"LỖI: {message}")


def run_ffmpeg(*args, capture=False):
    cmd = ["ffmpeg", "-y", "-hide_banner", "-nostats"]
    if not capture:
        cmd += ["-v", "error"]
    result = subprocess.run(cmd + [str(a) for a in args], capture_output=capture,
                            text=True, encoding="utf-8", errors="replace")
    if result.returncode:
        detail = result.stderr[-1500:] if capture else "xem thông báo phía trên"
        fail(f"ffmpeg thất bại: {detail}")
    return result.stderr if capture else ""


def media_duration(path):
    result = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)],
        capture_output=True, text=True, encoding="utf-8")
    try:
        return float(result.stdout.strip())
    except ValueError:
        fail(f"không đọc được thời lượng của {path}")


def loudness(path):
    log = run_ffmpeg("-i", path, "-vn", "-af",
                     f"loudnorm=I={TARGET_I}:TP={TARGET_TP}:LRA={TARGET_LRA}:print_format=json",
                     "-f", "null", "-", capture=True)
    block = re.search(r"\{[^{}]*\"input_i\"[^{}]*\}", log)
    if not block:
        fail(f"không đo được loudness của {path}")
    return json.loads(block.group(0))


def lead_silence(path):
    """Số giây im lặng ở đầu file (sfx_low_thud: 2.08 s). Phải cắt thì tiếng mới rơi đúng cue."""
    log = run_ffmpeg("-i", path, "-af", "silencedetect=noise=-45dB:d=0.05", "-f", "null", "-", capture=True)
    starts = re.findall(r"silence_start: (-?[\d.]+)", log)
    ends = re.findall(r"silence_end: ([\d.]+)", log)
    if starts and ends and float(starts[0]) <= 0.01:
        return float(ends[0])
    return 0.0


def build_sfx_stem(cues, total, work):
    """Dựng stem SFX từ sfx_cues. Trả về đường dẫn wav hoặc None nếu không có file nào."""
    missing = sorted({c["file"] for c in cues if not (SFX_DIR / c["file"]).is_file()})
    if missing:
        print(f"  CẢNH BÁO thiếu file SFX trong audio_kit/sfx/ (bỏ qua các cue này): {', '.join(missing)}")
    usable = [c for c in cues if (SFX_DIR / c["file"]).is_file()]
    if not usable:
        return None

    files = sorted({c["file"] for c in usable})
    graph, labels = [], []
    for i, name in enumerate(files):
        uses = [c for c in usable if c["file"] == name]
        taps = [f"f{i}_{k}" for k in range(len(uses))]
        trim = f"atrim=start={lead_silence(SFX_DIR / name):.3f},asetpts=PTS-STARTPTS"
        graph.append(f"[{i}:a]{NORMALIZE_IN},{trim},asplit={len(uses)}" + "".join(f"[{t}]" for t in taps))
        for tap, cue in zip(taps, uses):
            delay = round(cue["time"] * 1000)
            graph.append(f"[{tap}]volume={cue['gain_db']}dB,adelay={delay}:all=1,asetpts=N/SR/TB[d{tap}]")
            labels.append(f"[d{tap}]")
    graph.append("".join(labels) + f"amix=inputs={len(labels)}:normalize=0:duration=longest,"
                 f"apad=whole_dur={total:.3f},atrim=0:{total:.3f}[out]")

    script = work / "sfx_graph.txt"
    script.write_text(";\n".join(graph), encoding="utf-8")
    inputs = [a for name in files for a in ("-i", str(SFX_DIR / name))]
    out = work / "sfx.wav"
    run_ffmpeg(*inputs, "-/filter_complex", str(script), "-map", "[out]", "-c:a", "pcm_f32le", str(out))
    return out


def mix(vo, ambience, music, sfx, total, work):
    vo_gain = VO_TARGET_LUFS - float(loudness(vo)["input_i"])
    print(f"  VO: chỉnh {vo_gain:+.1f} dB để đạt {VO_TARGET_LUFS} LUFS")
    graph = ";".join([
        f"[0:a]{NORMALIZE_IN},highpass=f=80,volume={vo_gain:.2f}dB,"
        f"apad=whole_dur={total:.3f},atrim=0:{total:.3f},asplit=3[vo][k1][k2]",
        f"[1:a]{NORMALIZE_IN},volume={AMBIENCE_DB}dB,apad=whole_dur={total:.3f},atrim=0:{total:.3f}[amb]",
        f"[2:a]{NORMALIZE_IN},volume={MUSIC_DB}dB,apad=whole_dur={total:.3f},atrim=0:{total:.3f}[mus]",
        f"[3:a]{NORMALIZE_IN},apad=whole_dur={total:.3f},atrim=0:{total:.3f}[sfx]",
        f"[amb][k1]{DUCK}[ambd]",
        f"[mus][k2]{MUSIC_DUCK}[musd]",
        "[vo][ambd][musd][sfx]amix=inputs=4:normalize=0:duration=longest[mix]",
    ])
    premix = work / "premix.wav"
    run_ffmpeg("-i", vo, "-i", ambience, "-i", music, "-i", sfx,
               "-filter_complex", graph, "-map", "[mix]", "-c:a", "pcm_f32le", str(premix))

    m = loudness(premix)
    norm = (f"loudnorm=I={TARGET_I}:TP={TARGET_TP}:LRA={TARGET_LRA}:linear=true"
            f":measured_I={m['input_i']}:measured_TP={m['input_tp']}"
            f":measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}"
            f":offset={m['target_offset']}")
    mixed = work / "mix.wav"
    run_ffmpeg("-i", premix, "-af", f"{norm},aresample=48000", "-c:a", "pcm_s24le", str(mixed))
    return mixed


def main():
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--video", type=Path, required=True, help="video đã dựng, thường 04_remotion/out.mp4")
    parser.add_argument("--vo", type=Path, required=True)
    parser.add_argument("--ambience", type=Path, required=True)
    parser.add_argument("--music", type=Path, required=True)
    parser.add_argument("--sfx", type=Path, help="stem SFX đã render; bỏ trống thì dựng từ cue")
    parser.add_argument("--transcript", type=Path, help="transcript_sync.json, nguồn sfx_cues")
    parser.add_argument("--output", type=Path, required=True, help="ví dụ 05_master/final_ep01.mp4")
    parser.add_argument("--dry-run", action="store_true", help="chỉ kiểm tra đầu vào")
    parser.add_argument("--nvenc", action="store_true", help="encode video bằng h264_nvenc (nhanh hơn, không dùng cho bản phát hành)")
    args = parser.parse_args()

    if not shutil.which("ffmpeg") or not shutil.which("ffprobe"):
        fail("không thấy ffmpeg/ffprobe trong PATH")

    stems = {"VO": args.vo, "Ambience": args.ambience, "Music": args.music}
    for label, path in stems.items():
        if not path.is_file():
            fail(f"thiếu stem {label}: {path}")

    cues = []
    if args.transcript:
        try:
            cues = json.loads(args.transcript.read_text(encoding="utf-8-sig")).get("sfx_cues", [])
        except (OSError, json.JSONDecodeError) as error:
            fail(f"không đọc được {args.transcript}: {error}")
    if args.sfx and not args.sfx.is_file():
        fail(f"không thấy stem SFX {args.sfx}")
    if not args.sfx and not cues:
        fail("thiếu stem SFX: không có --sfx và không có sfx_cues trong --transcript")

    total = media_duration(args.video)
    vo_len = media_duration(args.vo)
    if abs(vo_len - total) > 0.5:
        print(f"  CẢNH BÁO VO dài {vo_len:.2f}s, video dài {total:.2f}s. Audio sẽ được cắt hoặc đệm về độ dài video.")
    if args.transcript:
        expected = json.loads(args.transcript.read_text(encoding="utf-8-sig")).get("duration_sec")
        if expected and abs(expected - total) > 0.1:
            print(f"  CẢNH BÁO transcript dài {expected:.2f}s, video dài {total:.2f}s.")

    print(f"Video {total:.2f}s | VO: có | Ambience: có | Music: có | "
          f"SFX: {'file' if args.sfx else f'dựng từ {len(cues)} cue'}")
    if args.dry_run:
        print("Dry-run: đầu vào đủ.")
        return

    args.output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=args.output.parent) as tmp:
        work = Path(tmp)
        sfx = args.sfx or build_sfx_stem(cues, total, work)
        if sfx is None:
            fail("không có file SFX nào trong audio_kit/sfx/ để dựng stem")
        print("Trộn 4 stem...")
        mixed = mix(args.vo, args.ambience, args.music, sfx, total, work)

        print("Encode bản master...")
        if args.nvenc:
            codec = ["-c:v", "h264_nvenc", "-preset", "p7", "-rc", "vbr", "-cq", "16", "-b:v", "0"]
        else:
            codec = ["-c:v", "libx264", "-crf", "16", "-preset", "slow"]
        run_ffmpeg("-i", args.video, "-i", mixed, "-map", "0:v:0", "-map", "1:a:0",
                   *codec, "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "320k", "-ar", "48000",
                   "-movflags", "+faststart", "-t", f"{total:.3f}", str(args.output))

    final = loudness(args.output)
    measured = float(final["input_i"])
    print(f"Xong: {args.output}")
    print(f"Loudness {measured:.1f} LUFS, true peak {final['input_tp']} dBTP, LRA {final['input_lra']} LU")
    if abs(measured - TARGET_I) > LOUDNESS_TOLERANCE:
        fail(f"loudness {measured:.1f} LUFS lệch quá {LOUDNESS_TOLERANCE} LU so với {TARGET_I} LUFS")


if __name__ == "__main__":
    main()
