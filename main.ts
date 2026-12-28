'use strict';

const { readFileSync, writeFileSync, readdirSync, mkdirSync } = require('node:fs');
const path = require('node:path');

function run() {
  const inputDir = process.env.MAKEFUN_INPUT_DIR || '/input';
  const outputDir = process.env.MAKEFUN_OUTPUT_DIR || '/output';
  const files = readdirSync(inputDir);
  let name = '';
  for (let i = 0; i < files.length; i++) {
    if (files[i].endsWith('.in')) {
      name = files[i];
      break;
    }
  }

  const buf = readFileSync(path.join(inputDir, name));
  const n = buf.length;

  // One open-addressing table: each uint32 slot holds an 11-bit hash tag
  // in the high bits and (unique line id + 1) in the low 21 bits. Zero means empty.
  // No separate slot array is needed. Sizing the table at 2^20 slots covers the
  // sealed pack's maximum of 910,000 lines per file (verified faster than 2^21,
  // which adds zero-fill and cache-footprint cost without reducing run time).
  const cap = 1 << 20;
  const mask = cap - 1;
  const tagMask = 0xffe00000;
  const slots = new Uint32Array(cap);

  // Kept line spans [start, length] in discovery order (last occurrence, back to front).
  // Since every non-empty line plus its LF takes at least 2 bytes, uCount * 2 <= n always.
  const meta = new Uint32Array(n);
  let uCount = 0;
  let pos = n - 1;

  while (pos > 0) {
    // Walk backward to the preceding LF while accumulating a rotate-xor hash.
    // This fuses boundary finding and hashing into a single pass over the bytes.
    let i = pos - 1;
    let h = 0x9e3779b1 | 0;
    while (i >= 0 && buf[i] !== 10) {
      h = ((h << 7) | (h >>> 25)) ^ buf[i];
      i--;
    }

    const start = i + 1;
    const len = pos - start;
    h ^= len;
    h ^= h >>> 16;
    h = Math.imul(h, 0x85ebca6b);
    h ^= h >>> 15;
    h = h >>> 0;

    const tag = h & tagMask;
    let p = h & mask;
    while (true) {
      const entry = slots[p];
      if (entry === 0) {
        slots[p] = tag | (uCount + 1);
        const m = uCount * 2;
        meta[m] = start;
        meta[m + 1] = len;
        uCount++;
        break;
      }
      if ((entry & tagMask) === tag) {
        const m = ((entry & 0x1fffff) - 1) * 2;
        if (meta[m + 1] === len) {
          // Hashes only locate candidates; every match is confirmed on all bytes.
          const os = meta[m];
          let k = 0;
          while (k < len && buf[start + k] === buf[os + k]) k++;
          if (k === len) break;
        }
      }
      p = (p + 1) & mask;
    }
    pos = i;
  }

  // Output length never exceeds input length, so write into a single fresh buffer
  // from its tail backwards: id 0 (latest last occurrence) goes at the very end.
  const out = Buffer.allocUnsafe(n);
  let wp = n;
  for (let id = 0; id < uCount; id++) {
    const m = id * 2;
    const s = meta[m];
    const l = meta[m + 1];
    wp -= l + 1;
    if (l <= 64) {
      // s + l is the line's LF, so l + 1 bytes include the exact line ending.
      for (let j = 0; j <= l; j++) out[wp + j] = buf[s + j];
    } else {
      buf.copy(out, wp, s, s + l + 1);
    }
  }

  mkdirSync(outputDir, { recursive: true });
  writeFileSync(path.join(outputDir, name.slice(0, -3) + '.out'), out.subarray(wp));
}

run();
