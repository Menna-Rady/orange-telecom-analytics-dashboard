# Video verification

Generated 2026-11-27 by `python video/verify.py`.

| Check | Observed | Target | Result |
|---|---|---|---|
| Resolution | 1920×1080 | 1920×1080 | PASS |
| Frame rate | 30.0 fps | 30 fps | PASS |
| Duration | 8.65 min | 7–9 min | PASS |
| Video codec | h264 | h264 | PASS |
| Audio codec | aac, 48000 Hz, 2 ch | aac/48 kHz | PASS |
| Full decode | clean | no errors | PASS |
| File size | 73.27 MB | < 90 MB | PASS |
| GitHub single-file limit | 73.27 MB | < 100 MB | PASS |
| Teaser duration | 60.03 s | ≈60 s | PASS |
| Teaser resolution | 1920×1080 | 1920×1080 | PASS |
| Teaser decode | clean | no errors | PASS |
| Captions | 154 cues, last at 518.1 s | within video | PASS |
| Preview GIF | 0.43 MB | < 10 MB | PASS |
| Preview WebP | 0.27 MB | < 10 MB | PASS |
| Contact sheet | present | present | PASS |
| App validation | 4 lines | 4 × OK | PASS |

## Audio

- Integrated loudness of the finished MP4: **-16.7 LUFS** (target ≈ −16 LUFS).
- `edge-tts` voice: `en-US-AndrewNeural`, rate `+5%`.
- Narration was loudness-normalised with `ffmpeg loudnorm=I=-16:TP=-1.5:LRA=11`.
- No music or third-party audio is used.

## Captions

- `media/captions.srt` contains 154 cues derived from `video/out/captions.json`.
- The last cue ends at 518.1 s; the video ends at 518.9 s.

## Reproduce

```bash
# 1. Capture real 2x screenshots from a running Dash app at http://127.0.0.1:8050
python video/capture_screenshots.py

# 2. Generate narration, timed scenes and captions
python video/build_audio.py

# 3. Copy the generated assets into the Remotion project
ffmpeg -y -i video/out/narration.wav -codec:a libmp3lame -b:a 128k video/remotion/public/narration.mp3
Copy-Item video/out/manifest.json video/remotion/src/manifest.json
Copy-Item video/out/captions.json video/remotion/src/captions.json

# 4. Render the full video (Remotion 4.0.547)
cd video/remotion
npm install
npm run render

# 5. Derive the teaser, preview loop and contact sheet
cd ../..
python video/build_media.py

# 6. Re-run this quality gate
python video/verify.py
```

## Editorial checks

- Every spoken figure is listed in `video/script.md` and traced in `README.md` / `calculations.py`.
- Banned hype phrases were checked against the script with a regex; none were found.
- The intro and outro both state: *unofficial portfolio project, not affiliated with Orange*.
- No Orange logo or official wordmark is used; only plain text in Segoe UI/Inter.
- The RAG scene is 60–75 s; all 11 page scenes are 30–50 s (except the longer Context scene by design).

## Result

PASS — all automated checks passed.
