# Media deliverables

| File | Description |
| --- | --- |
| `orange-dashboard-walkthrough.mp4` | Full 1920×1080, 30 fps showcase (~8.65 min) with English narration and burned-in captions. |
| `orange-dashboard-teaser-60s.mp4` | 60-second cut from the same render, using the cold open, four dashboard pages, the RAG workflow and the close. |
| `preview.gif` | Small looping preview for the top of the README; links through to the full MP4. |
| `preview.webp` | Animated WebP alternative with better quality per byte. |
| `captions.srt` | Standalone caption file aligned to the narration timeline. |

The MP4 files are tracked with **Git LFS** because the full walkthrough is
about 73 MB. Run `git lfs install` before cloning to download the real files;
otherwise Git shows only small pointer files. The GIF, WebP and SRT are regular
Git files.

Everything is generated locally: there is **no copyrighted music or stock
footage**. The voice is Microsoft `en-US-AndrewNeural` via `edge-tts`; the
screen recordings are Playwright captures of the real Dash app.

Rebuild instructions are in [`../video/VERIFICATION.md`](../video/VERIFICATION.md).
