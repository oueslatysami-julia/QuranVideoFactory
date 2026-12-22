"""Validated editorial scene plans for future video rendering.

This module describes scene structure only. It does not download media,
render Quran text, or imply that any asset has reuse permission.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Literal

VisualType = Literal[
    "nature",
    "mosque",
    "landscape",
    "sky",
    "architecture",
    "abstract",
]
Transition = Literal["cut", "fade", "dissolve"]


@dataclass(frozen=True, slots=True)
class Scene:
    """One timed visual segment in an editorial plan."""

    scene_id: str
    visual_type: VisualType
    duration_seconds: float
    transition_in: Transition = "fade"
    asset_id: str | None = None

    def __post_init__(self) -> None:
        if not self.scene_id.strip():
            raise ValueError("scene_id must not be empty.")
        if self.visual_type not in {
            "nature", "mosque", "landscape", "sky", "architecture", "abstract"
        }:
            raise ValueError("Unsupported visual_type.")
        if self.duration_seconds <= 0:
            raise ValueError("Scene duration must be greater than zero.")
        if self.transition_in not in {"cut", "fade", "dissolve"}:
            raise ValueError("Unsupported transition_in.")
        if self.asset_id is not None and not self.asset_id.strip():
            raise ValueError("asset_id must be non-empty when provided.")


@dataclass(frozen=True, slots=True)
class ScenePlan:
    """A complete ordered scene plan with a variable total duration."""

    plan_id: str
    scenes: tuple[Scene, ...]

    def __post_init__(self) -> None:
        if not self.plan_id.strip():
            raise ValueError("plan_id must not be empty.")
        if not self.scenes:
            raise ValueError("A scene plan must contain at least one scene.")
        scene_ids = [scene.scene_id for scene in self.scenes]
        if len(scene_ids) != len(set(scene_ids)):
            raise ValueError("Scene IDs must be unique within a plan.")

    @property
    def total_duration_seconds(self) -> float:
        """Return the sum of scene durations without assuming a fixed video length."""
        return sum(scene.duration_seconds for scene in self.scenes)

    @property
    def visual_types(self) -> tuple[str, ...]:
        """Return visual categories in editorial order."""
        return tuple(scene.visual_type for scene in self.scenes)
