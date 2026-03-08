#!/usr/bin/env python3
"""Claude Code hook — intercepts empty prompts and opens screenshot annotator.

On Windows, this script reads stdin JSON from Claude Code,
detects if the prompt is empty, finds the latest screenshot,
and launches the annotation GUI.
"""

import sys
import json
import os
import glob
import subprocess
import tempfile


def find_latest_screenshot():
    """Find the most recent PNG screenshot in common Windows locations."""
    search_dirs = [
        os.path.expanduser("~/Pictures/Screenshots"),
        os.path.join(tempfile.gettempdir(), "Screenshots"),
        os.path.expanduser("~/OneDrive/Pictures/Screenshots"),
        os.path.expanduser("~/Desktop"),
    ]

    latest = None
    latest_mtime = 0

    for search_dir in search_dirs:
        pattern = os.path.join(search_dir, "*.png")
        for filepath in glob.glob(pattern):
            mtime = os.path.getmtime(filepath)
            if mtime > latest_mtime:
                latest_mtime = mtime
                latest = filepath

    return latest


def main():
    data = json.load(sys.stdin)
    prompt = data.get("prompt", "").strip()

    if not prompt:
        latest = find_latest_screenshot()

        if latest:
            annotate_script = os.path.expanduser("~/playground/annotate.py")
            subprocess.Popen(
                [sys.executable, annotate_script, latest],
                creationflags=getattr(subprocess, "CREATE_NEW_PROCESS_GROUP", 0),
            )
            print("Annotation in progress...")
            sys.exit(2)

    sys.exit(0)


if __name__ == "__main__":
    main()
