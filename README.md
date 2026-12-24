# system488.org

The System 488 website, built with [Astro](https://astro.build). The project was called
System 85, at system85.org, until December 2026.

## Development

```bash
npm install
npm run dev       # import your `local` copies as they are now, then a dev server on http://localhost:4321
npm run build     # import the locked versions from GitHub, type check, then build to dist/
npm start         # run the built site
npm run update    # move to the newest version of every repository, and import
```

Importing needs `uv` and `git`.

## Content

The kits, builds, parts and techniques are not in this repository. They are imported
from the repositories listed in [repos.yaml](repos.yaml):

| File | What |
|---|---|
| [repos.yaml](repos.yaml) | Which repositories the site is built from |
| `repos.lock.yaml` | The version of each one. `npm run update` moves them; commit the change to approve it |
| [catalog.yaml](catalog.yaml) | How the site lays out what it imports: page order, the front page's drawings, redirects |
| [scripts/repos.py](scripts/repos.py) | Clones the repositories into `.repos/`, checks them and imports them |
| [scripts/drawings.py](scripts/drawings.py) | Draws each item from its STL files: SVG edges, WebP colour, and the mesh for the 3D view |
| [public/tools/check.py](public/tools/check.py) | Says whether a repository can be imported, and what the site would take from it |
| [public/tools/render.py](public/tools/render.py) | Makes an item's STL files again from its OpenSCAD sources |
| [src/placeholders/](src/placeholders/) | The pages for kits that nobody has a repository for yet: XRP and SPIKE Prime |

The import writes `src/generated/` and `public/items/`. Git ignores both, so change the
repository a page comes from, never the generated files. Drawings are kept in
`.repos/.cache/`, and only the items whose models changed are drawn again.

To work on a repository and see it on the site, set its `local` folder in `repos.yaml`
and run `npm run dev`. Run `scripts/repos.py import --working` again after each change.

Contributors check their own repository with the same tool the import uses:

```bash
uv run https://system488.org/tools/check.py
```

[scripts/test_check.py](scripts/test_check.py) tests it. The package format is in
[system488-spec](https://github.com/System-488/system488-spec/blob/main/packages/package-format.md);
[src/content.config.ts](src/content.config.ts) lists the fields of the imported pages.
Text in a dashed box (`<Tbd>`) is still to be written or decided.

## Static and dynamic pages

Pages are prerendered to static HTML by default. To render a page or endpoint on
each request instead, add this to it:

```js
export const prerender = false;
```

[src/pages/health.ts](src/pages/health.ts) is an example. Nothing else changes: the
same Node server serves both kinds. To make on-demand rendering the default,
set `output: 'server'` in [astro.config.mjs](astro.config.mjs).

## Deployment

Production is the `system488` stack on the League Docker Swarm, behind the Caddy
docker proxy. Commit your changes, then:

```bash
npm run docker:local    # optional: try the production image on http://localhost:8085
npm run deploy          # build on swarm1 and update the stack
```

This needs a Docker context named `swarm1`. It imports the versions in `repos.lock.yaml` first, and
stops if any repository is private, because visitors could not open the links to its files. Only committed files and the import are built. Images are tagged with the commit
date and hash. To go back to the previous version:

```bash
docker --context swarm1 service rollback system488_web
```

DNS for `system488.org` and `www.system488.org` points to 134.199.185.97. Caddy gets
and renews the certificates, and redirects `http` and `www` to https://system488.org.

## Configuration

Environment variables are managed with dotconfig; see
[config/AGENTS.md](config/AGENTS.md). The site does not use any yet, and the
container is not passed any: add them under `environment` in
[docker-stack.yml](docker-stack.yml) when it does.
