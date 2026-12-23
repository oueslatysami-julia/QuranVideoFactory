#!/usr/bin/env python3
"""Discover a batch of Wikimedia Commons video candidates without downloading originals.

Only metadata and small preview thumbnails are fetched. Results are always pending
human review; this tool never grants rights or approves a clip.
"""
from __future__ import annotations

import csv
import json
import os
import re
import time
import urllib.parse
import urllib.request
from pathlib import Path

API = "https://commons.wikimedia.org/w/api.php"
QUERIES = [
    "filetype:video forest",
    "filetype:video waterfall",
    "filetype:video ocean OR sea",
    "filetype:video mountain landscape",
    "filetype:video desert dunes",
    "filetype:video clouds sky sunset",
    "filetype:video mosque architecture",
    "filetype:video river nature",
]
ALLOWED_LICENSES = {
    "CC0 1.0", "CC BY 1.0", "CC BY 2.0", "CC BY 2.5",
    "CC BY 3.0", "CC BY 4.0", "Public domain",
}
MAX_BYTES = int(float(os.getenv("MAX_SOURCE_MB", "80")) * 1024 * 1024)
MAX_PER_QUERY = int(os.getenv("MAX_PER_QUERY", "25"))
MAX_CANDIDATES = int(os.getenv("MAX_CANDIDATES", "40"))
MIN_DURATION = 10.0
MAX_DURATION = 180.0
MIN_WIDTH = 1280


def api(params: dict) -> dict:
    query = urllib.parse.urlencode({"format": "json", "formatversion": 2, **params})
    request = urllib.request.Request(
        f"{API}?{query}",
        headers={"User-Agent": "QuranVideoFactory/1.0 (batch discovery; contact via repository)"},
    )
    with urllib.request.urlopen(request, timeout=30) as response:
        return json.load(response)


def clean(value: str) -> str:
    return re.sub(r"\s+", " ", value or "").strip()


def main() -> None:
    output = Path(os.getenv("OUTPUT_DIR", "batch-review"))
    output.mkdir(parents=True, exist_ok=True)
    found: dict[str, dict] = {}
    rejected: dict[str, int] = {}

    for search in QUERIES:
        data = api({
            "action": "query",
            "generator": "search",
            "gsrsearch": search,
            "gsrnamespace": 6,
            "gsrlimit": min(MAX_PER_QUERY, 50),
            "prop": "imageinfo",
            "iiprop": "url|size|extmetadata|duration|mime",
            "iiurlwidth": 640,
        })
        for page in data.get("query", {}).get("pages", []):
            title = page.get("title", "")
            info = (page.get("imageinfo") or [{}])[0]
            meta = info.get("extmetadata") or {}
            license_name = clean((meta.get("LicenseShortName") or {}).get("value", ""))
            duration = info.get("duration")
            size = info.get("size")
            width = info.get("width")
            height = info.get("height")
            mime = info.get("mime", "")
            reason = None
            if not mime.startswith("video/"):
                reason = "not_video"
            elif license_name not in ALLOWED_LICENSES:
                reason = "licence_not_in_initial_allowlist"
            elif not isinstance(size, int) or size <= 0 or size > MAX_BYTES:
                reason = "source_size_over_limit_or_unknown"
            elif not isinstance(duration, (int, float)) or not MIN_DURATION <= duration <= MAX_DURATION:
                reason = "duration_out_of_range_or_unknown"
            elif not isinstance(width, int) or width < MIN_WIDTH:
                reason = "width_below_1280_or_unknown"
            if reason:
                rejected[reason] = rejected.get(reason, 0) + 1
                continue
            page_url = info.get("descriptionurl")
            thumb_url = info.get("thumburl")
            if not page_url or not thumb_url:
                rejected["missing_preview_or_source_page"] = rejected.get("missing_preview_or_source_page", 0) + 1
                continue
            key = page_url
            found[key] = {
                "title": title,
                "source_page": page_url,
                "direct_original_url": info.get("url"),
                "preview_thumbnail_url": thumb_url,
                "creator": clean((meta.get("Artist") or {}).get("value", "")),
                "license": license_name,
                "license_url": clean((meta.get("LicenseUrl") or {}).get("value", "")),
                "attribution_required": license_name.startswith("CC BY"),
                "duration_seconds": duration,
                "width": width,
                "height": height,
                "source_bytes": size,
                "mime": mime,
                "status": "PENDING_VISUAL_AND_RIGHTS_REVIEW",
                "discovered_from_query": search,
            }
        time.sleep(0.2)

    candidates = sorted(found.values(), key=lambda x: (x["source_bytes"], -x["width"], -x["duration_seconds"]))
    candidates = candidates[:MAX_CANDIDATES]
    (output / "candidates.json").write_text(
        json.dumps({"status": "PENDING_REVIEW_NOT_APPROVED", "candidate_count": len(candidates),
                    "rejected_counts": rejected, "candidates": candidates},
                   ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    columns = ["title", "source_page", "creator", "license", "duration_seconds",
               "width", "height", "source_bytes", "status", "discovered_from_query"]
    with (output / "candidates.csv").open("w", newline="", encoding="utf-8-sig") as stream:
        writer = csv.DictWriter(stream, fieldnames=columns)
        writer.writeheader()
        writer.writerows({k: item.get(k, "") for k in columns} for item in candidates)

    # Download only small preview thumbnails, never the full source videos.
    previews = output / "previews"
    previews.mkdir(exist_ok=True)
    try:
        from PIL import Image, ImageDraw
    except ImportError as exc:
        raise SystemExit("Pillow is required for the contact sheet.") from exc

    tiles = []
    for index, item in enumerate(candidates, start=1):
        filename = previews / f"{index:02d}.jpg"
        try:
            request = urllib.request.Request(
                item["preview_thumbnail_url"],
                headers={"User-Agent": "QuranVideoFactory/1.0 (batch preview)"},
            )
            with urllib.request.urlopen(request, timeout=25) as response:
                data = response.read(2 * 1024 * 1024 + 1)
            if len(data) > 2 * 1024 * 1024:
                raise ValueError("preview exceeds 2 MiB")
            filename.write_bytes(data)
            image = Image.open(filename).convert("RGB")
            image.thumbnail((480, 270))
            tile = Image.new("RGB", (500, 330), "white")
            tile.paste(image, ((500 - image.width) // 2, 8))
            draw = ImageDraw.Draw(tile)
            label = f"{index:02d} | {item['license']} | {item['width']}x{item['height']} | {item['duration_seconds']:.0f}s"
            draw.text((10, 285), label[:72], fill="black")
            draw.text((10, 305), item["title"][:72], fill="black")
            tiles.append(tile)
        except Exception as exc:
            item["preview_error"] = str(exc)[:240]

    if tiles:
        columns_count = 2
        rows_count = (len(tiles) + columns_count - 1) // columns_count
        sheet = Image.new("RGB", (columns_count * 500, rows_count * 330), "#d8d8d8")
        for index, tile in enumerate(tiles):
            sheet.paste(tile, ((index % columns_count) * 500, (index // columns_count) * 330))
        sheet.save(output / "batch-contact-sheet.jpg", quality=88)

    print(json.dumps({
        "candidates": len(candidates),
        "previews_created": len(tiles),
        "rejected_counts": rejected,
        "max_source_bytes": MAX_BYTES,
        "note": "Thumbnail contact sheet is only a first-pass visual aid. It does not prove motion quality, rights clearance, or approval.",
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
