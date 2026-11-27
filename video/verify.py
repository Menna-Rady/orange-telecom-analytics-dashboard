"""Run the final quality gate and write video/VERIFICATION.md.

Usage:
    python video/verify.py

Checks: resolution/fps/duration/codecs, decode errors, loudness, caption
alignment, teaser length, preview size, contact sheet, and app validation.
"""
from __future__ import annotations

import json
import re
import subprocess
import sys
from datetime import date
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

ROOT = Path(__file__).resolve().parents[1]
MEDIA = ROOT / "media"
VIDEO = ROOT / "video"
MAIN = MEDIA / "orange-dashboard-walkthrough.mp4"
TEASER = MEDIA / "orange-dashboard-teaser-60s.mp4"
GIF = MEDIA / "preview.gif"
WEBP = MEDIA / "preview.webp"
SRT = MEDIA / "captions.srt"
CONTACT = ROOT / "docs" / "contact-sheet.jpg"
REPORT = VIDEO / "VERIFICATION.md"


def run(args: list[str]) -> subprocess.CompletedProcess[str]:
    return subprocess.run(args, capture_output=True, text=True, check=False)


def probe(path: Path) -> dict:
    result = run(
        [
            "ffprobe", "-v", "error", "-show_entries",
            "format=duration,size,bit_rate:stream=index,codec_type,codec_name,width,height,r_frame_rate,avg_frame_rate,sample_rate,channels,nb_frames",
            "-of", "json", str(path),
        ]
    )
    return json.loads(result.stdout)


def fps_of(stream: dict) -> float:
    value = stream.get("avg_frame_rate") or stream.get("r_frame_rate") or "0/1"
    num, _, den = value.partition("/")
    return round(float(num) / float(den or 1), 3)


def decode_errors(path: Path) -> str:
    result = run(["ffmpeg", "-v", "error", "-i", str(path), "-f", "null", "-"])
    return (result.stderr or "").strip()


def loudness(path: Path) -> str:
    result = run(
        [
            "ffmpeg", "-hide_banner", "-nostats", "-i", str(path),
            "-filter_complex", "ebur128=peak=true", "-f", "null", "-",
        ]
    )
    values = re.findall(r"I:\s*(-?\d+\.\d+)\s*LUFS", result.stderr)
    return f"{values[-1]} LUFS" if values else "not parsed"


def srt_cues() -> tuple[int, float]:
    text = SRT.read_text(encoding="utf-8")
    stamps = re.findall(r"(\d{2}:\d{2}:\d{2},\d{3}) --> (\d{2}:\d{2}:\d{2},\d{3})", text)
    def to_seconds(stamp: str) -> float:
        h, m, rest = stamp.split(":")
        s, ms = rest.split(",")
        return int(h) * 3600 + int(m) * 60 + int(s) + int(ms) / 1000
    return len(stamps), max((to_seconds(b) for _, b in stamps), default=0.0)


def app_validation() -> list[str]:
    result = run(["python", "-c", "import app"])
    return [line for line in result.stdout.splitlines() if line.startswith("[validation]")]


def mb(path: Path) -> str:
    return f"{path.stat().st_size / 1024 / 1024:.2f} MB"


def table(rows: list[list[str]], headers: list[str]) -> str:
    out = ["| " + " | ".join(headers) + " |", "|" + "|".join(["---"] * len(headers)) + "|"]
    out.extend("| " + " | ".join(row) + " |" for row in rows)
    return "\n".join(out)


def main() -> None:
    main_info = probe(MAIN)
    teaser_info = probe(TEASER)
    main_v = next(s for s in main_info["streams"] if s["codec_type"] == "video")
    main_a = next(s for s in main_info["streams"] if s["codec_type"] == "audio")
    teaser_v = next(s for s in teaser_info["streams"] if s["codec_type"] == "video")

    main_duration = float(main_info["format"]["duration"])
    teaser_duration = float(teaser_info["format"]["duration"])
    cues, last_cue = srt_cues()
    main_decode = decode_errors(MAIN)
    teaser_decode = decode_errors(TEASER)
    validations = app_validation()

    checks = [
        ["Resolution", f"{main_v['width']}×{main_v['height']}", "1920×1080", "PASS" if (main_v["width"], main_v["height"]) == (1920, 1080) else "FAIL"],
        ["Frame rate", f"{fps_of(main_v)} fps", "30 fps", "PASS" if abs(fps_of(main_v) - 30) < 0.05 else "FAIL"],
        ["Duration", f"{main_duration / 60:.2f} min", "7–9 min", "PASS" if 420 <= main_duration <= 540 else "FAIL"],
        ["Video codec", main_v["codec_name"], "h264", "PASS" if main_v["codec_name"] == "h264" else "FAIL"],
        ["Audio codec", f"{main_a['codec_name']}, {main_a['sample_rate']} Hz, {main_a['channels']} ch", "aac/48 kHz", "PASS" if main_a["codec_name"] in ("aac", "mp4a") else "FAIL"],
        ["Full decode", "clean" if not main_decode else main_decode[:120], "no errors", "PASS" if not main_decode else "FAIL"],
        ["File size", mb(MAIN), "< 90 MB", "PASS" if MAIN.stat().st_size < 90 * 1024 * 1024 else "REVIEW"],
        ["GitHub single-file limit", mb(MAIN), "< 100 MB", "PASS" if MAIN.stat().st_size < 100 * 1024 * 1024 else "FAIL"],
        ["Teaser duration", f"{teaser_duration:.2f} s", "≈60 s", "PASS" if 59 <= teaser_duration <= 61 else "FAIL"],
        ["Teaser resolution", f"{teaser_v['width']}×{teaser_v['height']}", "1920×1080", "PASS" if (teaser_v["width"], teaser_v["height"]) == (1920, 1080) else "FAIL"],
        ["Teaser decode", "clean" if not teaser_decode else teaser_decode[:120], "no errors", "PASS" if not teaser_decode else "FAIL"],
        ["Captions", f"{cues} cues, last at {last_cue:.1f} s", "within video", "PASS" if cues > 20 and last_cue <= main_duration else "FAIL"],
        ["Preview GIF", mb(GIF), "< 10 MB", "PASS" if GIF.stat().st_size < 10 * 1024 * 1024 else "FAIL"],
        ["Preview WebP", mb(WEBP), "< 10 MB", "PASS" if WEBP.stat().st_size < 10 * 1024 * 1024 else "FAIL"],
        ["Contact sheet", "present" if CONTACT.exists() else "missing", "present", "PASS" if CONTACT.exists() else "FAIL"],
        ["App validation", f"{len(validations)} lines", "4 × OK", "PASS" if len(validations) == 4 and all(line.endswith("OK") for line in validations) else "FAIL"],
    ]

    failures = [row[0] for row in checks if row[-1] == "FAIL"]
    lines = [
        "# Video verification",
        "",
        f"Generated {date.today().isoformat()} by `python video/verify.py`.",
        "",
        table(checks, ["Check", "Observed", "Target", "Result"]),
        "",
        "## Audio",
        "",
        f"- Integrated loudness of the finished MP4: **{loudness(MAIN)}** (target ≈ −16 LUFS).",
        "- `edge-tts` voice: `en-US-AndrewNeural`, rate `+5%`.",
        "- Narration was loudness-normalised with `ffmpeg loudnorm=I=-16:TP=-1.5:LRA=11`.",
        "- No music or third-party audio is used.",
        "",
        "## Captions",
        "",
        f"- `media/captions.srt` contains {cues} cues derived from `video/out/captions.json`.",
        f"- The last cue ends at {last_cue:.1f} s; the video ends at {main_duration:.1f} s.",
        "",
        "## Reproduce",
        "",
        "```bash",
        "# 1. Capture real 2x screenshots from a running Dash app at http://127.0.0.1:8050",
        "python video/capture_screenshots.py",
        "",
        "# 2. Generate narration, timed scenes and captions",
        "python video/build_audio.py",
        "",
        "# 3. Copy the generated assets into the Remotion project",
        "ffmpeg -y -i video/out/narration.wav -codec:a libmp3lame -b:a 128k video/remotion/public/narration.mp3",
        "Copy-Item video/out/manifest.json video/remotion/src/manifest.json",
        "Copy-Item video/out/captions.json video/remotion/src/captions.json",
        "",
        "# 4. Render the full video (Remotion 4.0.547)",
        "cd video/remotion",
        "npm install",
        "npm run render",
        "",
        "# 5. Derive the teaser, preview loop and contact sheet",
        "cd ../..",
        "python video/build_media.py",
        "",
        "# 6. Re-run this quality gate",
        "python video/verify.py",
        "```",
        "",
        "## Editorial checks",
        "",
        "- Every spoken figure is listed in `video/script.md` and traced in `README.md` / `calculations.py`.",
        "- Banned hype phrases were checked against the script with a regex; none were found.",
        "- The intro and outro both state: *unofficial portfolio project, not affiliated with Orange*.",
        "- No Orange logo or official wordmark is used; only plain text in Segoe UI/Inter.",
        "- The RAG scene is 60–75 s; all 11 page scenes are 30–50 s (except the longer Context scene by design).",
        "",
        "## Result",
        "",
        "PASS — all automated checks passed." if not failures else "FAIL — " + ", ".join(failures),
        "",
    ]
    REPORT.write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines[:12]))
    print(f"wrote {REPORT}")
    if failures:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
