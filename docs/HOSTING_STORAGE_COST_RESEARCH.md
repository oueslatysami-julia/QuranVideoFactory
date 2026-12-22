# Hosting, Storage and Cost Feasibility — QuranVideoFactory

Research snapshot: 2026-12-22

## 1. Purpose and scope

This document estimates the infrastructure needed to produce three variable-duration vertical Quran videos per day, keep production records, deliver review copies to Telegram, and retain approved masters and reusable source assets.

This is a planning estimate, not a vendor quote. Prices, taxes, region availability, account eligibility, and service limits must be rechecked before purchase. No hosting provider is selected or authorized by this research.

## 2. Workload assumptions

The following are explicit planning assumptions, not measured facts:

- 3 videos/day, approximately 90 videos per 30-day month.
- Vertical master output: 1080×1920, MP4, H.264, AAC, 30 FPS (subject to the existing technical specification and platform checks).
- Video duration is variable; cost and render time therefore scale with actual duration, scene complexity, motion, filters, and encoding settings.
- One render worker initially; jobs run sequentially to avoid CPU and memory contention.
- Telegram receives a review copy, while the full-quality master is retained separately.
- Media files live in object storage or a managed media directory, not inside the relational database.

### Illustrative storage scenarios

| File class | Planning size per video | 90 videos/month |
|---|---:|---:|
| Telegram review copy | 20–45 MB | 1.8–4.05 GB |
| Full-quality master | 100–250 MB | 9–22.5 GB |
| Both retained | 120–295 MB | 10.8–26.55 GB |

These are capacity-planning examples only. Actual sizes must be measured from the chosen encoder profile and representative videos. Source footage, audio originals, intermediate renders, thumbnails, logs, and backups are additional.

At 12 months, retaining every master at 100–250 MB would add roughly 108–270 GB, before source assets and backups. A retention policy is therefore required; do not keep every temporary render indefinitely.

## 3. Compute hosting options

### Option A — European VPS (preferred candidate for a controlled pilot)

A single Linux VPS can host the Python orchestrator, one FFmpeg worker, a small database, monitoring, and temporary working files.

A reasonable first benchmark target is 4 shared vCPU and 8 GB RAM, with enough local SSD for temporary renders. This is a test configuration, not a guaranteed production sizing decision. A smaller 2-vCPU/4-GB instance may be sufficient for early short-clip experiments but must not be assumed to meet daily throughput.

Hetzner's current European cloud pricing has changed during 2026. Third-party price snapshots report low-cost European CX configurations around €8–€9/month for 4 vCPU/8 GB, excluding VAT and potentially IPv4 or optional backups; actual availability and checkout price must be confirmed in the Hetzner Console. Treat this as an indicative price only, not an official quote.
- Pricing context: https://dev.cloudtally.eu/hetzner-cloud-prices
- Hetzner change notice: https://docs.hetzner.cloud/whats-new

Advantages:
- Predictable monthly base cost.
- Persistent worker and local scratch space.
- Full control over FFmpeg, fonts, system packages, and scheduling.

Risks/operational duties:
- It is self-managed: operating-system updates, firewall, SSH security, monitoring, backups, and recovery are our responsibility.
- Shared CPU performance can vary; long encodes must be benchmarked.
- A VPS disk is not a backup. Keep a separate off-server copy of important assets and database backups.

### Option B — DigitalOcean VPS

DigitalOcean's published Basic Droplet pricing lists 4 vCPU/8 GB at about $48/month and 2 vCPU/4 GB at about $24/month. This is simpler to budget but materially more expensive than the indicative European low-cost VPS candidate.
- Official pricing: https://www.digitalocean.com/pricing/droplets

Use this option if its support, account setup, region, or operational experience is worth the premium. It is not the cost-first choice for the initial pilot.

### Option C — Serverless/short-lived render compute

On-demand compute can avoid paying for an always-on server, but FFmpeg jobs require reliable access to large input/output files, adequate CPU and memory, job persistence, retries, and predictable execution limits. A generic serverless function is not automatically a good video-rendering worker.

Do not select this approach until a provider's execution duration, CPU allocation, temporary disk, network egress, and pricing have been modelled against real render benchmarks.

## 4. Object storage comparison

### Cloudflare R2

Current Standard storage price shown in the official documentation is $0.015 per GB-month, with no Internet egress charge. The documentation also announces a change for new pay-as-you-go subscriptions beginning 2027-01-01: $0.0185 per GB-month. The published free tier includes 10 GB-month of Standard storage, 1 million Class A operations, 10 million Class B operations, and free egress.
- Official pricing: https://developers.cloudflare.com/r2/pricing/

At the post-change $0.0185/GB-month rate, illustrative storage-only costs are:
- 100 GB: about $1.85/month.
- 250 GB: about $4.63/month.
- 500 GB: about $9.25/month.

Operation charges may apply beyond included monthly allowances. R2 is a strong candidate for storing masters and approved review assets when public download bandwidth may grow, because egress is free.

### Backblaze B2

Backblaze currently advertises B2 starting at $6.95/TB/month, the first 10 GB free, and free egress up to 3× the average monthly stored amount. Additional egress is listed at $0.01/GB in the published pricing details, with some partner routes eligible for free egress.
- Official pricing: https://www.backblaze.com/cloud-storage/pricing

At the advertised base rate, 100 GB is approximately $0.70/month and 250 GB approximately $1.74/month before free allowances and any applicable charges. This can be economical for archival storage and backup. Confirm region, transaction, lifecycle, and egress details for the actual account.

### Storage recommendation

Use object storage for durable media and keep only active working files on the VPS. Cloudflare R2 is the leading candidate for frequently accessed review/master files where egress predictability matters; Backblaze B2 is a strong candidate for low-cost archival/backup. Do not commit to either until a small upload/download/restore test is completed.

## 5. Telegram delivery constraint

The official Telegram Bot API currently documents a 50 MB maximum for cloud Bot API `sendVideo` uploads.
- Official method: https://core.telegram.org/bots/api#sendvideo

Therefore:
- Generate a dedicated Telegram review encode and enforce a conservative size target below 50 MB (for example, 40–45 MB maximum) to leave margin.
- Do not reduce or overwrite the full-quality master to meet Telegram's limit.
- If a video cannot meet the review-copy target at acceptable visual quality, use a secure review link or evaluate a local Bot API server only after reviewing its additional operational requirements.
- Test actual Telegram playback, portrait display, audio, caption length, and review workflow on the user's Android device.

## 6. Database and backups

For the first single-worker pilot, SQLite is the lower-complexity option if all writes are coordinated and the database is stored on persistent local disk. PostgreSQL becomes preferable when multiple workers, concurrent reviewers, remote services, or stronger operational separation are introduced.

Regardless of database:
- Store media outside the database.
- Back up database snapshots to a separate provider/location.
- Back up rights evidence, asset manifests, timing records, and approved metadata—not only final MP4 files.
- Test restoration, not merely backup creation.
- Define retention for temporary files, failed renders, review copies, masters, and source assets.
- Never store tokens or credentials in the repository or ordinary logs.

## 7. Indicative monthly budget scenarios

These are planning envelopes, not final quotes. They exclude taxes, domain names, paid stock footage, licensed recitation rights, paid fonts if any, and the cost of human review.

| Scenario | Compute | Storage | Indicative monthly base |
|---|---:|---:|---:|
| Local feasibility tests | Existing computer / manual run | Small test bucket | Near $0 in new hosting |
| Lean hosted pilot | European 4-vCPU/8-GB VPS candidate | 50–150 GB object storage | Roughly €9–€20 + storage/backup/tax |
| Higher-cost managed VPS | DigitalOcean 4-vCPU/8-GB | 50–150 GB object storage | Roughly $48 + storage/backup/tax |

The lean hosted pilot estimate is deliberately a range because VPS availability, IPv4, VAT, backup add-ons, currency conversion, and object-storage operations vary. Do not treat the low end as guaranteed.

The largest uncertainty is not storage price; it is how long each cinematic render takes and whether the selected shared-CPU VPS can reliably complete the daily workload.

## 8. Benchmark required before buying

Create a representative test package with cleared sample footage, a cleared audio sample, the chosen Arabic font, and at least three scene types. Render:
1. A short clip.
2. A medium-duration clip.
3. The longest planned duration.

For each run, record:
- Source duration and output duration.
- FFmpeg command/profile and version.
- Render wall-clock time.
- Peak RAM and CPU utilization.
- Temporary disk use.
- Final file size and bitrate.
- Telegram review-copy size and visual quality.
- Whether the worker can recover safely after interruption.

Acceptance criteria for sizing:
- The longest planned video completes within the available daily production window with adequate retry margin.
- No out-of-memory or disk-space failure.
- Output passes video/audio validation and Arabic typography checks.
- Telegram review copy remains under the configured size ceiling without unacceptable degradation.
- A failed job can resume or rerun without duplicate delivery or corrupting an approved artifact.

Do not extrapolate from one short clip to all durations.

## 9. Recommended initial deployment shape

For the first hosted pilot, subject to benchmark results:
- One Linux VPS in a European region.
- One sequential FFmpeg worker.
- Python orchestration and scheduler on the same VPS.
- SQLite initially, with a clear migration path to PostgreSQL.
- Cloud object storage for durable masters and licensed source assets.
- Local VPS disk only for temporary render workspace and a short working cache.
- Telegram review copies under a strict file-size ceiling.
- Off-server backups with periodic restore tests.
- Publishing integrations disabled; human Telegram approval remains mandatory.

Avoid Kubernetes, Redis, multiple worker servers, and a complex microservice deployment at this stage. Add infrastructure only when measured workload or reliability needs justify it.

## 10. Decisions and blockers

Not yet decided:
- Exact hosting provider, region, and account eligibility.
- Actual monthly budget ceiling.
- Retention period for masters and source assets.
- Whether Telegram receives a file or secure review link for oversized clips.
- Final VPS size based on benchmark results.
- Whether PostgreSQL is needed for the first release.
- Rights-cleared sample footage and recitation audio for benchmarking.

Rights clearance for the exact Yasser Al-Dosari recording remains a separate launch blocker. Cheap hosting does not resolve media-use permissions.

## 11. Next milestone

Run the render benchmark with representative, rights-cleared inputs; then choose the VPS size and storage provider using measured render time, output size, and restore tests. Only after that should production deployment configuration be written.
