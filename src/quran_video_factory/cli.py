"""Command-line entry point for QuranVideoFactory."""

from __future__ import annotations

import argparse
import json
import platform
import shutil
import sys

from quran_video_factory.background_catalogue import load_background_catalogue
from quran_video_factory.media_inspector import inspect_video
from quran_video_factory.render import render_synthetic_demo


def build_status() -> dict[str, object]:
    """Return a safe, non-sensitive summary of the local runtime."""
    return {
        "application": "QuranVideoFactory",
        "version": "0.1.0",
        "python": platform.python_version(),
        "platform": platform.system(),
        "ffmpeg_available": shutil.which("ffmpeg") is not None,
        "synthetic_demo_rendering": "available" if shutil.which("ffmpeg") else "ffmpeg_missing",
        "production_rendering": "not_implemented",
        "publishing": "disabled",
    }


def main() -> int:
    parser = argparse.ArgumentParser(
        prog="qvf",
        description="QuranVideoFactory rendering and project checks.",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)
    subparsers.add_parser("status", help="Show a safe runtime status summary.")

    catalogue_parser = subparsers.add_parser(
        "backgrounds-check",
        help="Validate the local background catalogue and file hashes.",
    )
    catalogue_parser.add_argument(
        "--catalogue", default="assets/backgrounds/catalogue.json",
        help="Path to the background catalogue JSON.",
    )

    inspect_parser = subparsers.add_parser(
        "inspect-video",
        help="Inspect a local video file (technical checks only; no rights approval).",
    )
    inspect_parser.add_argument("input", help="Path to a local video file.")

    demo_parser = subparsers.add_parser(
        "render-demo",
        help="Render a synthetic vertical test video without Quran media.",
    )
    demo_parser.add_argument("--output", default="artifacts/synthetic-demo.mp4")
    demo_parser.add_argument("--duration", type=float, default=3.0)
    demo_parser.add_argument("--width", type=int, default=360)
    demo_parser.add_argument("--height", type=int, default=640)

    args = parser.parse_args()
    if args.command == "status":
        print(json.dumps(build_status(), ensure_ascii=False, indent=2))
        return 0
    if args.command == "backgrounds-check":
        try:
            assets = load_background_catalogue(args.catalogue)
            summary = {
                "status": "success",
                "catalogue": args.catalogue,
                "asset_count": len(assets),
                "pending": sum(x.record.rights_status == "pending" for x in assets),
                "approved": sum(x.record.rights_status == "approved" for x in assets),
                "rejected": sum(x.record.rights_status == "rejected" for x in assets),
                "note": "Integrity validation only; licence claims are not independently verified.",
            }
            print(json.dumps(summary, ensure_ascii=False, indent=2))
            return 0
        except Exception as exc:
            print(json.dumps({"status": "error", "message": str(exc)}, ensure_ascii=False), file=sys.stderr)
            return 1
    if args.command == "inspect-video":
        try:
            print(json.dumps(inspect_video(args.input), ensure_ascii=False, indent=2))
            return 0
        except Exception as exc:
            print(
                json.dumps({"status": "error", "message": str(exc)}, ensure_ascii=False),
                file=sys.stderr,
            )
            return 1
    if args.command == "render-demo":
        output = render_synthetic_demo(
            args.output,
            duration=args.duration,
            width=args.width,
            height=args.height,
        )
        print(json.dumps({
            "status": "success",
            "output": str(output),
            "bytes": output.stat().st_size,
            "synthetic_only": True,
            "publishing": "disabled",
        }, ensure_ascii=False, indent=2))
        return 0
    return 2


if __name__ == "__main__":
    sys.exit(main())
