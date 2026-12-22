"""Rights-aware selection of varied local backgrounds for a video.

This module selects already-downloaded, human-approved files. It does not
generate, download, license, or approve media.
"""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Literal, Sequence

from quran_video_factory.asset_registry import AssetRecord, Platform
from quran_video_factory.scenes import VisualType

OriginType = Literal[
    "stock_footage", "stock_image", "ai_generated",
    "original_capture", "public_domain",
]


@dataclass(frozen=True, slots=True)
class BackgroundAsset:
    """A visual category and provenance attached to a rights-tracked asset."""

    record: AssetRecord
    visual_type: VisualType
    tags: tuple[str, ...] = ()
    origin_type: OriginType = "stock_footage"
    generation_details: dict[str, str] | None = None

    @property
    def asset_id(self) -> str:
        return self.record.asset_id


def select_backgrounds(
    candidates: Sequence[BackgroundAsset],
    *,
    platform: Platform,
    count: int,
    recently_used_ids: Sequence[str] = (),
    preferred_types: Sequence[VisualType] = (),
    require_existing_files: bool = True,
) -> tuple[BackgroundAsset, ...]:
    """Choose distinct approved backgrounds while reducing recent repetition.

    Preferred categories are spread across the selection where possible.
    Recently used assets are deferred, not permanently blacklisted; if the
    fresh pool is too small, older approved assets may be reused as a fallback.
    """
    if count < 1:
        raise ValueError("count must be at least 1.")
    if len({item.asset_id for item in candidates}) != len(candidates):
        raise ValueError("Background asset IDs must be unique.")

    eligible = [
        item for item in candidates
        if item.record.is_usable_for(platform)
        and (not require_existing_files or (
            Path(item.record.local_path).is_file()
            and Path(item.record.local_path).stat().st_size > 0
        ))
    ]
    if len(eligible) < count:
        raise ValueError(
            f"Not enough eligible local backgrounds: need {count}, found {len(eligible)}."
        )

    recent = set(recently_used_ids)
    preferred = list(dict.fromkeys(preferred_types))
    type_rank = {kind: index for index, kind in enumerate(preferred)}

    def score(item: BackgroundAsset) -> tuple[int, int, str]:
        return (
            1 if item.asset_id in recent else 0,
            type_rank.get(item.visual_type, len(type_rank)),
            item.asset_id,
        )

    ordered: list[BackgroundAsset] = []
    remaining = sorted(eligible, key=score)
    category_order = preferred + [
        kind for kind in dict.fromkeys(x.visual_type for x in remaining)
        if kind not in preferred
    ]
    while remaining and len(ordered) < count:
        progressed = False
        for kind in category_order:
            match = next((item for item in remaining if item.visual_type == kind), None)
            if match is not None:
                ordered.append(match)
                remaining.remove(match)
                progressed = True
                if len(ordered) == count:
                    break
        if not progressed:
            break
    return tuple(ordered)
