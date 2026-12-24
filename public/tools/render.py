#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.11"
# dependencies = ["s488util @ git+https://github.com/System-488/s488util@v0"]
# ///
"""Make a repository's STL files again from its OpenSCAD sources.

    uv run https://system488.org/tools/render.py [item folder ...]     # default: every item

The same as `s488 render`: https://github.com/System-488/s488util
"""
import sys

from s488util.cli import main

sys.argv = ["s488", "render", *sys.argv[1:]]
main()
