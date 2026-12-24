#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.10"
# dependencies = ["pyyaml", "numpy"]
# ///
"""Tests for public/tools/check.py: scripts/test_check.py"""
import struct
import sys
import tempfile
import unittest
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "public" / "tools"))
import check  # noqa: E402

TOP = "system488: 1\npackage: { title: T, summary: S, licence: CC0-1.0 }\n"
PART = """system488: 1
kind: part
title: A
summary: B
status: draft
group: frames
prints: [{ title: P, stl: [stl/a.stl] }]
"""


def tetra(faces=4) -> bytes:
    v = [(0, 0, 0), (9, 0, 0), (0, 9, 0), (0, 0, 9)]
    f = [(0, 2, 1), (0, 1, 3), (0, 3, 2), (1, 2, 3)][:faces]
    return b"\0" * 80 + struct.pack("<I", len(f)) + b"".join(
        struct.pack("<12fH", 0, 0, 0, *v[a], *v[b], *v[c], 0) for a, b, c in f)


class Check(unittest.TestCase):
    def repo(self, files=None, readme="# A\n\nText.\n", part=PART, top=TOP):
        """A repository with one good part, changed as each test needs."""
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name) / "repo"
        for name, data in {"system488.yaml": top, "parts/a/system488.yaml": part, "parts/a/README.md": readme,
                           "parts/a/DESIGN.md": "x", "parts/a/stl/a.stl": tetra(), **(files or {})}.items():
            p = root / name
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_bytes(data if isinstance(data, bytes) else data.encode())
        return root

    def problems(self, root):
        p = check.load(root)
        return p.errors + [e for i in p.items for e in i.errors], p.warnings + [w for i in p.items for w in i.warnings]

    def bad(self, text, root):
        errors, _ = self.problems(root)
        self.assertTrue(any(text in e for e in errors), errors)

    def test_good(self):
        self.assertEqual(self.problems(self.repo()), ([], []))

    def test_not_a_package(self):
        self.bad("no system488.yaml", Path(tempfile.gettempdir()) / "no-such-repo")

    def test_outside_the_repository(self):
        self.bad("outside the repository", self.repo(part=PART.replace("stl/a.stl", "../../../secret.stl")))
        self.bad("outside the repository", self.repo(part=PART.replace("stl/a.stl", "/etc/hosts")))
        root = self.repo()
        (root / "parts/a/stl/a.stl").unlink()
        (root / "parts/a/stl/a.stl").symlink_to("/etc/hosts")
        self.bad("outside the repository", root)

    def test_files(self):
        self.bad("file not found", self.repo(part=PART.replace("a.stl", "b.stl")))
        self.bad("can't be read", self.repo({"parts/a/stl/a.stl": "not a model"}))
        _, warnings = self.problems(self.repo({"parts/a/stl/a.stl": tetra(3)}))
        self.assertTrue(any("not a closed surface" in w for w in warnings), warnings)

    def test_fields(self):
        self.bad("`status`", self.repo(part=PART.replace("draft", "done")))
        self.bad("`group`", self.repo(part=PART.replace("frames", "misc")))
        self.bad("`kind`", self.repo(part=PART.replace("kind: part", "kind: robot")))
        self.bad("can't be read", self.repo(part="a: [1"))
        _, warnings = self.problems(self.repo(part=PART + "facts: [{ label: Motors, value: Two, built in }]\n"))
        self.assertTrue(any("built in" in w for w in warnings), warnings)

    def test_readme(self):
        self.bad("link to nothing", self.repo(readme="[x](../b/)"))
        self.bad("link not allowed", self.repo(readme="[x](javascript:alert)"))
        self.bad("runs a script", self.repo(readme="[x](java&#115;cript:alert\\(1\\) 'y')"))
        self.bad("reference-style", self.repo(readme="[x][y]\n\n[y]: https://example.org"))
        self.bad("put the picture in the repository", self.repo(readme="![x](https://example.org/a.png)"))
        self.bad("contains a script", self.repo({"parts/a/p.svg": "<svg onload='x()'/>"}, readme="![x](p.svg)"))
        self.assertEqual(self.problems(self.repo(readme="`[x](nowhere)` and `<b>`"))[0], [])

    def test_references(self):
        self.bad("is not an item", self.repo(part=PART + "uses: [bought/motor]\n"))
        self.assertEqual(self.problems(self.repo(part=PART + "uses: ['github:a/b/bought/motor@v1']\n"))[0], [])

    def test_technique(self):
        t = "system488: 1\nkind: technique\ntitle: T\nsummary: S\nparts: [parts/a]\n"
        files = {"techniques/t/system488.yaml": t, "techniques/t/README.md": "Text"}
        self.assertEqual(self.problems(self.repo(files)), ([], []))
        files["techniques/t/system488.yaml"] = t + "picture: no.svg\n"
        self.bad("file not found", self.repo(files))


if __name__ == "__main__":
    unittest.main()
