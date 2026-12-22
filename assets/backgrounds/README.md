# Background asset library

This directory is the canonical location for original background files once
they have been obtained or generated and reviewed.

## Categories

Use these subdirectories:

- `mosque/`
- `nature/`
- `mountains/`
- `water/`
- `sky/`
- `desert/`
- `architecture/`
- `abstract/`

Keep original files unchanged. Use unique IDs in filenames, for example
`mosque-0001.mp4`. Do not commit large binary files until repository storage
and size limits have been checked; use local storage during development.

## Required catalogue record

Every asset must have: ID, category, media type, original source/generation
method, source URL or generation record, SHA-256, licence/rights evidence,
attribution, allowed platforms, cost, review status, and local path.

New entries start as `pending`. Only records reviewed and explicitly approved
for each platform may be selected by the production engine.

## Current state

This is an empty directory scaffold. No production background is approved or
stored here yet. The sample manifest is a schema/example, not a real asset.
