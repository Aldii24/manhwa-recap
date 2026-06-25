#!/usr/bin/env python3
"""Validate a scenes_partN.json: timing targets and the ~70/30 short/long split.

Checks:
  - schema basics (ids contiguous from 1, required fields present)
  - each scene's estimated spoken length vs its target_seconds (150 wpm)
  - overall distribution: ~70% of scenes target 5s, ~30% target 10s
  - characters referenced exist in character_bible.json (if present)

Usage:
    python validate_scenes.py ../content/<title>/scenes_part1.json
"""
import argparse
import json
import sys
from pathlib import Path

try:
    from rich.console import Console
    from rich.table import Table
    _console = Console()
except Exception:  # pragma: no cover - rich is optional
    _console = None

WPM = 150.0
VALID_ANIMATIONS = {
    "auto", "zoomIn", "zoomOut", "panLeft", "panRight", "panUp", "panDown", "diag",
}
# Acceptable word-count windows per target (at ~150 wpm).
WINDOWS = {5: (9, 18), 10: (20, 33)}


def _print(msg: str) -> None:
    if _console:
        _console.print(msg)
    else:
        # strip rich markup for plain terminals
        import re
        print(re.sub(r"\[/?[a-z0-9 _#]+\]", "", msg))


def estimate_seconds(narration: str) -> float:
    return len(narration.split()) / WPM * 60.0


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("scenes", type=Path)
    args = ap.parse_args()

    data = json.loads(args.scenes.read_text(encoding="utf-8"))
    scenes = data.get("scenes", [])
    if not scenes:
        sys.exit("No scenes found")

    bible_chars: set[str] = set()
    bible_path = args.scenes.parent / "character_bible.json"
    if bible_path.exists():
        try:
            bible = json.loads(bible_path.read_text(encoding="utf-8"))
            bible_chars = set(bible.get("characters", {}).keys())
        except Exception as e:
            _print(f"[yellow]Could not read character_bible.json: {e}[/yellow]")

    errors: list[str] = []
    warnings: list[str] = []
    n_short = n_long = 0
    total_words = 0

    rows = []
    for i, s in enumerate(scenes, start=1):
        sid = s.get("id")
        if sid != i:
            errors.append(f"scene #{i}: id is {sid!r}, expected {i} (must be contiguous from 1)")
        for field in ("narration", "target_seconds", "image_prompt"):
            if not s.get(field):
                errors.append(f"scene {sid}: missing '{field}'")
        anim = s.get("animation", "auto")
        if anim not in VALID_ANIMATIONS:
            errors.append(f"scene {sid}: invalid animation {anim!r}")

        target = s.get("target_seconds")
        narration = s.get("narration", "")
        words = len(narration.split())
        total_words += words
        est = estimate_seconds(narration)

        if target == 5:
            n_short += 1
        elif target == 10:
            n_long += 1
        elif target is not None:
            warnings.append(f"scene {sid}: target_seconds={target} (expected 5 or 10)")

        if target in WINDOWS:
            lo, hi = WINDOWS[target]
            if not (lo <= words <= hi):
                warnings.append(
                    f"scene {sid}: {words} words (~{est:.1f}s) is off target {target}s "
                    f"[ideal {lo}-{hi} words]"
                )

        for c in s.get("characters", []):
            if bible_chars and c not in bible_chars:
                warnings.append(f"scene {sid}: character {c!r} not in character_bible.json")

        rows.append((sid, target, words, f"{est:.1f}", anim))

    n = len(scenes)
    pct_short = n_short / n * 100 if n else 0
    pct_long = n_long / n * 100 if n else 0

    if _console:
        table = Table(title=f"{args.scenes.name} — {n} scenes")
        for col in ("id", "target", "words", "est.s", "anim"):
            table.add_column(col)
        for r in rows:
            table.add_row(*[str(x) for x in r])
        _console.print(table)
    else:
        for r in rows:
            print(r)

    _print("")
    _print(f"[bold]Distribution[/bold]: short(5s)={n_short} ({pct_short:.0f}%)  "
           f"long(10s)={n_long} ({pct_long:.0f}%)  total={n}")
    _print(f"Estimated narration: ~{total_words / WPM:.1f} min ({total_words} words)")

    # 70/30 target with a tolerance band.
    if n and not (60 <= pct_short <= 80):
        warnings.append(f"short ratio {pct_short:.0f}% is outside the 60-80% band (target ~70%)")

    if warnings:
        _print("\n[yellow]Warnings:[/yellow]")
        for w in warnings:
            _print(f"  - {w}")
    if errors:
        _print("\n[red]Errors:[/red]")
        for e in errors:
            _print(f"  - {e}")
        sys.exit(1)
    _print("\n[green]OK[/green]" if not warnings else "\n[yellow]OK with warnings[/yellow]")


if __name__ == "__main__":
    main()
