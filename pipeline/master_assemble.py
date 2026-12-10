#!/usr/bin/env python3
"""Ghép cảnh 3D + Remotion + archival, mix 4 stem, chuẩn hóa -14 LUFS.

    python pipeline/master_assemble.py episodes/<tập> [--dry-run] [--allow-missing]

Cần: FFmpeg 7 trở lên.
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
WIDTH, HEIGHT = 1920, 1080
TARGET_I, TARGET_TP, TARGET_LRA = -14.0, -1.5, 11.0
VO_LUFS = -18.0
AMBIENCE_DB, MUSIC_DB = -6, -8
DUCK = "sidechaincompress=threshold=0.02:ratio=8:attack=20:release=400"
STEREO = "aresample=48000,aformat=sample_fmts=fltp:channel_layouts=stereo"


def fail(message):
    sys.exit(f"LỖI: {message}")


def load_json(path):
    if not path.is_file():
        fail(f"Không thấy {path}")
    try:
        return json.loads(path.read_text(encoding="utf-8-sig"))
    except json.JSONDecodeError as error:
        fail(f"{path} sai cú pháp JSON: {error}")


def ffmpeg(*args, capture=False):
    cmd = ["ffmpeg", "-y", "-hide_banner", "-nostats"]
    if not capture:
        cmd += ["-v", "error"]
    result = subprocess.run(cmd + [str(a) for a in args], capture_output=capture,
                            text=True, encoding="utf-8", errors="replace")
    if result.returncode:
        fail("ffmpeg thất bại" + (f":\n{result.stderr[-2000:]}" if capture else ""))
    return result.stderr


def duration_of(path):
    result = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)],
        capture_output=True, text=True, check=True)
    return float(result.stdout.strip())


def find_clip(episode, scene):
    """Trả về (loại, đường dẫn) hoặc None."""
    sid = scene["id"]
    if scene["type"] == "3D":
        base = episode / "03_blender" / "renders"
        frames = sorted((base / sid).glob("frame_*.png"))
        if frames:
            return "sequence", frames
    elif scene["type"] == "2.5D":
        base = episode / "04_remotion"
    elif scene["type"] == "ARCHIVAL":
        base = episode / "archival" / "prepared"
    else:
        fail(f"{sid}: type không hợp lệ {scene['type']!r}")
    for suffix in (".mp4", ".mov"):
        if (base / f"{sid}{suffix}").is_file():
            return "video", base / f"{sid}{suffix}"
    return None


def render_segment(scene, clip, fps, out):
    frames = scene["durationInFrames"]
    seconds = frames / fps
    if clip is None:
        source = ["-f", "lavfi", "-i", f"color=black:s={WIDTH}x{HEIGHT}:r={fps}"]
    elif clip[0] == "sequence":
        files = clip[1]
        numbers = [int(re.search(r"(\d+)$", f.stem).group(1)) for f in files]
        if numbers != list(range(numbers[0], numbers[0] + len(numbers))):
            fail(f"{scene['id']}: PNG sequence bị thiếu frame ở giữa")
        if len(files) < frames - fps // 2:
            print(f"  CẢNH BÁO {scene['id']}: render {len(files)}/{frames} frame, phần cuối đứng hình")
        pattern = files[0].parent / "frame_%04d.png"
        source = ["-framerate", fps, "-start_number", numbers[0], "-i", pattern]
    else:
        have = duration_of(clip[1])
        if have < seconds - 0.5:
            print(f"  CẢNH BÁO {scene['id']}: clip {have:.1f}s ngắn hơn {seconds:.1f}s, phần cuối đứng hình")
        source = ["-i", clip[1]]
    vf = (f"scale={WIDTH}:{HEIGHT}:force_original_aspect_ratio=decrease,"
          f"pad={WIDTH}:{HEIGHT}:(ow-iw)/2:(oh-ih)/2,setsar=1,fps={fps},"
          f"tpad=stop_mode=clone:stop_duration={seconds:.3f},format=yuv420p")
    ffmpeg(*source, "-vf", vf, "-frames:v", frames, "-an",
           "-c:v", "libx264", "-crf", "12", "-preset", "medium", out)


def measure(path):
    log = ffmpeg("-i", path, "-vn", "-af",
                 f"loudnorm=I={TARGET_I}:TP={TARGET_TP}:LRA={TARGET_LRA}:print_format=json",
                 "-f", "null", "-", capture=True)
    return json.loads(log[log.rindex("{"):log.rindex("}") + 1])


def build_sfx_stem(cues, total, work):
    """Dựng stem SFX từ cue. Trả về None nếu không có file nào."""
    available = [c for c in cues if (SFX_DIR / c["file"]).is_file()]
    missing = sorted({c["file"] for c in cues} - {c["file"] for c in available})
    if missing:
        print(f"  CẢNH BÁO thiếu SFX trong audio_kit/sfx/: {', '.join(missing)}")
    if not available:
        return None
    files = sorted({c["file"] for c in available})
    graph, labels = [], []
    for i, name in enumerate(files):
        uses = [c for c in available if c["file"] == name]
        taps = [f"f{i}_{k}" for k in range(len(uses))]
        graph.append(f"[{i}:a]{STEREO},asplit={len(uses)}" + "".join(f"[{t}]" for t in taps))
        for tap, cue in zip(taps, uses):
            graph.append(f"[{tap}]volume={cue['gain_db']}dB,adelay={round(cue['time'] * 1000)}:all=1[d{tap}]")
            labels.append(f"[d{tap}]")
    graph.append("".join(labels) + f"amix=inputs={len(labels)}:normalize=0:duration=longest,"
                 f"apad=whole_dur={total:.3f},atrim=0:{total:.3f}[out]")
    script = work / "sfx_graph.txt"  # ghi ra file để tránh giới hạn độ dài lệnh của Windows
    script.write_text(";\n".join(graph), encoding="utf-8")
    inputs = [a for name in files for a in ("-i", SFX_DIR / name)]
    out = work / "sfx.wav"
    ffmpeg(*inputs, "-/filter_complex", script, "-map", "[out]", out)
    return out


def mix_audio(episode, sync, total, work):
    audio = episode / "02_audio"
    vo = audio / "vo.wav"
    vo_gain = VO_LUFS - float(measure(vo)["input_i"])

    def stem(name):
        path = audio / "stems" / f"{name}.wav"
        return path if path.is_file() else None

    ambience, music = stem("ambience"), stem("music")
    sfx = stem("sfx") or build_sfx_stem(sync.get("sfx_cues", []), total, work)
    for label, path in (("ambience", ambience), ("music", music), ("sfx", sfx)):
        if not path:
            print(f"  CẢNH BÁO không có stem {label}, thay bằng im lặng")

    inputs = ["-i", vo]
    for path in (ambience, music, sfx):
        inputs += ["-i", path] if path else ["-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo"]
    fit = f"apad=whole_dur={total:.3f},atrim=0:{total:.3f}"
    graph = ";".join([
        f"[0:a]{STEREO},volume={vo_gain:.2f}dB,{fit},asplit=3[vo][key1][key2]",
        f"[1:a]{STEREO},volume={AMBIENCE_DB}dB,{fit}[amb]",
        f"[2:a]{STEREO},volume={MUSIC_DB}dB,{fit}[mus]",
        f"[3:a]{STEREO},{fit}[sfx]",
        f"[amb][key1]{DUCK}[ambd]",
        f"[mus][key2]{DUCK}[musd]",
        "[vo][ambd][musd][sfx]amix=inputs=4:normalize=0:duration=first[out]",
    ])
    premix = work / "premix.wav"
    ffmpeg(*inputs, "-filter_complex", graph, "-map", "[out]", "-c:a", "pcm_f32le", premix)

    m = measure(premix)
    loudnorm = (f"loudnorm=I={TARGET_I}:TP={TARGET_TP}:LRA={TARGET_LRA}:linear=true"
                f":measured_I={m['input_i']}:measured_TP={m['input_tp']}"
                f":measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}"
                f":offset={m['target_offset']}")
    mixed = work / "mix.wav"
    ffmpeg("-i", premix, "-af", f"{loudnorm},aresample=48000", "-c:a", "pcm_s24le", mixed)
    return mixed


def main():
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("episode", type=Path)
    parser.add_argument("--out", type=Path)
    parser.add_argument("--dry-run", action="store_true", help="chỉ kiểm tra file đầu vào")
    parser.add_argument("--allow-missing", action="store_true", help="cảnh thiếu thành khung đen (bản nháp)")
    parser.add_argument("--nvenc", action="store_true", help="encode bản cuối bằng h264_nvenc")
    args = parser.parse_args()

    episode = args.episode.resolve()
    sync = load_json(episode / "02_audio" / "transcript_sync.json")
    fps = sync["fps"]
    scenes = sync["scenes"]
    total = sum(s["durationInFrames"] for s in scenes) / fps
    if not shutil.which("ffmpeg") or not shutil.which("ffprobe"):
        fail("không thấy ffmpeg/ffprobe trong PATH")

    clips = {s["id"]: find_clip(episode, s) for s in scenes}
    missing = [f"{s['id']} ({s['type']})" for s in scenes if clips[s["id"]] is None]
    has_vo = (episode / "02_audio" / "vo.wav").is_file()
    overlay = episode / "04_remotion" / "overlay.mov"

    print(f"{len(scenes)} cảnh, {total:.1f}s | thiếu hình: {len(missing)} | "
          f"VO: {'có' if has_vo else 'THIẾU'} | overlay: {'có' if overlay.is_file() else 'không'}")
    if missing:
        print("  Thiếu: " + ", ".join(missing))
    if args.dry_run:
        sys.exit(0 if has_vo and not missing else 1)
    if not has_vo:
        fail("thiếu 02_audio/vo.wav")
    if missing and not args.allow_missing:
        fail("thiếu render. Thêm --allow-missing nếu chỉ muốn duyệt nháp")

    out = (args.out or episode / "05_master" / f"{episode.name}_master.mp4").resolve()
    out.parent.mkdir(parents=True, exist_ok=True)

    with tempfile.TemporaryDirectory(dir=out.parent) as tmp:
        work = Path(tmp)
        listing = []
        for i, scene in enumerate(scenes, 1):
            print(f"[{i}/{len(scenes)}] {scene['id']}")
            segment = work / f"{i:04d}.mp4"
            render_segment(scene, clips[scene["id"]], fps, segment)
            listing.append(f"file '{segment.name}'")
        concat = work / "concat.txt"
        concat.write_text("\n".join(listing), encoding="utf-8")
        video = work / "video.mp4"
        ffmpeg("-f", "concat", "-safe", "0", "-i", concat, "-c", "copy", video)

        print("Mix 4 stem...")
        mixed = mix_audio(episode, sync, total, work)

        print("Encode bản master...")
        if args.nvenc:
            codec = ["-c:v", "h264_nvenc", "-preset", "p7", "-rc", "vbr", "-cq", "18", "-b:v", "0"]
        else:
            codec = ["-c:v", "libx264", "-crf", "16", "-preset", "slow"]
        tail = [*codec, "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "320k", "-ar", "48000",
                "-movflags", "+faststart", "-t", f"{total:.3f}", out]
        if overlay.is_file():
            ffmpeg("-i", video, "-i", overlay, "-i", mixed,
                   "-filter_complex", "[0:v][1:v]overlay=0:0:eof_action=pass[v]",
                   "-map", "[v]", "-map", "2:a", *tail)
        else:
            ffmpeg("-i", video, "-i", mixed, "-map", "0:v", "-map", "1:a", *tail)

    final = measure(out)
    loudness = float(final["input_i"])
    print(f"Xong: {out}\nLoudness {loudness:.1f} LUFS, true peak {final['input_tp']} dBTP")
    if abs(loudness - TARGET_I) > 1:
        fail(f"loudness lệch quá 1 LU so với {TARGET_I} LUFS")


if __name__ == "__main__":
    main()
