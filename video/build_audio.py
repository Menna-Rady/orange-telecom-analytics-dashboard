"""Synthesise one TTS file per scene, time the video to the measured audio,
build a normalised narration track, and export SRT captions + a scene manifest.

Usage:
    python video/build_audio.py

Requires edge-tts and ffmpeg/ffprobe on PATH.
"""
from __future__ import annotations

import asyncio
import json
import os
import re
import subprocess
import wave
from pathlib import Path

import edge_tts

ROOT = Path(__file__).resolve().parents[1]
VIDEO = ROOT / "video"
OUT = VIDEO / "out"
AUDIO_DIR = OUT / "audio"
AUDIO_DIR.mkdir(parents=True, exist_ok=True)

VOICE = os.environ.get("TTS_VOICE", "en-US-AndrewNeural")
RATE = os.environ.get("TTS_RATE", "+5%")
PAUSE = float(os.environ.get("SCENE_PAUSE", "0.9"))
SAMPLE_RATE = 48000

SCENE_RE = re.compile(r"^## Scene (\d+) — (.+)$", re.MULTILINE)


def parse_script() -> list[dict]:
    text = (VIDEO / "script.md").read_text(encoding="utf-8")
    matches = list(SCENE_RE.finditer(text))
    scenes = []
    for index, match in enumerate(matches):
        end = matches[index + 1].start() if index + 1 < len(matches) else len(text)
        body = text[match.end():end].strip()
        body = re.sub(r"^> .*$\n?", "", body, flags=re.MULTILINE).strip()
        scenes.append(
            {"number": int(match.group(1)), "title": match.group(2).strip(), "text": body}
        )
    return scenes


def probe_duration(path: Path) -> float:
    result = subprocess.check_output(
        [
            "ffprobe", "-v", "error", "-show_entries", "format=duration",
            "-of", "default=noprint_wrappers=1:nokey=1", str(path),
        ],
        text=True,
    )
    return float(result.strip())


def decode_mono(path: Path, target: Path) -> None:
    subprocess.run(
        [
            "ffmpeg", "-y", "-loglevel", "error", "-i", str(path),
            "-ar", str(SAMPLE_RATE), "-ac", "1", "-c:a", "pcm_s16le", str(target),
        ],
        check=True,
    )


def split_caption(text: str, max_chars: int = 88) -> list[str]:
    sentences = re.split(r"(?<=[.!?])\s+", text)
    pieces: list[str] = []
    for sentence in sentences:
        if len(sentence) <= max_chars:
            pieces.append(sentence)
            continue
        chunks = re.split(r",\s+", sentence)
        current = ""
        for chunk in chunks:
            candidate = f"{current}, {chunk}" if current else chunk
            if len(candidate) <= max_chars:
                current = candidate
            else:
                if current:
                    pieces.append(current)
                words, line = chunk.split(), ""
                for word in words:
                    trial = f"{line} {word}".strip()
                    if len(trial) <= max_chars:
                        line = trial
                    else:
                        pieces.append(line)
                        line = word
                current = line
        if current:
            pieces.append(current)
    return [p.strip() for p in pieces if p.strip()]


def timestamp(seconds: float) -> str:
    millis = int(round(seconds * 1000))
    hours, millis = divmod(millis, 3_600_000)
    minutes, millis = divmod(millis, 60_000)
    secs, millis = divmod(millis, 1000)
    return f"{hours:02d}:{minutes:02d}:{secs:02d},{millis:03d}"


async def synth_all(scenes: list[dict]) -> None:
    for scene in scenes:
        target = AUDIO_DIR / f"scene{scene['number']:02d}.mp3"
        if target.exists() and probe_duration(target) > 1:
            continue
        print(f"TTS scene {scene['number']:02d}: {scene['title']}")
        await edge_tts.Communicate(
            scene["text"], VOICE, rate=RATE, volume="+0%"
        ).save(str(target))


def main() -> None:
    scenes = parse_script()
    asyncio.run(synth_all(scenes))

    combined = wave.open(str(OUT / "narration_raw.wav"), "wb")
    combined.setnchannels(1)
    combined.setsampwidth(2)
    combined.setframerate(SAMPLE_RATE)

    captions: list[dict] = []
    timeline: list[dict] = []
    cursor = 0.0

    for scene in scenes:
        number = scene["number"]
        mp3 = AUDIO_DIR / f"scene{number:02d}.mp3"
        wav = AUDIO_DIR / f"scene{number:02d}.wav"
        decode_mono(mp3, wav)
        spoken = probe_duration(mp3)
        with wave.open(str(wav), "rb") as handle:
            frames = handle.readframes(handle.getnframes())
        combined.writeframes(frames)
        pause = PAUSE + (0.4 if number in (3, 6, 8, 15) else 0.0)
        combined.writeframes(b"\x00\x00" * int(SAMPLE_RATE * pause))
        duration = spoken + pause

        pieces = split_caption(scene["text"])
        weights = [max(len(p), 1) for p in pieces]
        total_weight = sum(weights)
        caption_cursor = cursor
        for piece, weight in zip(pieces, weights):
            cue_duration = max(1.1, spoken * weight / total_weight)
            captions.append(
                {"start": caption_cursor, "end": caption_cursor + cue_duration, "text": piece}
            )
            caption_cursor += cue_duration

        timeline.append(
            {
                "number": number,
                "title": scene["title"],
                "start": round(cursor, 3),
                "duration": round(duration, 3),
                "spoken": round(spoken, 3),
                "text": scene["text"],
            }
        )
        cursor += duration

    combined.close()
    total = cursor

    subprocess.run(
        [
            "ffmpeg", "-y", "-loglevel", "error", "-i", str(OUT / "narration_raw.wav"),
            "-af", "loudnorm=I=-16:TP=-1.5:LRA=11", "-ar", "48000", "-ac", "1",
            str(OUT / "narration.wav"),
        ],
        check=True,
    )

    (OUT / "manifest.json").write_text(
        json.dumps({"totalDuration": round(total, 3), "scenes": timeline}, indent=2),
        encoding="utf-8",
    )
    (OUT / "captions.json").write_text(json.dumps(captions, indent=2), encoding="utf-8")

    srt_lines = []
    for index, cue in enumerate(captions, start=1):
        srt_lines.extend(
            [
                str(index),
                f"{timestamp(cue['start'])} --> {timestamp(cue['end'])}",
                cue["text"],
                "",
            ]
        )
    (ROOT / "media" / "captions.srt").parent.mkdir(parents=True, exist_ok=True)
    (ROOT / "media" / "captions.srt").write_text("\n".join(srt_lines), encoding="utf-8")

    print(f"scenes={len(scenes)} total={total:.1f}s ({total / 60:.2f} min)")
    print(f"voice={VOICE} rate={RATE} pause={PAUSE}s")
    print(f"wrote {OUT / 'manifest.json'}, {OUT / 'captions.json'}, media/captions.srt")


if __name__ == "__main__":
    main()
