# QuranVideoFactory — Project Master

## 1. Project mission

Build a new, independent system that produces high-quality cinematic Quran videos reliably and consistently. This repository is the sole source of truth for this project. Do not import code, assets, or assumptions from unrelated previous projects.

## 2. Initial product requirements

- Produce three videos per day.
- Primary reciter: Sheikh Yasser Al-Dosari.
- Support variable video durations selected according to the passage and editorial plan.
- Use a varied visual library: nature, mosques, landscapes, skies, architecture, and other respectful spiritual scenes.
- Target vertical-first distribution for TikTok, Instagram, and Facebook.
- Send each rendered video to Telegram for human review and approval before publication.
- Do not publish automatically until platform integrations, permissions, and approval safeguards have been designed and explicitly validated.

These are initial requirements and may be refined after research.

## 3. Non-negotiable quality and integrity requirements

### Quranic correctness
- Use a trusted, verified Quran text source.
- Store surah and ayah references with every passage.
- Validate the displayed Arabic text, diacritics, verse order, and passage boundaries.
- Ensure the recitation audio corresponds exactly to the displayed passage.
- Never silently truncate, reorder, or fabricate Quranic text.
- Require a human verification step for content where automated matching is uncertain.

### Audio and media rights
- Verify the licensing and permitted use of every recitation recording.
- Verify the licensing and permitted use of every background video, image, font, and other asset.
- Track source, license, attribution requirements, and usage restrictions in an asset register.
- Do not assume that publicly accessible media is free to reuse.

### Visual and audio production
- Aim for cinematic, polished visuals rather than repetitive static backgrounds.
- Use intentional composition, restrained motion, smooth transitions, legible Arabic typography, and consistent color treatment.
- Preserve clear audio, natural recitation pacing, and appropriate loudness.
- Render and validate the final output before sending it for approval.

### Reliability and safety
- Make production jobs traceable and repeatable.
- Detect missing media, invalid durations, rendering failures, and incomplete output files.
- Avoid duplicate daily deliveries through stable job identifiers and delivery records.
- Keep credentials and tokens out of source code, logs, and committed files.
- Maintain a clear human approval gate before publishing.

## 4. Research required before implementation

Research and document:
1. Successful Quran video formats on YouTube and TikTok, distinguishing cumulative views from recent performance.
2. Common visual approaches, durations, passage types, pacing, and presentation patterns.
3. Official platform requirements and available publishing APIs for TikTok, Instagram, and Facebook.
4. Quran text sources and recitation audio licensing, especially for Yasser Al-Dosari recordings.
5. Legal reuse conditions for background footage, images, fonts, and music-free production assets.
6. Technical options for rendering, Arabic typography, audio alignment, storage, scheduling, and Telegram review.
7. Hosting, compute capacity, object storage, backups, retention, and monthly operating cost.

Treat observed correlations as hypotheses, not guaranteed growth formulas. Cite sources and record uncertainty.

## 5. Proposed system areas

The architecture is not final until the research and technical design are reviewed. Expected areas include:
- Passage catalogue and metadata
- Recitation and media asset catalogue
- Editorial calendar and daily selection
- Audio preparation and validation
- Visual scene planning and rendering
- Arabic text layout and timing
- Quality-control checks
- Telegram review and approval
- Publication adapters (only after approval and platform validation)
- Delivery history, logs, metrics, and reporting

## 6. Initial daily content hypothesis

A possible test mix is:
- One short, recognisable verse or passage
- One connected passage from a well-known surah
- One longer recitation or carefully selected passage

This is an experiment, not a fixed rule. Evaluate it using watch time, completion rate, replays, shares, saves, and other available platform metrics.

## 7. Delivery workflow

1. Select a verified passage and editorial brief.
2. Resolve the exact recitation recording and licensed visual assets.
3. Prepare and validate the audio.
4. Build the scene plan and Arabic text timing.
5. Render the vertical video.
6. Run automated quality checks.
7. Send the video and review information to Telegram.
8. Wait for explicit human approval.
9. Publish only through a validated, authorised integration.
10. Record the result and available performance metrics.

## 8.1 Zero-budget constraint (mandatory)

- The project must be designed and operated with a total cash budget of €0 / $0 unless the user explicitly changes this requirement.
- Do not recommend or depend on paid VPS instances, paid storage, paid APIs, paid fonts, paid stock media, paid subscriptions, or services that require a payment method as a prerequisite.
- Prefer open-source software and genuinely free services. Verify current free-tier limits, eligibility, scheduling restrictions, storage/egress limits, and usage terms before depending on any provider.
- A free tier is not equivalent to guaranteed capacity or uptime. Clearly document limitations and do not promise reliable three-video-per-day unattended production until a real benchmark proves it.
- If no genuinely free hosted compute can meet the workload, keep the code portable and provide a zero-cost manual/on-demand execution path; do not silently introduce paid infrastructure.
- Rights clearance remains mandatory even when a media source is free to download. Public availability does not mean free reuse.

## 8. Development rules

- Research and specification come before implementation.
- Work in small, reviewable phases.
- Define acceptance criteria and tests before declaring a phase complete.
- Do not advance while critical tests are failing.
- Document architecture decisions, limitations, and unresolved questions.
- Do not expose secrets or personal identifiers in repository content.
- Do not add dependencies or services without explaining their purpose, cost, and operational impact.

## 9. Current status

- Repository: public GitHub repository `oueslatysami-julia/QuranVideoFactory`.
- Default branch: `main`.
- Initial product, social metadata, technical architecture, hosting/storage, and Arabic Quran typography research documents have been created.
- Mandatory operating budget: €0 / $0; all previous paid-hosting scenarios are research comparisons only and are not approved implementation dependencies.
- Initial FFmpeg synthetic-render module is implemented. It creates a short vertical MP4 from generated colour and geometric shapes only; it does not use Quran text, recitation, stock footage, or network assets.
- CLI now exposes `qvf render-demo` with output, duration, width, and height options.
- Automated tests cover invalid inputs and a real FFmpeg render when FFmpeg is available.
- GitHub Actions now installs FFmpeg, runs pytest, renders a synthetic demo, validates it with ffprobe, and uploads a one-day temporary artifact.
- GitHub Actions run `51187510555` completed successfully: pytest passed, the synthetic FFmpeg demo rendered, ffprobe validation passed, and the temporary artifact upload passed.
- A validated editorial scene-plan model is now implemented in `src/quran_video_factory/scenes.py`. It supports ordered scene categories, variable per-scene durations, transitions, optional asset references, and validation for empty plans, duplicate IDs, and invalid durations.
- Scene planning is now backed by `src/quran_video_factory/timeline.py`: it calculates exact start/end positions, explicit fade/dissolve overlaps, hard cuts, and final runtime. Overlaps are capped to protect short scenes. This is a tested timing engine, not yet a footage compositor; it does not acquire media or render transitions. No Quran text, recitation, or third-party media has been introduced.
- GitHub Actions run `51187777092` completed successfully on commit `63534a31a8ead86bd957b96f72032917cb37b004`: Python tests, synthetic FFmpeg render, ffprobe validation, and temporary artifact upload all passed, including the scene-plan test suite.
- Added `src/quran_video_factory/arabic_ass.py`, a dependency-free ASS subtitle document builder with configurable style, vertical-video PlayRes, timestamp conversion, safe text escaping, and validation of subtitle timing/order. It preserves supplied Arabic text; it does not verify Quran text or itself render/shaping-test Arabic glyphs.
- Added `tests/test_arabic_ass.py` for Arabic text preservation, subtitle timing, escaping, invalid values, ordering, and style validation. A follow-up CI run must verify these latest changes.
- Added `tests/test_timeline.py` for transition overlap math, short-scene overlap caps, hard cuts, negative transition rejection, and empty timeline rejection. CI must verify the new module.
- Next milestone: connect the timeline to an actual local-footage FFmpeg compositor, then verify Arabic shaping and diacritic rendering through a compatible libass/HarfBuzz renderer and licensed font. Real recitation remains excluded until rights are cleared.

## 10. Social metadata

Captions, hashtags, platform-specific descriptions, cover text, accessibility text, and required credits are core production outputs for every video. They must be generated from verified passage and media records, validated, included in Telegram review, approved alongside the exact render, and measured after publication. See `docs/SOCIAL_METADATA_STRATEGY.md`.

## 11. Hosting, storage and zero-budget execution

See `docs/HOSTING_STORAGE_COST_RESEARCH.md` for workload assumptions and the free-only feasibility review. Paid-hosting options in that document are comparison context only; they must not be selected or used unless the user explicitly changes the €0 budget constraint. A free hosted runner must pass a real render benchmark before being treated as capable of three daily videos.

## 12. Quran typography and fonts

See `docs/ARABIC_QURAN_TYPOGRAPHY.md`. The current first-choice candidate for Quranic ayat is KFGQPC Uthmanic Script — Hafs v3.0, subject to confirming the recording's riwayah, reviewing the official font license, and passing the Arabic rendering tests. Amiri Quran is retained as the main fallback candidate.

## 13. Open decisions

- Exact Quran text source and verification method
- Exact recitation source, file format, and licensing
- Asset providers and license-tracking process
- Rendering stack and Arabic font/rendering decision
- Final genuinely free execution environment and its verified limits
- Storage provider and retention policy
- Telegram approval interaction and audit trail
- Platform publishing method and account eligibility
- Video quality thresholds and automated test suite


## Local cinematic footage compositor milestone
- Added `src/quran_video_factory/cinematic.py` to compose explicitly supplied local video files into a vertical MP4 using FFmpeg.
- The compositor validates that every planned scene has a matching, non-empty local asset; scales/crops footage to fill the output; applies real FFmpeg fade/dissolve overlaps and hard cuts; and encodes H.264.
- Added `tests/test_cinematic.py`, including an integration test that generates two tiny local test clips and composes them. CI must confirm this test.
- Important limits: this is a local-footage compositor, not a media library or downloader. No footage is bundled, no rights are presumed, no Quran audio/text is inserted, and no remote hosting is required. A curated, licensed asset catalogue and review workflow remain separate milestones.


## Rights-aware visual asset catalogue milestone
- Added `src/quran_video_factory/asset_registry.py` with immutable records for local image/video assets, source and licence references, attribution requirements, platform scope, commercial-use declaration, zero-cost validation, and explicit pending/approved/rejected review state.
- An asset is usable for a platform only when it is explicitly approved, zero-cost, and that platform is listed in its allowed scope.
- Approval requires a recorded licence name and URL, evidence reference, reviewer, review date, and at least one allowed platform. Attribution-required assets must include attribution text.
- Added `tests/test_asset_registry.py` for pending-state blocking, platform restrictions, missing evidence, attribution, duplicate platforms, and zero-budget enforcement.
- This catalogue does not itself verify a licence or grant rights. Human review of the actual source terms remains mandatory; no media has been bundled or approved by this code.


## Cinematic visual asset intake policy
- Added `docs/ASSET_CATALOGUE_POLICY.md` defining a strict zero-cost intake and rights-review process for every visual asset.
- Requires exact asset page and licence evidence, platform-by-platform permission, commercial-use review, attribution, human approval, local file integrity hash, and technical quality metadata.
- Defines cinematic quality categories and anti-repetition tracking; licensed footage is not automatically editorially suitable.
- No provider or individual asset is pre-approved by this policy. Each exact asset and current terms must be checked before use.


## Free footage source screening
- Added `docs/FREE_FOOTAGE_SOURCE_RESEARCH.md` with official provider terms and project-specific screening for Pexels, Pixabay, Mixkit, and Wikimedia Commons.
- Preferred candidates for initial manual curation: Pexels and Pixabay, subject to exact item review.
- Mixkit is conditional: accept only items explicitly under its Free Video License; reject Restricted Video License items for potentially monetized social publishing.
- Wikimedia Commons is a secondary, item-by-item source because attribution and share-alike obligations vary by file.
- No provider or individual clip is blanket-approved. Third-party rights in depicted people, brands, artwork, and property remain separate checks.


## Candidate footage shortlist
- Added `docs/CANDIDATE_FOOTAGE_SHORTLIST.md` with five individually inspected candidate pages from Pexels and Pixabay.
- Two Pexels candidates are vertical 9:16 nature clips (1080×1920/30 FPS/14 s and 2160×3840/60 FPS/13 s).
- A Pixabay mosque-at-sunset clip is a high-resolution vertical candidate; another mosque exterior is horizontal and needs crop review.
- One vertical dusk-mosque candidate is explicitly labelled AI-generated by Pixabay; it is segregated as optional synthetic media, not preferred real footage.
- All entries remain candidates only: none has been downloaded, hashed, or approved. Full-clip inspection, current licence evidence, third-party rights review, and platform-specific approval remain mandatory.


## Restrained cinematic grading milestone
- Extended the local-footage FFmpeg compositor with a restrained, configurable visual grade: default brightness reduction of 0.16, slight contrast increase, slightly reduced saturation, and a subtle vignette.
- The darkness parameter is bounded from 0.0 (no brightness reduction) to 0.5; values outside that range are rejected to prevent accidental over-darkening.
- Added tests for invalid darkness values and a real FFmpeg render using the grading filter.
- This is a technical baseline, not a final artistic preset. The grade must be reviewed against varied licensed footage; scene-specific exposure tuning and a soft lower text-safe gradient remain future visual calibration work.


## Candidate page verification — 2026-12-22
- Re-opened the exact Pexels item pages for Candidate 01 and Candidate 06.
- Candidate 01 (Şahin Durmaz, Pexels video 13044932): page currently reports Free licence, 1080×1920, 9:16, 14 seconds, 30 FPS. Source page: https://www.pexels.com/video/waterfall-in-forest-13044932/
- Candidate 06 (Reyhan, Pexels video 35772129): page currently reports Free licence, 2160×3840, 9:16, 11 seconds, 60 FPS. Source page: https://www.pexels.com/video/serene-mosque-silhouette-in-breathtaking-sky-35772129/
- Both remain candidates, not approved assets. Page-level metadata is not a substitute for downloading and inspecting the complete original file, recording its SHA-256, preserving current licence evidence, and checking third-party rights.
- The current environment can inspect source pages but cannot retrieve the original binary video files through the available browsing route. Therefore no real-footage render or full-clip inspection is claimed in this milestone.
- Next acceptance gate: obtain the exact original MP4 files through the provider's normal free-download interface, then run full technical inspection and compose a short test using the existing local-footage compositor. Do not replace these originals with screenshots, thumbnails, generated images, or synthetic stand-ins.


## Local video inspection milestone
- Added `src/quran_video_factory/media_inspector.py` and the `qvf inspect-video <path>` command.
- The inspector uses the locally installed `ffprobe` to report container, duration, dimensions, aspect ratio, frame rate, video/audio codecs, audio presence, file size, and a SHA-256 hash of the exact file bytes.
- The report explicitly marks rights as `NOT_CHECKED` and editorial status as `NOT_REVIEWED`. Technical inspection is not a licence decision or asset approval.
- Added `tests/test_media_inspector.py`, including missing-file/tool checks and an FFmpeg-generated local fixture test. These tests still require a fresh CI run; they are not yet declared passed.
- No third-party video has been downloaded or inspected as a complete original file in this environment. The Pexels candidate pages are discovery evidence only.
- A further free Pexels waterfall candidate surfaced during research: https://www.pexels.com/video/waterfall-in-the-forest-6573052/ (page metadata reports vertical 1080×1920, 16 seconds, 29.97 FPS, free licence). It remains an unapproved candidate until the original file, current licence evidence, and full clip are checked.
- Next gate: run CI for the inspector changes; then use the inspector against actual candidate MP4 files before any asset is approved or used in a production render.


## 2026-12-23 — Background library selection milestone

- Added `src/quran_video_factory/background_library.py`, a dependency-free selector for local background assets.
- Selection is restricted to human-approved, zero-cost assets explicitly permitted for the target platform; missing/empty files are excluded.
- Preferred visual categories are spread across the selected scenes, and recently used assets are deferred when fresh approved alternatives exist.
- Added `tests/test_background_library.py` and `docs/BACKGROUND_LIBRARY_AND_SELECTION.md`.
- This is selection logic only. It does not generate images, download stock footage, populate a library, or grant rights. The repository still needs actual local files and completed rights reviews before production can use them.
- AI image generation remains a separate acquisition step; no paid API or unlimited free generation service is assumed.
- CI status for this milestone: not yet verified.


## 2026-12-23 — Background library structure

- Added `assets/backgrounds/` with category layout guidance for mosque, nature, mountains, water, sky, desert, architecture, and abstract scenes.
- Added an empty `catalogue.json` and a JSON Schema for traceable background records (origin, SHA-256, rights evidence, platforms, zero cost, review state).
- The catalogue is intentionally empty: no generated or stock asset is claimed to be stored or approved yet.
- This prepares a scalable asset intake process; it does not itself generate images or download footage.


## 2026-12-23 — Executable background catalogue intake

- Added `src/quran_video_factory/background_catalogue.py` to load the JSON catalogue into typed background records.
- Relative media paths resolve from the catalogue directory. The loader checks required metadata, duplicate IDs, category/kind values, rights-record consistency, local file presence, and SHA-256 integrity.
- Added `qvf backgrounds-check` to report catalogue totals and validate all referenced local files and hashes.
- Added `tests/test_background_catalogue.py` for empty catalogue support, pending/approved records, platform scope, missing files, duplicate IDs, and hash mismatch.
- This is an integrity and metadata validator, not a licence-verification service. It cannot establish that a source licence is genuine or that a clip is visually suitable.
- The starter catalogue remains empty; no real media files have been added or approved.
- CI must pass on the latest commit before this milestone is considered verified.

## 2026-12-23 — Explicit background provenance

- Extended background records with an explicit origin type: stock footage, stock photography, AI-generated media, original capture, or public-domain material.
- AI-generated records now require a generation record containing tool, model/version, prompt reference, and generation date. This is provenance only; it does not certify free usage or legal rights.
- Added validation that stock footage is a video and stock photography is an image. The JSON Schema now describes these distinctions.
- Updated catalogue tests for AI-generation metadata, stock-vs-generated separation, and invalid combinations.
- Added the two-track cinematic background intake workflow to `docs/BACKGROUND_LIBRARY_AND_SELECTION.md`.
- The catalogue remains empty and no new media has been acquired or approved. Real footage and generated artwork remain separate asset classes; both must pass file integrity, zero-cost, rights review, platform scope, and human visual approval.
- CI status: pending verification for this commit series.


## Background intake hardening milestone — 2026-12-23
- Hardened `src/quran_video_factory/background_catalogue.py`: strict category/kind/origin types, finite non-negative cost validation, explicit boolean commercial-use validation, strict SHA-256 format checks, and chunked file hashing.
- Added `src/quran_video_factory/background_intake.py` and the `qvf backgrounds-add` CLI command. It registers one existing local image/video file at a time, calculates SHA-256, records provenance, and appends a zero-cost `pending` record with no approved platforms. It does not download, approve, or modify media.
- Added intake and malformed-catalogue regression tests in `tests/test_background_intake.py` and `tests/test_background_catalogue.py`.
- Documented command usage in `docs/BACKGROUND_LIBRARY_AND_SELECTION.md`.
- GitHub Actions run [51195522090](https://github.com/oueslatysami-julia/QuranVideoFactory/actions/runs/51195522090) completed successfully on code commit `0eea1ac598050954aaeb476d403077b5ea0248f9`: all Python tests, synthetic FFmpeg render, ffprobe validation, and temporary artifact upload passed.
- No actual background media has been downloaded or added to the catalogue; it remains empty until individual source files are acquired and rights-reviewed. The intake command is now ready for those files.


## Footage research expansion — 2026-12-23
- Expanded `docs/CANDIDATE_FOOTAGE_SHORTLIST.md` with individual source-page candidates for vertical sea, misty forest, mountain sunrise, mosque silhouettes, and horizontal mosque/desert clips.
- Rechecked the exact source pages and current Pexels/Pixabay licence-summary pages. These remain candidates only: no source binaries were downloaded, hashed, or approved; per-item third-party rights and full-clip visual inspection remain required.
- Explicitly recorded crop risk for horizontal candidates and short duration for vertical cutaways. The shortlist now supports balanced curation rather than repeating one background family.


## Additional footage category coverage — 2026-12-23
- Added seven more individually identified Pexels candidates to `docs/CANDIDATE_FOOTAGE_SHORTLIST.md`: waterfalls, mosque interiors/ornate architecture, and desert dunes.
- These are source-page candidates only. No video binaries were downloaded or approved; exact clips still require complete playback, file hashing, archived licence evidence, crop/contrast review, and third-party-rights checks.


## Direct background acquisition and visual-inspection test — 2026-12-23
- Confirmed that Wikimedia Commons original-file downloads work from GitHub Actions without scraping the file page. Test clip: Tiny Water Fall-HD.ogv (Ogg Theora, 1280×720, 12.7127 s, 12,967,437 bytes).
- Added automated four-frame contact-sheet generation, technical metadata, SHA-256, and a pending-review notice to the acquisition workflow. The acquisition workflow remains manual-dispatch for exact candidate URLs; it never marks media approved.
- The first contact-sheet test exposed an escaped shell line-continuation error. Fixed the test workflow and reran automatically; run [51198564994](https://github.com/oueslatysami-julia/QuranVideoFactory/actions/runs/51198564994) completed successfully. Artifact [qvf-wikimedia-download-test](https://github.com/oueslatysami-julia/QuranVideoFactory/actions/runs/51198564994/artifacts/17606807715) contains the original clip, FFprobe metadata, SHA-256, and generated contact sheet. Artifact expires after 7 days.
- The generated contact sheet was downloaded and visually inspected: four extracted frames show the waterfall scene; image generation and packaging succeeded. This is only a technical/visual preview, not rights or final editorial approval.
- Fixed shell variable expansion in the production acquisition workflow's contact-sheet command.
- Added additional Commons research candidates 28–34 covering vertical sea, waterfalls, and Mansourah Mosque interior. Candidates with CC BY-SA 4.0 are explicitly flagged for ShareAlike compatibility review and remain research-only.
- Current limitation: GitHub Actions artifacts expire; no permanent free binary media store is yet integrated, and assets/backgrounds/catalogue.json remains empty.


## 2026-12-23 — Expanded Commons background research

- Latest quality-check run for the previous master milestone: run 51198773202, commit ef46faa66e23edaf27e91792696d60b40ce4fba3 — completed successfully. Python tests, synthetic vertical FFmpeg render, ffprobe validation, and temporary artifact upload all passed.
- Expanded `docs/CANDIDATE_FOOTAGE_SHORTLIST.md` with three individually researched Wikimedia Commons candidates: Mma Legage waterfall (CC0, 640×360; low-resolution concern), Nopah Range/Mojave desert (CC0, 1920×1080; horizontal crop), and Second Glow cloud time-lapse (CC BY 2.0, 3840×2160; creator attribution required and helicopters appear at the beginning).
- These are research-only candidates. No new media was downloaded, hash-verified, fully watched, or approved. The permanent background catalogue remains empty until actual files are acquired and reviewed.
- The new shortlist commit is 5d9702bd0b7e5eeaf0a0e343e0c4addeabae601b. A new quality run is expected from this documentation-only commit; verify it before claiming its status.


## 2026-12-23 — Persistent background storage experiment

- Latest quality CI run 51199824859 on commit 7f40bca5f2d9092ce03a17643888e78dcd20782f completed successfully. Python tests, synthetic vertical FFmpeg render, ffprobe validation, and temporary demo artifact upload all passed.
- Added .github/workflows/intake-commons-to-release.yml. It is designed to fetch the CC0 Nopah Range/Mojave Desert Commons video, run FFprobe, create a four-frame contact sheet, compute SHA-256, and upload the original plus evidence files to a GitHub draft release (qvf-background-inbox) using the automatic repository-scoped GITHUB_TOKEN.
- Draft release is a quarantine area, not a production asset library. Candidate 036 remains pending full playback, crop, rights, and human review.
- GitHub's current Releases documentation states up to 1,000 assets per release, each under 2 GiB, with no specified total release-size or bandwidth quota. This is useful for a zero-cost experiment, not a promise of unlimited service or guaranteed permanence. Official documentation: https://docs.github.com/en/repositories/releasing-projects-on-github/about-releases.
- The new intake workflow has not yet been verified end-to-end. Do not claim permanent storage is working until a successful workflow run confirms release creation, asset upload, and download.
- The background shortlist now includes candidates 35–37 (waterfall, desert range, sunset cloud time-lapse); all remain research-only.


## Persistent background quarantine storage — verified 2026-12-23

- Verified successful end-to-end run [51200178157](https://github.com/oueslatysami-julia/QuranVideoFactory/actions/runs/51200178157) on commit `96fd8b186749ca63ca31cc7b98376f7542f91afd`. Every workflow step passed, including download, complete media decode, FFprobe, SHA-256, contact-sheet generation, draft-release creation, original/evidence upload, and release asset confirmation.
- Draft release `qvf-background-inbox` now contains candidate 036 original video and four evidence files. This proves the persistent quarantine route works for one actual Commons source; it does not prove unlimited storage or production-grade backup guarantees.
- Downloaded the one-day review artifact and inspected its contact sheet. Candidate 036 is a 49.672-second 1920×1080 VP9/Opus desert/mountain clip. Three samples show the landscape; one sample is an end/title slate. A 9:16 crop and complete editorial review remain outstanding. Candidate remains pending, not approved, and catalogue remains unchanged.
- Temporary review artifact ID `17606914095` expires 2026-12-23T23:42:07Z; the original and evidence were also uploaded to the draft release, which is the persistent quarantine copy.


## Candidate 029 intake milestone — 2026-12-23

- Candidate 029 Bigora waterfall was downloaded, fully decoded, probed, hashed, previewed, and uploaded with review evidence to the draft release `qvf-background-inbox`.
- Successful intake run: [51368869118](https://github.com/oueslatysami-julia/QuranVideoFactory/actions/runs/51368869118). Quality run for the same commit: [51368869275](https://github.com/oueslatysami-julia/QuranVideoFactory/actions/runs/51368869275), completed successfully.
- Visual review found a visible flag above the waterfall and horizontal framing; candidate remains pending and is not in the production catalogue.
- The draft release now contains two actual source videos (candidate 029 waterfall and candidate 036 desert) plus review evidence. This is a verified quarantine-storage path, not an approved library or a guarantee of unlimited GitHub storage.
