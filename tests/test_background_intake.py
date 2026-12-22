import hashlib
import json

import pytest

from quran_video_factory.background_catalogue import BackgroundCatalogueError, load_background_catalogue
from quran_video_factory.background_intake import register_pending_background


def test_registers_file_as_pending_and_hashes_it(tmp_path):
    media = tmp_path / "waterfall.mp4"
    media.write_bytes(b"individual-background-video")
    catalogue = tmp_path / "assets" / "catalogue.json"
    entry = register_pending_background(
        media, catalogue, asset_id="waterfall-01", kind="video",
        category="water", origin_type="stock_footage",
        source_name="Pexels", source_reference="https://example.org/video",
    )
    assert entry["rights_status"] == "pending"
    assert entry["allowed_platforms"] == []
    assert entry["cost_usd"] == 0
    assert entry["sha256"] == hashlib.sha256(media.read_bytes()).hexdigest()
    loaded = load_background_catalogue(catalogue)
    assert len(loaded) == 1
    assert loaded[0].record.rights_status == "pending"


def test_rejects_duplicate_asset_id(tmp_path):
    media = tmp_path / "scene.jpg"
    media.write_bytes(b"image")
    catalogue = tmp_path / "catalogue.json"
    args = dict(
        asset_id="scene-01", kind="image", category="nature",
        origin_type="stock_image", source_name="Source",
        source_reference="https://example.org/image",
    )
    register_pending_background(media, catalogue, **args)
    with pytest.raises(BackgroundCatalogueError, match="Duplicate"):
        register_pending_background(media, catalogue, **args)


def test_ai_background_requires_generation_provenance(tmp_path):
    media = tmp_path / "generated.png"
    media.write_bytes(b"image")
    with pytest.raises(BackgroundCatalogueError, match="generation details"):
        register_pending_background(
            media, tmp_path / "catalogue.json", asset_id="ai-01",
            kind="image", category="sky", origin_type="ai_generated",
            source_name="Local model", source_reference="generation-record",
        )


def test_ai_background_records_generation_provenance(tmp_path):
    media = tmp_path / "generated.png"
    media.write_bytes(b"image")
    details = {
        "tool": "Local tool", "model": "Model v1",
        "prompt_reference": "prompts/sky.md", "generated_on": "2026-12-23",
    }
    entry = register_pending_background(
        media, tmp_path / "catalogue.json", asset_id="ai-02",
        kind="image", category="sky", origin_type="ai_generated",
        source_name="Local model", source_reference="generation-record",
        generation_details=details,
    )
    assert entry["generation_details"] == details


def test_rejects_stock_footage_image_mismatch(tmp_path):
    media = tmp_path / "scene.jpg"
    media.write_bytes(b"image")
    with pytest.raises(BackgroundCatalogueError, match="must be videos"):
        register_pending_background(
            media, tmp_path / "catalogue.json", asset_id="bad-01",
            kind="image", category="nature", origin_type="stock_footage",
            source_name="Source", source_reference="https://example.org",
        )


def test_rejects_missing_media(tmp_path):
    with pytest.raises(BackgroundCatalogueError, match="missing or empty"):
        register_pending_background(
            tmp_path / "missing.mp4", tmp_path / "catalogue.json",
            asset_id="missing-01", kind="video", category="nature",
            origin_type="stock_footage", source_name="Source",
            source_reference="https://example.org",
        )
