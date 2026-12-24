#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy", "numba", "pyyaml", "pillow"]
# ///
"""Build the site's content from the repositories listed in repos.yaml.

    scripts/repos.py import             check out the versions in repos.lock.yaml, and import them
    scripts/repos.py import --working   import the `local` folders as they are now, commits or not
    scripts/repos.py update [name ...]  move to the newest version of all or some of them, and import
    scripts/repos.py deployable         fail if visitors can't open any of the repositories

The repositories are cloned into .repos/. The import checks each one with
public/tools/check.py, the same check contributors run, and stops if anything in
one can't be imported. It writes the pages' text and data to src/generated/, the
drawings and 3D models with them, and the pictures to public/items/. Git ignores
all of these: change the repository, or catalog.yaml, not the generated files.

Nothing from a repository is ever run.
"""
import argparse
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from urllib.parse import quote

import yaml

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "public" / "tools"), str(ROOT / "scripts")]
sys.dont_write_bytecode = True
import check  # noqa: E402

REPOS = ROOT / ".repos"
CACHE = REPOS / ".cache"
LOCK = ROOT / "repos.lock.yaml"
OUT = ROOT / "src" / "generated"
PICTURES = ROOT / "public" / "items"
PLACEHOLDERS = ROOT / "src" / "placeholders"
SECTIONS = ("kits", "builds", "parts", "techniques")
OPEN_LICENCES = {"CC0-1.0"}      # a bought part's model under anything else is not copied into our drawings
URL = re.compile(r"https://github\.com/([\w.-]+)/([\w.-]+?)(?:\.git)?/?\Z")


def git(*args, cwd=None) -> str:
    r = subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True)
    if r.returncode:
        sys.exit(f"git {' '.join(args)}\n{r.stderr.strip()}")
    return r.stdout.strip()


# --- fetching ----------------------------------------------------------------

def manifest() -> list[dict]:
    repos = yaml.safe_load((ROOT / "repos.yaml").read_text())["repos"]
    for r in repos:
        if not check.SLUG.match(r["name"]) or not URL.match(r["url"]):
            sys.exit(f"repos.yaml: {r['name']}: needs a simple name and a url like https://github.com/owner/name")
    if len({r["name"] for r in repos}) < len(repos):
        sys.exit("repos.yaml: two repositories have the same name")
    return repos


def fetch(r: dict, commit: str | None) -> tuple[Path, str]:
    """Clone or update a repository in .repos/, at `commit` or the newest one."""
    d = REPOS / r["name"]
    where = r["url"]
    branch = r.get("branch", "main")
    if not (d / ".git").exists():
        REPOS.mkdir(exist_ok=True)
        git("clone", "--quiet", "--no-checkout", "--branch", branch, "--", where, str(d))
    git("remote", "set-url", "origin", where, cwd=d)
    known = commit and not subprocess.run(["git", "cat-file", "-e", f"{commit}^{{commit}}"], cwd=d, capture_output=True).returncode
    if not known:
        git("fetch", "--quiet", "origin", f"+refs/heads/{branch}:refs/remotes/origin/{branch}", cwd=d)
    commit = commit or git("rev-parse", f"refs/remotes/origin/{branch}", cwd=d)
    git("checkout", "--quiet", "--force", "--detach", commit, cwd=d)
    git("clean", "--quiet", "-ffdx", cwd=d)
    return d, commit


def is_public(r: dict) -> bool:
    """Whether someone who isn't signed in to GitHub can read a repository."""
    env = {**os.environ, "GIT_TERMINAL_PROMPT": "0", "GIT_ASKPASS": "", "SSH_ASKPASS": "",
           "GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_NOSYSTEM": "1"}      # so no saved login is used
    return not subprocess.run(["git", "ls-remote", "--quiet", "--", r["url"], "HEAD"], cwd="/", env=env, capture_output=True).returncode


# --- drawing -----------------------------------------------------------------

def draw_one(plan) -> str:
    """Draw one item into the cache (in its own process)."""
    import drawings
    kept, slug, pieces, colors, loose, how = plan
    part = kept.with_name(f"{kept.name}.part")      # so a stopped run never leaves half an item
    shutil.rmtree(part, ignore_errors=True)
    part.mkdir(parents=True)
    meshes = [(pid, check.read_stl(f), bought) for pid, f, bought in pieces]
    index = drawings.item(slug, drawings.side_by_side(meshes) if loose else meshes, colors, part, **how)
    if loose:
        del index[slug]["size"]
    (part / "index.json").write_text(json.dumps(index))
    shutil.rmtree(kept, ignore_errors=True)
    part.rename(kept)
    return slug


# --- importing ---------------------------------------------------------------

class Importer:
    def __init__(self, repos, packages, commits):
        self.repos = {r["name"]: r for r in repos}
        self.packages: dict[str, check.Package] = packages
        self.commits = commits
        self.by_url = {URL.match(r["url"]).groups(): r["name"] for r in repos}
        self.catalog = yaml.safe_load((ROOT / "catalog.yaml").read_text())
        self.index: dict[str, dict] = {}
        self.notes: list[str] = []
        self.pages: dict[str, dict[str, tuple[dict, str]]] = {s: {} for s in SECTIONS}
        self.used: set[Path] = set()

    # addresses
    def link(self, repo: str, path: str, kind="blob") -> str:
        r = self.repos[repo]
        return f"{r['url'].removesuffix('.git').rstrip('/')}/{kind}/{self.commits[repo] or r.get('branch', 'main')}/{quote(path)}".rstrip("/")

    def find(self, repo: str, ref) -> check.Item | None:
        """The item a reference points at, if it is in one of our repositories."""
        ref = str(ref)
        if check.external(ref):
            m = re.match(r"(?:github:|https://github\.com/)([\w.-]+)/([\w.-]+)/(?:tree/[^/]+/)?(.+?)(?:@[\w./-]+)?/?\Z", ref)
            repo, ref = (self.by_url.get(m.groups()[:2]), m[3]) if m else (None, ref)
            if repo is None:
                return None
        path = ref.split("@")[0].strip("/")
        return next((i for i in self.packages[repo].items if i.path == path), None)

    def slugs(self, repo: str, it: check.Item, name: str) -> list[str]:
        out = []
        for ref in it.data.get(name) or []:
            target = self.find(repo, ref)
            if target and target.page:
                out.append(target.slug)
            else:
                self.notes.append(f"{repo}/{it.path}: {name}: nothing here for {ref}, so the page leaves it out")
        return out

    # text
    def text(self, repo: str, it: check.Item) -> str:
        """README.md for the site: HTML shown as text, links to other items made links
        to their pages, other links to the repository, pictures copied."""
        root = self.packages[repo].root

        def one(m):
            bang, label, target, title = m.groups()
            if re.match(r"(https?:|mailto:|#)", target):
                return m[0]
            path, _, anchor = target.partition("#")
            p = check.inside(root, it.dir, path)
            if bang:
                return f"![{label}]({self.picture(it, p)}{title})"
            rel = p.relative_to(root).as_posix()
            there = next((i for i in self.packages[repo].items if i.path == rel and i.page), None)
            href = there.page if there else self.link(repo, "" if rel == "." else rel, "tree" if p.is_dir() else "blob")
            return f"[{label}]({href}{'#' + anchor if anchor else ''}{title})"

        return check.outside_code(it.body, lambda s: check.LINK.sub(one, check.TAG.sub("&lt;", s)))

    def picture(self, it: check.Item, p: Path) -> str:
        name = f"{p.stem}-{hashlib.sha256(p.read_bytes()).hexdigest()[:8]}{p.suffix.lower()}"
        name = re.sub(r"[^\w.-]", "-", name)
        out = PICTURES / it.slug / name
        out.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(p, out)
        self.used.add(out)
        return f"/items/{it.slug}/{name}"

    # drawings
    def plan(self, repo: str, it: check.Item) -> tuple | None:
        """What to draw for an item, and the folder in the cache that holds it. The
        folder's name changes when its models, colours or the drawing code do."""
        pieces, colors = [], {}
        for p in it.data.get("pieces") or []:
            model = self.find(repo, p["bought"]) if p.get("bought") else None
            if model and model.licence not in OPEN_LICENCES:
                self.notes.append(f"{repo}/{it.path}: {p['id']} is left out of the drawing: its model is {model.licence}")
                continue
            pieces.append((p["id"], it.dir / p["stl"], bool(p.get("bought") or p.get("hardware"))))
            colors[p["id"]] = p.get("colour", "#c8c8c8")
        loose = not pieces and it.kind != "build"
        if loose:
            files = [s for p in it.data["prints"] for s in p.get("stl") or []]
            pieces = [(f"print{i}", it.dir / s, False) for i, s in enumerate(files)]
            colors = {pid: "#e8c547" for pid, *_ in pieces}
        if not pieces:
            return None
        how = dict(view=it.data.get("view"), views=it.kind != "build", width=1400 if it.kind == "build" else 1000)
        h = hashlib.sha256((ROOT / "scripts" / "drawings.py").read_bytes())
        h.update(json.dumps([it.slug, loose, colors, how, [(a, c) for a, _, c in pieces]]).encode())
        for _, f, _ in pieces:
            h.update(hashlib.sha256(f.read_bytes()).digest())
        return CACHE / h.hexdigest()[:24], it.slug, pieces, colors, loose, how

    def draw_all(self, items):
        """Draw everything that isn't in the cache, several at once."""
        self.plans = {it.dir: p for repo, it in items if it.kind in ("part", "assembly", "build") and (p := self.plan(repo, it))}
        new = [p for p in self.plans.values() if not (p[0] / "index.json").exists()]
        if new:
            new.sort(key=lambda p: -sum(f.stat().st_size for _, f, _ in p[2]))      # the slowest first
            print(f"drawing {len(new)} items", flush=True)
            with ProcessPoolExecutor(max(1, min(8, (os.cpu_count() or 2) // 2))) as pool:
                for slug in pool.map(draw_one, new):
                    print(f"  {slug}", flush=True)

    def draw(self, it: check.Item) -> bool:
        """Put an item's drawings where the site looks for them."""
        if it.dir not in self.plans:
            return False
        kept = self.plans[it.dir][0]
        self.index |= json.loads((kept / "index.json").read_text())
        for f in kept.iterdir():
            if f.suffix != ".json":
                shutil.copyfile(f, OUT / ("models" if f.suffix == ".mesh" else "drawings") / f.name)
        return True

    # pages
    def files(self, repo: str, it: check.Item, p: dict) -> list[dict]:
        out = []
        for s in p.get("stl") or []:
            f = check.inside(self.packages[repo].root, it.dir, s)
            out.append({"name": f.name, "url": self.link(repo, f.relative_to(self.packages[repo].root).as_posix())})
        return out

    def page(self, repo: str, it: check.Item) -> dict:
        y = it.data
        d = {"title": y["title"], "summary": y["summary"], "repo": repo, "source": self.link(repo, it.path, "tree")}
        if (it.dir / "DESIGN.md").is_file():
            d["design"] = self.link(repo, f"{it.path}/DESIGN.md".lstrip("/"))
        facts = [{"label": str(f["label"]), "value": str(f.get("value", ""))} for f in y.get("facts") or []]
        if it.kind != "technique":
            d["status"] = y["status"]
        if it.kind in ("part", "assembly", "build", "technique"):
            d["kits"] = [k for k in y.get("kits") or [] if k in self.kits]
        if it.kind in ("part", "assembly"):
            self.draw(it)
            d |= {
                "kind": it.kind, "group": y["group"], "facts": facts,
                "hardware": [f"{h['count']} × {h['item']}" if h.get("count", 1) != 1 else str(h["item"]) for h in y.get("hardware") or []],
                "pieces": [{"id": p["id"], "label": str(p["label"]), "bought": bool(p.get("bought") or p.get("hardware")),
                            **({"note": str(p["note"])} if p.get("note") else {})} for p in y.get("pieces") or []],
                "prints": [{k: str(p[k]) for k in ("title", "set", "note") if p.get(k)} | {"count": p.get("count", 1), "files": self.files(repo, it, p)}
                           | ({"part": t.slug} if p.get("item") and (t := self.find(repo, p["item"])) and t.page else {}) for p in y["prints"]],
            }
        elif it.kind == "build":
            if self.draw(it):
                d["drawing"] = it.slug
            rows = []
            for p in y.get("print") or []:
                t = self.find(repo, p["ref"]) if p.get("ref") else None
                rows.append({"item": str(p["item"])} | ({"part": t.slug} if t and t.page else {}))
            d |= {"buy": [{k: str(b[k]) for k in ("item", "price") if b.get(k)} for b in y.get("buy") or []], "print": rows,
                  "techniques": self.slugs(repo, it, "techniques")}
        elif it.kind == "technique":
            d |= {"parts": self.slugs(repo, it, "parts"), "builds": self.slugs(repo, it, "builds")}
            if y.get("picture"):
                d["picture"] = self.picture(it, check.inside(self.packages[repo].root, it.dir, y["picture"]))
        elif it.kind == "kit":
            d["facts"] = facts
            start = self.find(repo, y["start"]) if y.get("start") else None
            if start:
                d["start"] = start.slug
        return d

    def run(self):
        for s in ("drawings", "models"):
            (OUT / s).mkdir(parents=True, exist_ok=True)
            for f in (OUT / s).iterdir():
                f.unlink()
        for f in sorted(PLACEHOLDERS.glob("*/*.md")):
            _, front, body = f.read_text().split("---\n", 2)
            self.pages[f.parent.name][f.stem] = ({**yaml.safe_load(front), "repo": None}, body)
        self.kits = {i.slug for p in self.packages.values() for i in p.items if i.kind == "kit"} | set(self.pages["kits"])

        items = [(repo, it) for repo, p in self.packages.items() for it in p.items if it.page]
        owner: dict[str, str] = {}
        for repo, it in items:
            # parts and builds share one set of drawings, so their names can't meet either
            key = it.slug if it.kind in ("part", "assembly", "build") else it.page
            if key in owner:
                sys.exit(f"{repo}/{it.path} and {owner[key]} would have the same page or drawing: rename one")
            owner[key] = f"{repo}/{it.path}"
        self.draw_all(items)
        for repo, it in items:
            self.pages[check.SECTION[it.kind]][it.slug] = (self.page(repo, it), self.text(repo, it))
        self.finish()

    def finish(self):
        for kit, _ in self.pages["kits"].values():      # a kit is pictured by the robot to start with
            start = self.pages["builds"].get(kit.get("start"), ({},))[0]
            if start.get("drawing"):
                kit["drawing"] = start["drawing"]
        for s in SECTIONS:
            order = self.catalog.get(s) or []
            if missing := [x for x in order if x not in self.pages[s]]:
                sys.exit(f"catalog.yaml: {s}: not in any repository: {', '.join(missing)}")
            if new := sorted(set(self.pages[s]) - set(order)):
                self.notes.append(f"{s}: not in catalog.yaml, so listed last: {', '.join(new)}")
            shutil.rmtree(OUT / s, ignore_errors=True)
            (OUT / s).mkdir(parents=True)
            for i, slug in enumerate([*order, *new]):
                data, body = self.pages[s][slug]
                front = json.dumps({**data, "order": i}, indent=1, ensure_ascii=False)      # JSON is YAML
                (OUT / s / f"{slug}.md").write_text(f"---\n{front}\n---\n\n{body.strip()}\n")
        home = self.catalog["home"]
        for k in ("hero", "example"):
            if home[k] not in self.index:
                sys.exit(f"catalog.yaml: home: {k}: no drawing of {home[k]}")
        (OUT / "drawings" / "index.json").write_text(json.dumps(self.index, indent=1, sort_keys=True) + "\n")
        (OUT / "site.json").write_text(json.dumps({"home": home, "redirects": self.catalog.get("redirects") or {}}, indent=1) + "\n")
        if PICTURES.exists():
            for f in list(PICTURES.rglob("*")):
                if f.is_file() and f not in self.used:
                    f.unlink()


# --- commands ----------------------------------------------------------------

def bring_in(repos, folders, commits):
    packages, bad = {}, False
    for r in repos:
        p = check.load(folders[r["name"]], r["name"])
        packages[r["name"]] = p
        kinds = [i.kind for i in p.items]
        print(f"{r['name']:<22} {(commits[r['name']] or 'working copy')[:12]:<13}" + ", ".join(
            f"{kinds.count(k)} {k}" for k in ("part", "assembly", "build", "technique", "kit", "bought") if k in kinds), flush=True)
        if not p.ok:
            bad = True
            print(check.report(p, quiet=True))
    if bad:
        sys.exit("\nNothing was imported. Fix the repositories above, or take them out of repos.yaml.")
    imp = Importer(repos, packages, commits)
    imp.run()
    for n in dict.fromkeys(imp.notes):
        print("note:", n)
    print("imported " + ", ".join(f"{len(imp.pages[s])} {s}" for s in SECTIONS))


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = a.add_subparsers(dest="command", required=True)
    sub.add_parser("import").add_argument("--working", action="store_true")
    sub.add_parser("update").add_argument("names", nargs="*")
    sub.add_parser("deployable")
    args = a.parse_args()
    repos = manifest()
    lock = (yaml.safe_load(LOCK.read_text()) if LOCK.exists() else None) or {}

    if args.command == "deployable":
        closed = [r["url"] for r in repos if not is_public(r)]
        if closed:
            sys.exit("Visitors can't open these repositories, so the site's links to their files would not work:\n  "
                     + "\n  ".join(closed) + "\nMake them public first.")
        return
    if args.command == "import" and args.working:
        folders = {r["name"]: (ROOT / r["local"]).resolve() for r in repos if r.get("local")}
        for r in repos:
            if r["name"] not in folders:
                folders[r["name"]] = fetch(r, lock.get(r["name"]))[0]
        return bring_in(repos, folders, {r["name"]: None if r.get("local") else lock.get(r["name"]) for r in repos})

    names = {r["name"] for r in repos}
    want = set(getattr(args, "names", []))
    if want - names:
        sys.exit(f"not in repos.yaml: {', '.join(sorted(want - names))}")
    folders, commits = {}, {}
    for r in repos:
        n = r["name"]
        newest = args.command == "update" and (not want or n in want)
        folders[n], commits[n] = fetch(r, None if newest else lock.get(n))
        if commits[n] != lock.get(n):
            print(f"{n}: {(lock.get(n) or 'new')[:12]} -> {commits[n][:12]}")
    bring_in(repos, folders, commits)
    # only once they all import, so the lock never names a version that doesn't
    LOCK.write_text("# The version of each repository the site is built from. scripts/repos.py update moves them.\n" + yaml.safe_dump(commits, sort_keys=True))


if __name__ == "__main__":
    main()
