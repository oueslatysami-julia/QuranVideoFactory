"""Compose a scene plan from explicitly supplied local video assets with FFmpeg.

This module never downloads media and never assumes an asset is licensed.
Callers must supply an asset path for every scene and maintain their own
rights/attribution register. Audio and Quran overlays are intentionally separate.
"""
from __future__ import annotations

import shutil
import subprocess
from pathlib import Path
from typing import Mapping

from .scenes import ScenePlan
from .timeline import build_timeline


class CinematicRenderError(RuntimeError):
    """Raised when local footage cannot be composed."""


def render_scene_plan(
    plan: ScenePlan,
    asset_paths: Mapping[str, str | Path],
    output_path: str | Path,
    *,
    transition_seconds: float = 0.8,
    width: int = 1080,
    height: int = 1920,
    fps: int = 30,
    crf: int = 20,
    preset: str = "medium",
    darkness: float = 0.16,
) -> Path:
    """Render supplied local footage into one vertical MP4.

    Scene asset IDs are mandatory. Inputs are scaled/cropped to fill the
    requested canvas, then receive restrained brightness, contrast, saturation,
    and vignette grading. ``darkness`` is a brightness reduction from 0.0 to 0.5.
    Fade/dissolve transitions overlap; cuts concatenate.
    """
    ffmpeg = shutil.which("ffmpeg")
    if not ffmpeg:
        raise CinematicRenderError("FFmpeg executable was not found.")
    if width < 180 or height < 320 or width % 2 or height % 2:
        raise ValueError("width and height must be even and at least 180x320.")
    if not 1 <= fps <= 60:
        raise ValueError("fps must be between 1 and 60.")
    if not 0 <= crf <= 51:
        raise ValueError("crf must be between 0 and 51.")
    if preset not in {"ultrafast", "superfast", "veryfast", "faster", "fast", "medium", "slow", "slower", "veryslow"}:
        raise ValueError("Unsupported x264 preset.")
    if not 0.0 <= darkness <= 0.5:
        raise ValueError("darkness must be between 0.0 and 0.5.")

    inputs: list[Path] = []
    for scene in plan.scenes:
        if not scene.asset_id:
            raise ValueError(f"Scene {scene.scene_id!r} has no asset_id.")
        raw = asset_paths.get(scene.asset_id)
        if raw is None:
            raise ValueError(f"No local asset path supplied for {scene.asset_id!r}.")
        path = Path(raw).expanduser()
        if not path.is_file() or path.stat().st_size == 0:
            raise ValueError(f"Local video asset is missing or empty: {scene.asset_id!r}.")
        inputs.append(path)

    timeline = build_timeline(plan, transition_seconds=transition_seconds)
    destination = Path(output_path).expanduser()
    destination.parent.mkdir(parents=True, exist_ok=True)

    command = [ffmpeg, "-hide_banner", "-loglevel", "error", "-y"]
    for path in inputs:
        command += ["-i", str(path)]

    filters: list[str] = []
    for i, scene in enumerate(plan.scenes):
        filters.append(
            f"[{i}:v]trim=duration={scene.duration_seconds:.6f},"
            "setpts=PTS-STARTPTS,"
            f"scale={width}:{height}:force_original_aspect_ratio=increase,"
            f"crop={width}:{height},fps={fps},setsar=1,"
            f"eq=brightness={-darkness:.4f}:contrast=1.06:saturation=0.94,"
            f"vignette=PI/5,format=yuv420p[v{i}]"
        )

    current = "v0"
    accumulated = plan.scenes[0].duration_seconds
    for i in range(1, len(plan.scenes)):
        scene = plan.scenes[i]
        overlap = timeline[i].transition_seconds
        output_label = f"mix{i}"
        if overlap > 0:
            transition = "dissolve" if scene.transition_in == "dissolve" else "fade"
            offset = accumulated - overlap
            filters.append(
                f"[{current}][v{i}]xfade=transition={transition}:"
                f"duration={overlap:.6f}:offset={offset:.6f}[{output_label}]"
            )
            accumulated += scene.duration_seconds - overlap
        else:
            filters.append(
                f"[{current}][v{i}]concat=n=2:v=1:a=0[{output_label}]"
            )
            accumulated += scene.duration_seconds
        current = output_label

    command += [
        "-filter_complex", ";".join(filters),
        "-map", f"[{current}]",
        "-an",
        "-c:v", "libx264",
        "-preset", preset,
        "-crf", str(crf),
        "-pix_fmt", "yuv420p",
        "-r", str(fps),
        "-movflags", "+faststart",
        str(destination),
    ]
    result = subprocess.run(
        command, capture_output=True, text=True, check=False,
        timeout=max(120, int(accumulated * 30)),
    )
    if result.returncode:
        detail = result.stderr.strip()[-2500:] or "Unknown FFmpeg error."
        raise CinematicRenderError(f"FFmpeg scene composition failed: {detail}")
    if not destination.is_file() or destination.stat().st_size == 0:
        raise CinematicRenderError("FFmpeg did not create a non-empty MP4.")
    return destination
