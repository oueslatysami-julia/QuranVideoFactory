import pytest

from quran_video_factory.arabic_ass import (
    ArabicSubtitle,
    AssStyle,
    build_ass_document,
    escape_ass_text,
)


def test_ass_document_preserves_arabic_text_and_timing():
    arabic = "سُبْحَانَ اللَّهِ"
    result = build_ass_document((ArabicSubtitle(0, 4.25, arabic),))
    assert arabic in result
    assert "Dialogue: 0,0:00:00.00,0:00:04.25,Quran" in result
    assert "PlayResX: 1080" in result
    assert "PlayResY: 1920" in result


def test_ass_text_escapes_control_characters_and_maps_newlines():
    assert escape_ass_text(r"{\an8}سطر 1\nسطر 2") == r"\{\\an8\}سطر 1\\Nسطر 2"


@pytest.mark.parametrize(
    "start,end,text",
    [(-1, 2, "نص"), (2, 2, "نص"), (3, 2, "نص"), (0, 1, "  ")],
)
def test_subtitle_rejects_invalid_values(start, end, text):
    with pytest.raises(ValueError):
        ArabicSubtitle(start, end, text)


def test_document_rejects_empty_or_unordered_events():
    with pytest.raises(ValueError, match="At least one"):
        build_ass_document(())
    with pytest.raises(ValueError, match="ordered"):
        build_ass_document(
            (ArabicSubtitle(2, 3, "ثان"), ArabicSubtitle(1, 2, "أول"))
        )


def test_style_validation():
    with pytest.raises(ValueError, match="font_name"):
        AssStyle(font_name=" ")
    with pytest.raises(ValueError, match="font_size"):
        AssStyle(font_size=0)
