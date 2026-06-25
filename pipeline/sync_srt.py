#!/usr/bin/env python3
"""Align a voiceover SRT to the scenes and emit timeline_partN.json for Remotion.

How alignment works:
  1. Each scene's `narration` is tokenized into words. The scenes concatenated == the text
     the TTS read (guaranteed by export_tts_text.py), so the global word stream matches.
  2. The SRT is parsed into cues. Within each cue the words are spread evenly across the
     cue's time span, giving an approximate timestamp for every word.
  3. Scene boundaries are placed at cumulative word indices; a scene starts at the timestamp
     of its first word and runs until the next scene starts (last scene -> end of audio).
  4. Times are converted to frames at `--fps`. `animation: "auto"` is resolved
     deterministically from the scene id. Each scene id maps to images/scene_<NNNN>.<ext>.

Usage:
    python sync_srt.py ../content/<title>/scenes_part1.json \
        --srt ../content/<title>/audio/part1.srt \
        --audio audio/part1.mp3
"""
import argparse
import json
import sys
from pathlib import Path

try:
    import srt as srtlib
except ImportError:
    sys.exit("Missing dependency 'srt'. Run: pip install -r requirements.txt")

FPS_DEFAULT = 30
WIDTH, HEIGHT = 1920, 1080
IMAGE_EXTS = (".png", ".jpg", ".jpeg", ".webp", ".svg")
# Weighted pool for resolving "auto": pans favoured over zooms, gentle motion overall.
AUTO_POOL = [
    "panLeft", "panRight", "panLeft", "panRight",
    "zoomIn", "zoomOut", "panUp", "panDown", "diag",
]


def words_of(text: str) -> list[str]:
    return text.split()


def build_word_times(cues: list) -> list[tuple[float, float]]:
    """Return (start_s, end_s) for every word across all cues, evenly distributed."""
    times: list[tuple[float, float]] = []
    for cue in cues:
        ws = words_of(cue.content.replace("\n", " "))
        if not ws:
            continue
        start = cue.start.total_seconds()
        end = cue.end.total_seconds()
        span = max(end - start, 0.0)
        step = span / len(ws) if ws else 0.0
        for i in range(len(ws)):
            w_start = start + step * i
            w_end = start + step * (i + 1)
            times.append((w_start, w_end))
    return times


def resolve_image(images_dir: Path, scene_id: int) -> str:
    stem = f"scene_{scene_id:04d}"
    for ext in IMAGE_EXTS:
        if (images_dir / f"{stem}{ext}").exists():
            return f"images/{stem}{ext}"
    return f"images/{stem}.png"  # default if not generated yet


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("scenes", type=Path)
    ap.add_argument("--srt", type=Path, required=True)
    ap.add_argument("--audio", default=None, help="audio path relative to public-dir")
    ap.add_argument("--fps", type=int, default=FPS_DEFAULT)
    ap.add_argument("--width", type=int, default=WIDTH)
    ap.add_argument("--height", type=int, default=HEIGHT)
    ap.add_argument("-o", "--out", type=Path, default=None)
    args = ap.parse_args()

    title_dir = args.scenes.parent
    data = json.loads(args.scenes.read_text(encoding="utf-8"))
    scenes = data.get("scenes", [])
    if not scenes:
        sys.exit("No scenes found")

    cues = list(srtlib.parse(args.srt.read_text(encoding="utf-8")))
    if not cues:
        sys.exit("SRT has no cues")
    word_times = build_word_times(cues)
    total_words = len(word_times)
    audio_end = cues[-1].end.total_seconds()

    # Cumulative word boundaries per scene.
    counts = [len(words_of(s.get("narration", ""))) for s in scenes]
    narration_words = sum(counts)
    if narration_words != total_words:
        print(
            f"[warn] narration has {narration_words} words but SRT has {total_words}; "
            "alignment will be approximate. Make sure the TTS read tts_partN.txt verbatim.",
            file=sys.stderr,
        )

    fps = args.fps
    images_dir = title_dir / "images"

    # Compute each scene's start time from its first word.
    starts_s: list[float] = []
    cursor = 0
    for c in counts:
        idx = min(cursor, total_words - 1)
        starts_s.append(word_times[idx][0])
        cursor += c

    out_scenes = []
    for i, s in enumerate(scenes):
        start_s = starts_s[i]
        end_s = starts_s[i + 1] if i + 1 < len(scenes) else audio_end
        start_frame = round(start_s * fps)
        end_frame = round(end_s * fps)
        dur = max(end_frame - start_frame, 1)

        anim = s.get("animation", "auto")
        if anim == "auto":
            anim = AUTO_POOL[s["id"] % len(AUTO_POOL)]

        out_scenes.append({
            "id": s["id"],
            "image": resolve_image(images_dir, s["id"]),
            "startFrame": start_frame,
            "durationFrames": dur,
            "animation": anim,
        })

    # Rebuild contiguous startFrames so there are no gaps/overlaps from rounding.
    frame_cursor = 0
    for sc in out_scenes:
        sc["startFrame"] = frame_cursor
        frame_cursor += sc["durationFrames"]

    timeline = {
        "part": data.get("part"),
        "fps": fps,
        "width": args.width,
        "height": args.height,
        "audio": args.audio,
        "scenes": out_scenes,
    }

    out = args.out
    if out is None:
        build_dir = title_dir / "build"
        build_dir.mkdir(exist_ok=True)
        part = args.scenes.stem.replace("scenes_", "")
        out = build_dir / f"timeline_{part}.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(timeline, indent=2), encoding="utf-8")

    total_frames = frame_cursor
    print(f"Wrote {out}")
    print(f"  scenes : {len(out_scenes)}")
    print(f"  length : {total_frames} frames = {total_frames / fps / 60:.1f} min @ {fps}fps")


if __name__ == "__main__":
    main()
