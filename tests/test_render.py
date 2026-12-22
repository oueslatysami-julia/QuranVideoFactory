import shutil

import pytest

from quran_video_factory.render import RenderError, render_synthetic_demo


def test_render_rejects_invalid_duration(tmp_path):
    with pytest.raises(ValueError):
        render_synthetic_demo(tmp_path / "invalid.mp4", duration=0)


def test_render_rejects_odd_dimensions(tmp_path):
    with pytest.raises(ValueError):
        render_synthetic_demo(tmp_path / "invalid.mp4", width=361, height=640)


@pytest.mark.skipif(shutil.which("ffmpeg") is None, reason="FFmpeg is not installed")
def test_synthetic_demo_creates_nonempty_mp4(tmp_path):
    output = render_synthetic_demo(
        tmp_path / "demo.mp4",
        duration=1.0,
        width=180,
        height=320,
        fps=10,
    )
    assert output.exists()
    assert output.stat().st_size > 1000
