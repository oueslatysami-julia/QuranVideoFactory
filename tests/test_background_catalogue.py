import hashlib
import json

import pytest

from quran_video_factory.background_catalogue import (
    BackgroundCatalogueError,
    load_background_catalogue,
)


def write_catalogue(tmp_path, *, rights_status="pending", sha_override=None,
                    origin_type="stock_footage", generation_details=None):
    media = tmp_path / "forest.mp4"
    media.write_bytes(b"local-video-fixture")
    digest = hashlib.sha256(media.read_bytes()).hexdigest()
    entry = {
        "asset_id": "forest-001",
        "kind": "video",
        "category": "nature",
        "origin_type": origin_type,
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
    if generation_details is not None:
        entry["generation_details"] = generation_details
    path = tmp_path / "catalogue.json"
    path.write_text(json.dumps({"schema_version": 1, "assets": [entry]}), encoding="utf-8")
    return path


def test_loads_pending_asset_and_resolves_relative_path(tmp_path):
    path = write_catalogue(tmp_path)
    assets = load_background_catalogue(path)
    assert len(assets) == 1
    assert assets[0].asset_id == "forest-001"
    assert assets[0].record.rights_status == "pending"
    assert assets[0].origin_type == "stock_footage"
    assert assets[0].record.local_path == str((tmp_path / "forest.mp4").resolve())


def test_loads_approved_asset_with_platform_scope(tmp_path):
    path = write_catalogue(tmp_path, rights_status="approved")
    asset, = load_background_catalogue(path)
    assert asset.record.is_usable_for("tiktok")
    assert not asset.record.is_usable_for("facebook")


def test_loads_ai_generated_asset_with_generation_record(tmp_path):
    details = {
        "tool": "Local open-source renderer",
        "model": "documented-model-id",
        "prompt_reference": "prompts/sky-scene-01.md",
        "generated_on": "2026-12-23",
    }
    path = write_catalogue(
        tmp_path, origin_type="ai_generated", generation_details=details,
    )
    asset, = load_background_catalogue(path)
    assert asset.origin_type == "ai_generated"
    assert asset.generation_details == details


def test_ai_generated_asset_requires_generation_details(tmp_path):
    path = write_catalogue(tmp_path, origin_type="ai_generated")
    with pytest.raises(BackgroundCatalogueError, match="generation_details is required"):
        load_background_catalogue(path)


def test_generation_details_are_rejected_for_stock_assets(tmp_path):
    details = {
        "tool": "Tool", "model": "Model",
        "prompt_reference": "prompt.md", "generated_on": "2026-12-23",
    }
    path = write_catalogue(tmp_path, generation_details=details)
    with pytest.raises(BackgroundCatalogueError, match="only valid for ai_generated"):
        load_background_catalogue(path)


def test_rejects_stock_image_marked_as_video(tmp_path):
    path = write_catalogue(tmp_path, origin_type="stock_image")
    with pytest.raises(BackgroundCatalogueError, match="must be images"):
        load_background_catalogue(path)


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


@pytest.mark.parametrize("bad_category", [[], {}, None])
def test_rejects_non_string_category_without_crashing(tmp_path, bad_category):
    path = write_catalogue(tmp_path)
    payload = json.loads(path.read_text(encoding="utf-8"))
    payload["assets"][0]["category"] = bad_category
    path.write_text(json.dumps(payload), encoding="utf-8")
    with pytest.raises(BackgroundCatalogueError, match="category is unsupported"):
        load_background_catalogue(path)


@pytest.mark.parametrize("bad_cost", [True, float("nan"), float("inf"), -1])
def test_rejects_invalid_cost_values(tmp_path, bad_cost):
    path = write_catalogue(tmp_path)
    payload = json.loads(path.read_text(encoding="utf-8"))
    payload["assets"][0]["cost_usd"] = bad_cost
    path.write_text(json.dumps(payload), encoding="utf-8")
    with pytest.raises(BackgroundCatalogueError, match="cost_usd"):
        load_background_catalogue(path)


def test_rejects_non_boolean_commercial_use_flag(tmp_path):
    path = write_catalogue(tmp_path)
    payload = json.loads(path.read_text(encoding="utf-8"))
    payload["assets"][0]["commercial_use_allowed"] = "yes"
    path.write_text(json.dumps(payload), encoding="utf-8")
    with pytest.raises(BackgroundCatalogueError, match="commercial_use_allowed"):
        load_background_catalogue(path)


@pytest.mark.parametrize("bad_hash", ["z" * 64, "0" * 63, "not-a-hash"])
def test_rejects_malformed_hashes(tmp_path, bad_hash):
    path = write_catalogue(tmp_path, sha_override=bad_hash)
    with pytest.raises(BackgroundCatalogueError, match="sha256"):
        load_background_catalogue(path)
