#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.10"
# dependencies = ["pyyaml"]
# ///
"""Make a repository's STL files again from its OpenSCAD sources.

    uv run https://system488.org/tools/render.py [item folder ...]     # default: every item

Run it in the repository's top folder. For each piece and print in system488.yaml
that has a `model`, it exports the STL named beside it:

    model: { scad: src/tray.scad, set: { part: print, $fn: 64 } }

`set` gives values to variables in the source. This runs the repository's OpenSCAD
files, so use it on your own or on ones you have read. Needs OpenSCAD 2026 or later;
set OPENSCAD if it isn't found.
"""
import json
import os
import shutil
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import yaml

OPENSCAD = os.environ.get("OPENSCAD") or shutil.which("openscad") or "/Applications/OpenSCAD.app/Contents/MacOS/OpenSCAD"


def jobs(item: Path):
    y = yaml.safe_load((item / "system488.yaml").read_text())
    for p in (y.get("pieces") or []) + (y.get("prints") or []):
        stl, model = p.get("stl"), p.get("model") or {}
        if stl and "scad" in model:
            yield item / (stl if isinstance(stl, str) else stl[0]), item / model["scad"], model.get("set") or {}


def export(job) -> str | None:
    out, scad, values = job
    out.parent.mkdir(parents=True, exist_ok=True)
    defs = [x for k, v in values.items() for x in ("-D", f"{k}={json.dumps(v)}")]
    r = subprocess.run([OPENSCAD, "--backend=manifold", "--export-format=binstl", "-o", str(out), *defs, str(scad)],
                       capture_output=True, text=True)
    noise = [line for line in r.stderr.splitlines() if line.startswith(("ERROR", "WARNING"))]
    print("\n".join([str(out), *(f"  {n}" for n in noise)]), flush=True)
    return str(out) if r.returncode else None


def main():
    if any(a.startswith("-") for a in sys.argv[1:]):
        sys.exit(__doc__)
    items = [Path(a) for a in sys.argv[1:]] or [p.parent for p in sorted(Path(".").rglob("system488.yaml")) if ".git" not in p.parts]
    if missing := [str(i) for i in items if not (i / "system488.yaml").is_file()]:
        sys.exit("no system488.yaml in: " + ", ".join(missing))
    with ThreadPoolExecutor(os.cpu_count()) as pool:
        failed = [f for f in pool.map(export, [j for i in items for j in jobs(i)]) if f]
    if failed:
        sys.exit("failed: " + ", ".join(failed))


if __name__ == "__main__":
    main()
