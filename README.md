# system85.org

The System 85 website, built with [Astro](https://astro.build).

## Development

```bash
npm install
npm run dev       # dev server on http://localhost:4321
npm run build     # type check, then build to dist/
npm start         # run the built site
```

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

This needs a Docker context named `swarm1`. Images are tagged with the commit
date and hash. To go back to the previous version:

```bash
docker --context swarm1 service rollback system85_web
```

### Switching to HTTPS

The site is served over plain HTTP until public DNS is ready, because Caddy
cannot get a certificate before then. Once `system85.org` and `www.system85.org`
resolve publicly to 134.199.185.97, change the `SITE_SCHEME` defaults in
[docker-stack.yml](docker-stack.yml) from `http` to `https`, commit, and deploy.

## Configuration

Environment variables are managed with dotconfig; see
[config/AGENTS.md](config/AGENTS.md). The site does not use any yet, and the
container is not passed any: add them under `environment` in
[docker-stack.yml](docker-stack.yml) when it does.
