"""Load and validate the on-disk background catalogue.

The loader verifies file existence and SHA-256 integrity. It does not verify
licence claims, inspect visual suitability, or grant rights approval.
"""
from __future__ import annotations

import hashlib
import json
from datetime import date
from pathlib import Path
from typing import Any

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
            "asset_id", "kind", "category", "local_path", "source", "sha256",
            "cost_usd", "rights_status", "allowed_platforms",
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
        if category not in {
            "mosque", "nature", "landscape", "sky", "architecture",
            "abstract", "mountains", "water", "desert",
        }:
            raise BackgroundCatalogueError(f"{prefix}.category is unsupported.")
        kind = entry["kind"]
        if kind not in {"image", "video"}:
            raise BackgroundCatalogueError(f"{prefix}.kind is unsupported.")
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
        if not isinstance(expected_hash, str) or len(expected_hash) != 64:
            raise BackgroundCatalogueError(f"{prefix}.sha256 must contain 64 hexadecimal characters.")
        if verify_hashes:
            try:
                int(expected_hash, 16)
            except ValueError as exc:
                raise BackgroundCatalogueError(f"{prefix}.sha256 is not hexadecimal.") from exc
            if not media_path.is_file():
                raise BackgroundCatalogueError(f"{prefix} cannot verify hash; local file is missing.")
            digest = hashlib.sha256(media_path.read_bytes()).hexdigest()
            if digest.lower() != expected_hash.lower():
                raise BackgroundCatalogueError(f"{prefix} SHA-256 mismatch for {asset_id}.")

        platforms = entry["allowed_platforms"]
        if not isinstance(platforms, list) or any(not isinstance(x, str) for x in platforms):
            raise BackgroundCatalogueError(f"{prefix}.allowed_platforms must be a string list.")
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
                cost_usd=float(entry["cost_usd"]),
                reviewed_by=entry.get("reviewed_by"),
                reviewed_on=review_date,
            )
            result.append(BackgroundAsset(record, category))
        except (TypeError, ValueError) as exc:
            raise BackgroundCatalogueError(f"{prefix} is invalid: {exc}") from exc

    return tuple(result)
