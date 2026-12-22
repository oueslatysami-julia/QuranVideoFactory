"""Synthetic demo rendering helpers (no Quran media or external assets)."""

from __future__ import annotations

import shutil
import subprocess
from pathlib import Path


class RenderError(RuntimeError):
    """Raised when FFmpeg is unavailable or a render fails."""


def render_synthetic_demo(
    output_path: str | Path,
    *,
    duration: float = 3.0,
    width: int = 360,
    height: int = 640,
    fps: int = 30,
) -> Path:
    """Render a short abstract vertical MP4 for pipeline testing.

    The output contains generated color and geometric shapes only. It does not
    use Quran text, recitation, stock footage, or network resources.
    """
    ffmpeg = shutil.which("ffmpeg")
    if not ffmpeg:
        raise RenderError("FFmpeg executable was not found.")

    if duration <= 0 or duration > 30:
        raise ValueError("duration must be greater than 0 and at most 30 seconds.")
    if width < 180 or height < 320 or width % 2 or height % 2:
        raise ValueError("width and height must be even and at least 180x320.")
    if fps < 1 or fps > 60:
        raise ValueError("fps must be between 1 and 60.")

    destination = Path(output_path).expanduser()
    destination.parent.mkdir(parents=True, exist_ok=True)

    video_filter = (
        "drawbox=x=0:y=ih*0.37:w=iw:h=ih*0.26:"
        "color=0xD6B66A@0.12:t=fill,"
        "drawbox=x=iw*0.08:y=ih*0.08:w=iw*0.84:h=2:"
        "color=0xD6B66A@0.8:t=fill,"
        "fade=t=in:st=0:d=0.5,"
        f"fade=t=out:st={max(0.0, duration - 0.5):.3f}:d=0.5"
    )
    command = [
        ffmpeg,
        "-hide_banner",
        "-loglevel",
        "error",
        "-y",
        "-f",
        "lavfi",
        "-i",
        f"color=c=0x101827:s={width}x{height}:r={fps}:d={duration}",
        "-vf",
        video_filter,
        "-an",
        "-c:v",
        "libx264",
        "-preset",
        "ultrafast",
        "-crf",
        "24",
        "-pix_fmt",
        "yuv420p",
        "-movflags",
        "+faststart",
        str(destination),
    ]
    completed = subprocess.run(
        command,
        capture_output=True,
        text=True,
        check=False,
        timeout=max(60, int(duration * 20)),
    )
    if completed.returncode != 0:
        message = completed.stderr.strip()[-2000:] or "Unknown FFmpeg error."
        raise RenderError(f"FFmpeg render failed: {message}")
    if not destination.is_file() or destination.stat().st_size == 0:
        raise RenderError("FFmpeg finished without creating a valid output file.")
    return destination
