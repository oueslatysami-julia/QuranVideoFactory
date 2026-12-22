from datetime import date

import pytest

from quran_video_factory.asset_registry import AssetRecord
from quran_video_factory.background_library import BackgroundAsset, select_backgrounds


def candidate(tmp_path, asset_id, visual_type="nature", approved=True):
    media = tmp_path / f"{asset_id}.jpg"
    media.write_bytes(b"fixture")
    record = AssetRecord(
        asset_id=asset_id,
        kind="image",
        source_name="Local test fixture",
        source_url="https://example.org/fixture",
        local_path=str(media),
        rights_status="approved" if approved else "pending",
        licence_name="CC0" if approved else None,
        licence_url="https://example.org/licence" if approved else None,
        evidence_reference="test-evidence" if approved else None,
        allowed_platforms=("tiktok", "instagram", "facebook") if approved else (),
        reviewed_by="test" if approved else None,
        reviewed_on=date(2026, 12, 22) if approved else None,
    )
    return BackgroundAsset(record, visual_type)


def test_selects_distinct_approved_files_and_spreads_categories(tmp_path):
    items = [
        candidate(tmp_path, "forest-a", "nature"),
        candidate(tmp_path, "forest-b", "nature"),
        candidate(tmp_path, "mosque-a", "mosque"),
        candidate(tmp_path, "sky-a", "sky"),
        candidate(tmp_path, "pending-a", "landscape", approved=False),
    ]
    selected = select_backgrounds(
        items, platform="tiktok", count=3,
        preferred_types=("mosque", "sky", "nature"),
    )
    assert [item.asset_id for item in selected] == ["mosque-a", "sky-a", "forest-a"]


def test_recent_assets_are_deferred_when_fresh_choices_exist(tmp_path):
    items = [candidate(tmp_path, f"asset-{i}") for i in range(3)]
    selected = select_backgrounds(
        items, platform="instagram", count=2,
        recently_used_ids=("asset-0", "asset-1"),
    )
    assert [item.asset_id for item in selected] == ["asset-2", "asset-0"]


def test_missing_local_files_are_not_selected(tmp_path):
    record = AssetRecord(
        asset_id="missing", kind="image", source_name="Test",
        source_url="https://example.org", local_path=str(tmp_path / "missing.jpg"),
        rights_status="approved", licence_name="CC0",
        licence_url="https://example.org/licence", evidence_reference="evidence",
        allowed_platforms=("tiktok",), reviewed_by="reviewer",
        reviewed_on=date(2026, 12, 22),
    )
    with pytest.raises(ValueError, match="found 0"):
        select_backgrounds(
            [BackgroundAsset(record, "nature")],
            platform="tiktok", count=1,
        )


def test_duplicate_ids_are_rejected(tmp_path):
    item = candidate(tmp_path, "same")
    with pytest.raises(ValueError, match="unique"):
        select_backgrounds([item, item], platform="tiktok", count=1)


def test_count_must_be_positive():
    with pytest.raises(ValueError, match="at least 1"):
        select_backgrounds([], platform="tiktok", count=0)
