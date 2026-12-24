// @ts-check
import { existsSync, readFileSync } from 'node:fs';
import { defineConfig } from 'astro/config';

import node from '@astrojs/node';
import sitemap from '@astrojs/sitemap';

// Written by scripts/repos.py, from catalog.yaml.
const generated = new URL('./src/generated/site.json', import.meta.url);
if (!existsSync(generated)) throw new Error('Nothing imported yet: run npm run import');
const { redirects } = JSON.parse(readFileSync(generated, 'utf8'));

// https://astro.build/config
export default defineConfig({
  site: 'https://system488.org',
  // Every page is prerendered to static HTML unless it opts out with
  // `export const prerender = false`; those routes are rendered on request by
  // the Node server, which also serves the static files. To make on-demand
  // rendering the default instead, change this to 'server'.
  output: 'static',
  adapter: node({ mode: 'standalone' }),
  integrations: [sitemap()],
  // Design notes became techniques.
  redirects: {
    '/notes': '/techniques',
    '/notes/[id]': '/techniques/[id]',
    ...redirects,
  },
  security: {
    // Hosts trusted from the proxy's forwarded headers, so Astro.url is right
    // in on-demand routes.
    allowedDomains: [{ hostname: 'system488.org' }],
  },
});
