#!/usr/bin/env node
/**
 * Render one queue JSON item with Remotion.
 * Usage: node scripts/render_remotion_short.mjs queue/item.json
 * Output: short.mp4 in cwd
 */
import { readFileSync, mkdirSync, copyFileSync, existsSync } from "fs";
import { resolve, dirname } from "path";
import { fileURLToPath } from "url";
import { execSync } from "child_process";

const __dirname = dirname(fileURLToPath(import.meta.url));
const root = resolve(__dirname, "..");

const queuePath = process.argv[2];
if (!queuePath) {
  console.error("usage: node scripts/render_remotion_short.mjs <queue.json>");
  process.exit(2);
}

const data = JSON.parse(readFileSync(resolve(queuePath), "utf8"));
const props = {
  title: String(data.title || "Positioning note"),
  layer: String(data.layer || "MLOps stack"),
  lines: Array.isArray(data.lines) ? data.lines.map(String) : [String(data.title || "")],
  handle: String(data.handle || "c_kapsalis_tech"),
};

mkdirSync(resolve(root, "out"), { recursive: true });
const propsPath = resolve(root, "out", "props.json");
const outMp4 = resolve(root, "out", "short.mp4");

import { writeFileSync } from "fs";
writeFileSync(propsPath, JSON.stringify(props, null, 2));

console.log("Props:", props);
console.log("Rendering with Remotion...");

execSync(
  `npx remotion render src/index.ts PositioningShort "${outMp4}" --props="${propsPath}"`,
  { cwd: root, stdio: "inherit", env: process.env }
);

// GitHub Action expects short.mp4 in cwd of the job (usually repo root after checkout)
const cwdOut = resolve(process.cwd(), "short.mp4");
if (existsSync(outMp4)) {
  copyFileSync(outMp4, cwdOut);
  console.log("Wrote", cwdOut);
} else {
  console.error("Remotion did not produce", outMp4);
  process.exit(1);
}
