"""Rights-aware catalogue records for local visual assets.

A record is metadata only: it does not prove that a source's licence is valid.
Assets remain unusable until a human records the exact licence and evidence.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from typing import Literal

AssetKind = Literal["video", "image"]
RightsStatus = Literal["pending", "approved", "rejected"]
Platform = Literal["tiktok", "instagram", "facebook"]


@dataclass(frozen=True, slots=True)
class AssetRecord:
    """Traceable visual asset with explicit rights-review state."""

    asset_id: str
    kind: AssetKind
    source_name: str
    source_url: str
    local_path: str
    rights_status: RightsStatus = "pending"
    licence_name: str | None = None
    licence_url: str | None = None
    evidence_reference: str | None = None
    attribution_required: bool = False
    attribution_text: str | None = None
    allowed_platforms: tuple[Platform, ...] = ()
    commercial_use_allowed: bool = False
    cost_usd: float = 0.0
    reviewed_by: str | None = None
    reviewed_on: date | None = None

    def __post_init__(self) -> None:
        for field_name in ("asset_id", "source_name", "source_url", "local_path"):
            value = getattr(self, field_name)
            if not isinstance(value, str) or not value.strip():
                raise ValueError(f"{field_name} must not be empty.")
        if self.kind not in {"video", "image"}:
            raise ValueError("Unsupported asset kind.")
        if self.rights_status not in {"pending", "approved", "rejected"}:
            raise ValueError("Unsupported rights status.")
        if self.cost_usd < 0:
            raise ValueError("Asset cost cannot be negative.")
        if len(self.allowed_platforms) != len(set(self.allowed_platforms)):
            raise ValueError("Allowed platforms must not contain duplicates.")
        if any(p not in {"tiktok", "instagram", "facebook"} for p in self.allowed_platforms):
            raise ValueError("Unsupported platform.")
        if self.attribution_required and not (self.attribution_text or "").strip():
            raise ValueError("Attribution text is required when attribution is required.")
        if self.rights_status == "approved":
            required = {
                "licence_name": self.licence_name,
                "licence_url": self.licence_url,
                "evidence_reference": self.evidence_reference,
                "reviewed_by": self.reviewed_by,
            }
            missing = [name for name, value in required.items() if not (value or "").strip()]
            if missing or self.reviewed_on is None:
                raise ValueError(
                    "Approved assets require licence details, evidence, reviewer, and review date."
                )
            if not self.allowed_platforms:
                raise ValueError("Approved assets must list at least one allowed platform.")
            if self.cost_usd != 0:
                raise ValueError("Only zero-cost assets can be approved in this project.")

    def is_usable_for(self, platform: Platform) -> bool:
        """Return true only for explicitly approved, zero-cost platform use."""
        return (
            self.rights_status == "approved"
            and self.cost_usd == 0
            and platform in self.allowed_platforms
        )
