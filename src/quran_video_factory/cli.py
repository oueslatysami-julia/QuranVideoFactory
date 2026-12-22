"""Command-line entry point for QuranVideoFactory."""

from __future__ import annotations

import argparse
import json
import platform
import shutil
import sys


def build_status() -> dict[str, object]:
    """Return a safe, non-sensitive summary of the local runtime."""
    return {
        "application": "QuranVideoFactory",
        "version": "0.1.0",
        "python": platform.python_version(),
        "platform": platform.system(),
        "ffmpeg_available": shutil.which("ffmpeg") is not None,
        "production_rendering": "not_implemented",
        "publishing": "disabled",
    }


def main() -> int:
    parser = argparse.ArgumentParser(
        prog="qvf",
        description="QuranVideoFactory environment and project checks.",
    )
    parser.add_argument(
        "command",
        choices=("status",),
        help="Run a safe project status check.",
    )
    args = parser.parse_args()

    if args.command == "status":
        print(json.dumps(build_status(), ensure_ascii=False, indent=2))
        return 0

    return 2


if __name__ == "__main__":
    sys.exit(main())
