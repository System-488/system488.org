#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.11"
# dependencies = ["s488util @ git+https://github.com/System-488/s488util@v0"]
# ///
"""Can system488.org import this repository, and what would it take from it?

    uv run https://system488.org/tools/check.py [folder] [--json] [--quiet]

The same as `s488 check`: https://github.com/System-488/s488util
"""
import sys

from s488util.cli import main

flags = [a for a in sys.argv[1:] if a.startswith("-")]
folder = [a for a in sys.argv[1:] if not a.startswith("-")][:1] or ["."]
sys.argv = ["s488", "-C", *folder, "check", *flags]
main()
