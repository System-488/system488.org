import { getCollection } from 'astro:content';
import type { APIRoute } from 'astro';

export const GET: APIRoute = async ({ site }) => {
  const url = (path: string) => new URL(path, site).href;
  const line = (kind: string) => (e: { id: string; data: { title: string; summary: string; status?: string; kind?: string } }) =>
    `- [${e.data.title}](${url(`/${kind}/${e.id}/`)})${e.data.status ? ` (${[e.data.kind === 'assembly' && 'assembly', e.data.status].filter(Boolean).join(', ')})` : ''}: ${e.data.summary}`;
  const kits = (await getCollection('kits')).sort((a, b) => a.data.order - b.data.order).map(line('kits'));
  const parts = (await getCollection('parts')).map(line('parts'));
  const builds = (await getCollection('builds')).map(line('builds'));
  const techniques = (await getCollection('techniques')).map(line('techniques'));
  return new Response(`# System 488

> An open standard for 3D-printed robot parts and competition robots. Parts have pin holes 4.8 mm across (drawn at 4.95 mm for 3D printing) on an 8 mm grid and join with friction pins.

## Rules (draft)

- Hole centres are on an 8 mm grid, in all three directions.
- Pin hole: nominally 4.8 mm; draw it at 4.95 mm for 3D printing. At each face it widens to 6.4 mm for a depth of 0.89 mm.
- On the face that prints against the bed, join the two diameters with a cone 1 mm tall, so it prints without support.
- Outside faces sit 0.2 mm inside the grid. One unit is 7.6 mm thick; n units are 8n - 0.4 mm.
- Axle hole: a cross with arms 2.02 mm wide, inside a 4.95 mm circle.
- Connect with friction pins and cross axles (LEGO Technic sizes), or M3 screws.
- State which face prints down and whether supports are needed.
- Do not guess the size of bought components. Ask for measurements.

## Index

- [All kits, builds, parts and techniques, as JSON](${url('/parts.json')})
- [The standard, with drawings](${url('/standard/')})
- [How to make and package a part](${url('/make/')})

## Words

- Kit: the hardware a robot starts from (controller, motors, software).
- Build: a whole robot.
- Part: one thing you print, even if it prints in pieces that are glued or pinned together.
- Assembly: pieces you could also use on their own, combined.
- Technique: how and why something is designed or made a certain way.

## Kits

${kits.join('\n')}

## Builds

${builds.join('\n')}

## Parts and assemblies

${parts.join('\n')}

## Techniques

${techniques.join('\n')}
`, { headers: { 'Content-Type': 'text/plain; charset=utf-8' } });
};
