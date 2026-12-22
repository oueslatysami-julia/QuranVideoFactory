# Zero-Budget Hosting, Storage and Execution Feasibility — QuranVideoFactory

Research snapshot: 2026-12-22

## 1. Mandatory budget rule

The user's requirement is a hard constraint: total cash spend must remain €0 / $0. No paid VPS, paid object storage, paid API, paid font, paid stock-media subscription, or other paid dependency may be selected or introduced unless the user explicitly changes this requirement.

The paid-provider comparisons in the earlier research are retained only as historical comparison context. They are not approved dependencies or recommendations for implementation.

## 2. Workload to support

- Three videos per day, approximately 90 per 30-day month.
- Variable duration; the longest planned duration is not yet fixed.
- Vertical master target: 1080×1920, MP4, H.264/AAC, 30 FPS, subject to platform validation.
- FFmpeg-based rendering with Arabic shaping and Quranic text validation.
- Telegram delivery for human review; no automatic publishing before explicit approval.
- Persistent records for passage, audio source, asset rights, render hashes, metadata versions, review state, and delivery history.

The render time and storage use are unknown until a representative benchmark is run. Do not promise that a free runner can complete three videos every day before measuring.

## 3. Free-first execution candidates

### A. GitHub Actions on this public repository

Candidate for initial automation and controlled render experiments:
- Keep workflow definitions and source code in this public repository.
- Use GitHub-hosted standard runners only where the current public-repository policy makes the relevant usage free.
- Install FFmpeg and open-source Python dependencies at job runtime.
- Trigger controlled test renders manually first; only add scheduled runs after reliability and rights checks pass.
- Send a Telegram review copy only after a complete output passes validation.

Risks and limitations to verify against current official GitHub documentation:
- Workflow runtime ceilings, runner CPU/RAM/disk, schedule delays, concurrency, artifact size/retention, and public-repository policy.
- Scheduled workflows are not a guaranteed real-time scheduler and can be delayed.
- Hosted runners are ephemeral; local files disappear after the job. Durable outputs need a separately verified free destination or a short-term artifact workflow.
- Secrets must be stored in GitHub Actions secrets and must never be committed or printed.

GitHub Actions is a promising no-payment starting point, but it is not yet proven to meet the longest video render or daily throughput.

### B. GitHub repository and workflow artifacts

Use the repository for code, documentation, tests, and small non-sensitive fixtures. Workflow artifacts may help transfer test outputs temporarily, but they are not a permanent media archive. Verify current per-file, total-storage, retention, and billing rules before relying on them.

Do not commit generated MP4 files, private recitations, large source footage, bot credentials, or user-specific identifiers into Git history.

### C. Cloudflare R2 free allowance (optional, not assumed)

R2 has historically advertised a limited free allowance for storage and operations. However, account eligibility, payment-method requirements, free-tier scope, and any changes to the pricing schedule must be checked in the official current terms. Since the project must remain truly free, do not create a dependency on R2 until it is confirmed that the user's account can use the required features without payment or a paid subscription.

### D. Local/on-demand execution fallback

If free hosted runners cannot complete the required render workload, keep the engine portable so it can be run on a computer the user already owns, with no new hosting bill. This is not unattended cloud automation and must be described honestly. The user currently works from an Android phone and has no PC, so this fallback may not be immediately practical; do not present it as an available solution without confirming access to a suitable device.

## 4. Free software stack

Preferred candidates, subject to compatibility tests:
- Python for orchestration and validation.
- FFmpeg for audio/video processing and encoding.
- ASS/libass with proper complex text shaping, or Pillow/libraqm after comparative testing, for Arabic layout.
- SQLite for the first single-worker metadata store.
- GitHub Actions for controlled CI and automation experiments.
- Telegram Bot API for sending review messages/videos, subject to its current upload constraints.
- Open-source font files only after verifying the exact license and redistribution requirements.

A free software license does not automatically grant rights to Quran recitation recordings, background footage, photographs, or other third-party media.

## 5. Storage policy under a zero budget

- Keep code, small test fixtures, manifests, and documentation in Git.
- Do not use Git as a media archive.
- Prefer temporary workflow artifacts for short-lived test outputs where policy and limits permit.
- Keep the canonical render only in a storage destination whose ongoing use is verified to cost zero.
- If no such durable destination is available, retain only the minimum necessary outputs and clearly state that permanent cloud archival is not included in the zero-cost design.
- Track file hashes, source URLs, license evidence, and retention metadata independently from the media file.
- Never assume that free storage means unlimited download bandwidth or permanent retention.

## 6. Telegram review

Telegram is the review and approval interface, not the canonical archive. The review package should include:
- A compressed review MP4 suitable for the current Telegram Bot API limits.
- Surah and ayah range, reciter and source reference.
- Platform-specific caption and hashtags.
- Asset/font attribution and any rights warnings.
- A render identifier and metadata version so approval is bound to the exact reviewed package.

If the review file exceeds the current cloud Bot API limit, reduce the review encode only within acceptable quality, or use another genuinely free and safe review route. Do not switch to paid infrastructure.

## 7. Mandatory benchmark before claiming daily automation

Build a test workflow using only rights-cleared, small sample inputs and free tools. Measure:
1. Short, medium, and longest planned render durations.
2. Wall-clock render time.
3. Peak memory and temporary disk use.
4. Output size and quality.
5. Arabic shaping, diacritics, RTL, and verse markers.
6. Audio/video sync and decode integrity.
7. Telegram delivery success.
8. Workflow reliability, retries, and duplicate prevention.
9. Artifact availability and retention after workflow completion.

Pass criteria:
- Longest planned video completes inside the runner's permitted time with retry margin.
- Memory and disk use stay within the runner limits.
- Three daily jobs can be completed without relying on paid services.
- Failed jobs can be retried without duplicate Telegram delivery or invalidating an earlier approval.
- The reviewed output remains accessible for the required review period.
- The solution does not require a payment method or paid upgrade.

If any criterion fails, record the exact limitation and revise the workflow. Do not claim the free plan supports the workload until all criteria pass.

## 8. Security and religious/media integrity

- Store Telegram credentials only in GitHub Actions secrets.
- Never expose tokens, chat identifiers, or secret values in logs or artifacts.
- Keep automatic social publishing disabled.
- Require human review of Quran text, recitation match, timing, visuals, captions, and credits.
- Obtain permission for the exact Yasser Al-Dosari recording intended for reuse. A publicly downloadable recording is not automatically licensed for redistribution or monetization.
- Track licenses for every font, image, and video asset.

## 9. Revised decision

The first implementation target is a zero-cost GitHub Actions prototype, not a paid VPS. It must be treated as an experiment until a benchmark proves it can render the required variable-duration videos reliably and retain/send the review outputs without paid services.

No paid service is approved. If GitHub-hosted execution or free storage proves insufficient, stop and document the blocker rather than introducing a cost.

## 10. Next implementation milestone

Create a minimal, safe, manually triggered GitHub Actions workflow that:
- Checks out the repository.
- Installs the pinned FFmpeg/Python toolchain.
- Runs automated project tests.
- Renders a tiny, rights-cleared synthetic/sample clip (not a real recitation).
- Validates the resulting MP4 and logs only non-sensitive metrics.
- Uploads a temporary artifact only if current policy allows it at zero cost.

After the controlled workflow passes, extend to real Quran media only after text, recording, and asset rights are cleared.
