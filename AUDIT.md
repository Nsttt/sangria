# Audit of the fast paths

An audit on 24 December 2026 by an AI agent (Claude) that had not written the code, most of which other agents wrote. It answers three questions about every shortcut: what it
checks before it is taken, why the result is then right (or how wrong it can be), and how we tried to break it.

`SANGRIA_PLAIN=1` turns off the reading of huge contents in parallel (flood, scan, speck, stamp, reel). Nothing turns off the others;
they were compared with the page drawn 4 or 8 times bigger and averaged, and with MuPDF and PDFium.

## Does it recognise the arena's files?

No. No shortcut looks at names, producers, seeds, object numbers, file sizes or hashes. The number constants of `generar.py`,
`corrientes.py`, `conforme.py` and `hostil.py` were searched for in the sources; what they share are powers of two, limits of the
formats and round numbers. Two tests mention the arena in a comment or a function name (`pkg/jit/calc_tests.blood`,
`pkg/rast/bench_tests.blood`); no code that ships does, but for the first line of the adapter.

A reviewer should still know this:

- Some shortcuts test a general property that ordinary documents seldom have: sixteen or more nested clips each followed by a fill of
  everything (chain), page trees thousands of levels deep (spine), calculator functions with hundreds of equal rounds (calc_loop),
  three or more nested blending groups (fine). They exist because of the arena. They are right for any file that has the property.
- `DENSE` (scan_paths) is 0.25. The abyss needs it: it works at 0.18, and at 0.13 the page falls back to the general path and
  takes 17 to 34 s instead of 0.3. The value is a limit on error, not a sign of the file, but it is the one closest to a monster.
- `DUST` (cell) is 0.3 pixels. The nested cells of babel are 1 and 0.1 pixels wide, on either side of it.
- Size thresholds (3 MB, 1.5 MB, 256 KB of content, 4 million samples) choose a way of working. One of them changes the picture too:
  see "Known gaps".

## Shortcuts that give the same result as the long way

| Where | What it tests | Why it is right | How it was attacked |
|---|---|---|---|
| tape, reel | A chunk of content read from a guessed place counts only if the chunk before ends on that same byte | The tokenizer has no other state there. If a guess fails, that chunk (tape) or everything (reel) is read again | Random contents with chunks of 64 to 300 bytes and streams cut anywhere |
| march | Three figures in a row at the same whole step; each next one is compared as text with the one before, digit by digit | What passes spells the numbers the tokenizer would have read | Steps back, across zero, carries, `.0`, `.5`, signs, zeros in front, another operator in the middle |
| peel | `path W n color rectangle f`, device colors; the rectangle has to cover all that shows | It keeps every outline and color, only folded | Rectangles that do not cover, that are no rectangles, `B`, `f*`, other color operators, turned pages |
| ring | Bernstein bounds of the squared distance to the center; for stars, every side turns the same way, once | The disc is off by 0.01 pixels at most; a star's sides say alone which side is inside | Ellipses, spirals, circles walked twice or backwards, pentagrams, both rules |
| scan, flood | Each stretch supposes a graphics state; when joined, every field it used without setting is compared with the real one | "Over" is associative, so films laid in order are the same as painting one by one | See "What was run" |
| calc (graph, kernel, jit) | Domain of the function; bounds of every integer | Same bits as the direct interpreter | 18,300 random programs on the final code, each interpreted and in native code, with the memory past the end of the buffer checked |
| calc_loop, calc_rounds | The state of a lane comes back bit for bit to an earlier one | Each round depends on the state only, so the rest repeats. Counters are left out only if nothing else reads them and they stay whole and under 2^52 | The same programs |
| calc_narrow | Moduli 3 to 16384 and masks, with a proven bound on every 16-bit lane | Anything that does not fit goes to doubles | Random moduli and domains with negatives and numbers past 16 bits |
| spine | A node counts only if the cross-reference table gives that place for its number, and a step only if the last kid is the node noted under what is left of `/Count` | Any other shape goes on the general way | Counts that lie (one, many, 2,000,000,000), swapped nodes, cycles, repeated kids, inherited boxes: the same pages as the unpacked file |
| codec, parallel Flate | A block found in the middle counts only if the one before ends there | The result is the stream's | 87 streams against zlib in ten encodings, cut and with flipped bits |

## Shortcuts that approximate, and by how much

Levels are out of 255 and assume black on white.

| Where | What it tests | Error |
|---|---|---|
| shave (chains) | Follows peel and ring | Exact across, 4 lines per pixel down. Up to 44 levels in single pixels at a border (85 in one pixel of a pentagram), mean 0.0 to 0.8, 1.8 for a hundred nested rectangles; MuPDF is no closer to its own 4x |
| dots, stamp | Round pens under a similarity, segments under 1/64 pixel, polygons up to 6 pixels, one opaque plain color | 8 x 8 samples per pixel, joined as a union. Mean 0.01 to 0.6 and up to 110 levels in single pixels; painted one by one the same files give 0.8 to 2.0 and 222 |
| speck (films) | Things up to 6 pixels | Exact area; crossed outlines 16 lines per pixel |
| scan_text | Letters under half a pixel | One point with the area of the letter: 5 levels at most against the general path |
| scan_paths, thin paths | One path, solid pen up to 1/8 pixel wide | Lengths times width. Neighbours: exact. Crossings: the product of their coverages. Lines that lie on one another are added up, and no pixel may get more than `DENSE` = 0.25, so 64 levels at the very most |
| strips | Edges in view all parallel within 0.01, both ends out of view, no overlap over 0.002 pixels | Exact area of each strip. Runs that cross with contrast send the whole page to 64 samples per pixel (16 when it has 4,096 items or more) |
| dash (rast), tame_dashes | Period under 1/128 pixel, or under 1/8 when there are more dashes than can be cut | Half a period: 1/16 pixel |
| cell | Pattern cells under 64 pixels, softened by the shape of the pixel | Mean under 1, up to 29 levels at sharp borders |
| cell, `DUST` | Cells under 0.3 pixels each way | Their mean color. The ripple left out measures up to 11 levels |
| fine | Three or more nested isolated blending groups | 4 x 4 samples per pixel, forms as textures. Mean 0.1 to 0.4 up to six levels (17 levels at most), 1.7 at nine. Under three levels the ordinary way measures the same |
| area | Images along the axes | Exact in 1/4096 of a sample (1/16 when reduced 4000 times or more) |

## What it found

All fixed. Those marked with a star have no test in the packages: they need a file of megabytes or half a minute, and were checked by hand.

1. **Bus error.** Generated code longer than a conditional branch reaches (262,143 instructions) jumped out of the code. A 4.6 MB
   function was enough. Such code is now left to the interpreter.
2. A calculator with more than 24 variables trapped (exit 101) while noting its counters.
3. (*) A calculator of a few kilobytes could run for over a minute. It now stops 30 s after it was compiled, and leaves what it has.
4. (*) 3,000 shadings by long functions took 15 GB. Only the pixels their domain reaches are kept, 2^26 a page: 1.4 GB at most.
5. Flood: `sc` after `rg` lost the `rg`, and the object took a color of another space.
6. (*) Flood: a name read in one piece of text was looked up in the next, which trapped.
7. (*) Flood: an empty first stream lost what the next one had read before its first sure place.
8. Flood: a `W` with no path was forgotten; the spacings of `"` did not stay for later text.
9. Reel: operands at the end of one stream whose operator is in the next were dropped.
10. Lines of dashes with a period from 1/128 to 1/8 pixel: each was cut on its own, and a thousand of them took 31 s and came out
    wrong. The cost is now shared by the page.
11. Thin paths: a line drawn again right after itself (`m a l b h`) was painted twice, up to 61 levels too dark. The comment in the
    code promised half the real bound.

## What was run

- 54,569 mutants: of the arena's fractal, babel, oraculo, firmamento, guiones and enigma, and of 59 small files that enter each
  shortcut. Two special builds with the size thresholds lowered make small files go through flood, tapes, reels and streamed images.
  They found number 2. The last 22,184, on the final code, gave no signal and no trap.
- About 30,000 random contents drawn by flood, or with the lowered thresholds, and by the general path; where they differ, 8x says who
  is right. On the final code, 4,200 of them showed no page where the shortcut is worse. Flood went all the way in a quarter to two
  fifths of those meant for it; in the others something it had supposed did not hold and it gave up, as it should.
- Eighteen files made to exhaust each path: 1.6 GB and 8 s at most. Ten files with long functions: 35 s at most, which is the page's own limit.
- After the changes, everyday pages, real PDFs, conformance and stability came out as before.

## Generated code

Only `pkg/jit` touches raw memory; everything else is bounds-checked. It maps private memory for each long function, never frees it, and
calls it through `bsearch` with one element. The code reads and writes only at offsets the compiler wrote into its stream, inside a
buffer sized from the same layout. Marks after the end of that buffer were intact after
every one of the 18,300 programs. That shows writes past the end, not reads.

## Known gaps

- Thin lines of one path that repeat an earlier line, but not the one just before, are still added up (two equal rectangles, say).
- Under 256 KB of content, dots that overlap are painted one by one and their borders mix; over it they are joined. The same figures
  look a little different in a small and in a big file (mean 0.8 and 0.15 against 4x).
- Flood does not paint the same as the general path to the last bit: 1 level apart as a rule, more where samples replace areas.

## Not checked

Other machines than an Apple M1 Max; the fonts, JPEG, JPEG 2000 and JBIG2 decoders, beyond the arena's own sets; interactivity and the
timed session scores after the changes (page times and differences with the references were compared, and did not change). The abyss and the mesh
have no computed reference: the abyss was compared with the general path (mean 0.8, 4 pixels over 48 levels), the mesh with nothing.
