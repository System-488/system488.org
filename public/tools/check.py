#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.10"
# dependencies = ["pyyaml", "numpy"]
# ///
"""Can system488.org import this repository, and what would it take from it?

    uv run https://system488.org/tools/check.py [folder]     # default: this folder

Run it in your repository before you submit it. It reads every system488.yaml and
says, item by item, whether the site can import it, what the site would show, and
what to fix. It never runs anything from the repository. Exit code 0 means
everything in it can be imported.

    --json    the same report for programs
    --quiet   only the items with something to say

The site's own importer (scripts/repos.py in the system488.org repository) uses
this file, so the two can't disagree. The format is written down in
packages/package-format.md in the system488-spec repository.
"""
from __future__ import annotations

import argparse
import html
import json
import re
import sys
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np
import yaml

VERSION = 1
KINDS = {"part", "assembly", "build", "technique", "kit", "bought"}
# Where an item's page goes. Bought parts are read, for reference, but have no page.
SECTION = {"part": "parts", "assembly": "parts", "build": "builds", "technique": "techniques", "kit": "kits"}
STATUS = {
    "part": {"draft", "proven"}, "assembly": {"draft", "proven"}, "bought": {"draft", "proven"},
    "build": {"planned", "draft", "proven"}, "kit": {"started", "planned"},
}
KITS = {"nezha", "cutebot-pro", "xrp", "spike-prime"}
GROUPS = {"grippers", "robots", "frames", "cameras"}

COMMON = {"system488", "kind", "title", "summary", "licence", "authors", "tags"}
MADE = COMMON | {"status", "kits", "group", "facts", "hardware", "uses", "source", "pieces", "prints", "view"}
FIELDS = {
    "part": MADE,
    "assembly": MADE,
    "build": COMMON | {"status", "kits", "facts", "buy", "print", "pieces", "view", "code", "assembly", "competitions", "techniques", "cost"},
    "technique": COMMON | {"parts", "builds", "kits", "picture"},
    "kit": COMMON | {"status", "facts", "start"},
    "bought": COMMON | {"status", "kits", "facts", "maker", "where", "measured", "source", "pieces", "step"},
}
PIECE = {"id", "label", "note", "stl", "model", "colour", "bought", "hardware", "item", "step", "licence"}
PRINT = {"title", "set", "stl", "count", "note", "item", "model"}
PACKAGE = {"title", "summary", "licence", "authors", "homepage", "ignore"}
ROWS = {"hardware": {"item", "count"}, "facts": {"label", "value"}, "buy": {"item", "price", "ref"}, "print": {"item", "ref", "count"}}

PICTURES = {".png", ".jpg", ".jpeg", ".webp", ".svg"}
MAX_PICTURE = 5_000_000
MAX_STL = 50_000_000
SLUG = re.compile(r"[a-z0-9]+(-[a-z0-9]+)*\Z")
ID = re.compile(r"[A-Za-z0-9_-]+\Z")
COLOUR = re.compile(r"#[0-9a-fA-F]{6}\Z")
SKIP_DIRS = {".git", "node_modules", ".venv"}


@dataclass
class Item:
    slug: str
    path: str               # of its folder, from the repository's root; "" is the root
    dir: Path
    kind: str = "?"
    data: dict = field(default_factory=dict)
    body: str = ""          # README.md without its heading
    licence: str = ""
    errors: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)
    refs: list[str] = field(default_factory=list)      # references to other repositories

    @property
    def ok(self): return not self.errors

    @property
    def page(self): return f"/{SECTION[self.kind]}/{self.slug}/" if self.kind in SECTION else None


@dataclass
class Package:
    root: Path
    name: str
    data: dict = field(default_factory=dict)
    items: list[Item] = field(default_factory=list)
    errors: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)

    @property
    def ok(self): return not self.errors and all(i.ok for i in self.items)


# --- reading -----------------------------------------------------------------

def inside(root: Path, base: Path, rel) -> Path | None:
    """The file `rel` names, or None if it is outside the repository (by .., by an
    absolute path or through a symlink)."""
    p = (base / str(rel)).resolve()
    return p if p == root or root in p.parents else None


def external(ref) -> bool:
    return str(ref).startswith(("github:", "https://"))


def read_stl(path: Path) -> np.ndarray:
    """An STL's triangles, (n, 3, 3), in mm."""
    b = path.read_bytes()
    n = int.from_bytes(b[80:84], "little") if len(b) >= 84 else -1
    if len(b) == 84 + 50 * n:
        rec = np.frombuffer(b, dtype=[("n", "<f4", 3), ("v", "<f4", (3, 3)), ("a", "<u2")], offset=84)
        return rec["v"].astype(np.float64)
    v = re.findall(rb"vertex\s+(\S+)\s+(\S+)\s+(\S+)", b)
    return np.array(v, dtype=np.float64).reshape(-1, 3, 3)


def open_edges(t: np.ndarray) -> int:
    """How many edges don't join exactly two faces; 0 is a closed surface."""
    _, inv = np.unique(np.round(t.reshape(-1, 3) / 1e-3).astype(np.int64), axis=0, return_inverse=True)
    f = inv.reshape(-1, 3)
    f = f[(f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 2] != f[:, 0])]
    e = np.sort(np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]), axis=1)
    _, count = np.unique(e, axis=0, return_counts=True)
    return int((count % 2 != 0).sum())


CODE = re.compile(r"(```.*?```|~~~.*?~~~|`[^`\n]*`)", re.S)
TAG = re.compile(r"<(?=[A-Za-z/!?])(?!https?://[^\s<>]*>)")
LINK = re.compile(r"(!?)\[((?:[^\[\]]|\[[^\]]*\])*)\]\(\s*<?([^)\s>]+)>?((?:\s+\"[^\"]*\")?)\s*\)")
REFERENCE = re.compile(r"^ {0,3}\[[^\]]+\]:\s*\S+", re.M)


def outside_code(text: str, change) -> str:
    return "".join(s if i % 2 else change(s) for i, s in enumerate(CODE.split(text)))


def without_heading(text: str) -> str:
    return re.sub(r"\A\s*# [^\n]*\n+", "", text)


# --- checking ----------------------------------------------------------------

class Checker:
    def __init__(self, pkg: Package, by_path: dict[str, Item], kits: set[str], meshes: bool):
        self.pkg, self.by_path, self.kits, self.meshes = pkg, by_path, kits, meshes

    def file(self, it: Item, rel, what: str) -> Path | None:
        p = inside(self.pkg.root, it.dir, rel)
        if p is None:
            it.errors.append(f"{what}: {rel} is outside the repository")
        elif not p.is_file():
            it.errors.append(f"{what}: file not found: {rel}")
        else:
            return p

    def ref(self, it: Item, ref, what: str, kinds: set[str] | None = None):
        """A reference to another item: a path from this repository's root, or another repository."""
        if external(ref):
            it.refs.append(str(ref))
            return
        target = self.by_path.get(str(ref).split("@")[0].strip("/"))
        if target is None:
            it.errors.append(f"{what}: {ref} is not an item in this repository")
        elif kinds and target.kind not in kinds:
            it.errors.append(f"{what}: {ref} is a {target.kind}, not a {' or '.join(sorted(kinds))}")

    def stl(self, it: Item, rel, what: str, printed: bool):
        p = self.file(it, rel, what)
        if p is None:
            return
        if p.suffix.lower() != ".stl":
            it.errors.append(f"{what}: {rel} is not an STL file")
        elif p.stat().st_size > MAX_STL:
            it.errors.append(f"{what}: {rel} is over {MAX_STL // 1_000_000} MB")
        elif self.meshes:
            try:
                t = read_stl(p)
            except ValueError:
                t = np.empty((0, 3, 3))
            if not len(t) or not np.isfinite(t).all():
                it.errors.append(f"{what}: {rel} can't be read as an STL")
            elif printed and (n := open_edges(t)):
                it.warnings.append(f"{what}: {rel} is not a closed surface ({n} open edges), so it may not slice properly")

    def rows(self, it: Item, name: str) -> list:
        rows = it.data.get(name) or []
        if not isinstance(rows, list):
            it.errors.append(f"`{name}` must be a list")
            return []
        for r in rows:
            first = "label" if name == "facts" else "item"
            if not isinstance(r, dict) or first not in r:
                it.errors.append(f"every row of `{name}` needs `{first}`: {r!r}")
                return []
            self.extra(it, r, ROWS[name], f"{name} row")
        return rows

    def extra(self, it: Item, d: dict, allowed: set[str], what: str):
        for k in d:
            if k not in allowed:
                it.warnings.append(f"{what}: the site ignores `{k}`, which is not in the format")

    def item(self, it: Item):
        y = it.data
        if y.get("system488") != VERSION:
            it.errors.append(f"needs `system488: {VERSION}`")
        if it.kind not in KINDS:
            it.errors.append(f"`kind` must be one of {', '.join(sorted(KINDS))}, not {it.kind!r}")
            return
        if not SLUG.match(it.slug):
            it.errors.append(f"the folder name {it.slug!r} becomes the page's address: use small letters, digits and hyphens")
        for f in ("title", "summary"):
            if not isinstance(y.get(f), str) or not y[f].strip():
                it.errors.append(f"needs `{f}`")
        allowed = FIELDS[it.kind] | (({"package"}) if it.path == "" else set())
        self.extra(it, y, allowed, "item")
        if it.kind in STATUS and y.get("status") not in STATUS[it.kind]:
            it.errors.append(f"`status` must be one of {', '.join(sorted(STATUS[it.kind]))}")
        if it.kind in ("part", "assembly") and y.get("group") not in GROUPS:
            it.errors.append(f"`group` must be one of {', '.join(sorted(GROUPS))}")
        for k in y.get("kits") or []:
            if k not in self.kits:
                it.warnings.append(f"the site has no kit called {k}, so it leaves that out")

        for name in ("facts", "hardware", "buy", "print"):
            if name in FIELDS[it.kind]:
                for r in self.rows(it, name):
                    if r.get("ref"):
                        self.ref(it, r["ref"], f"{name} {r['item']!r}")
        for r in y.get("uses") or []:
            self.ref(it, r, "uses", {"bought"})
        for r in y.get("techniques") or []:
            self.ref(it, r, "techniques", {"technique"})
        if it.kind == "technique":
            for r in y.get("parts") or []:
                self.ref(it, r, "parts", {"part", "assembly"})
            for r in y.get("builds") or []:
                self.ref(it, r, "builds", {"build"})
            if "picture" in y:
                self.picture(it, y["picture"], "picture")
        if it.kind == "kit" and y.get("start"):
            self.ref(it, y["start"], "start", {"build"})
        if y.get("source") and not external(y["source"]):
            self.file(it, y["source"], "source")
        if y.get("code") and not external(y["code"]) and not ((p := inside(self.pkg.root, it.dir, y["code"])) and p.exists()):
            it.errors.append(f"code: not found: {y['code']}")

        self.pieces(it)
        self.prints(it)
        self.readme(it)
        if it.kind in ("part", "assembly", "build") and not (it.dir / "DESIGN.md").is_file():
            it.warnings.append("no DESIGN.md: say what it is for, what you measured and what you asked the AI")

    def pieces(self, it: Item):
        seen = set()
        for p in it.data.get("pieces") or []:
            pid = p.get("id") if isinstance(p, dict) else None
            if not pid or not ID.match(str(pid)) or "label" not in p:
                it.errors.append(f"every piece needs an `id` (letters, digits, - and _) and a `label`: {p!r}")
                continue
            what = f"piece {pid}"
            if pid in seen:
                it.errors.append(f"{what}: used twice")
            seen.add(pid)
            self.extra(it, p, PIECE, what)
            if "colour" in p and not COLOUR.match(str(p["colour"])):
                it.errors.append(f"{what}: `colour` must look like \"#e8c547\"")
            if "stl" in p:
                self.stl(it, p["stl"], what, printed=False)
            elif it.kind != "bought":
                it.errors.append(f"{what}: needs `stl`, the piece in its place")
            if "bought" in p:
                self.ref(it, p["bought"], what, {"bought"})
            if "item" in p:
                self.ref(it, p["item"], what)
            self.model(it, p, what)
        v = it.data.get("view")
        if v is not None and not (isinstance(v, list) and len(v) == 3 and all(isinstance(x, (int, float)) for x in v) and any(v[:2])):
            it.errors.append("`view` must be three numbers, the direction the drawing is seen from, and not straight up or down")

    def model(self, it: Item, d: dict, what: str):
        scad = (d.get("model") or {}).get("scad")
        if scad:
            self.file(it, scad, f"{what} model")

    def prints(self, it: Item):
        if it.kind not in ("part", "assembly"):
            return
        prints = it.data.get("prints") or []
        if not prints:
            it.errors.append("needs `prints`, the files to print")
        named = {(it.dir / str(p["stl"])).resolve() for p in it.data.get("pieces") or [] if isinstance(p, dict) and "stl" in p}
        for p in prints:
            if not isinstance(p, dict) or "title" not in p:
                it.errors.append(f"every print needs a `title`: {p!r}")
                continue
            what = f"print {p['title']!r}"
            self.extra(it, p, PRINT, what)
            for s in p.get("stl") or []:
                self.stl(it, s, what, printed=True)
                named.add((it.dir / str(s)).resolve())
            if "item" in p:
                self.ref(it, p["item"], what)
            elif not p.get("stl"):
                it.errors.append(f"{what}: needs `stl`")
            self.model(it, p, what)
        for s in sorted(it.dir.rglob("*.stl")):     # in src/ they are inputs: scans, measured models
            if "src" not in s.relative_to(it.dir).parts and s.resolve() not in named:
                it.warnings.append(f"{s.relative_to(it.dir)} is not named in system488.yaml, so the site doesn't show it")

    def picture(self, it: Item, rel, what: str) -> Path | None:
        p = self.file(it, rel, what)
        if p is None:
            return None
        if p.suffix.lower() not in PICTURES:
            it.errors.append(f"{what}: {rel}: use {', '.join(sorted(x[1:] for x in PICTURES))}")
        elif p.stat().st_size > MAX_PICTURE:
            it.errors.append(f"{what}: {rel} is over {MAX_PICTURE // 1_000_000} MB")
        elif p.suffix.lower() == ".svg" and re.search(r"<script|<foreignObject|\son\w+\s*=|javascript:", p.read_text(errors="replace"), re.I):
            it.errors.append(f"{what}: {rel} contains a script")
        return p

    def readme(self, it: Item):
        p = it.dir / "README.md"
        if not p.is_file() or inside(self.pkg.root, it.dir, "README.md") is None:
            it.errors.append("needs README.md, the text of its page")
            return
        it.body = without_heading(p.read_text(encoding="utf-8", errors="replace"))
        if not it.body.strip():
            it.errors.append("README.md is empty: it is the text of its page")
        prose = CODE.sub("", it.body)
        if TAG.search(prose):
            it.warnings.append("README.md contains HTML, which the site shows as plain text")
        if REFERENCE.search(prose):
            it.errors.append("README.md has reference-style links, which the site can't follow: write [text](address)")
        if re.search(r"(javascript|vbscript)\s*:", html.unescape(prose).replace("\\", ""), re.I):
            it.errors.append("README.md has a link that runs a script")
        for bang, _, target, _ in LINK.findall(prose):
            path = target.split("#")[0]
            if re.match(r"(https?:|mailto:|#)", target) or not path:
                if bang:
                    it.errors.append(f"README.md: put the picture in the repository: {target}")
            elif re.match(r"[a-zA-Z][\w+.-]*:|/", target):
                it.errors.append(f"README.md: link not allowed: {target}")
            elif bang:
                self.picture(it, path, "README.md")
            elif (q := inside(self.pkg.root, it.dir, path)) is None or not q.exists():
                it.errors.append(f"README.md: link to nothing: {target}")


def load_yaml(path: Path) -> tuple[dict, str | None]:
    try:
        y = yaml.safe_load(path.read_text(encoding="utf-8"))
    except (yaml.YAMLError, UnicodeDecodeError, OSError) as e:
        return {}, f"system488.yaml can't be read: {' '.join(str(e).split())}"
    return (y, None) if isinstance(y, dict) else ({}, "system488.yaml must be a list of fields")


def load(root: Path, name: str | None = None, kits: set[str] = KITS, meshes: bool = True) -> Package:
    """Read a repository and check it. Skipping `meshes` leaves out reading every STL."""
    root = root.resolve()
    pkg = Package(root, name or root.name)
    if not (root / "system488.yaml").is_file():
        pkg.errors.append("no system488.yaml in its top folder, so the site can't tell this is a System 488 repository")
        return pkg
    top, problem = load_yaml(root / "system488.yaml")
    if problem:
        pkg.errors.append(problem)
        return pkg
    if top.get("system488") != VERSION:
        pkg.errors.append(f"system488.yaml needs `system488: {VERSION}`")
    pkg.data = top.get("package") or {}
    for f in ("title", "summary", "licence"):
        if not pkg.data.get(f):
            pkg.errors.append(f"system488.yaml: `package` needs `{f}`")
    for k in pkg.data:
        if k not in PACKAGE:
            pkg.warnings.append(f"system488.yaml: the site ignores `{k}`, which is not in the format")

    ignore = [root / str(p) for p in pkg.data.get("ignore") or []]
    found = []
    for p in sorted(root.rglob("system488.yaml")):
        d = p.parent
        if SKIP_DIRS & set(d.relative_to(root).parts) or any(i == d or i in d.parents for i in ignore):
            continue
        if root not in p.resolve().parents:
            pkg.errors.append(f"{p.relative_to(root)} is a link to outside the repository")
        elif d != root or "kind" in top:
            found.append(d)
    by_path: dict[str, Item] = {}
    for d in found:
        rel = d.relative_to(root).as_posix() if d != root else ""
        it = Item(d.name if rel else pkg.name, rel, d)
        it.data, problem = load_yaml(d / "system488.yaml")
        it.kind = str(it.data.get("kind"))
        it.licence = it.data.get("licence") or pkg.data.get("licence") or ""
        if problem:
            it.errors.append(problem)
        for other in found:
            if other != d and d in other.parents:
                it.errors.append(f"contains another item, {other.relative_to(root)}: put them side by side")
        by_path[rel] = it
    pkg.items = list(by_path.values())
    if not pkg.items:
        pkg.errors.append("no items: put a system488.yaml with a `kind` in the folder of each part, build or technique")
    pages: dict[str, Item] = {}
    for it in pkg.items:
        if it.page and pages.setdefault(it.page, it) is not it:
            it.errors.append(f"{it.page} is also the page of {pages[it.page].path}: rename one of the folders")
    kits = kits | {i.slug for i in pkg.items if i.kind == "kit"}
    checker = Checker(pkg, by_path, kits, meshes)
    for it in pkg.items:
        if it.data:
            checker.item(it)
    return pkg


# --- the report --------------------------------------------------------------

def shows(it: Item) -> str:
    """What the site takes from an item, in a line."""
    n = lambda k: len(it.data.get(k) or [])
    count = lambda k, one, many: f"{k} {one if k == 1 else many}"
    out = []
    if it.kind in ("part", "assembly"):
        files = sum(len(p.get("stl") or []) for p in it.data.get("prints") or [] if isinstance(p, dict))
        out.append(count(files, "file to print", "files to print"))
        out.append(f"a 3D view of {count(n('pieces'), 'piece', 'pieces')}" if n("pieces") else "a drawing of the prints side by side")
    elif it.kind == "build":
        out += [f"{n('buy')} things to buy", f"{n('print')} to print",
                f"a 3D view of {count(n('pieces'), 'piece', 'pieces')}" if n("pieces") else "no drawing"]
    elif it.kind == "bought":
        return "used by the other items; it has no page of its own"
    pics = len([1 for b, *_ in LINK.findall(CODE.sub("", it.body)) if b])
    if pics:
        out.append(count(pics, "picture", "pictures"))
    return ", ".join(["its text"] + out)


def report(pkg: Package, quiet=False) -> str:
    good = [i for i in pkg.items if i.ok]
    out = [f"{pkg.data.get('title', pkg.name)}: " + (
        "can be imported" if pkg.ok else "cannot be imported yet" if pkg.errors or not good else
        f"{len(good)} of {len(pkg.items)} items can be imported")]
    out += [f"  FIX   {e}" for e in pkg.errors] + [f"  note  {w}" for w in pkg.warnings]
    for it in pkg.items:
        if quiet and it.ok and not it.warnings:
            continue
        out.append(f"\n{'ok ' if it.ok else 'NO '} {it.kind:<9} {it.path or '(top folder)'}")
        if it.ok:
            out.append(f"      {it.page + ': ' if it.page else ''}{shows(it)}")
        out += [f"      FIX   {e}" for e in it.errors] + [f"      note  {w}" for w in it.warnings]
        if it.refs:
            out.append(f"      note  points at other repositories, not checked here: {', '.join(sorted(set(it.refs)))}")
    fixes = len(pkg.errors) + sum(len(i.errors) for i in pkg.items)
    notes = len(pkg.warnings) + sum(len(i.warnings) for i in pkg.items)
    out.append(f"\n{fixes} to fix, {notes} notes")
    return "\n".join(out)


def as_json(pkg: Package) -> str:
    return json.dumps({
        "name": pkg.name, "importable": pkg.ok, "errors": pkg.errors, "warnings": pkg.warnings,
        "items": [{"path": i.path, "kind": i.kind, "slug": i.slug, "page": i.page, "importable": i.ok,
                   "errors": i.errors, "warnings": i.warnings, "refs": i.refs} for i in pkg.items],
    }, indent=1)


def main():
    a = argparse.ArgumentParser(description="Can system488.org import this repository?")
    a.add_argument("folder", nargs="?", default=".", type=Path)
    a.add_argument("--json", action="store_true")
    a.add_argument("--quiet", action="store_true")
    args = a.parse_args()
    if not args.folder.is_dir():
        sys.exit(f"no folder called {args.folder}")
    pkg = load(args.folder)
    print(as_json(pkg) if args.json else report(pkg, args.quiet))
    sys.exit(0 if pkg.ok else 1)


if __name__ == "__main__":
    main()
