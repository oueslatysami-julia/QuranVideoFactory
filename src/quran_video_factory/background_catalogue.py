"""Load and validate the on-disk background catalogue.

The loader verifies file existence and SHA-256 integrity. It distinguishes
stock, original, public-domain, and AI-generated origins, but does not verify
licence claims, inspect visual suitability, or grant rights approval.
"""
from __future__ import annotations

import hashlib
import json
import math
import re
from datetime import date
from pathlib import Path

from quran_video_factory.asset_registry import AssetRecord
from quran_video_factory.background_library import BackgroundAsset


class BackgroundCatalogueError(ValueError):
    """Raised when a background catalogue or one of its files is invalid."""


def load_background_catalogue(
    catalogue_path: str | Path,
    *,
    verify_hashes: bool = True,
    require_existing_files: bool = True,
) -> tuple[BackgroundAsset, ...]:
    """Load catalogue entries, resolve paths relative to the catalogue, verify hashes."""
    source = Path(catalogue_path).expanduser()
    if not source.is_file():
        raise BackgroundCatalogueError(f"Catalogue file does not exist: {source}")
    try:
        payload = json.loads(source.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise BackgroundCatalogueError(f"Could not read valid catalogue JSON: {source}") from exc
    if not isinstance(payload, dict) or payload.get("schema_version") != 1:
        raise BackgroundCatalogueError("Unsupported or missing catalogue schema_version.")
    entries = payload.get("assets")
    if not isinstance(entries, list):
        raise BackgroundCatalogueError("Catalogue 'assets' must be a list.")

    result: list[BackgroundAsset] = []
    seen: set[str] = set()
    for index, entry in enumerate(entries):
        prefix = f"assets[{index}]"
        if not isinstance(entry, dict):
            raise BackgroundCatalogueError(f"{prefix} must be an object.")
        required = (
            "asset_id", "kind", "category", "origin_type", "local_path",
            "source", "sha256", "cost_usd", "rights_status", "allowed_platforms",
        )
        missing = [key for key in required if key not in entry]
        if missing:
            raise BackgroundCatalogueError(f"{prefix} missing fields: {', '.join(missing)}.")
        asset_id = entry["asset_id"]
        if not isinstance(asset_id, str) or not asset_id.strip():
            raise BackgroundCatalogueError(f"{prefix}.asset_id must be non-empty.")
        if asset_id in seen:
            raise BackgroundCatalogueError(f"Duplicate background asset_id: {asset_id}.")
        seen.add(asset_id)

        category = entry["category"]
        if not isinstance(category, str) or category not in {
            "mosque", "nature", "landscape", "sky", "architecture",
            "abstract", "mountains", "water", "desert",
        }:
            raise BackgroundCatalogueError(f"{prefix}.category is unsupported.")
        kind = entry["kind"]
        if not isinstance(kind, str) or kind not in {"image", "video"}:
            raise BackgroundCatalogueError(f"{prefix}.kind is unsupported.")
        origin_type = entry["origin_type"]
        if not isinstance(origin_type, str) or origin_type not in {
            "stock_footage", "stock_image", "ai_generated",
            "original_capture", "public_domain",
        }:
            raise BackgroundCatalogueError(f"{prefix}.origin_type is unsupported.")
        if origin_type == "stock_footage" and kind != "video":
            raise BackgroundCatalogueError(f"{prefix} stock_footage assets must be videos.")
        if origin_type == "stock_image" and kind != "image":
            raise BackgroundCatalogueError(f"{prefix} stock_image assets must be images.")

        generation = entry.get("generation_details")
        if origin_type == "ai_generated":
            if not isinstance(generation, dict):
                raise BackgroundCatalogueError(
                    f"{prefix}.generation_details is required for AI-generated assets."
                )
            for field in ("tool", "model", "prompt_reference", "generated_on"):
                value = generation.get(field)
                if not isinstance(value, str) or not value.strip():
                    raise BackgroundCatalogueError(
                        f"{prefix}.generation_details.{field} must be non-empty."
                    )
            try:
                date.fromisoformat(generation["generated_on"])
            except ValueError as exc:
                raise BackgroundCatalogueError(
                    f"{prefix}.generation_details.generated_on must be YYYY-MM-DD."
                ) from exc
        elif generation is not None:
            raise BackgroundCatalogueError(
                f"{prefix}.generation_details is only valid for ai_generated assets."
            )

        source_info = entry["source"]
        if not isinstance(source_info, dict):
            raise BackgroundCatalogueError(f"{prefix}.source must be an object.")
        source_name = source_info.get("name")
        source_url = source_info.get("url_or_generation_record")
        if not isinstance(source_name, str) or not source_name.strip():
            raise BackgroundCatalogueError(f"{prefix}.source.name must be non-empty.")
        if not isinstance(source_url, str) or not source_url.strip():
            raise BackgroundCatalogueError(
                f"{prefix}.source.url_or_generation_record must be non-empty."
            )

        relative_path = entry["local_path"]
        if not isinstance(relative_path, str) or not relative_path.strip():
            raise BackgroundCatalogueError(f"{prefix}.local_path must be non-empty.")
        media_path = Path(relative_path)
        if not media_path.is_absolute():
            media_path = (source.parent / media_path).resolve()
        if require_existing_files and (not media_path.is_file() or media_path.stat().st_size == 0):
            raise BackgroundCatalogueError(f"{prefix} local file is missing or empty: {media_path}")

        expected_hash = entry["sha256"]
        if not isinstance(expected_hash, str) or not re.fullmatch(r"[0-9a-fA-F]{64}", expected_hash):
            raise BackgroundCatalogueError(f"{prefix}.sha256 must contain 64 hexadecimal characters.")
        if verify_hashes:
            if not media_path.is_file():
                raise BackgroundCatalogueError(f"{prefix} cannot verify hash; local file is missing.")
            digest_builder = hashlib.sha256()
            with media_path.open("rb") as media_file:
                for chunk in iter(lambda: media_file.read(1024 * 1024), b""):
                    digest_builder.update(chunk)
            if digest_builder.hexdigest() != expected_hash.lower():
                raise BackgroundCatalogueError(f"{prefix} SHA-256 mismatch for {asset_id}.")

        platforms = entry["allowed_platforms"]
        if not isinstance(platforms, list) or any(not isinstance(x, str) for x in platforms):
            raise BackgroundCatalogueError(f"{prefix}.allowed_platforms must be a string list.")
        cost = entry["cost_usd"]
        if isinstance(cost, bool) or not isinstance(cost, (int, float)) or not math.isfinite(cost) or cost < 0:
            raise BackgroundCatalogueError(f"{prefix}.cost_usd must be a finite non-negative number.")
        if "commercial_use_allowed" in entry and not isinstance(entry["commercial_use_allowed"], bool):
            raise BackgroundCatalogueError(f"{prefix}.commercial_use_allowed must be a boolean.")
        if "attribution" in entry and entry["attribution"] is not None and not isinstance(entry["attribution"], str):
            raise BackgroundCatalogueError(f"{prefix}.attribution must be a string or null.")
        reviewed_on = entry.get("reviewed_on")
        try:
            review_date = date.fromisoformat(reviewed_on) if reviewed_on else None
        except (TypeError, ValueError) as exc:
            raise BackgroundCatalogueError(f"{prefix}.reviewed_on must be YYYY-MM-DD.") from exc

        try:
            record = AssetRecord(
                asset_id=asset_id,
                kind=kind,
                source_name=source_name,
                source_url=source_url,
                local_path=str(media_path),
                rights_status=entry["rights_status"],
                licence_name=entry.get("licence_name"),
                licence_url=entry.get("licence_url"),
                evidence_reference=entry.get("rights_evidence"),
                attribution_required=bool(entry.get("attribution")),
                attribution_text=entry.get("attribution"),
                allowed_platforms=tuple(platforms),
                commercial_use_allowed=bool(entry.get("commercial_use_allowed", False)),
                cost_usd=float(cost),
                reviewed_by=entry.get("reviewed_by"),
                reviewed_on=review_date,
            )
            result.append(BackgroundAsset(
                record, category, origin_type=origin_type,
                generation_details=generation,
            ))
        except (TypeError, ValueError) as exc:
            raise BackgroundCatalogueError(f"{prefix} is invalid: {exc}") from exc

    return tuple(result)
