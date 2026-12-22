# Arabic Quran Typography and Font Evaluation — QuranVideoFactory

Research snapshot: 2026-12-22

## 1. Decision objective

Choose a font and rendering method for Quranic Arabic burned into vertical videos (1080×1920, viewed primarily on phones). The priority order is:

1. Exact and reliable rendering of the intended Quranic script, diacritics, and verse signs.
2. Legibility at real phone size over cinematic footage.
3. Correct shaping, RTL order, line wrapping, and glyph placement.
4. Reproducible rendering in the server environment.
5. Clear permission to use and redistribute the font file in this project.

A beautiful font that drops or misplaces a Quranic mark is not acceptable.

## 2. Strongest Quran-specific candidate: KFGQPC Uthmanic Script — Hafs v3.0

The King Fahd Glorious Qur'an Printing Complex's official font page lists a Hafs 'an Asim Uthmanic-script font, version 3.0, with a ZIP download and SHA-256 checksum. The Complex describes it as specifically built for Quranic text matching the Uthmanic script of the Madinah Mushaf, using Unicode, with work overseen by the Mushaf calligrapher Sheikh Uthman Taha.

Official source:
- https://qurancomplex.gov.sa/fonts/hafs
- Font collection: https://qurancomplex.gov.sa/fonts

Official page metadata:
- Version: 3.0
- Package: ZIP
- Published SHA-256: DB6329E457B912E012160EC1EAA5CF15BD2116F47EA0F466A6C8951EA5F95C29

Why it is the leading candidate:
- It is explicitly intended for Quranic text, not generic Arabic body copy.
- It targets the Hafs reading and Madinah Mushaf Uthmanic script.
- It includes Quran-specific marks and Unicode-oriented text handling.
- The user's selected reciter is Yasser Al-Dosari; the project must verify that the actual recording and Quran text are Hafs before using this font/text pairing.

Important limitation:
- A font alone does not guarantee correctness. The input text must use the exact supported Unicode characters and encoding conventions, and the renderer must correctly shape and position all marks.
- Preserve the downloaded font package unchanged unless the rights holder explicitly permits a particular operation.
- Inspect and archive the license/EULA included with the official download before redistributing the font in a public repository or application. The official page is the source of truth; third-party summaries are not a substitute for the actual terms.

## 3. Alternative: Amiri / Amiri Quran

Official project:
- https://aliftype.com/amiri/english.html
- Source repository: https://github.com/aliftype/amiri

Amiri is a classical Naskh Arabic typeface intended for book and running-text typesetting. The project states that it supports Quranic notation and is distributed under the SIL Open Font License (OFL). Amiri Quran is a related variant intended for Quranic typesetting.

Strengths:
- Elegant and highly readable Naskh style.
- Explicit support for many Arabic Unicode characters, including Quranic notation.
- OFL licensing is comparatively flexible for embedding and redistribution, subject to the license conditions.

Why it is not the first choice for the canonical Quran overlay:
- It is a general Arabic typeface with Quranic notation support, while KFGQPC Hafs is specifically designed to reproduce the Uthmanic script of the Madinah Mushaf.
- It remains a valuable fallback and a possible editorial font for non-Quran Arabic labels, headings, or supporting text after visual review.

## 4. Separate screen font candidate

The Complex also publishes a distinct "Screens and Smart Devices" Arabic font family. Its official page describes it as designed for clear text and headings on smart-device screens, televisions, websites, and signage:
- https://qurancomplex.gov.sa/fonts/screens-and-smart-devices-regular

This is a candidate for non-Quran UI labels, titles, and metadata overlays. Do not use it for Quranic ayat unless it passes the complete Quranic glyph and mark test suite. Its screen-oriented description alone does not establish Quran-text suitability.

## 5. Recommended font roles

Provisional role assignment:

| Use | Candidate | Status |
|---|---|---|
| Quranic ayat in Hafs/Uthmanic script | KFGQPC Uthmanic Script — Hafs v3.0 | First-choice candidate; must pass test suite and license review |
| Fallback Quranic typesetting | Amiri Quran | Secondary candidate; must pass same test suite |
| Non-Quran Arabic titles/labels | KFGQPC Screens and Smart Devices or Amiri | Compare at phone scale |
| Latin metadata (reciter name, short credits) | A clear Latin sans-serif | To be selected separately |

Do not use one decorative font for every type of text. Keep Quran text visually distinct and make secondary labels subordinate.

## 6. Required visual and technical test

Build one controlled comparison render using identical text, size, line width, color, shadow, background, and video settings for each candidate.

Test passage content must include:
- Basmalah with full marks.
- A verse containing shadda, sukun, tanwin, dagger alif, and small Quranic signs.
- A verse containing a sajdah or other relevant stop/recitation mark where applicable.
- Long Arabic lines requiring wrapping.
- Verse-end markers and verse numbers.
- A mixed overlay with Arabic ayah plus a separate Latin reciter credit.

For every font, verify:
1. No missing-glyph boxes or substituted marks.
2. Correct joining and letter forms.
3. All diacritics are visible, correctly attached, and not clipped.
4. Correct RTL order and punctuation placement.
5. No overlap between marks, letters, and verse markers.
6. Line breaks do not split or reorder Quranic text incorrectly.
7. Readability on a real Android phone at normal viewing size.
8. Output remains correct after encoding and social-platform recompression.

Use a renderer with proper Arabic shaping and bidirectional support. Continue the existing technical recommendation to test ASS/libass with complex shaping/HarfBuzz against Pillow/libraqm. Never reverse Arabic strings manually or remove Quranic marks to make a font appear to work.

## 7. Acceptance gate

No font is approved for production until:
- The exact Quran text source and recitation riwayah are confirmed.
- Font license terms are archived and approved for the intended distribution.
- The same verified test passage is rendered by each candidate.
- Automated text/glyph checks and human visual review pass.
- A reviewer checks the final encoded video on a phone.

If KFGQPC Hafs v3.0 passes, use it for the Quranic ayat. If it fails due to rendering-engine limitations, fix the shaping/layout pipeline first; do not silently switch fonts or alter the Quran text. Amiri Quran remains the fallback candidate.

## 8. Research sources

- King Fahd Glorious Qur'an Printing Complex, Hafs font page: https://qurancomplex.gov.sa/fonts/hafs
- King Fahd Glorious Qur'an Printing Complex, font library: https://qurancomplex.gov.sa/fonts
- King Fahd Glorious Qur'an Printing Complex, screen/smart-device font: https://qurancomplex.gov.sa/fonts/screens-and-smart-devices-regular
- Amiri official project: https://aliftype.com/amiri/english.html
- Amiri source repository: https://github.com/aliftype/amiri

## 9. Current decision

KFGQPC Uthmanic Script — Hafs v3.0 is the first-choice candidate for Quranic ayat because it is purpose-built for the Uthmanic Quran script and the selected reciter is expected to use Hafs. This is a candidate decision, not final production approval. Final approval depends on confirming the recording's riwayah, checking the official font package license, and passing the rendering tests above.
