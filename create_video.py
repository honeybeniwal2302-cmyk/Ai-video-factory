#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""CLI entry — delegates to core.pipeline."""

import asyncio
import io
import os
import subprocess
import sys

if sys.platform == "win32":
    os.environ["PYTHONIOENCODING"] = "utf-8"
    try:
        subprocess.run(["chcp", "65001"], shell=True, capture_output=True, timeout=5)
        sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
        sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding="utf-8", errors="replace")
    except Exception:
        pass

from core.pipeline import orchestrate_pipeline, create_video_pipeline_local  # noqa: F401


def main():
    if len(sys.argv) < 2:
        print("Usage: python create_video.py '<topic>'")
        print("Dashboard: reflex run")
        return
    topic = " ".join(sys.argv[1:])
    asyncio.run(orchestrate_pipeline(topic))


if __name__ == "__main__":
    main()
