// news-image-20261129 entry (Node 22, standard library only).
// The entry image is the entry.png beside this file: a one-page newspaper
// front page summing up Sunday 29 November 2026, drawn by generate.py
// (PIL, DejaVu fonts, verified news facts only) and committed here.
// This program copies it to /output/entry.png. It reads nothing else,
// writes nothing else, and is deterministic: every run writes the same bytes.
//
// Local test: mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts

import { copyFileSync, mkdirSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const here = dirname(fileURLToPath(import.meta.url));
const outDir = process.env.MAKEFUN_OUTPUT_DIR ?? "/output";
mkdirSync(outDir, { recursive: true });
copyFileSync(join(here, "entry.png"), join(outDir, "entry.png"));
