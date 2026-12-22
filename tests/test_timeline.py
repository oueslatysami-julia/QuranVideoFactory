import pytest

from quran_video_factory.scenes import Scene, ScenePlan
from quran_video_factory.timeline import build_timeline, timeline_duration


def test_dissolve_overlaps_scenes_and_reduces_runtime():
    plan = ScenePlan(
        "cinematic",
        (
            Scene("opening", "sky", 10, transition_in="fade"),
            Scene("mountains", "landscape", 12, transition_in="dissolve"),
            Scene("mosque", "mosque", 8, transition_in="cut"),
        ),
    )
    timeline = build_timeline(plan, transition_seconds=2)
    assert [item.start_seconds for item in timeline] == [0, 8, 20]
    assert [item.end_seconds for item in timeline] == [10, 20, 28]
    assert [item.transition_seconds for item in timeline] == [0, 2, 0]
    assert timeline_duration(timeline) == 28


def test_transition_is_capped_to_half_of_shorter_scene():
    plan = ScenePlan(
        "short-scenes",
        (Scene("a", "sky", 2), Scene("b", "nature", 1, transition_in="fade")),
    )
    timeline = build_timeline(plan, transition_seconds=5)
    assert timeline[1].transition_seconds == 0.5
    assert timeline_duration(timeline) == 2.5


def test_cut_does_not_overlap():
    plan = ScenePlan(
        "hard-cut",
        (Scene("a", "sky", 4), Scene("b", "mosque", 6, transition_in="cut")),
    )
    timeline = build_timeline(plan, transition_seconds=1)
    assert timeline[1].start_seconds == 4
    assert timeline_duration(timeline) == 10


def test_negative_transition_duration_is_rejected():
    plan = ScenePlan("valid", (Scene("a", "sky", 4),))
    with pytest.raises(ValueError, match="not be negative"):
        build_timeline(plan, transition_seconds=-0.1)


def test_empty_timeline_duration_is_rejected():
    with pytest.raises(ValueError, match="at least one"):
        timeline_duration(())
