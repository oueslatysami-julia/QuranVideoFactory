import pytest

from quran_video_factory.scenes import Scene, ScenePlan


def test_scene_plan_supports_variable_total_duration():
    short = ScenePlan("short", (Scene("s1", "sky", 8.0),))
    long = ScenePlan(
        "long",
        (
            Scene("s1", "nature", 12.0),
            Scene("s2", "mosque", 18.5, transition_in="dissolve"),
        ),
    )

    assert short.total_duration_seconds == 8.0
    assert long.total_duration_seconds == 30.5
    assert long.visual_types == ("nature", "mosque")


def test_scene_plan_rejects_empty_scenes():
    with pytest.raises(ValueError, match="at least one"):
        ScenePlan("empty", ())


def test_scene_plan_rejects_duplicate_ids():
    with pytest.raises(ValueError, match="unique"):
        ScenePlan(
            "duplicate",
            (Scene("same", "sky", 5), Scene("same", "nature", 6)),
        )


@pytest.mark.parametrize("duration", [0, -1])
def test_scene_rejects_non_positive_duration(duration):
    with pytest.raises(ValueError, match="greater than zero"):
        Scene("invalid", "sky", duration)


def test_scene_rejects_blank_asset_id():
    with pytest.raises(ValueError, match="asset_id"):
        Scene("scene", "sky", 5, asset_id="  ")
