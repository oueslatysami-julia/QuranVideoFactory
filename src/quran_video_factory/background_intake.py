"""Create pending background-catalogue records from local media files.

This module never downloads, approves, or modifies the media itself.
"""
from __future__ import annotations

import hashlib
import json
import os
from datetime import date
from pathlib import Path
from typing import Any

from quran_video_factory.background_catalogue import BackgroundCatalogueError, load_background_catalogue


CATEGORIES = {
    "mosque", "nature", "landscape", "sky", "architecture",
    "abstract", "mountains", "water", "desert",
}
ORIGINS = {
    "stock_footage", "stock_image", "ai_generated",
    "original_capture", "public_domain",
}


def register_pending_background(
    media_path: str | Path,
    catalogue_path: str | Path,
    *,
    asset_id: str,
    kind: str,
    category: str,
    origin_type: str,
    source_name: str,
    source_reference: str,
    generation_details: dict[str, str] | None = None,
) -> dict[str, Any]:
    """Append one integrity-checked, zero-cost, pending asset record."""
    media = Path(media_path).expanduser().resolve()
    catalogue = Path(catalogue_path).expanduser().resolve()
    if not media.is_file() or media.stat().st_size == 0:
        raise BackgroundCatalogueError(f"Media file is missing or empty: {media}")
    if not asset_id.strip() or not source_name.strip() or not source_reference.strip():
        raise BackgroundCatalogueError("Asset ID and source details must not be empty.")
    if kind not in {"image", "video"}:
        raise BackgroundCatalogueError("kind must be image or video.")
    if category not in CATEGORIES:
        raise BackgroundCatalogueError("Unsupported background category.")
    if origin_type not in ORIGINS:
        raise BackgroundCatalogueError("Unsupported origin_type.")
    if origin_type == "stock_footage" and kind != "video":
        raise BackgroundCatalogueError("stock_footage assets must be videos.")
    if origin_type == "stock_image" and kind != "image":
        raise BackgroundCatalogueError("stock_image assets must be images.")

    if origin_type == "ai_generated":
        if not isinstance(generation_details, dict):
            raise BackgroundCatalogueError("AI-generated assets require generation details.")
        for field in ("tool", "model", "prompt_reference", "generated_on"):
            value = generation_details.get(field)
            if not isinstance(value, str) or not value.strip():
                raise BackgroundCatalogueError(f"generation_details.{field} must not be empty.")
        try:
            date.fromisoformat(generation_details["generated_on"])
        except ValueError as exc:
            raise BackgroundCatalogueError("generation_details.generated_on must be YYYY-MM-DD.") from exc
    elif generation_details is not None:
        raise BackgroundCatalogueError("generation_details are only valid for AI-generated assets.")

    if catalogue.exists():
        try:
            payload = json.loads(catalogue.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            raise BackgroundCatalogueError("Cannot read existing catalogue JSON.") from exc
        if not isinstance(payload, dict) or payload.get("schema_version") != 1 or not isinstance(payload.get("assets"), list):
            raise BackgroundCatalogueError("Existing catalogue has an invalid structure.")
    else:
        payload = {"schema_version": 1, "assets": []}

    if any(isinstance(item, dict) and item.get("asset_id") == asset_id for item in payload["assets"]):
        raise BackgroundCatalogueError(f"Duplicate background asset_id: {asset_id}.")

    digest = hashlib.sha256()
    with media.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)

    try:
        local_path = str(media.relative_to(catalogue.parent))
    except ValueError:
        local_path = str(media)

    entry: dict[str, Any] = {
        "asset_id": asset_id,
        "kind": kind,
        "category": category,
        "origin_type": origin_type,
        "local_path": local_path,
        "source": {
            "name": source_name,
            "url_or_generation_record": source_reference,
        },
        "sha256": digest.hexdigest(),
        "licence_name": None,
        "licence_url": None,
        "rights_evidence": None,
        "attribution": None,
        "allowed_platforms": [],
        "commercial_use_allowed": False,
        "cost_usd": 0,
        "rights_status": "pending",
        "reviewed_by": None,
        "reviewed_on": None,
    }
    if generation_details is not None:
        entry["generation_details"] = generation_details
    payload["assets"].append(entry)

    catalogue.parent.mkdir(parents=True, exist_ok=True)
    temporary = catalogue.with_suffix(catalogue.suffix + ".tmp")
    temporary.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    os.replace(temporary, catalogue)

    # Re-load the complete catalogue to catch path/hash/schema inconsistencies.
    load_background_catalogue(catalogue)
    return entry
