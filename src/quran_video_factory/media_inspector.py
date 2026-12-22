"""Inspect local video files before they enter the production asset catalogue.

This module reports technical facts only. It does not approve licensing or editorial use.
"""
from __future__ import annotations

import hashlib
import json
import shutil
import subprocess
from pathlib import Path
from typing import Any


class MediaInspectionError(RuntimeError):
    """Raised when a media file cannot be inspected safely."""


def inspect_video(path: str | Path) -> dict[str, Any]:
    source = Path(path)
    if not source.is_file() or source.stat().st_size <= 0:
        raise MediaInspectionError(f"Video file is missing or empty: {source}")
    ffprobe = shutil.which("ffprobe")
    if not ffprobe:
        raise MediaInspectionError("ffprobe is not installed or not on PATH")

    command = [
        ffprobe, "-v", "error", "-show_entries",
        "format=duration,size,format_name:stream=index,codec_type,codec_name,width,height,avg_frame_rate,r_frame_rate,duration,sample_rate,channels",
        "-of", "json", str(source),
    ]
    try:
        completed = subprocess.run(command, check=True, capture_output=True, text=True)
        payload = json.loads(completed.stdout)
    except (subprocess.CalledProcessError, json.JSONDecodeError) as exc:
        raise MediaInspectionError(f"ffprobe could not inspect {source}") from exc

    streams = payload.get("streams", [])
    video = next((item for item in streams if item.get("codec_type") == "video"), None)
    audio = next((item for item in streams if item.get("codec_type") == "audio"), None)
    if video is None:
        raise MediaInspectionError("The file has no video stream")

    digest = hashlib.sha256()
    with source.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)

    fmt = payload.get("format", {})
    duration = float(fmt.get("duration") or video.get("duration") or 0)
    width, height = int(video.get("width") or 0), int(video.get("height") or 0)
    try:
        numerator, denominator = (video.get("avg_frame_rate") or "0/1").split("/", 1)
        fps = float(numerator) / float(denominator) if float(denominator) else 0.0
    except (ValueError, ZeroDivisionError):
        fps = 0.0

    return {
        "file_name": source.name,
        "file_size_bytes": source.stat().st_size,
        "sha256": digest.hexdigest(),
        "container": fmt.get("format_name"),
        "duration_seconds": round(duration, 3),
        "width": width,
        "height": height,
        "aspect_ratio": round(width / height, 5) if height else None,
        "fps": round(fps, 3),
        "video_codec": video.get("codec_name"),
        "has_audio": audio is not None,
        "audio_codec": audio.get("codec_name") if audio else None,
        "audio_sample_rate": audio.get("sample_rate") if audio else None,
        "audio_channels": audio.get("channels") if audio else None,
        "technical_flags": {
            "vertical": height > width,
            "full_hd_vertical_or_better": height >= 1920 and height > width,
            "has_audio": audio is not None,
            "duration_positive": duration > 0,
        },
        "rights_status": "NOT_CHECKED",
        "editorial_status": "NOT_REVIEWED",
    }
