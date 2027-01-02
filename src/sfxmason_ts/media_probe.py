"""Bounded local FFprobe metadata inspection for compressed audio files."""
from __future__ import annotations

import json
import math
from pathlib import Path
import shutil
import subprocess


SUPPORTED_COMPRESSED = {".mp3", ".flac", ".ogg", ".m4a", ".aac"}


def probe_compressed_audio(path: Path) -> dict[str, object]:
    """Read local audio metadata; never invokes a shell or contacts a remote service."""
    target = Path(path).resolve(strict=True)
    if not target.is_file() or target.suffix.casefold() not in SUPPORTED_COMPRESSED:
        raise ValueError("source must be a supported compressed audio file")
    executable = shutil.which("ffprobe")
    if executable is None:
        raise RuntimeError("FFprobe is required for compressed audio; install local FFmpeg tools")
    try:
        completed = subprocess.run(
            [executable, "-v", "error", "-select_streams", "a:0",
             "-show_entries", "stream=codec_name,sample_rate,channels,duration:format=format_name,duration",
             "-of", "json", str(target)],
            check=True, capture_output=True, text=True, timeout=20,
        )
        payload = json.loads(completed.stdout)
    except (subprocess.SubprocessError, json.JSONDecodeError) as exc:
        raise ValueError("FFprobe could not inspect the compressed audio source") from exc
    streams = payload.get("streams")
    if not isinstance(streams, list) or not streams or not isinstance(streams[0], dict):
        raise ValueError("source contains no readable audio stream")
    stream = streams[0]
    fmt = payload.get("format") if isinstance(payload.get("format"), dict) else {}
    def positive_int(value: object, label: str) -> int:
        try:
            number = int(value)
        except (TypeError, ValueError) as exc:
            raise ValueError(f"audio {label} metadata is missing or invalid") from exc
        if number <= 0:
            raise ValueError(f"audio {label} metadata must be positive")
        return number
    duration_value = stream.get("duration") or fmt.get("duration")
    try:
        duration_seconds = float(duration_value)
    except (TypeError, ValueError) as exc:
        raise ValueError("audio duration metadata is missing or invalid") from exc
    if not math.isfinite(duration_seconds) or duration_seconds <= 0:
        raise ValueError("audio duration metadata must be finite and positive")
    channels = positive_int(stream.get("channels"), "channel count")
    if channels not in (1, 2):
        raise ValueError("only mono or stereo audio sources are supported")
    codec = stream.get("codec_name")
    if not isinstance(codec, str) or not codec:
        raise ValueError("audio codec metadata is missing")
    return {
        "codec_name": codec,
        "container_format": str(fmt.get("format_name", target.suffix.lstrip("."))),
        "sample_rate_hz": positive_int(stream.get("sample_rate"), "sample rate"),
        "channels": channels,
        "duration_ms": round(duration_seconds * 1000),
        "size_bytes": target.stat().st_size,
    }
