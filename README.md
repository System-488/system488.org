# system488.org

The System 488 website, built with [Astro](https://astro.build). The project was called
System 85 until December 2026. The site still runs at system85.org, and the server names
below keep the old name, until the new domain is set up.

## Development

```bash
npm install
npm run dev       # dev server on http://localhost:4321
npm run build     # type check, then build to dist/
npm start         # run the built site
```

## Content

Kits, builds, parts and techniques are Markdown files in [src/content/](src/content/);
[src/content.config.ts](src/content.config.ts) lists their fields. Text in a dashed
box (`<Tbd>`) is still to be written or decided.

The drawings (edges as SVG, the pieces in colour as WebP) are generated from the 3D models in
[cad-cam-models](https://github.com/League-Robotics/cad-cam-models), and committed.
The same script writes the models for the 3D view on each part page to
[src/models/](src/models/). [src/scripts/viewer.ts](src/scripts/viewer.ts) draws them;
the drawing shows until the view loads, or if the browser can't run it.
To redraw them (needs `uv` and OpenSCAD):

```bash
scripts/draw-parts.py ~/src/cad-cam-models             # all of them
scripts/draw-parts.py ~/src/cad-cam-models tilt-table  # one part
```

To add a part, add its name to `PARTS` in that script too.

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

Production is the `system85` stack on the League Docker Swarm, behind the Caddy
docker proxy. Commit your changes, then:

```bash
npm run docker:local    # optional: try the production image on http://localhost:8085
npm run deploy          # build on swarm1 and update the stack
```

This needs a Docker context named `swarm1`. Only committed files are built. Images are tagged with the commit
date and hash. To go back to the previous version:

```bash
docker --context swarm1 service rollback system85_web
```

DNS for `system85.org` and `www.system85.org` points to 134.199.185.97. Caddy gets
and renews the certificates, and redirects `http` and `www` to https://system85.org.

## Configuration

Environment variables are managed with dotconfig; see
[config/AGENTS.md](config/AGENTS.md). The site does not use any yet, and the
container is not passed any: add them under `environment` in
[docker-stack.yml](docker-stack.yml) when it does.
