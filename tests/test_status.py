from quran_video_factory.cli import build_status


def test_status_is_safe_and_explicit():
    status = build_status()

    assert status["application"] == "QuranVideoFactory"
    assert status["production_rendering"] == "not_implemented"
    assert status["publishing"] == "disabled"
    assert isinstance(status["ffmpeg_available"], bool)
