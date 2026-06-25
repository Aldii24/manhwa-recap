# Manhwa Recap Pipeline

Turns an under-the-radar web novel into a ~1-hour **English** recap video (16:9), built in
**two ~30-minute sessions** so the script work never loses context.

```
scraper/    Python  – best-effort fetch helper (Claude's web tools are the primary path)
pipeline/   Python  – export TTS text, validate scene timing, sync SRT -> timeline
remotion/   Node    – render timeline + images into mp4 with pan/zoom (Ken Burns)
content/    data     – one folder per manhwa (_TEMPLATE skeleton, _sample for testing)
```

## Roles

| Step | Who | Output |
|------|-----|--------|
| Pick title + pull source | Claude (web tools) | `content/<title>/source/` |
| Character bible | Claude | `character_bible.json` |
| Script + scenes + image prompts | Claude | `scenes_partN.json` |
| TTS export text | `pipeline/export_tts_text.py` | `tts_partN.txt` |
| Generate images | **You** in Google Flow | `images/scene_0001.png …` |
| Generate voiceover | **You** in Google AI Studio | `audio/partN.mp3` + `partN.srt` |
| Sync to timeline | `pipeline/sync_srt.py` | `build/timeline_partN.json` |
| Render video | `remotion` | `out/partN.mp4` |
| Concat parts | `ffmpeg` | final `out/full.mp4` |

## Scene timing

- One scene ≈ one image. Target **5s for ~70%** of scenes, **10s for ~30%**.
- 5s ≈ 12-14 words, 10s ≈ 25-28 words of English narration (≈150 wpm).
- The concatenated `narration` of all scenes **is** the exact text fed to the TTS, so the
  SRT aligns word-for-word and on-screen durations follow the real voiceover.
- A full hour ≈ ~550 scenes/images. Adjust scene length if that is too many to generate.

## Per-title workflow

**Session 1 (part 1, ~30 min of video)**
1. Claude picks the manhwa and pulls source into `content/<title>/source/`.
2. Claude writes `character_bible.json` + character reference-sheet prompts (seed Flow).
3. Claude writes `content/<title>/scenes_part1.json`.
4. `cd pipeline && python validate_scenes.py ../content/<title>/scenes_part1.json`
5. `python export_tts_text.py ../content/<title>/scenes_part1.json`
6. You: generate images in Google Flow → `images/scene_0001.png …`
   and run `tts_part1.txt` through Google AI Studio → `audio/part1.mp3` + `part1.srt`.

**Session 2 (part 2)** — same steps with `_part2`.

**Render (after both parts have audio + images)**
```bash
cd pipeline
python sync_srt.py ../content/<title>/scenes_part1.json \
  --srt ../content/<title>/audio/part1.srt --audio audio/part1.mp3
# repeat for part2

cd ../remotion
npm install                       # first time only
npx remotion render Recap out/part1.mp4 \
  --props=../content/<title>/build/timeline_part1.json \
  --public-dir=../content/<title>
# repeat for part2, then concat:
ffmpeg -f concat -safe 0 -i list.txt -c copy out/full.mp4
```

`--public-dir` points Remotion's `staticFile()` at the title folder, so the relative
`images/…` and `audio/…` paths in the timeline resolve.

## Animation (Remotion)

Every still is over-scaled to `baseScale 1.2` (10% headroom each side) so pan/zoom never
shows a black edge — this is the "zoom dulu beberapa persen" requirement. Moves: `zoomIn`,
`zoomOut`, `panLeft/Right/Up/Down`, `diag`. `"auto"` in a scene is resolved deterministically
by `sync_srt.py`. See `remotion/src/kenburns.ts` for the math.

## Quick smoke test (no real content)

```bash
cd pipeline && pip install -r requirements.txt
python validate_scenes.py ../content/_sample/scenes_part1.json
python export_tts_text.py ../content/_sample/scenes_part1.json
python sync_srt.py ../content/_sample/scenes_part1.json --srt ../content/_sample/audio/part1.srt

cd ../remotion && npm install
npm run studio        # opens Studio with the bundled sample, or:
npx remotion render Recap out/sample.mp4 \
  --props=../content/_sample/build/timeline_part1.json --public-dir=../content/_sample
```
