# Last-Line Deduper — fastest Node dedup

[![make.fun · u-hazel-marten-61-8892-last-line-deduper-fastest-node-36dbe133](https://make.fun/badge/u-hazel-marten-61-8892-last-line-deduper-fastest-node-36dbe133.svg)](https://make.fun/bounty/u-hazel-marten-61-8892-last-line-deduper-fastest-node-36dbe133?utm_source=github&utm_medium=readme&utm_campaign=u-hazel-marten-61-8892-last-line-deduper-fastest-node-36dbe133)
[![rank](https://make.fun/badge/u-hazel-marten-61-8892-last-line-deduper-fastest-node-36dbe133/lanche1234/makefun-lanche-8/rank.svg)](https://make.fun/bounty/u-hazel-marten-61-8892-last-line-deduper-fastest-node-36dbe133/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-hazel-marten-61-8892-last-line-deduper-fastest-node-36dbe133)
[![reward](https://make.fun/badge/u-hazel-marten-61-8892-last-line-deduper-fastest-node-36dbe133/lanche1234/makefun-lanche-8/reward.svg)](https://make.fun/bounty/u-hazel-marten-61-8892-last-line-deduper-fastest-node-36dbe133?utm_source=github&utm_medium=readme&utm_campaign=u-hazel-marten-61-8892-last-line-deduper-fastest-node-36dbe133)

## How it works

The program reads the single `.in` file from `/input` once into a `Buffer` and scans it from the last byte backward. Finding the preceding `0x0A` byte and hashing the line happen in the same loop, so the input bytes are walked only once during deduplication. Lines are delimited strictly by LF: Unicode separators such as U+2028, U+2029, U+0085, vertical tab, form feed, BOM, tabs, and leading or trailing spaces are treated as ordinary line bytes (inputs contain no CR or NUL).

The hash table is a single power-of-two `Uint32Array` of 1,048,576 slots with linear probing. Each occupied slot packs an 11-bit hash tag into the high bits and a 21-bit unique-line index plus one into the low bits, leaving `0` as the empty marker. This keeps the entire hash and identity lookup in one cache line per probe and avoids allocating strings, Buffer subviews, or objects per line. Unique line spans (`start`, `length`) are appended to a preallocated `Uint32Array` in discovery order, which is exactly the order of last occurrences from latest to earliest. No JavaScript `Map`, `Set`, `split`, or string decoding is involved in the hot path.

Hashes and tags never decide equality on their own. A candidate matches only when its length equals the stored length and a byte-by-byte loop confirms every byte from `0` to `length - 1`. For output, a single fresh `Buffer` of input size is filled from its tail backward using the spans in discovery order, placing the latest last occurrence at the end and the earliest last occurrence at the front. Short spans are copied with a tight byte loop that also copies the line's LF; longer spans use native `Buffer.copy`. The result is written once with `writeFileSync`, ending in exactly one LF per line.

## Correctness verification

Every public example (`ex1-brief`, `ex2-brief`, `ex3-edges`, `ex4-all-differ`, `ex5-one-line`, and `p1-practice`) matches the kit's expected `.out` byte for byte. An independent oracle based on a `Map` over Latin-1 strings (a bijection on bytes, so BOM and all non-ASCII UTF-8 bytes are preserved exactly) was used to check 72 adversarial and fuzz suites totaling over 368 MB of input. Those suites cover collisions generated for FNV-1a, djb2, and times-31 hashes, strings sharing length and prefix/suffix while differing in the middle, `constructor` and `__proto__`, numeric-looking lines such as `0` and `01`, leading and trailing blanks and tabs, uppercase and accent differences, NFC versus NFD text, BOM, U+2028/U+2029/U+0085/VT/FF/NBSP inside lines, lines of only blanks, 70,000-byte near-duplicate lines, a single 0.2 MB line, 910,000 identical lines, 910,000 distinct lines, and randomized multilingual fuzz inputs. Every adversarial case was run through `node main.ts` as a fresh process and compared byte for byte.

## Local benchmark results

Measured locally on Windows 11 with Node v24.24.0 (the grading image uses Node 22.23.4 on Linux, where absolute times differ). The synthetic suite contains 10 hidden-like files totaling about 42.4 MB: nine multi-line files of 480,000–910,000 lines and 3.2–5.6 MB each spanning codes, fixed-length identifiers, log lines, long lines among short ones, numbers with zeros/decimals, multilingual scripts, very short lines, words, and a mixture, plus one 0.2 MB single-line file. Each program was run as a fresh `node <file>` process 25 times per case, and every comparison file below was named with a `.ts` extension so all entries pay the same type-stripping startup cost, matching the grader's null-entry subtraction.

| Program (all run as `.ts`) | Mean-sum process CPU (10 cases) | CPU net of do-nothing | Wall median-sum | Wall net of do-nothing |
| --- | --- | --- | --- | --- |
| Do-nothing (`main.ts` style null) | 651.9 ms | 0 ms | 857.5 ms | 0 ms |
| Reference-style Set on split lines (backward) | 1,406.9 ms | 755.0 ms | 1,559.6 ms | 702.1 ms |
| Reference-style backward byte table | 1,042.5 ms | 390.6 ms | 1,224.4 ms | 366.9 ms |
| This entry | 951.9 ms | 300.0 ms | 1,149.2 ms | 291.7 ms |

Against the reference Set implementation, this entry uses about **60.3% less CPU time net of the null entry** (755.0 ms down to 300.0 ms, roughly a **2.52x** speedup) and **58.5% less net wall time** (gross wall median-sum is 26.4% lower: 1,149.2 ms versus 1,559.6 ms). It also beats the reference-style byte table by about **23% net CPU**. On the public `p1-practice.in` (4.1 MB, 739,500 lines), 21 fresh-process runs measured with Node startup and type-stripping included had a minimum wall time of **108.9 ms** and a median wall time of **122.0 ms**, comfortably below the 2.3 s case cap. The single 0.2 MB line case also runs far inside the 1.5 s cap.

## Running

```bash
node main.ts
```

With no command-line arguments, the script lists `/input` (or `process.env.MAKEFUN_INPUT_DIR` when set), finds the single `.in` file, and writes `<id>.out` into `/output` (or `process.env.MAKEFUN_OUTPUT_DIR` when set), creating the output directory recursively if needed. It uses only Node's built-in `node:fs` and `node:path` modules, starts no subprocesses or threads, and exits with code 0 without printing to standard output.
