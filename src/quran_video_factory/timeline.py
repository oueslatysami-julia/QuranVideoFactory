"""Deterministic timing calculations for multi-scene editorial plans.

Transition durations are explicit. A transition overlaps adjacent scenes, so
the final runtime is the sum of scene durations minus all transition overlaps.
This module plans timing only; it does not render or acquire media.
"""

from __future__ import annotations

from dataclasses import dataclass

from .scenes import ScenePlan


@dataclass(frozen=True, slots=True)
class TimedScene:
    """A scene's placement on the final timeline."""

    scene_id: str
    start_seconds: float
    end_seconds: float
    transition_in: str
    transition_seconds: float

    @property
    def duration_seconds(self) -> float:
        return self.end_seconds - self.start_seconds


def build_timeline(
    plan: ScenePlan,
    *,
    transition_seconds: float = 0.8,
) -> tuple[TimedScene, ...]:
    """Build a timeline with bounded overlaps for fade/dissolve transitions.

    A cut has no overlap. The first scene also has no incoming overlap because
    there is no preceding scene. Each overlap is capped at half the shorter
    adjacent scene, preventing transitions from consuming a scene.
    """
    if transition_seconds < 0:
        raise ValueError("transition_seconds must not be negative.")

    result: list[TimedScene] = []
    cursor = 0.0
    previous_duration: float | None = None

    for index, scene in enumerate(plan.scenes):
        overlap = 0.0
        if index and scene.transition_in != "cut":
            assert previous_duration is not None
            overlap = min(transition_seconds, previous_duration / 2, scene.duration_seconds / 2)

        start = cursor - overlap
        end = start + scene.duration_seconds
        result.append(
            TimedScene(
                scene_id=scene.scene_id,
                start_seconds=start,
                end_seconds=end,
                transition_in=scene.transition_in,
                transition_seconds=overlap,
            )
        )
        cursor = end
        previous_duration = scene.duration_seconds

    return tuple(result)


def timeline_duration(timeline: tuple[TimedScene, ...]) -> float:
    """Return the exact final runtime of a non-empty timeline."""
    if not timeline:
        raise ValueError("A timeline must contain at least one scene.")
    return timeline[-1].end_seconds
