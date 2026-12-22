import hashlib
import json
import shutil
import subprocess

import pytest

from quran_video_factory.media_inspector import MediaInspectionError, inspect_video


def test_rejects_missing_file(tmp_path):
    with pytest.raises(MediaInspectionError, match="missing or empty"):
        inspect_video(tmp_path / "missing.mp4")


def test_rejects_missing_ffprobe(tmp_path, monkeypatch):
    source = tmp_path / "clip.mp4"
    source.write_bytes(b"video")
    monkeypatch.setattr(shutil, "which", lambda _: None)
    with pytest.raises(MediaInspectionError, match="ffprobe"):
        inspect_video(source)


@pytest.mark.skipif(shutil.which("ffmpeg") is None or shutil.which("ffprobe") is None,
                    reason="FFmpeg/ffprobe is not installed")
def test_inspects_generated_video_and_hashes_exact_bytes(tmp_path):
    source = tmp_path / "fixture.mp4"
    subprocess.run([
        "ffmpeg", "-hide_banner", "-loglevel", "error", "-y",
        "-f", "lavfi", "-i", "color=c=0x243447:s=180x320:r=10:d=1.5",
        "-f", "lavfi", "-i", "anullsrc=r=44100:cl=stereo",
        "-t", "1.5", "-c:v", "libx264", "-pix_fmt", "yuv420p",
        "-c:a", "aac", str(source)
    ], check=True)
    report = inspect_video(source)
    assert report["sha256"] == hashlib.sha256(source.read_bytes()).hexdigest()
    assert report["width"] == 180
    assert report["height"] == 320
    assert report["has_audio"] is True
    assert report["rights_status"] == "NOT_CHECKED"
    assert report["technical_flags"]["vertical"] is True
