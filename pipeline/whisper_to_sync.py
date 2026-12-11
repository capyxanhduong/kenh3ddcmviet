#!/usr/bin/env python3
"""Căn giọng đọc tiếng Việt với storyboard và xuất transcript_sync.json.

Ví dụ (PowerShell, một dòng):
    python pipeline/whisper_to_sync.py --audio episodes/ep01/02_audio/vo.wav --output episodes/ep01/02_audio/transcript_sync.json --fps 30 --model medium --storyboard episodes/ep01/01_script/storyboard.json

Backend: faster-whisper nếu đã cài, không thì openai-whisper. Cả hai chạy với word_timestamps=True.
--from-json <file> dùng JSON đã có sẵn (định dạng openai-whisper hoặc định dạng nội bộ có "words")
để chạy lại căn chỉnh mà không nạp model.

Đầu ra gồm segments[], words[] (kèm startFrame/endFrame), shots[] (nếu có --storyboard) và sfx_cues[].
Quy tắc và mã cảnh báo: core/AUDIO_AND_SYNC_SPEC.md mục 4 và 2.
"""
import argparse
import difflib
import json
import re
import shutil
import subprocess
import sys
import unicodedata
from pathlib import Path

VALID_TYPES = {"3D", "2.5D", "ARCHIVAL"}
VALID_TRANSITIONS = {"cut", "door_wipe", "light_slat", "zoom_into_object", "map_to_3d"}
TYPE_RANGE = {"3D": (4.0, 7.0), "2.5D": (3.0, 6.0), "ARCHIVAL": (2.5, 5.0)}
SILENCE_RANGE = (1.5, 3.0)  # shot không có lời (vo_cue rỗng) là khoảng lặng
MATCH_MIN = 0.6
RATE_RANGE = (135, 145)

# Khớp core/AUDIO_AND_SYNC_SPEC.md mục 2.1 — sửa cả hai nơi khi đổi.
SFX_BY_COMPONENT = {
    "ChapterSplatterCard": [("sfx_paper_tear", 0.0, -10), ("sfx_paint_splat", 0.3, -12)],
    "PressHighlightCard": [("sfx_paper_rustle", 0.0, -14), ("sfx_marker_stroke", 0.6, -12)],
    "TacticalVectorMap": [("sfx_whoosh_soft", 0.0, -14), ("sfx_map_ping", 0.8, -16)],
    "PhosphorCrtHud": [("sfx_crt_hum", 0.0, -20), ("sfx_digital_clicks", 0.5, -18)],
    "UnitScaleGrid": [("sfx_digital_clicks", 0.0, -18), ("sfx_low_thud", 1.5, -8)],
    "LaserEvidenceBoard": [("sfx_photo_pin", 0.0, -12), ("sfx_laser_zap", 0.5, -16)],
    "DroneInfraredHud": [("sfx_radio_static", 0.0, -20), ("sfx_target_lock", 1.0, -12)],
    "PolaroidDeskScene": [("sfx_photo_pin", 0.0, -12), ("sfx_heavy_stamp", 1.2, -8), ("sfx_low_thud", 1.2, -14)],
}
# Khớp core/AUDIO_AND_SYNC_SPEC.md mục 2.2.
SFX_BY_TRANSITION = {
    "door_wipe": ("sfx_door_slam", 0.0, -8),
    "light_slat": ("sfx_whoosh_soft", 0.0, -14),
    "zoom_into_object": ("sfx_tv_static", 0.0, -14),
    "map_to_3d": ("sfx_whoosh_deep", 0.0, -12),
}
SFX_BY_ARCHIVAL = [("sfx_projector_click", 0.0, -16)]
# Chuyển cảnh che khung ở cuối shot: (file, số frame trước điểm cắt, gain dB).
# Khớp core/CAMERA_AND_TRANSITION_BIBLE.md mục 4 và remotion_kit/src/overlays/TransitionOverlay.tsx.
SFX_BY_TRANSITION_OUT = {
    "BLACK_BEAT": ("sfx_low_thud", 6, -6),
    "FOG_WIPE": ("sfx_whoosh_soft", 7, -8),
    "FLASH_STING": ("sfx_projector_click", 2, -16),
    "MATCH_MOTION": None,
    "HARD_CUT": None,
}
RED_STING = ("sfx_whoosh_deep", 2, -12)


def fail(message):
    sys.exit(f"LỖI: {message}")


def tokens(text):
    return re.findall(r"\w+", unicodedata.normalize("NFC", text).lower())


def load_json(path):
    if not path.is_file():
        fail(f"không thấy file {path}")
    try:
        return json.loads(path.read_text(encoding="utf-8-sig"))
    except json.JSONDecodeError as error:
        fail(f"{path} sai cú pháp JSON: {error}")


def audio_duration(path):
    if not shutil.which("ffprobe"):
        return None
    result = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)],
        capture_output=True, text=True)
    try:
        return float(result.stdout.strip())
    except ValueError:
        return None


def cuda_available():
    try:
        import ctranslate2
        return ctranslate2.get_cuda_device_count() > 0
    except Exception:
        return False


def load_audio_16k(path):
    """Giải mã bằng FFmpeg thành float32 mono 16 kHz. Không đi qua PyAV, tránh lệch phiên bản."""
    import numpy as np
    if not shutil.which("ffmpeg"):
        fail("cần ffmpeg trong PATH để đọc file giọng")
    result = subprocess.run(
        ["ffmpeg", "-v", "error", "-i", str(path), "-f", "f32le", "-ac", "1", "-ar", "16000", "-"],
        capture_output=True)
    if result.returncode:
        fail(f"ffmpeg không đọc được {path}: {result.stderr.decode('utf-8', 'replace')[-400:]}")
    return np.frombuffer(result.stdout, dtype=np.float32)


def transcribe(audio, model_name, language):
    """Trả về (segments, words, tên backend). segments/words có khóa start, end, text."""
    try:
        from faster_whisper import WhisperModel
    except ImportError:
        WhisperModel = None

    if WhisperModel is not None:
        # Thử GPU trước. Thiếu thư viện CUDA (cuBLAS, cuDNN) thì lỗi đến lúc nhận dạng, nên thử cả hai bước.
        attempts = [("cuda", "float16"), ("cpu", "int8")] if cuda_available() else [("cpu", "int8")]
        audio_array = load_audio_16k(audio)
        collected, backend, last_error = None, None, None
        for device, compute in attempts:
            try:
                model = WhisperModel(model_name, device=device, compute_type=compute)
                seg_iter, _ = model.transcribe(audio_array, language=language, word_timestamps=True)
                collected = list(seg_iter)
                backend = f"faster-whisper ({device}, {compute})"
                break
            except Exception as error:
                last_error = error
                print(f"  Không chạy được trên {device}: {error}. Thử thiết bị tiếp theo.")
        if collected is None:
            fail(f"faster-whisper không chạy được trên thiết bị nào: {last_error}")
        segments, words = [], []
        for i, seg in enumerate(collected):
            segments.append({"id": i, "start": seg.start, "end": seg.end, "text": seg.text.strip()})
            for w in seg.words or []:
                words.append({"text": w.word.strip(), "start": w.start, "end": w.end,
                              "probability": w.probability})
        return segments, words, backend

    try:
        import whisper
    except ImportError:
        fail("chưa có faster-whisper hoặc openai-whisper. Cài một trong hai:\n"
             "  pip install -U faster-whisper\n  pip install -U openai-whisper")
    model = whisper.load_model(model_name)
    result = model.transcribe(str(audio), language=language, word_timestamps=True)
    segments, words = [], []
    for seg in result["segments"]:
        segments.append({"id": seg["id"], "start": seg["start"], "end": seg["end"], "text": seg["text"].strip()})
        for w in seg.get("words", []):
            words.append({"text": w["word"].strip(), "start": w["start"], "end": w["end"],
                          "probability": w.get("probability", 0.0)})
    return segments, words, "openai-whisper"


def read_cached(path):
    data = load_json(path)
    segments = data.get("segments", [])
    words = data.get("words")
    if words is None:
        words = [w for s in segments for w in s.get("words", [])]
    normalized = []
    for w in words:
        normalized.append({"text": (w.get("text") or w.get("word", "")).strip(),
                           "start": float(w["start"]), "end": float(w["end"]),
                           "probability": float(w.get("probability", 0.0))})
    if not normalized:
        fail(f"{path} không có word timestamps")
    clean_segments = [{"id": s.get("id", i), "start": float(s["start"]), "end": float(s["end"]),
                       "text": s.get("text", "").strip()} for i, s in enumerate(segments)]
    return clean_segments, normalized, f"cached ({path.name})"


def align(shots, words):
    """Căn từng shot có vo_cue với các từ Whisper nghe được. Trả về {index: {start, end, match}}."""
    script, spans = [], {}
    for i, shot in enumerate(shots):
        toks = tokens(shot.get("vo_cue", ""))
        if toks:
            spans[i] = (len(script), len(script) + len(toks))
            script.extend(toks)
    if not script:
        return {}

    heard, owner = [], []
    for wi, w in enumerate(words):
        for t in tokens(w["text"]):
            heard.append(t)
            owner.append(wi)
    if not heard:
        fail("Whisper không trả về từ nào")

    times = [None] * len(script)
    matched = [False] * len(script)
    matcher = difflib.SequenceMatcher(None, script, heard, autojunk=False)
    for a, b, size in matcher.get_matching_blocks():
        for k in range(size):
            w = words[owner[b + k]]
            times[a + k] = (w["start"], w["end"])
            matched[a + k] = True
    if not any(matched):
        fail("giọng đọc không khớp từ nào với vo_cue. Kiểm tra đúng file và đúng tập chưa.")

    i = 0
    while i < len(times):
        if times[i] is not None:
            i += 1
            continue
        j = i
        while j < len(times) and times[j] is None:
            j += 1
        left = times[i - 1][1] if i > 0 else 0.0
        right = times[j][0] if j < len(times) else words[-1]["end"]
        step = max(right - left, 0.0) / (j - i)
        for k in range(i, j):
            times[k] = (left + step * (k - i), left + step * (k - i + 1))
        i = j

    return {
        index: {"start": times[a][0], "end": times[b - 1][1], "match": sum(matched[a:b]) / (b - a)}
        for index, (a, b) in spans.items()
    }


def plan_bounds(shots, spans, total):
    """Trả về n+1 mốc thời gian liên tiếp cho n shot, cùng danh sách cảnh báo."""
    n = len(shots)
    starts = [None] * n
    for index, span in spans.items():
        starts[index] = 0.0 if index == 0 else span["start"]

    warnings = []
    prev_end = 0.0
    i = 0
    while i < n:
        if starts[i] is not None:
            prev_end = spans[i]["end"]
            i += 1
            continue
        j = i
        while j < n and starts[j] is None:
            j += 1
        gap_start = prev_end
        gap_end = starts[j] if j < n else total
        if gap_end < gap_start:
            warnings.append(f"{shots[i]['id']}: giọng đọc chồng lấn, khoảng lặng bị đặt về 0")
            gap_end = gap_start
        gap = gap_end - gap_start
        wanted = [float(shots[k].get("duration_sec", 2.0)) for k in range(i, j)]
        if gap < 0.5 * sum(wanted):
            warnings.append(f"SILENCE_SHORT {shots[i]['id']}–{shots[j - 1]['id']}: "
                            f"khoảng lặng đo được {gap:.1f}s, mục tiêu {sum(wanted):.1f}s")
        cursor = gap_start
        for k, w in zip(range(i, j), wanted):
            starts[k] = cursor
            cursor += gap * w / sum(wanted)
        i = j

    return starts + [total], warnings


def build_sfx_cues(shot, start, length, fps):
    planned = []
    if shot["type"] == "2.5D":
        planned += SFX_BY_COMPONENT.get(shot["component"], [])
    if shot["type"] == "ARCHIVAL":
        planned += SFX_BY_ARCHIVAL
    transition = shot.get("transition_in", "cut")
    if transition in SFX_BY_TRANSITION:
        planned.insert(0, SFX_BY_TRANSITION[transition])
    for extra in shot.get("extra_sfx", []):
        planned.append((extra["file"], float(extra["offset_sec"]), float(extra["gain_db"])))

    out = shot.get("transition_out")
    if out:
        cue = SFX_BY_TRANSITION_OUT[out]
        if out == "FLASH_STING" and shot.get("transition_out_variant") == "red":
            cue = RED_STING
        if cue:
            name, lead, gain = cue
            planned.append((name, max(length - lead / fps, 0.0), gain))

    cues = []
    event = shot.get("component") or shot["type"]
    for name, offset, gain in planned:
        if offset >= length:
            continue
        time = start + offset
        # Tên chuẩn theo audio_kit/PIXABAY_SFX_MANIFEST.md là .mp3; extra_sfx có đuôi thì giữ nguyên.
        filename = name if Path(name).suffix else f"{name}.mp3"
        cues.append({"shot_id": shot["id"], "file": filename, "time": round(time, 3),
                     "frame": round(time * fps), "gain_db": gain, "event": event})
    return cues


def build_sync(storyboard, segments, words, fps, total, backend, model_name, audio_path):
    shots = storyboard.get("shots", [])
    for shot in shots:
        if shot.get("type") not in VALID_TYPES:
            fail(f"{shot.get('id')}: type {shot.get('type')!r} không hợp lệ")
        if shot.get("transition_in", "cut") not in VALID_TRANSITIONS:
            fail(f"{shot.get('id')}: transition_in {shot.get('transition_in')!r} không hợp lệ")
        if shot.get("transition_out") and shot["transition_out"] not in SFX_BY_TRANSITION_OUT:
            fail(f"{shot.get('id')}: transition_out {shot['transition_out']!r} không hợp lệ")
        if shot["type"] == "2.5D" and not shot.get("component"):
            fail(f"{shot['id']}: shot 2.5D thiếu component")
    ids = [s["id"] for s in shots]
    if len(ids) != len(set(ids)):
        fail("trùng shot id trong storyboard")

    spans = align(shots, words)
    total = max(total, words[-1]["end"]) if words else total
    bounds, warnings = plan_bounds(shots, spans, total)

    out_shots = []
    for i, shot in enumerate(shots):
        start, end = bounds[i], bounds[i + 1]
        start_frame, end_frame = round(start * fps), round(end * fps)
        frames = end_frame - start_frame
        if frames < 1:
            fail(f"{shot['id']} không có thời lượng. Kiểm tra vo_cue hoặc khoảng lặng trong giọng thu.")
        length = frames / fps
        ratio = round(spans[i]["match"], 2) if i in spans else None
        if ratio is not None and ratio < MATCH_MIN:
            warnings.append(f"LOW_MATCH {shot['id']}: {ratio:.0%} từ khớp vo_cue")
        if i in spans:
            low, high = TYPE_RANGE[shot["type"]]
            label = shot["type"]
        else:
            low, high = SILENCE_RANGE
            label = "khoảng lặng"
        if not low <= length <= high:
            warnings.append(f"OUT_OF_RANGE {shot['id']}: dài {length:.1f}s, dải {label} là {low}–{high}s")
        out_shots.append({"id": shot["id"], "type": shot["type"], "component": shot.get("component"),
                          "start": round(start, 3), "end": round(end, 3), "startFrame": start_frame,
                          "durationInFrames": frames, "match_ratio": ratio})

    sfx = []
    for i, shot in enumerate(shots):
        start = bounds[i]
        length = bounds[i + 1] - start
        sfx += build_sfx_cues(shot, start, length, fps)

    total_frames = round(total * fps)
    rate = len(words) / total * 60 if total else 0
    if not RATE_RANGE[0] <= rate <= RATE_RANGE[1]:
        warnings.append(f"RATE: {rate:.0f} từ/phút, mục tiêu {RATE_RANGE[0]}–{RATE_RANGE[1]}")

    return {
        "schema_version": "1.0",
        "episode_id": storyboard.get("episode_id"),
        "audio_file": audio_path,
        "language": storyboard.get("language", "vi"),
        "fps": fps,
        "model": model_name,
        "backend": backend,
        "duration_sec": round(total_frames / fps, 3),
        "duration_frames": total_frames,
        "words_per_minute": round(rate, 1),
        "segments": [{**s, "start": round(s["start"], 3), "end": round(s["end"], 3),
                      "startFrame": round(s["start"] * fps), "endFrame": round(s["end"] * fps)}
                     for s in segments],
        "words": [{**w, "start": round(w["start"], 3), "end": round(w["end"], 3),
                   "probability": round(w["probability"], 3),
                   "startFrame": round(w["start"] * fps), "endFrame": round(w["end"] * fps)}
                  for w in words],
        "shots": out_shots,
        "sfx_cues": sfx,
        "warnings": warnings,
    }


def main():
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--audio", type=Path, required=True, help="file giọng đọc, ví dụ 02_audio/vo.wav")
    parser.add_argument("--output", type=Path, required=True, help="transcript_sync.json đầu ra")
    parser.add_argument("--fps", type=int, default=30, help="mặc định 30")
    parser.add_argument("--model", default="medium", help="medium (mặc định) hoặc large-v3")
    parser.add_argument("--language", default="vi")
    parser.add_argument("--storyboard", type=Path, help="storyboard.json để căn shot; bỏ trống thì chỉ xuất lời")
    parser.add_argument("--from-json", type=Path, help="dùng JSON Whisper có sẵn, không nạp model")
    args = parser.parse_args()

    if args.fps not in (24, 25, 30, 50, 60):
        fail(f"--fps {args.fps} không được hỗ trợ")
    storyboard = {}
    if args.storyboard:
        storyboard = load_json(args.storyboard)
        if storyboard.get("fps", args.fps) != args.fps:
            fail(f"fps của storyboard ({storyboard['fps']}) khác --fps ({args.fps})")
    if not args.audio.is_file() and not args.from_json:
        fail(f"không thấy file giọng {args.audio}")

    if args.from_json:
        segments, words, backend = read_cached(args.from_json)
        model_name = "cached"
    else:
        segments, words, backend = transcribe(args.audio, args.model, args.language)
        model_name = args.model
    if not words:
        fail("Whisper không nhận được từ nào trong file giọng. Kiểm tra file có tiếng nói không, đúng ngôn ngữ chưa.")

    duration = audio_duration(args.audio) if args.audio.is_file() else None
    total = duration if duration else (words[-1]["end"] if words else 0.0)
    sync = build_sync(storyboard, segments, words, args.fps, total, backend, model_name,
                      args.audio.as_posix())
    sync["language"] = args.language

    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(sync, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Đã ghi {args.output}: {len(sync['words'])} từ, {len(sync['shots'])} shot, "
          f"{sync['duration_sec']:.2f}s, {len(sync['sfx_cues'])} SFX cue, {sync['words_per_minute']} từ/phút")
    for warning in sync["warnings"]:
        print(f"  CẢNH BÁO {warning}")


if __name__ == "__main__":
    main()
