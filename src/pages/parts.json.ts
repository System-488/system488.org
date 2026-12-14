import { getCollection } from 'astro:content';
import type { APIRoute } from 'astro';
import index from '../drawings/index.json';

const sizes = index as unknown as Record<string, { size: number[] }>;

export const GET: APIRoute = async ({ site }) => {
  const url = (path: string) => new URL(path, site).href;
  const parts = (await getCollection('parts')).map(({ id, data }) => ({
    id, title: data.title, summary: data.summary, group: data.group, status: data.status,
    size_mm: sizes[id].size, needs: data.hardware, url: url(`/parts/${id}/`), source: data.source,
  }));
  const builds = (await getCollection('builds')).map(({ id, data }) => ({
    id, title: data.title, summary: data.summary, status: data.status,
    buy: data.buy.map((b) => b.item), print: data.print.map((p) => p.item), url: url(`/builds/${id}/`),
  }));
  return Response.json({ grid_mm: 8, hole_mm: 4.95, parts, builds });
};
