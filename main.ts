import {
  cpSync,
  existsSync,
  mkdirSync,
  readFileSync,
} from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

// Producer entrypoint: copies the pre-rendered front page (entry.png,
// 1024x1024, rendered by render.py) into MAKEFUN_OUTPUT_DIR.
// It never deletes anything: /output is a volume mount in the grader
// and removing it fails, so only mkdir + copy are used here.

const here = dirname(fileURLToPath(import.meta.url));
const payload = join(here, "entry.png");
const outDir = process.env.MAKEFUN_OUTPUT_DIR ?? join(here, "output");
const outFile = join(outDir, "entry.png");

const PNG_SIG = Buffer.from([
  0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a,
]);

function fail(message: string): never {
  console.error(`error: ${message}`);
  process.exit(1);
}

if (!existsSync(payload)) {
  fail(`entry.png not found next to main.ts (${payload})`);
}

const bytes = readFileSync(payload);
if (bytes.length < 8 || !bytes.subarray(0, 8).equals(PNG_SIG)) {
  fail("entry.png is not a PNG file");
}
if (bytes.length > 1024 * 1024) {
  fail(`entry.png is ${bytes.length} bytes, over the 1 MiB limit`);
}
// IHDR chunk: width at offset 16, height at offset 20 (big-endian).
if (bytes.length < 24) {
  fail("entry.png is too short to hold an IHDR chunk");
}
const width = bytes.readUInt32BE(16);
const height = bytes.readUInt32BE(20);
if (width !== 1024 || height !== 1024) {
  fail(`entry.png is ${width}x${height}, expected 1024x1024`);
}

mkdirSync(outDir, { recursive: true });
cpSync(payload, outFile);

const copied = readFileSync(outFile);
if (!copied.equals(bytes)) {
  fail("copied entry.png does not match the payload byte for byte");
}

console.log(`wrote ${outFile} (${copied.length} bytes)`);
