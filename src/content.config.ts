import { defineCollection, reference } from 'astro:content';
import { glob } from 'astro/loaders';
import { z } from 'astro/zod';

const parts = defineCollection({
  loader: glob({ pattern: '*.md', base: './src/content/parts' }),
  schema: z.object({
    title: z.string(),
    summary: z.string(),
    // A part is one thing you print, even if it prints in pieces that are glued
    // or pinned together. An assembly combines pieces you could also use on their
    // own, such as the gripper's frames, arms and jaws.
    kind: z.enum(['part', 'assembly']).default('part'),
    // the kits it is made for; none means it fits any of them
    kits: z.array(reference('kits')).default([]),
    group: z.enum(['grippers', 'robots', 'frames', 'cameras']),
    order: z.number(),
    // draft: not yet printed and shown to fit
    status: z.enum(['draft', 'proven']),
    facts: z.array(z.object({ label: z.string(), value: z.string() })),
    hardware: z.array(z.string()),
    source: z.url(),
    // ids match the pieces in src/drawings/index.json
    pieces: z.array(
      z.object({ id: z.string(), label: z.string(), note: z.string().optional(), bought: z.boolean().default(false) }),
    ),
    prints: z.array(z.object({ title: z.string(), set: z.string().optional(), note: z.string().optional() })),
  }),
});

const builds = defineCollection({
  loader: glob({ pattern: '*.md', base: './src/content/builds' }),
  schema: z.object({
    title: z.string(),
    summary: z.string(),
    order: z.number(),
    status: z.enum(['planned', 'draft', 'proven']),
    kits: z.array(reference('kits')),
    drawing: z.string().optional(),
    buy: z.array(z.object({ item: z.string(), price: z.string().optional() })),
    print: z.array(z.object({ item: z.string(), part: reference('parts').optional() })),
    techniques: z.array(reference('techniques')).default([]),
  }),
});

// How and why we do things, for reference: kept up to date, not dated posts.
const techniques = defineCollection({
  loader: glob({ pattern: '*.md', base: './src/content/techniques' }),
  schema: z.object({
    title: z.string(),
    summary: z.string(),
    order: z.number(),
    // the pages it applies to; each of them links back
    parts: z.array(reference('parts')).default([]),
    builds: z.array(reference('builds')).default([]),
    kits: z.array(reference('kits')).default([]),
  }),
});

// The hardware people start from. Each kit's page is the site seen from that kit.
const kits = defineCollection({
  loader: glob({ pattern: '*.md', base: './src/content/kits' }),
  schema: z.object({
    title: z.string(),
    summary: z.string(),
    order: z.number(),
    // started: there is a build for it; planned: only notes so far
    status: z.enum(['started', 'planned']),
    drawing: z.string().optional(),
    facts: z.array(z.object({ label: z.string(), value: z.string() })),
    // the build to make first
    start: reference('builds').optional(),
  }),
});

export const collections = { parts, builds, techniques, kits };
