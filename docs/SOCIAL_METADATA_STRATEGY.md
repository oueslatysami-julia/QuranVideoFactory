# Social Metadata Strategy — QuranVideoFactory

Research/design snapshot: 2026-12-22

## 1. Purpose

Every video must be delivered with platform-ready publishing metadata. Captions, titles, descriptions, hashtags, accessibility text, and review notes are part of the production pipeline—not an afterthought.

The system must generate metadata from the actual video content and passage record. It must never invent a surah name, verse reference, translation, reciter attribution, or claim about the meaning of a passage.

## 2. Metadata package per video

For each rendered video, prepare and store:

- Internal content ID and campaign ID
- Exact surah name and number
- Exact ayah range
- Verified Arabic passage text
- Translation language, translator/source, and exact translated passage if used
- Reciter name and exact recording/source reference
- A short platform-specific title or opening line
- Caption/description
- Hashtag set
- Optional pinned comment suggestion
- Accessibility description / alt-text where supported
- Audio and visual credit / attribution text where required
- Rights and license references
- Content language and target audience
- CTA choice, if appropriate
- Metadata generation version and review status

## 3. Caption generation principles

Captions should be:
- Respectful, calm, and appropriate for Quranic content.
- Accurate to the displayed and recited passage.
- Distinct across videos; avoid repetitive copy-paste templates.
- Concise enough for mobile viewing, with a meaningful first line.
- Free of exaggerated promises, fabricated religious virtues, clickbait, or unsupported claims.
- Free of sectarian or political framing unless explicitly and carefully approved.
- Written in the selected language(s), with correct Arabic spelling and punctuation.
- Clear about whether a translation is a meaning/translation rather than the Quran's Arabic text.

Possible caption structures:
1. Short reflective opening + exact surah/ayah reference + respectful invitation to listen or reflect.
2. Passage reference + brief neutral context verified from an approved source + invitation to save/share.
3. Recitation-focused caption identifying the reciter and passage, where attribution is verified and permitted.
4. For complete surahs: surah name + reciter + a simple listening-oriented description.

Do not add tafsir or theological explanations automatically unless they come from a trusted, cited, approved source and pass human review.

## 4. Hashtag strategy

Create platform-specific hashtag sets rather than using one identical block everywhere.

Maintain a controlled hashtag library with fields:
- Tag text
- Language
- Topic/category
- Platform applicability
- Intended meaning
- Source/evidence for relevance
- Date last reviewed
- Status (approved, test, retired)

Potential categories (examples only; validate relevance and current platform behavior):
- Quran and recitation: #Quran, #HolyQuran, #قرآن, #تلاوة
- Passage-specific: surah or verse identifiers, where useful and accurate
- Reciter: #YasserAlDosari, #ياسر_الدوسري, only when the audio attribution is verified
- Listening/learning: #QuranRecitation, #تدبر, #تلاوة_خاشعة, only when appropriate
- Language/community: Arabic or English tags selected for the intended audience

Rules:
- Never stuff a caption with irrelevant or excessive hashtags.
- Avoid misleading trending tags unrelated to Quran content.
- Avoid claims that a fixed hashtag count or set guarantees reach.
- Generate a small relevant set, then test variants using actual analytics.
- Keep platform character limits and current platform guidance in configuration, not hard-coded assumptions.
- Record which tag set was used on each post to support measurement.

## 5. Platform-specific metadata outputs

### TikTok
Prepare:
- Short opening caption with a clear, respectful hook
- Relevant hashtag set
- Optional cover text
- Optional pinned comment
- Audience/privacy and posting options only where supported by the approved workflow

### Instagram Reels
Prepare:
- Caption with a strong first line and clear passage reference
- Relevant hashtag set
- Optional alt text for accessibility
- Cover title / cover-safe text
- Verified credits where required

### Facebook Reels
Prepare:
- Natural description suitable for Facebook audiences
- Passage and reciter attribution
- Relevant hashtag set, without assuming hashtags behave identically to TikTok or Instagram
- Optional title/cover text if supported by the publishing route

The metadata can share a common verified content core, but the final text must be adapted per platform. Do not blindly cross-post identical metadata.

## 6. Language strategy

Support metadata profiles that can be selected and tested:
- Arabic
- English
- Arabic + English

The selected profile must be consistent with the video's on-screen text, translation, target audience, and platform strategy. Do not automatically translate religious terminology or verse explanations without review.

## 7. Generation and validation workflow

1. Load the verified passage and recitation record.
2. Load the video scene plan and actual duration.
3. Generate platform-specific caption and hashtag candidates from approved templates/rules.
4. Check every named entity and passage reference against the source record.
5. Check language, spelling, prohibited claims, duplicate phrasing, and hashtag relevance.
6. Attach required media credits and rights notes.
7. Include the metadata in the Telegram review package alongside the video.
8. Let the reviewer approve, edit, or reject each platform's metadata.
9. Store the final approved caption, hashtags, and metadata with the publication record.
10. After publishing, store available performance data and correlate it with the exact metadata version used.

## 8. Telegram review experience

The review message should show:
- Video preview/file
- Surah and ayah range
- Reciter and audio asset reference
- Platform-specific caption drafts
- Hashtags
- Credits/attribution
- Validation warnings, if any
- Approval/reject/revision actions

Approval must apply to a specific video render and specific metadata version. If either the video or metadata changes, approval must be invalidated and requested again.

## 9. Analytics and experimentation

Track, where available:
- Views / reach
- Average watch time
- Completion rate
- Replays
- Shares
- Saves
- Comments
- Follower conversion
- Profile visits
- Publication time and platform
- Caption variant and hashtag set IDs

Test one or a small number of variables at a time where practical. Compare results across similar content types and durations. Avoid attributing performance to hashtags or captions without enough comparable data.

## 10. Quality gates

A video must not be marked ready for review unless:
- Caption references match the verified passage record.
- Reciter attribution matches the actual licensed audio.
- Translation attribution is present if a translation is used.
- Hashtags are relevant and pass the controlled library rules.
- Required credits are included.
- No unsupported religious claims or fabricated context are present.
- All platform metadata variants are generated and linked to the exact render.

## 11. Open decisions

- Which languages should be enabled in the first release?
- Should English translation be on-screen, in the caption, both, or optional by content type?
- Which approved translation sources and translators may be used?
- Should the default caption style be minimal, reflective, or explanatory?
- Which hashtag sets should be included in the first controlled experiment?
- What platform-specific metadata fields are supported by the final publishing integration?

## 12. Next step

Include metadata generation, validation, Telegram review, and analytics in the technical architecture. Do not defer captions and hashtags to a later enhancement.
