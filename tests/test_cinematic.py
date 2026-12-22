import shutil
import subprocess

import pytest

from quran_video_factory.cinematic import CinematicRenderError, render_scene_plan
from quran_video_factory.scenes import Scene, ScenePlan


def test_requires_asset_id():
    plan = ScenePlan("missing-id", (Scene("one", "nature", 2),))
    with pytest.raises(ValueError, match="asset_id"):
        render_scene_plan(plan, {}, "out.mp4")


def test_requires_existing_local_asset(tmp_path):
    plan = ScenePlan("missing-file", (Scene("one", "nature", 2, asset_id="a"),))
    with pytest.raises(ValueError, match="missing or empty"):
        render_scene_plan(plan, {"a": tmp_path / "absent.mp4"}, tmp_path / "out.mp4")


@pytest.mark.skipif(shutil.which("ffmpeg") is None, reason="FFmpeg is not installed")
def test_composes_two_local_clips_with_transition(tmp_path):
    first, second = tmp_path / "a.mp4", tmp_path / "b.mp4"
    for path, color in ((first, "0x243447"), (second, "0x52634A")):
        subprocess.run([
            "ffmpeg", "-hide_banner", "-loglevel", "error", "-y",
            "-f", "lavfi", "-i", f"color=c={color}:s=180x320:r=10:d=2",
            "-an", "-c:v", "libx264", "-pix_fmt", "yuv420p", str(path)
        ], check=True)
    plan = ScenePlan("two-scenes", (
        Scene("opening", "sky", 2, transition_in="cut", asset_id="a"),
        Scene("forest", "nature", 2, transition_in="dissolve", asset_id="b"),
    ))
    output = render_scene_plan(
        plan, {"a": first, "b": second}, tmp_path / "joined.mp4",
        transition_seconds=0.5, width=180, height=320, fps=10, preset="ultrafast"
    )
    assert output.is_file() and output.stat().st_size > 1000
