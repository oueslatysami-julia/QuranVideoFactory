import pytest
from datetime import date

from quran_video_factory.asset_registry import AssetRecord


def pending_asset(**overrides):
    values = dict(
        asset_id="forest-001",
        kind="video",
        source_name="Example source",
        source_url="https://example.org/forest",
        local_path="assets/forest.mp4",
    )
    values.update(overrides)
    return AssetRecord(**values)


def approved_asset(**overrides):
    values = dict(
        rights_status="approved",
        licence_name="CC0 1.0",
        licence_url="https://creativecommons.org/publicdomain/zero/1.0/",
        evidence_reference="licence-snapshot-001",
        allowed_platforms=("tiktok", "instagram"),
        commercial_use_allowed=True,
        reviewed_by="human-reviewer",
        reviewed_on=date(2026, 12, 22),
    )
    values.update(overrides)
    return pending_asset(**values)


def test_pending_asset_is_never_usable():
    asset = pending_asset()
    assert not asset.is_usable_for("tiktok")
    assert not asset.is_usable_for("instagram")


def test_approved_asset_is_usable_only_on_allowed_platforms():
    asset = approved_asset()
    assert asset.is_usable_for("tiktok")
    assert asset.is_usable_for("instagram")
    assert not asset.is_usable_for("facebook")


def test_approved_asset_requires_evidence_and_review():
    with pytest.raises(ValueError, match="licence details"):
        approved_asset(evidence_reference=None)


def test_approved_asset_requires_platform_scope():
    with pytest.raises(ValueError, match="at least one"):
        approved_asset(allowed_platforms=())


def test_paid_asset_cannot_be_approved_under_zero_budget():
    with pytest.raises(ValueError, match="zero-cost"):
        approved_asset(cost_usd=1.0)


def test_attribution_text_is_required_when_flagged():
    with pytest.raises(ValueError, match="Attribution text"):
        pending_asset(attribution_required=True)


def test_duplicate_platforms_are_rejected():
    with pytest.raises(ValueError, match="duplicates"):
        approved_asset(allowed_platforms=("tiktok", "tiktok"))
