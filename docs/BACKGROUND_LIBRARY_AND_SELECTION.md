# Background library and automatic selection

## Purpose

QuranVideoFactory will not be built around two repeated pictures. The renderer
will draw from a growing local library of distinct background assets, including
AI-generated artwork and licensed stock footage. The selection engine in
`src/quran_video_factory/background_library.py` handles the local selection
step without requiring a paid API or external service.

## How the library grows

1. Create or obtain a visual asset.
2. Save the original file in the local asset store.
3. Record its exact source, licence terms, evidence, attribution, zero-cost
   status, and allowed platforms in the asset registry.
4. A human reviews the licence and visual suitability.
5. Only approved assets enter production selection.

AI-generated files must also be stored locally and recorded with their origin.
The fact that an image was generated does not mean the generation service is
free, grants unrestricted rights, or allows unlimited automated generation.
No paid API or paid storage is assumed.

## Variety and repetition control

The selector:
- filters out pending/rejected assets and assets not approved for the target platform;
- ignores missing or empty local files;
- spreads preferred visual categories across a video when enough assets exist;
- defers recently used assets when fresh approved alternatives exist;
- refuses to silently fill a video with too few eligible assets.

Recent-use history must be persisted by the future production scheduler. This
module accepts that history but does not yet own a database or scheduler.

## Important current limitation

This is the selection engine, not a populated image library and not an
AI-generation integration. The repository does not yet contain a bulk library
of approved backgrounds. Each file still needs to be created/downloaded,
reviewed, and registered. Do not describe a candidate, thumbnail, or generated
chat image as a production-ready repository asset until its actual file is
stored, its origin/licence is recorded, and the review is complete.

## Acceptance checks

- An unapproved asset can never be selected.
- A file missing from local storage can never be selected.
- IDs are unique within the candidate pool.
- Preferred visual categories are distributed where possible.
- Recently used assets are deferred when alternatives exist.
- The requested number of distinct assets is mandatory; insufficient eligible
  assets produce a clear error rather than repetition.
