# Technical Architecture Research — QuranVideoFactory

Research snapshot: 2026-12-22

This is a proposed architecture, not implementation code. The choices below are provisional and must be validated with a working prototype and representative Quran content before production.

## 1. Recommended high-level architecture

Use a modular Python application with FFmpeg as the media-rendering engine.

Logical modules:
1. Content catalogue — verified passages, surah/ayah identifiers, translations and source references.
2. Audio catalogue — reciter, recording provenance, rights evidence, audio metadata and approved segment timings.
3. Asset catalogue — footage, images, fonts, license records and file integrity hashes.
4. Editorial planner — selects daily content and creates a reproducible video brief.
5. Render orchestrator — creates and tracks production jobs.
6. Audio processor — inspects, trims, normalizes where appropriate, and validates audio.
7. Scene compositor — prepares visual sequences, overlays, transitions and motion.
8. Arabic typography renderer — renders exact Arabic text with correct shaping and layout.
9. Metadata generator — creates platform-specific titles, captions, hashtags, credits and accessibility descriptions.
10. Quality-control pipeline — validates content references, media streams, dimensions, duration, audio and output integrity.
11. Telegram review service — sends the render and metadata, then records explicit approval/rejection.
12. Publishing adapters — separate, disabled until each platform's API, account permissions and approval flow are validated.
13. Analytics and audit log — records each render, approval, publication and available metrics.

Keep each module replaceable. Do not tightly couple rendering to Telegram or any social platform.

## 2. Video rendering: FFmpeg

Recommendation: use FFmpeg directly as the primary renderer, orchestrated from Python.

Why:
- It supports complex filter graphs, scaling, cropping, overlays, transitions, audio processing and encoding.
- It can render deterministic outputs from a saved scene plan.
- It is widely used and has extensive filter documentation.

Design:
- Generate a render manifest for every video.
- Keep source assets and intermediate files separate from final exports.
- Use explicit video and audio stream mapping.
- Use a controlled encoder profile and record the FFmpeg version and command configuration.
- Capture stderr and exit status for every render.
- Write to a temporary output, validate it, then atomically mark it as final.
- Keep the master render separate from any platform-specific compressed copy.

Provisional master profile:
- 1080 × 1920, 9:16
- MP4 container
- H.264 video
- AAC audio
- 30 FPS

This is an initial interoperability target, not a substitute for validating platform-specific requirements.

Official documentation:
- https://ffmpeg.org/ffmpeg-filters.html

## 3. Arabic typography and text rendering

Arabic text must be treated as a high-risk quality component.

Recommendation:
- Prototype FFmpeg subtitles using ASS/libass with complex shaping enabled and a build that includes HarfBuzz.
- Test an alternative image-overlay pipeline using Pillow with libraqm where precise custom layout is required.
- Do not assume that drawing Arabic characters one by one, reversing strings, or using a generic draw-text operation will render correctly.
- Use licensed Arabic fonts with suitable Quranic glyph coverage and diacritics.
- Keep Quran text as immutable source data; the renderer may position and wrap it but must not alter the characters.
- Test mixed Arabic/English labels, punctuation, numerals, verse markers, line breaks, and long diacritics.

Required visual test suite:
- Connected Arabic letters in initial/medial/final forms
- Full Quranic diacritics and small marks
- RTL paragraph layout
- Arabic with Latin reciter names
- Verse markers and decorative elements
- Two-line and multi-line wrapping
- Text near the edge and platform safe zones
- Small-screen readability at actual phone scale

FFmpeg documentation states that complex shaping is required for scripts such as Arabic and that the complex shaper requires HarfBuzz support:
- https://ffmpeg.org/ffmpeg-filters.html

libraqm combines bidirectional text support and shaping using HarfBuzz:
- https://github.com/HOST-Oman/libraqm

## 4. Audio processing and ayah synchronization

Do not infer exact verse timestamps from duration or text length.

Recommended approach:
1. Store the original approved recording and its provenance.
2. Create a passage-specific audio segment with exact start/end offsets.
3. Store human-verified timing markers for every displayed ayah or text group.
4. Use waveform inspection and audio-assisted alignment as tools, not as final authority.
5. Require human review when boundaries are uncertain, recitation includes pauses/repetition, or the recording does not map cleanly to the canonical passage.
6. Compare the final audio segment against the passage record before rendering.
7. Keep recitation audio untouched in meaning and sequence; any loudness adjustment must preserve the recitation and be reviewed.

Store timing as offsets relative to the exact source recording, with a source file hash so timings cannot silently be reused against a different recording.

## 5. Scheduling and job execution

Separate scheduling from rendering.

Each production job should have:
- Unique immutable job ID
- Planned publication slot
- Passage ID and content version
- Audio asset ID and hash
- Visual asset IDs and hashes
- Metadata version
- Render profile/version
- Status, timestamps, attempts, and error details

Use a persistent job store and a worker process. A scheduler can enqueue jobs, but it must not perform heavy rendering itself.

Reliability requirements:
- Idempotency key prevents duplicate jobs and duplicate Telegram delivery.
- Retry transient failures with bounded backoff.
- Do not retry permanent validation or licensing failures automatically.
- Use a lock or atomic state transition so two workers cannot render the same job unintentionally.
- Persist progress so a restart does not lose job history.
- Support manual pause, resume, cancel, and rerun with a new render version.

APScheduler is one possible scheduling library, but it is not itself a daemon/service. A persistent worker and durable job state are still required:
- https://apscheduler.readthedocs.io/
- https://pypi.org/project/APScheduler/

A database-backed queue/worker design should be compared with a simpler database job table before choosing extra infrastructure. Avoid unnecessary services for the first release.

## 6. Telegram review

Telegram is the human approval gate, not merely a notification channel.

Review package should include:
- Video file or secure review link
- Job ID
- Surah and ayah range
- Reciter and audio asset reference
- Platform-specific captions and hashtag sets
- Cover text and credits
- Validation summary and warnings
- Approve, reject, and request-changes actions

Approval model:
- Approval binds to the exact render hash and metadata version.
- Any change to video, caption, hashtags, credits, or content invalidates the old approval.
- Record reviewer identity and timestamp in the private audit log.
- A rejected item cannot publish.
- No publish action should occur without a valid approval record.

Telegram Bot API cloud documentation currently lists a 50 MB limit for sendVideo uploads. Therefore:
- Estimate output size before Telegram delivery.
- Create a review-sized encode if necessary, while retaining the approved full-quality master.
- Alternatively investigate a secure review link or a self-hosted Telegram Bot API server if larger file delivery becomes essential.
- Confirm the actual account/runtime constraints before selecting a solution.

Official documentation:
- https://core.telegram.org/bots/api#sendvideo
- https://core.telegram.org/bots/api#using-a-local-bot-api-server

## 7. Database and storage

Start with a relational data model. SQLite may be sufficient for a single-process prototype; PostgreSQL is a stronger production candidate if multiple workers, remote hosting, or concurrent review actions are required.

Core entities:
- Passage
- QuranTextSource
- Translation
- RecitationAsset
- AudioSegment
- VisualAsset
- FontAsset
- LicenseRecord
- VideoBrief
- RenderJob
- RenderArtifact
- SocialMetadata
- ReviewDecision
- Publication
- PerformanceSnapshot
- SystemEvent

Store large media outside the relational database. The database stores metadata, file locations, hashes, rights, and lifecycle state.

Define backup and retention policies before storing valuable production assets.

## 8. Security and operational controls

- Store bot tokens and platform credentials only in managed secrets/environment configuration.
- Never commit credentials, private chat IDs, or authorization headers.
- Restrict Telegram approval actions to explicitly authorized reviewers.
- Validate callback data against the job ID, render hash, metadata version, and current state.
- Log actions without logging secrets.
- Use least-privilege platform scopes.
- Separate development/test credentials from production credentials.
- Keep publishing disabled until a safe end-to-end test is complete.

## 9. Testing and quality gates

Before a render can enter Telegram review:
- Quran text source and verse range validate.
- Audio rights record is approved.
- Audio source hash matches the timing record.
- Visual assets have approved license records.
- Arabic text passes glyph/layout tests.
- Render output exists and is non-empty.
- Video stream is decodable and matches expected dimensions/FPS.
- Audio stream exists and has expected duration.
- Final duration matches the approved brief within an explicit tolerance.
- No black frames, missing media, unexpected silence, or clipped audio.
- Caption, hashtags, translation and credits match the content metadata.
- Output file size is within the selected Telegram delivery route's limit.

Automated checks cannot prove the correctness or religious appropriateness of every final video. Human review remains mandatory.

## 10. Phased prototype plan

### Phase A — feasibility tests
- Render a short vertical clip from licensed sample footage.
- Add Arabic text with diacritics using ASS/libass and compare with Pillow/libraqm.
- Mix a cleared sample recitation.
- Validate the output on a real Android phone.
- Test a Telegram send to a private review chat.

### Phase B — content and asset foundation
- Add verified passage records.
- Add audio and visual asset catalogues.
- Add license/rights records.
- Add human-verified audio timing data.

### Phase C — first complete production flow
- Create one video brief.
- Render one complete video.
- Generate captions/hashtags for all target platforms.
- Run automated checks.
- Send to Telegram and record approval/rejection.

### Phase D — controlled daily operation
- Schedule three jobs per day.
- Add retries, duplicate prevention, monitoring, and recovery.
- Run a supervised pilot before unattended operation.

### Phase E — publishing and analytics
- Implement one platform at a time after account/API validation.
- Keep manual upload as a fallback.
- Record performance metrics and use them to refine editorial experiments.

## 11. Architecture decisions still open

- Final deployment host and budget
- SQLite prototype versus PostgreSQL production database
- Worker/queue implementation
- ASS/libass versus Pillow/libraqm for the main Arabic text renderer
- Exact audio rights and timing source
- Telegram review video size and delivery approach
- Backup, media retention and storage costs
- Platform account eligibility and publishing permissions

## 12. Recommended next action

Build a throwaway feasibility prototype only after selecting a licensed sample audio file, licensed footage, and a font. Do not begin the full production engine until Arabic rendering, audio synchronization, Telegram review, and render validation have passed this prototype.
