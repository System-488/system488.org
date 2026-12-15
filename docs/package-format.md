# System 85 package format

How a repository publishes System 85 parts, assemblies, builds and bought-part models so that system85.org can list them and an AI agent can use them. Draft of 15 December 2026. Items marked **(decided)** are Eric's decisions; everything else is **proposed**. Background is in [site-architecture-2026-12.md](site-architecture-2026-12.md).

## Summary

- A **package** is a repository. It can hold many items **(decided)**.
- An **item** is a directory with a `system85.yaml` file in it **(decided)**. The item's kind is part, assembly, build or bought part.
- An item's **name is the URL of its directory** **(decided)**. GitHub is one host among others: a GitHub shorthand is allowed but is not the definition.
- Each item directory holds its metadata (`system85.yaml`), its page text (`README.md`), its design intent and prompts (`DESIGN.md`), its source models, its STL files and its photos.
- The metadata matches the site's content schema, so the site imports it with a check, not a translation.
- The site never runs code from a package. It reads YAML, Markdown, STL files and images.
- A template repository gives contributors the layout, the shared geometry library, a copy of the standard, agent instructions and skills.

## 1. Terms

| Term | Meaning |
|---|---|
| Package | A repository (or any directory tree served over HTTPS) with a `system85.yaml` at its root. |
| Item | A directory inside a package with its own `system85.yaml`. |
| Part | Something you always print whole, even if it prints in pieces that are glued or pinned. One page. |
| Assembly | Pieces you could also use on their own, combined. Its pieces need not be items themselves. |
| Build | A whole robot: parts, bought components, code and the prompts used to design it. |
| Bought part | A measured model of a component you buy (a motor, a board, a servo), for designing against. |
| Kit | The hardware a student starts from (Nezha, Cutebot Pro, XRP). Kits are defined by the site, not by packages. |

The part and assembly rule is the one the site already uses (see `kind` in `src/content.config.ts`).

## 2. Names and references

**An item's name is the URL of its directory (decided).** For example:

```
https://github.com/League-Robotics/cad-cam-models/tree/main/parts/nezha-brick-cage
https://codeberg.org/someone/robots/src/branch/main/builds/sumo-1
https://example.org/system85/parts/wheel-hub/
```

The last part of the path is the item's slug. Two items can share a slug if their URLs differ; the site keeps the URL as the identity and makes its own page slug unique.

**Fetching.** For any host, the indexer reads `<directory URL>/system85.yaml` and the other files the same way. For hosts whose directory URLs do not serve raw files (GitHub, GitLab, Codeberg), the indexer knows each host's raw-file rule. A host it does not know must serve the files at plain HTTPS paths under the directory URL.

**References inside `system85.yaml`** can take three forms:

| Form | Example | Means |
|---|---|---|
| Path in the same package | `parts/tt-motor-case` | Relative to the package root. |
| Full URL | `https://example.org/system85/parts/wheel-hub/` | Any item anywhere. |
| GitHub shorthand | `github:League-Robotics/cad-cam-models/parts/gripper` | Expands to the GitHub URL on the default branch. |

A reference can pin a version with `@` and a tag or commit: `github:League-Robotics/cad-cam-models/parts/gripper@v1.2`. Without a pin it follows the default branch. Builds should pin the parts they use from other packages, so a build does not change under its builders.

## 3. Package layout

```
my-robots/
  system85.yaml            # package manifest (section 4)
  README.md                # for people browsing the repository
  AGENTS.md                # for agents: what this is, read reference/, use the skills
  .claude/skills/          # skills from the template (section 7)
  reference/               # copy of the standard this package was designed against
  lib/system85.scad        # shared geometry: grid, pin holes, tapered holes
  parts/
    nezha-brick-cage/      # an item (section 5)
    tt-motor-case/
  builds/
    nezha-gripper/
  bought/
    nezha-breakout-v2/
  .github/workflows/check.yml
```

The `parts/`, `builds/` and `bought/` folders are a convention, not a rule. The indexer finds items by looking for `system85.yaml` files under the package root. An item directory cannot contain another item.

A package that is a single item can put the item's files at the root. The root `system85.yaml` then carries both the package fields and the item fields.

## 4. The package manifest

`system85.yaml` at the package root:

```yaml
system85: 1                 # version of the standard the package follows
package:
  title: League robot parts
  summary: Parts, grippers and cages for micro:bit robots.
  licence: CC0-1.0          # SPDX id; the default for every item in the package
  authors:
    - name: The LEAGUE of Amazing Programmers
      url: https://jointheleague.org
  homepage: https://3d.busboom.org   # optional
  ignore: [archive/, scratch/]       # optional: folders the indexer skips
```

The `system85: 1` line is required, and is how the indexer knows the file is meant for it.

## 5. An item

```
parts/nezha-brick-cage/
  system85.yaml     # metadata (section 6)
  README.md         # page text, shown on system85.org and on GitHub
  DESIGN.md         # intent, constraints, prompts
  src/              # source models: .scad, .FCStd, .f3d, .step, or a link in system85.yaml
  stl/              # printable files, committed
  photos/           # printed and assembled, as evidence that it fits
```

A build also has `code/` (the robot's program) and `assembly/` (every piece as an STL already in position, for the robot drawing and 3D view).

**`README.md`** is the page. Use the same section headings as the site's part pages where they apply: *How it works*, *Printing*, *Putting it together*. Plain text, no front matter. It follows the site's writing rules, including generic names for generic hardware (friction pin, axle, pin hole, grid unit).

**`DESIGN.md`** is for the next designer, human or agent. It should let an agent regenerate the model if the files were lost:

- what the item is for and what it attaches to;
- the measurements it depends on and where they came from;
- the constraints (grid, clearances, print orientation, printer tolerance);
- the prompts used, in order, with what came back and what was changed;
- what was tried and did not work.

## 6. Item metadata

### Fields for every kind

```yaml
system85: 1
kind: part                  # part | assembly | build | bought
title: Nezha brick cage
summary: A cage around the Nezha breakout board, so it can be mounted any way up.
status: draft               # draft | proven  (build may also be planned)
kits: [nezha]               # site kit slugs; empty means any kit
licence: CC0-1.0            # optional; defaults to the package licence
authors: []                 # optional; defaults to the package authors
facts:
  - { label: Fits, value: ELECFREAKS Nezha Breakout Board V2, with its micro:bit }
  - { label: Size, value: 11 × 11 units, 6 high }
tags: [cage, mount]         # optional, free text
```

`status: proven` means it has been printed and shown to fit. Who may claim it is an open question (section 9).

### Parts and assemblies

```yaml
group: robots               # one of the site's groups
hardware:
  - { item: Friction pins, 2 units long, count: 11 }
uses:                       # bought parts it is designed around
  - bought/nezha-breakout-v2
source: src/brick_frame.scad   # or a URL, e.g. an Onshape document
pieces:
  - id: side_j
    label: J side
    note: Bottom rail, top rail and two corner posts
    stl: stl/side_j.stl
    model: { scad: src/brick_frame.scad, set: { part: "side_j" } }   # optional, for regenerating
    colour: "#3b82c4"
  - id: brick
    label: Nezha breakout board
    bought: bought/nezha-breakout-v2
prints:
  - { title: J side, set: Cage, stl: [stl/side_j.stl], count: 1 }
  - { title: All four pieces, set: One bed, stl: [stl/cage_bed.stl], note: 122 × 114 mm }
```

`pieces` are what the 3D view and the drawings show, in position. `prints` are the files a person downloads and puts on the printer, which are often laid flat or combined on one bed. A piece that is bought points at a bought item instead of an STL.

`model` records how the STL was made, so the package's own checks (and an agent) can remake it. The site does not use it.

### Builds

```yaml
kind: build
buy:
  - { item: ELECFREAKS Nezha brick and micro:bit, price: "$35", ref: bought/nezha-breakout-v2 }
  - { item: 9 g micro servo, price: "$3" }
print:
  - { item: "2 plates, 11 × 19 holes", ref: parts/plate-11x19, count: 2 }
  - { item: Gripper, ref: "github:League-Robotics/cad-cam-models/parts/gripper@v1.2" }
code: code/                 # or a URL
assembly: assembly/         # positioned STLs, one per piece
competitions: []            # optional, site competition slugs
techniques: []              # optional, site technique slugs
cost: "$95"                 # optional, total of buy
```

### Bought parts

```yaml
kind: bought
title: Nezha Breakout Board V2
maker: ELECFREAKS
where: https://www.elecfreaks.com/...
measured: true              # measured by hand, not taken from the maker's drawing
pieces:
  - { id: brick, label: Board with micro:bit, stl: stl/brick.stl, step: src/brick.step }
```

A bought part is a stand-in: accurate where things attach (holes, edges, connectors), simplified elsewhere. `DESIGN.md` says how it was measured. These are worth more than anything else in a package, because an agent cannot regenerate them.

### What the site adds

The site keeps some fields itself: page order, which items are featured, links between techniques and items, and the approved version of each item. A package does not set them.

## 7. The template repository

A contributor starts from a template repository. It holds:

- **`AGENTS.md`**: what System 85 is, where the rules are, the layout above, and which skill to use for which job. Linked from `CLAUDE.md` and other agents' instruction files.
- **`reference/`**: the standard (grid spacing, pin hole and axle hole sizes, tolerances, wall thickness), the techniques, and the field reference for `system85.yaml`, all as Markdown.
- **`lib/system85.scad`**: the shared geometry the standard describes.
- **A schema** (`reference/system85.schema.json`) for checking `system85.yaml`.
- **Skills:**

| Skill | Does |
|---|---|
| new-part | Asks what the part is for and what it attaches to, makes the item directory, writes `DESIGN.md` first, then the model. |
| new-build | Makes a build directory, finds existing parts and bought parts to use, writes the buy and print lists. |
| measure-bought-part | Walks a person through measuring a component and models the stand-in. |
| describe | Fills in `system85.yaml` and `README.md` from the model and `DESIGN.md`. |
| render | Exports STL files from the source models and checks they are current. |
| check | Validates every `system85.yaml` against the schema, checks references resolve, checks files exist, and checks pin holes sit on the grid. |
| publish | Adds the `system85` topic, tags a release, and tells the person how listing works. |

- **`.github/workflows/check.yml`**: runs `render` and `check` on each push and fails if the committed STLs differ from what the sources produce.

**How the template is kept up to date** is open (section 9): files copied from a template go stale when the standard changes.

## 8. How the site uses a package

1. **Discovery.** The site finds packages by the `system85` topic on GitHub, and by a list of submitted URLs for other hosts.
2. **Reading.** The indexer fetches the root `system85.yaml`, then finds every item's `system85.yaml`. It reads YAML, Markdown, images and STL files. **It never runs code from a package**, including OpenSCAD files.
3. **Checking.** Each item is validated against the same schema the template ships. Failures are reported to the reviewer, not published.
4. **Review.** A person approves each new item, and each change to an approved item, before it appears. The site records the commit it approved and serves that version until the next approval.
5. **Building pages.** The site maps the item's metadata to its content collections, uses `README.md` as the page body, and makes drawings and the 3D view from the STL files in `pieces`.
6. **Linking.** Downloads link to the package's own files. The site holds only what it generates (drawings, meshes, previews).

The current catalog in `League-Robotics/cad-cam-models` is the first package to convert. `scripts/draw-parts.py` already reads a `model` block from that repository's website front matter; it will read `pieces` from `system85.yaml` instead.

## 9. Open questions

- Is the contributor's `status: proven` enough, or are photos in `photos/` required?
- Can a package propose a new kit or group, or only use the site's?
- Template updates: a GitHub template copied once, or a skill or command that also updates `reference/`, `lib/` and the skills when the standard changes?
- Should the `README.md` body be published as written, after review, or is the page text always written by the site?
- Hosts beyond GitHub: how are non-GitHub packages submitted, and which hosts does the indexer support at first?
- Is `system85: 1` the right version scheme for the standard?
- STEP files alongside STL for parts, or only for bought parts?
