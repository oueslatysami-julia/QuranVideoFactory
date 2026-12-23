# Cinematic background production and intake workflow

## Two separate acquisition tracks

The catalogue records provenance explicitly. Never describe an AI-generated
still as real footage, or a stock clip as generated artwork.

### A. Real stock footage or photography

1. Find the exact individual asset page from a free provider.
2. Check the current provider licence and any item-specific restrictions.
3. Download the original file through the provider's normal interface.
4. Inspect the complete file, not just its thumbnail: subject, motion, duration,
   resolution, crop safety, watermark, embedded text, and visual quality.
5. Record the exact source page, creator, licence evidence, attribution,
   commercial-use status, platform scope, and any third-party-rights concerns.
6. Store the original locally, calculate SHA-256, and run technical inspection.
7. Keep the record pending until a human rights and editorial review is complete.

### B. AI-generated backgrounds

1. Use only a genuinely zero-cost tool or local open-source model. No paid API,
   subscription, credits, or required payment method may be introduced.
2. Record the tool, exact model/version, prompt reference, and generation date.
3. Save the original output locally without silently upscaling or altering it.
4. Record the tool's applicable terms and evidence separately; generated does
   not automatically mean unrestricted or cleared for commercial use.
5. Calculate SHA-256 and inspect dimensions, artifacts, anatomy/architecture,
   visual plausibility, text/watermarks, and 9:16 crop safety.
6. Human-review the result and rights terms. It remains pending until approved.

## Catalogue provenance fields

Every record has an origin_type:
- stock_footage: real video acquired from a stock source;
- stock_image: real still photography;
- ai_generated: generated image or video, with generation_details;
- original_capture: footage or photography created by the project owner;
- public_domain: an item whose public-domain status is evidenced and reviewed.

AI-generated entries must include tool, model, prompt_reference, and
generated_on. These details identify provenance; they do not prove that the
tool was free or that the output is legally unrestricted.

Stock footage must be a video record; stock photography must be an image
record. All origins still pass the common file-hash, zero-cost, rights-evidence,
platform-scope, and human-approval gates.

## Quality target for cinematic backgrounds

Build a varied library rather than repeating two images. Prioritise:
- moving nature: forests, rivers, waterfalls, rain, clouds, mountains;
- mosque architecture and courtyards where use and depiction are appropriate;
- wide landscapes, deserts, coastlines, dawn/dusk skies;
- controlled camera motion, calm natural movement, and sufficient clip length;
- clean high-resolution originals that can be cropped to 9:16.

For generated artwork, avoid fake Quranic calligraphy, pseudo-Arabic text,
invented religious symbols, implausible mosque geometry, and visual details
that could be mistaken for documentary depictions of sacred places. Do not
embed Quran verses or recitation into a background asset.

## Current limitations

The repository still has an empty starter catalogue and no approved background
files. The GitHub Actions acquisition workflow can download one exact candidate
from Wikimedia Commons, Pexels, or Pixabay, run FFprobe, calculate SHA-256,
generate a four-frame contact sheet, and package review metadata. The test
against the Commons waterfall completed successfully, including contact-sheet
generation and artifact upload. The workflow artifact is temporary (7 days),
not a permanent media library. A record cannot become production-ready merely
because its metadata passes validation:
licence claims and visual suitability still require human review. All work
must remain within the project's €0 / $0 budget.

## Local intake command

After placing an individual original media file on the machine running the
project, register it without approving it:

```bash
qvf backgrounds-add ./media/waterfall.mp4 \
  --asset-id waterfall-01 \
  --kind video \
  --category water \
  --origin-type stock_footage \
  --source-name Pexels \
  --source-reference https://www.pexels.com/video/EXACT-ASSET-PAGE/
```

For an AI-generated still, use `--kind image --origin-type ai_generated` and
also provide `--generation-tool`, `--generation-model`,
`--prompt-reference`, and `--generated-on YYYY-MM-DD`.

The command hashes the local file, appends a record with
`rights_status=pending`, zero cost, no allowed platforms, and no approval
metadata, then reloads the catalogue to verify its path and hash. It never
downloads media, copies or alters the original file, checks the provider's
licence, or approves the asset. Use `qvf backgrounds-check` afterwards to
validate the complete catalogue.


## Persistent zero-budget media storage experiment

GitHub Releases are being evaluated as a persistent binary store, separate from the Git source tree and the short-lived Actions artifact area. GitHub's current documentation states that a release can have up to 1,000 assets, each asset must be under 2 GiB, and it does not specify a total release-size or bandwidth quota. This is a published product limit, not a guarantee against abuse enforcement or future policy changes. See https://docs.github.com/en/repositories/releasing-projects-on-github/about-releases.

The repository now has a dedicated intake workflow at .github/workflows/intake-commons-to-release.yml. It is designed to download one specifically identified CC0 Commons candidate, inspect it with FFprobe, generate a four-frame contact sheet, calculate SHA-256, and upload the original plus review evidence to a draft GitHub Release named qvf-background-inbox. Draft status is deliberate: candidate files are quarantined and not approved for production or exposed as a published release.

The workflow uses the repository-scoped automatic GITHUB_TOKEN with only contents: write; no personal access token or paid service is required. GitHub documents that this token is created for each workflow job and can authenticate the GitHub CLI when passed as GH_TOKEN: https://docs.github.com/en/actions/concepts/security/github_token and https://docs.github.com/en/actions/how-tos/write-workflows/choose-what-workflows-do/use-github-cli.

Not yet proven: the release-intake workflow has been committed but has not yet completed an end-to-end run. Until its first run confirms release creation, asset upload, and subsequent download, do not claim the media library is persistent or operational. The candidate remains pending rights and editorial review even if upload succeeds. A later approval process must publish only assets that have passed full playback, crop, rights, and human review.

GitHub Releases are a storage option within the zero-cash constraint, but the project should retain a portable manifest and local backup/export procedure. Do not store source media in Git history.


## Persistent quarantine-storage proof — 2026-12-23

- The automated Commons intake workflow completed successfully on run [51200178157](https://github.com/oueslatysami-julia/QuranVideoFactory/actions/runs/51200178157), commit `96fd8b186749ca63ca31cc7b98376f7542f91afd`. Download, complete FFmpeg decode, FFprobe inspection, SHA-256, contact-sheet generation, draft-release creation, upload, and release-asset confirmation all passed.
- Candidate 036 (Nopah Range & Mojave Desert; CC0 1.0 as reported by Commons) is now stored in the draft release `qvf-background-inbox` with its original WebM (19,489,801 bytes), contact sheet, technical JSON, review record, and SHA-256 file. This demonstrates a working persistent quarantine store; it is not a production-approved asset library and availability/quotas remain subject to GitHub policy.
- The review contact sheet was retrieved and visually inspected. Three sampled frames show a broad, muted desert/mountain landscape under overcast sky; the fourth is an end/title slate. The source is 1920×1080, VP9/Opus, approximately 49.672 seconds at 29.97 fps. It is horizontal, so a 9:16 center crop and full-motion editorial review are still required. The title slate would need trimming if used.
- Candidate 036 remains `PENDING_REVIEW_NOT_APPROVED`. It has not been added to `assets/backgrounds/catalogue.json` and must not be used in production until vertical crop, visual quality, source/licence evidence, and rights checks are signed off.


## Candidate 029 — downloaded and inspected

The Bigora waterfall source has now passed automated download and complete FFmpeg decode. Original and evidence are stored in the draft release quarantine. Actual metadata: 1920×1080, 30 fps, 14.533 s, VP9/Opus, 74,486,440 bytes. SHA-256: `032d3f186ed758c09a62998cff39fd875bdcc98f594f25cb67156f20e86fee83`.

Visual contact sheet review: green wooded waterfall, but a visible flag above the falls is distracting; horizontal crop suitability remains untested. Keep pending, not approved. Replace/mute source audio in any future production use. The production catalogue remains empty.
