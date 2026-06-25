#!/usr/bin/env python3
"""Export the exact narration text for Google AI Studio TTS.

The concatenation of every scene's `narration` (in order) IS the text the TTS must read,
so that the resulting SRT lines up word-for-word with the scenes in `sync_srt.py`.

Usage:
    python export_tts_text.py ../content/<title>/scenes_part1.json
    python export_tts_text.py ../content/<title>/scenes_part1.json -o tts_part1.txt
"""
import argparse
import json
import sys
from pathlib import Path


def load_scenes(path: Path) -> list[dict]:
    data = json.loads(path.read_text(encoding="utf-8"))
    scenes = data.get("scenes", [])
    if not scenes:
        sys.exit(f"No scenes found in {path}")
    return scenes


def build_text(scenes: list[dict]) -> str:
    parts = []
    for s in scenes:
        narration = (s.get("narration") or "").strip()
        if not narration:
            sys.exit(f"Scene id={s.get('id')} has empty narration")
        parts.append(narration)
    # Single space between scenes keeps the word stream contiguous for SRT alignment.
    return " ".join(parts)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("scenes", type=Path, help="path to scenes_partN.json")
    ap.add_argument("-o", "--out", type=Path, help="output .txt (default: next to scenes file)")
    args = ap.parse_args()

    scenes = load_scenes(args.scenes)
    text = build_text(scenes)

    out = args.out
    if out is None:
        part = args.scenes.stem.replace("scenes_", "")
        out = args.scenes.parent / f"tts_{part}.txt"
    out.write_text(text, encoding="utf-8")

    words = len(text.split())
    print(f"Wrote {out}")
    print(f"  scenes : {len(scenes)}")
    print(f"  words  : {words}")
    print(f"  est.   : ~{words / 150:.1f} min of narration at 150 wpm")


if __name__ == "__main__":
    main()
