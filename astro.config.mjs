// @ts-check
import { defineConfig } from 'astro/config';

import node from '@astrojs/node';
import sitemap from '@astrojs/sitemap';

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
  },
  security: {
    // Hosts trusted from the proxy's forwarded headers, so Astro.url is right
    // in on-demand routes.
    allowedDomains: [{ hostname: 'system488.org' }],
  },
});
