#!/usr/bin/env python3
"""Căn giọng đọc với storyboard và sinh 02_audio/transcript_sync.json.

    python pipeline/whisper_to_sync.py episodes/<tập>

Cần: Whisper CLI (pip install -U openai-whisper) và FFmpeg.
"""
import argparse
import difflib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unicodedata
from pathlib import Path

# (file, offset giây, gain dB). Khớp bảng ở core/AUDIO_AND_SYNC_SPEC.md mục 2.
SFX_MAP = {
    "ChapterSplatterCard": [("paper_tear", 0.0, -10), ("paint_splat", 0.3, -12)],
    "PressHighlightCard": [("paper_slide", 0.0, -14), ("marker_stroke", 0.6, -12)],
    "TacticalVectorMap": [("map_whoosh", 0.0, -14), ("ping_marker", 0.8, -16)],
    "PhosphorCrtHud": [("crt_power_on", 0.0, -12), ("data_beeps", 0.5, -18)],
    "UnitScaleGrid": [("counter_ticks", 0.0, -18), ("sub_boom", 1.5, -8)],
    "LaserEvidenceBoard": [("photo_pin", 0.0, -12), ("laser_zap", 0.5, -16)],
    "DroneInfraredHud": [("radio_static", 0.0, -20), ("target_lock", 1.0, -12)],
    "PolaroidDeskScene": [("polaroid_drop", 0.0, -12), ("stamp_thud", 1.2, -8)],
    "ARCHIVAL": [("projector_click", 0.0, -16)],
}
TRANSITION_SFX = {
    "double_door": ("door_slam", -8),
    "light_slat": ("slat_whoosh", -14),
    "tv_zoom": ("tv_static_zoom", -14),
    "studio_zoom": ("studio_whoosh", -14),
    "map_to_street": ("dive_whoosh", -12),
}
PACING = {"3D": (4.0, 7.0), "2.5D": (3.0, 6.0), "ARCHIVAL": (2.5, 5.0)}
SILENCE_RANGE = (1.5, 3.0)
WPM_RANGE = (135, 145)


def fail(message):
    sys.exit(f"LỖI: {message}")


def tokens(text):
    return re.findall(r"\w+", unicodedata.normalize("NFC", text).lower())


def load_json(path):
    if not path.is_file():
        fail(f"Không thấy {path}")
    try:
        return json.loads(path.read_text(encoding="utf-8-sig"))
    except json.JSONDecodeError as error:
        fail(f"{path} sai cú pháp JSON: {error}")


def run_whisper(audio, model, language):
    exe = shutil.which("whisper")
    if not exe:
        fail("Chưa có Whisper CLI. Cài bằng: pip install -U openai-whisper")
    with tempfile.TemporaryDirectory() as tmp:
        subprocess.run(
            [exe, str(audio), "--model", model, "--language", language,
             "--word_timestamps", "True", "--output_format", "json", "--output_dir", tmp],
            check=True, env={**os.environ, "PYTHONUTF8": "1"},
        )
        return load_json(Path(tmp) / f"{audio.stem}.json")


def audio_duration(audio):
    if not (audio.is_file() and shutil.which("ffprobe")):
        return None
    result = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(audio)],
        capture_output=True, text=True, check=True,
    )
    return float(result.stdout.strip())


def extract_words(whisper_json):
    words = []
    for segment in whisper_json.get("segments", []):
        for w in segment.get("words", []):
            words.append({
                "word": w["word"].strip(),
                "start": float(w["start"]),
                "end": float(w["end"]),
                "probability": round(float(w.get("probability", 0)), 3),
            })
    if not words:
        fail("JSON của Whisper không có word timestamps (cần --word_timestamps True)")
    return words


def align(scenes, words):
    """Trả về {chỉ số cảnh: (bắt đầu lời, kết thúc lời, tỷ lệ khớp)} cho cảnh có lời."""
    script, ranges = [], {}
    for i, scene in enumerate(scenes):
        toks = tokens(scene.get("vo_text", ""))
        if toks:
            ranges[i] = (len(script), len(script) + len(toks))
            script.extend(toks)
    if not script:
        fail("Storyboard không có vo_text nào")

    heard, heard_word = [], []
    for index, word in enumerate(words):
        for tok in tokens(word["word"]):
            heard.append(tok)
            heard_word.append(index)

    times = [None] * len(script)
    matcher = difflib.SequenceMatcher(a=script, b=heard, autojunk=False)
    for block in matcher.get_matching_blocks():
        for k in range(block.size):
            word = words[heard_word[block.b + k]]
            times[block.a + k] = (word["start"], word["end"])
    matched = [t is not None for t in times]
    if not any(matched):
        fail("Giọng đọc không khớp từ nào với storyboard. Đúng file chưa?")

    # Nội suy các từ không khớp giữa hai từ khớp gần nhất.
    i = 0
    while i < len(times):
        if times[i] is not None:
            i += 1
            continue
        j = i
        while j < len(times) and times[j] is None:
            j += 1
        left = times[i - 1][1] if i else words[0]["start"]
        right = times[j][0] if j < len(times) else words[-1]["end"]
        step = max(right - left, 0) / (j - i)
        for k in range(i, j):
            times[k] = (left + step * (k - i), left + step * (k - i + 1))
        i = j

    return {
        i: (times[a][0], times[b - 1][1], sum(matched[a:b]) / (b - a))
        for i, (a, b) in ranges.items()
    }


def scene_starts(scenes, speech, total):
    """Mốc bắt đầu của từng cảnh, cộng thêm mốc kết thúc video ở cuối."""
    starts = [0.0] * len(scenes)
    warnings = []
    i, previous_end = 0, 0.0
    while i < len(scenes):
        if i in speech:
            starts[i] = 0.0 if i == 0 else speech[i][0]
            previous_end = speech[i][1]
            i += 1
            continue
        j = i
        while j < len(scenes) and j not in speech:
            j += 1
        wanted = [float(scenes[k].get("est_sec", 2)) for k in range(i, j)]
        gap_start = previous_end if i else 0.0
        if j < len(scenes):
            gap_end = speech[j][0]
        else:
            gap_end = max(total, gap_start + sum(wanted))
            total = gap_end
        gap = gap_end - gap_start
        if gap < 0.5 * sum(wanted):
            warnings.append(
                f"{scenes[i]['id']}: khoảng lặng trong giọng thu chỉ {gap:.1f}s, cần {sum(wanted):.1f}s")
        cursor = gap_start
        for k, share in zip(range(i, j), wanted):
            starts[k] = cursor
            cursor += gap * share / sum(wanted)
        i = j
    return starts + [total], warnings


def build_sync(storyboard, words, duration):
    scenes = storyboard.get("scenes", [])
    if not scenes:
        fail("Storyboard không có cảnh nào")
    ids = [s["id"] for s in scenes]
    if len(ids) != len(set(ids)):
        fail("Trùng scene id trong storyboard")
    fps = storyboard.get("fps", 30)
    speech = align(scenes, words)
    total = max(duration or 0, words[-1]["end"])
    starts, warnings = scene_starts(scenes, speech, total)

    out_scenes, cues = [], []
    for i, scene in enumerate(scenes):
        start, end = starts[i], starts[i + 1]
        start_frame, end_frame = round(start * fps), round(end * fps)
        frames = end_frame - start_frame
        if frames < 1:
            fail(f"Cảnh {scene['id']} không có thời lượng. Cảnh lặng cần khoảng nghỉ trong giọng thu.")
        ratio = round(speech[i][2], 2) if i in speech else None
        if ratio is not None and ratio < 0.6:
            warnings.append(f"{scene['id']}: khớp thấp ({ratio:.0%}) giữa vo_text và giọng đọc")
        low, high = PACING.get(scene["type"], (0, 999)) if i in speech else SILENCE_RANGE
        length = frames / fps
        if not low <= length <= high:
            warnings.append(f"{scene['id']}: dài {length:.1f}s, ngoài dải {low}–{high}s")
        out_scenes.append({
            "id": scene["id"], "type": scene["type"], "component": scene.get("component"),
            "start": round(start, 3), "end": round(end, 3),
            "startFrame": start_frame, "durationInFrames": frames, "match_ratio": ratio,
        })

        key = scene.get("component") if scene["type"] == "2.5D" else scene["type"]
        planned = list(SFX_MAP.get(key, []))
        transition = scene.get("transition_in", "cut")
        if transition in TRANSITION_SFX:
            name, gain = TRANSITION_SFX[transition]
            planned.insert(0, (name, 0.0, gain))
        for name, offset, gain in planned:
            if offset < length:
                time = start + offset
                cues.append({
                    "scene_id": scene["id"], "file": f"{name}.wav", "time": round(time, 3),
                    "frame": round(time * fps), "gain_db": gain,
                    "event": transition if name == TRANSITION_SFX.get(transition, ("",))[0] else key,
                })

    spoken = sum(len(tokens(s.get("vo_text", ""))) for s in scenes)
    total_sec = starts[-1]
    wpm = spoken / total_sec * 60
    if not WPM_RANGE[0] <= wpm <= WPM_RANGE[1]:
        warnings.append(f"tốc độ đọc {wpm:.0f} từ/phút (tính cả khoảng lặng), mục tiêu {WPM_RANGE[0]}–{WPM_RANGE[1]}")

    return {
        "schema_version": "1.0",
        "episode_id": storyboard.get("episode_id"),
        "fps": fps,
        "duration_sec": round(total_sec, 3),
        "words": [{**w, "startFrame": round(w["start"] * fps), "endFrame": round(w["end"] * fps)}
                  for w in words],
        "scenes": out_scenes,
        "sfx_cues": cues,
        "warnings": warnings,
    }


def main():
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("episode", type=Path)
    parser.add_argument("--audio", type=Path, help="mặc định <tập>/02_audio/vo.wav")
    parser.add_argument("--model", default="medium")
    parser.add_argument("--language", default="vi")
    parser.add_argument("--from-json", type=Path, help="dùng JSON Whisper có sẵn")
    args = parser.parse_args()

    storyboard = load_json(args.episode / "01_script" / "storyboard.json")
    audio = args.audio or args.episode / "02_audio" / "vo.wav"
    if args.from_json:
        whisper_json = load_json(args.from_json)
    else:
        if not audio.is_file():
            fail(f"Không thấy file giọng: {audio}")
        whisper_json = run_whisper(audio, args.model, args.language)

    sync = build_sync(storyboard, extract_words(whisper_json), audio_duration(audio))
    sync["audio_file"] = "02_audio/vo.wav"
    sync["language"] = args.language

    out = args.episode / "02_audio" / "transcript_sync.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(sync, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Đã ghi {out}: {len(sync['scenes'])} cảnh, {sync['duration_sec']:.1f}s, "
          f"{len(sync['sfx_cues'])} SFX cue")
    for warning in sync["warnings"]:
        print(f"  CẢNH BÁO {warning}")


if __name__ == "__main__":
    main()
