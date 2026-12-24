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
| [scripts/s488](scripts/s488) | Runs [s488util](https://github.com/System-488/s488util), which clones the repositories into `.repos/`, checks them, draws them and imports them |
| [public/tools/](public/tools/) | `check.py` and `render.py`, which run s488util's `check` and `render` from an address on the site |
| [src/placeholders/](src/placeholders/) | The pages for kits that nobody has a repository for yet: XRP and SPIKE Prime |

The import writes `src/generated/` and `public/items/`. Git ignores both, so change the
repository a page comes from, never the generated files. Drawings are kept in
`.repos/.cache/`, and only the items whose models changed are drawn again.

To work on a repository and see it on the site, set its `local` folder in `repos.yaml`
and run `npm run dev`. Run `scripts/s488 site import --working` again after each change.

Contributors check their own repository with the same tool the import uses:

```bash
uvx --from git+https://github.com/System-488/s488util s488 check
```

All the Python the site uses is in s488util, and so is the 3D view. To try a change to
them here, set `S488UTIL` to your copy: `S488UTIL=../s488util npm run dev`. To move to a
new version, change `VERSION` in [scripts/s488](scripts/s488). The package format is in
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
warns if any repository is private, because visitors can't open the links to its files. Only committed files and the import are built. Images are tagged with the commit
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
