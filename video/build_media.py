"""Derive the teaser, preview loop and review contact sheet from the final render.

Usage:
    python video/build_media.py

Reads video/out/manifest.json for exact scene start times so the teaser cuts
land on scene boundaries. Requires ffmpeg/ffprobe on PATH.
"""
from __future__ import annotations

import json
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
VIDEO = ROOT / "video"
OUT = VIDEO / "out"
MANIFEST = OUT / "manifest.json"
SOURCE = VIDEO / "remotion" / "out" / "walkthrough.mp4"
MEDIA = ROOT / "media"
DOCS = ROOT / "docs"


def run(args: list[str]) -> None:
    print("+", " ".join(str(a) for a in args))
    subprocess.run([str(a) for a in args], check=True)


def probe(path: Path) -> tuple[float, float, int, int]:
    result = subprocess.check_output(
        [
            "ffprobe", "-v", "error",
            "-select_streams", "v:0",
            "-show_entries", "stream=duration,width,height,nb_frames",
            "-of", "json", str(path),
        ],
        text=True,
    )
    stream = json.loads(result)["streams"][0]
    return (
        float(stream.get("duration") or 0),
        float(stream.get("nb_frames") or 0),
        int(stream["width"]),
        int(stream["height"]),
    )


def publish_main() -> None:
    """Re-encode the raw render so the published MP4 fits GitHub's file limit."""
    target = MEDIA / "orange-dashboard-walkthrough.mp4"
    run(
        [
            "ffmpeg", "-y", "-loglevel", "error", "-i", SOURCE,
            "-map", "0:v:0", "-map", "0:a:0",
            "-c:v", "libx264", "-preset", "slow", "-crf", "25",
            "-pix_fmt", "yuv420p", "-c:a", "copy",
            "-movflags", "+faststart", target,
        ]
    )
    print(
        f"published {target} "
        f"({SOURCE.stat().st_size / 1024 / 1024:.1f} -> "
        f"{target.stat().st_size / 1024 / 1024:.1f} MB)"
    )


def build_teaser(scenes: dict[int, dict]) -> None:
    # scene number -> seconds taken from the start of that scene
    plan = [(1, None), (4, 10.0), (5, 8.0), (7, 7.0), (10, 8.0), (15, 10.0), (16, None)]
    total_target = 60.0
    fixed = sum(d for _, d in plan if d is not None)
    last = total_target - fixed - scenes[1]["duration"]
    plan[-1] = (16, last)

    filters: list[str] = []
    for index, (number, duration) in enumerate(plan):
        start = scenes[number]["start"]
        duration = duration if duration is not None else scenes[number]["duration"]
        filters.append(
            f"[0:v]trim=start={start:.3f}:duration={duration:.3f},"
            f"setpts=PTS-STARTPTS[v{index}]"
        )
        filters.append(
            f"[0:a]atrim=start={start:.3f}:duration={duration:.3f},"
            f"asetpts=PTS-STARTPTS[a{index}]"
        )
    links = "".join(f"[v{i}][a{i}]" for i in range(len(plan)))
    filters.append(f"{links}concat=n={len(plan)}:v=1:a=1[outv][outa]")

    target = MEDIA / "orange-dashboard-teaser-60s.mp4"
    run(
        [
            "ffmpeg", "-y", "-loglevel", "error", "-i", SOURCE,
            "-filter_complex", ";".join(filters),
            "-map", "[outv]", "-map", "[outa]",
            "-c:v", "libx264", "-preset", "medium", "-crf", "23",
            "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "128k",
            "-movflags", "+faststart", target,
        ]
    )
    print(f"teaser target={total_target:.1f}s")


def build_preview() -> None:
    palette = OUT / "preview_palette.png"
    source = MEDIA / "orange-dashboard-teaser-60s.mp4"
    run(
        [
            "ffmpeg", "-y", "-loglevel", "error", "-ss", "0", "-t", "12", "-i", source,
            "-vf", "fps=12,scale=480:-1:flags=lanczos,palettegen=stats_mode=diff", palette,
        ]
    )
    gif = MEDIA / "preview.gif"
    run(
        [
            "ffmpeg", "-y", "-loglevel", "error", "-ss", "0", "-t", "12", "-i", source,
            "-i", palette,
            "-filter_complex", "[0:v]fps=12,scale=480:-1:flags=lanczos[x];[x][1:v]paletteuse=dither=bayer",
            "-loop", "0", gif,
        ]
    )
    webp = MEDIA / "preview.webp"
    run(
        [
            "ffmpeg", "-y", "-loglevel", "error", "-i", gif,
            "-c:v", "libwebp_anim", "-quality", "72", "-loop", "0", webp,
        ]
    )


def build_contact_sheet(total: float) -> None:
    interval = total / 12
    target = DOCS / "contact-sheet.jpg"
    run(
        [
            "ffmpeg", "-y", "-loglevel", "error", "-i", SOURCE,
            "-vf", f"fps=1/{interval:.6f},scale=320:180,tile=4x3:padding=4:margin=4:color=0xFF7900",
            "-frames:v", "1", "-q:v", "3", target,
        ]
    )


def main() -> None:
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    scenes = {scene["number"]: scene for scene in manifest["scenes"]}
    MEDIA.mkdir(parents=True, exist_ok=True)
    DOCS.mkdir(parents=True, exist_ok=True)

    publish_main()

    duration, frames, width, height = probe(SOURCE)
    print(f"source: {duration:.2f}s {frames:.0f} frames {width}x{height}")

    build_teaser(scenes)
    build_preview()
    build_contact_sheet(duration)

    for name in ("orange-dashboard-walkthrough.mp4", "orange-dashboard-teaser-60s.mp4", "preview.gif", "preview.webp"):
        path = MEDIA / name
        print(f"{name}: {path.stat().st_size / 1024 / 1024:.2f} MB")


if __name__ == "__main__":
    main()
