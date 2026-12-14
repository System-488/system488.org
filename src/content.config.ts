import { defineCollection, reference } from 'astro:content';
import { glob } from 'astro/loaders';
import { z } from 'astro/zod';

const parts = defineCollection({
  loader: glob({ pattern: '*.md', base: './src/content/parts' }),
  schema: z.object({
    title: z.string(),
    summary: z.string(),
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
    drawing: z.string().optional(),
    buy: z.array(z.object({ item: z.string(), price: z.string().optional() })),
    print: z.array(z.object({ item: z.string(), part: reference('parts').optional() })),
    notes: z.array(reference('notes')).default([]),
  }),
});

const notes = defineCollection({
  loader: glob({ pattern: '*.md', base: './src/content/notes' }),
  schema: z.object({
    title: z.string(),
    problem: z.string(),
    order: z.number(),
    parts: z.array(reference('parts')),
  }),
});

export const collections = { parts, builds, notes };
