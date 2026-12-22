# Initial Research — QuranVideoFactory

Research snapshot: 2026-12-22

This document records an initial evidence-based scan. It is not a final technical specification. Platform rules, API access, licensing, and performance metrics must be rechecked before implementation.

## 1. Audience and format signals

### YouTube examples
- Zikrullah TV's full Surah Ar-Rahman recitation (all 78 verses) was listed at approximately 187.1 million views when indexed. The video description says the audio and production are created by Zikrullah TV Studio and that its visual assets are licensed. This is evidence that long-form complete-surah presentation can attract a very large cumulative audience; it is not evidence that a new channel will reproduce that result.
  - https://www.youtube.com/watch?v=tQHAwV9B8hQ
- Zikrullah TV's full Surah Yasin recitation (verses 1–83) was listed at approximately 29.5 million views.
  - https://www.youtube.com/watch?v=0R1LKPRwxR4
- A third-party channel analytics page lists several multi-surah compilation videos from FAVORITE - Holy Quran, including one at approximately 55 million views. Treat this as a secondary analytics source and verify directly on YouTube before using it as a benchmark.
  - https://vidiq.com/youtube-stats/channel/%40favorite-holyquran/

### TikTok examples
Third-party TikTok trend trackers surfaced the following examples:
- A 44-second Yasser Al-Dosari-tagged video listed at approximately 37.2 million views and 6.0 million likes.
- A 65-second Yasser Al-Dosari recitation of Surah Al-Mu'minun listed at approximately 7.7 million views.
- Another 58-second Yasser Al-Dosari / Surah Al-Mu'minun example listed at approximately 6.2 million views.
- A 2:21 video tagged with Yasser Al-Dosari was listed at approximately 15 million views.
Sources:
  - https://vosscore.com/tag/ياسر_الدوسري
  - https://vosscore.com/en/trend/6ab3ffbd795b76690359362e
  - https://vosscore.com/en/trend/6ab3ffbd795b7669035935e6
  - https://vosscore.com/tag/قران

Caution:
- These are third-party indexed metrics, not a controlled study or a guarantee of future reach.
- Views and likes are cumulative; they do not reveal retention, completion, follower conversion, or current reach without time-series data.
- Do not infer that a particular background, verse, hashtag, or duration caused the result.
- TikTok examples show that short and medium-length recitation clips can both reach large audiences. Test multiple durations rather than hard-coding one length.

## 2. Quran text integrity

Tanzil publishes a carefully verified Quran text under a Creative Commons Attribution 3.0 license. Its terms permit verbatim copying/distribution and use in applications/websites with clear source attribution and a link to Tanzil. The terms explicitly prohibit changing the text. Include the required copyright notice with copies or substantial derived files.
Source: https://tanzil.net/docs/Text_License

Design implications:
- Store the canonical Arabic text and verse identifiers as immutable source data.
- Do not edit, normalize, remove diacritics, or retype Quran text in the rendering pipeline.
- Any visual line wrapping must preserve the exact sequence of characters.
- Add a verse-by-verse validation step comparing rendered text input against the canonical source.
- Display the Tanzil source credit and link where required.
- Decide whether Tanzil's terms fit the intended use and distribution before adopting it as the production source.

## 3. Recitation audio rights

Quran.com states that it does not own or produce the recitations on its service and cannot grant reuse or redistribution permission; rights belong to the reciters or organizations managing the recordings. Its response specifically addresses Yasser Al-Dosari recordings and directs users to the official rights holder or original publisher.
Sources:
- https://feedback.quran.com/reciters-request/p/permission-to-use-quran-recitations-by-mishary-al-afasy-and-yasser-al-dosari-on-y
- https://feedback.quran.com/feature-requests/p/permission-1

Mandatory decision:
- Do not assume that a recitation stream/download from Quran.com, YouTube, or another public source can be reused.
- Identify the exact recording and its rights holder.
- Obtain written permission covering editing, synchronization with video, public social distribution, territories, monetization, and the intended platforms, or select a recording with a clearly compatible license.
- Record the permission document, scope, expiry/conditions, and source in an audio asset register.
- If rights cannot be cleared for Yasser Al-Dosari recordings, pause that audio choice rather than silently substituting an unlicensed copy.

## 4. Background footage and other assets

Pexels states that its photos and videos may be used for personal and commercial purposes without attribution, and may be modified. Its terms also list prohibited uses and distinguish Pexels-licensed content from CC0 content.
Sources:
- https://www.pexels.com/legal-pages/license/
- https://www.pexels.com/terms-of-service/

Design implications:
- Pexels may be one candidate source for background footage, subject to checking the exact asset and restrictions.
- Keep a per-asset record: source URL, creator, download date, license/version, any restrictions, and local filename/hash.
- Do not scrape/repost other Quran channels' finished videos or assume their footage is reusable.
- Review footage for identifiable people, trademarks, religious sensitivities, and misleading implications before approval.
- A premium paid stock provider may be considered later if the free library cannot meet the desired cinematic quality or licensing needs.

## 5. Platform publishing and technical constraints

### TikTok
Official TikTok Content Posting API documentation states:
- Video formats include MP4, WebM, and MOV; H.264 is recommended.
- Frame rate must be 23–60 FPS.
- Dimensions must be within 360–4096 pixels on both sides.
- API maximum duration is 10 minutes, while the documentation says all creators can post 3-minute videos and some accounts can post 5- or 10-minute videos.
- Maximum file size is 4 GB.
- Direct posting requires an app registered in TikTok for Developers, the Content Posting API product, the relevant publish scope, and user authorization.
- Until the app passes TikTok's Content Posting API audit, direct posts are restricted to private viewing.
- Draft upload sends the video to the user's TikTok inbox; the user must finish and publish it in TikTok.
Sources:
- https://developers.tiktok.com/docs/en/content-posting-api-overview
- https://developers.tiktok.com/docs/en/content-posting-api-media-requirements
- https://developers.tiktok.com/docs/en/content-posting-api-get-started
- https://developers.tiktok.com/docs/en/content-posting-api-get-started-upload-content

### Instagram
Meta's Instagram API documentation collection describes Reels publishing for professional Instagram accounts. Its listed media constraints include MP4/MOV, H.264/HEVC, AAC audio, 23–60 FPS, recommended 9:16, and a duration range of 3 seconds to 15 minutes. The video must be hosted at a publicly accessible URL when using the video_url flow. Publishing requires the appropriate professional-account setup, permissions, and authorization.
Sources:
- https://www.postman.com/meta/instagram/documentation/6yqw8pt/instagram-api
- https://github.com/fbsamples/reels_publishing_apis

### Facebook
Meta's Facebook API collection documents a Page Reels publishing flow using a Page access token and a multi-step upload/publish process. A current API-version-specific duration and resolution limit must be confirmed in the official documentation and tested for the actual Page before implementation; older or copied examples may be stale.
Sources:
- https://www.postman.com/meta/facebook/documentation/r56bjfd/facebook-api
- https://www.postman.com/meta/facebook/request/rgkn91u/1-create-reel
- https://www.postman.com/meta/facebook/request/juhnm3q/4-publish-reel

### Shared production profile — provisional
A sensible initial master render candidate is:
- Vertical 9:16
- MP4 container
- H.264 video
- AAC audio
- 1080 × 1920
- 30 FPS

This is a provisional interoperability target, not a guarantee that every platform/API accepts every duration or encoding detail. Generate a master file and validate platform-specific copies against current requirements at publish time.

## 6. Initial product conclusions

1. Support multiple editorial durations. Evidence surfaced for high-performing examples ranging from under one minute to several minutes, alongside complete-surah long-form YouTube videos.
2. Use three daily editorial slots as an experiment, not as a claim about an optimal posting frequency.
3. Make exact Quran text/audio synchronization a first-class validation requirement.
4. Treat recitation rights as a launch blocker until documented.
5. Use an asset register and license checks from the start.
6. Build Telegram human review before any public publishing integration.
7. Keep publishing adapters separate per platform because their authentication, upload, review, and duration requirements differ.
8. Capture performance metrics per post and compare formats over a sufficiently long test window; do not optimize on view count alone.

## 7. Decisions still required before implementation

- Confirm a lawful, written-use source for Yasser Al-Dosari audio.
- Approve a Quran text source and attribution treatment.
- Choose background footage providers and asset retention policy.
- Confirm account types and ownership for TikTok, Instagram, and Facebook.
- Confirm whether the first release should export approved videos for manual upload or proceed toward platform API publishing.
- Define the human review checklist and rejection/revision flow.
- Define the initial render quality gates and test fixtures.
- Confirm hosting/storage budget and operational limits.

## 8. Next research milestone

Prepare a technical architecture comparison covering:
- FFmpeg-based rendering versus higher-level editing libraries
- Arabic shaping, font selection, line layout, and text rendering
- Audio segmentation and exact ayah-to-audio alignment
- Job scheduling, retries, idempotency, and storage
- Telegram video delivery and approval callbacks
- Secure secret management and deployment
- Automated validation and observability

No production code should be started until the rights and architecture decisions are reviewed.
