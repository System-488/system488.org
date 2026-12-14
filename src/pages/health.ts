import type { APIRoute } from 'astro';

// Rendered on request: the container health check uses this to confirm that
// the Node server is running, not just that static files exist.
export const prerender = false;

export const GET: APIRoute = () =>
  new Response('OK\n', {
    headers: { 'Content-Type': 'text/plain', 'Cache-Control': 'no-store' },
  });
