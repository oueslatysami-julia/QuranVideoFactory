import hashlib
import json
from datetime import date

import pytest

from quran_video_factory.background_catalogue import (
    BackgroundCatalogueError,
    load_background_catalogue,
)


def write_catalogue(tmp_path, *, rights_status="pending", sha_override=None):
    media = tmp_path / "forest.mp4"
    media.write_bytes(b"local-video-fixture")
    digest = hashlib.sha256(media.read_bytes()).hexdigest()
    entry = {
        "asset_id": "forest-001",
        "kind": "video",
        "category": "nature",
        "local_path": "forest.mp4",
        "source": {"name": "Local test fixture", "url_or_generation_record": "https://example.org/item"},
        "sha256": sha_override or digest,
        "licence_name": "CC0" if rights_status == "approved" else None,
        "licence_url": "https://example.org/licence" if rights_status == "approved" else None,
        "rights_evidence": "test-evidence" if rights_status == "approved" else None,
        "attribution": None,
        "allowed_platforms": ["tiktok", "instagram"] if rights_status == "approved" else [],
        "commercial_use_allowed": True,
        "cost_usd": 0,
        "rights_status": rights_status,
        "reviewed_by": "reviewer" if rights_status == "approved" else None,
        "reviewed_on": "2026-12-23" if rights_status == "approved" else None,
    }
    path = tmp_path / "catalogue.json"
    path.write_text(json.dumps({"schema_version": 1, "assets": [entry]}), encoding="utf-8")
    return path


def test_loads_pending_asset_and_resolves_relative_path(tmp_path):
    path = write_catalogue(tmp_path)
    assets = load_background_catalogue(path)
    assert len(assets) == 1
    assert assets[0].asset_id == "forest-001"
    assert assets[0].record.rights_status == "pending"
    assert assets[0].record.local_path == str((tmp_path / "forest.mp4").resolve())


def test_loads_approved_asset_with_platform_scope(tmp_path):
    path = write_catalogue(tmp_path, rights_status="approved")
    asset, = load_background_catalogue(path)
    assert asset.record.is_usable_for("tiktok")
    assert not asset.record.is_usable_for("facebook")


def test_rejects_hash_mismatch(tmp_path):
    path = write_catalogue(tmp_path, sha_override="0" * 64)
    with pytest.raises(BackgroundCatalogueError, match="SHA-256 mismatch"):
        load_background_catalogue(path)


def test_rejects_missing_media(tmp_path):
    path = write_catalogue(tmp_path)
    (tmp_path / "forest.mp4").unlink()
    with pytest.raises(BackgroundCatalogueError, match="missing or empty"):
        load_background_catalogue(path)


def test_rejects_duplicate_asset_ids(tmp_path):
    path = write_catalogue(tmp_path)
    payload = json.loads(path.read_text(encoding="utf-8"))
    payload["assets"].append(payload["assets"][0])
    path.write_text(json.dumps(payload), encoding="utf-8")
    with pytest.raises(BackgroundCatalogueError, match="Duplicate"):
        load_background_catalogue(path)


def test_empty_starter_catalogue_loads(tmp_path):
    path = tmp_path / "catalogue.json"
    path.write_text(json.dumps({"schema_version": 1, "assets": []}), encoding="utf-8")
    assert load_background_catalogue(path) == ()
