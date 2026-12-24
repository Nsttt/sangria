# Sangria: a PDF renderer in pure Blood

Goal: the best and fastest reader in https://pdf-arena.com (rules: ../pdf-arena/README.md and CLAUDE.md, in Spanish).
Score = mean(Performance, Interactivity, Fidelity, Stability, Conformance) x mean(Everyday pages, Real PDFs).
A correct general renderer comes first; speed comes second; both have to be excellent.

## Layout (one package each under pkg/)
geo -> codec, jbig2, jpx, dct, font, cos, rast, color -> engine (interpreter, display list, band renderer) -> app (adapter).
The stubs hold the CONTRACT: keep the public signatures. You may add public items, private files and fields. If a signature is
truly wrong, change it as little as possible and say so in your report.

## Rendering model
The interpreter runs once and builds a display list. Workers then replay it per horizontal band into small f32 RGBA
premultiplied tiles that fit in L2, and convert to RGB8 at the end. So kernels get a clip rectangle, must be reentrant, take
their scratch buffers from the caller, and must give the same pixels whatever the banding.
Device space: pixels, y down, pixel (i, j) covers [i, i+1) x [j, j+1).

## Rules
1. Clean room. Work from ISO 32000 and the format specs. Do NOT read or copy the source of other arena readers or of MuPDF,
   Poppler, Ghostscript, Xpdf (GPL/AGPL). Blood's std and pkg/ (MIT) may be reused. Any third-party DATA needs a permissive
   license, recorded in THIRD-PARTY.md of your package.
2. No recognising the arena's files. Never look for seeds, generator quirks or file names. A fast path must check a property of
   the data that makes it exact, and fall back to the general code when it does not hold.
3. Hostile input. No crash, hang or memory blowup: bound every loop, recursion and allocation by the input size or an explicit
   cap; never recurse on file-controlled depth without a limit. Blood traps are exit 101, which loses the page, so out-of-range
   indexes and overflow must be handled, not trapped. Lenient: keep what decoded before the damage.
4. Fast. Hot loops: `@overflow(wrap)`, `std.simd`, no per-item allocation, slices taken once. Measure on this Apple M1 Max.
5. Tests in `*_tests.blood` beside the code. `blood test pkg/NAME` must pass, and `blood check` + `blood lint pkg/NAME` be clean.
6. pkg/image, pkg/svg and std in ../blood-src show working, idiomatic, fast Blood.

## State after the first round
engine: interp.blood (operators), lex/tape (tokenizers), lazy (parallel flattening), scene/band/blend (display list, bands,
compositing), chain (clip chains), dots (runs of tiny strokes and polygons), relate (shape against box), image, text, res, engine.
Scoring: ../tools/score.py (--sets everyday real conformance stability; add --case NAME), ../tools/mon.sh BINARY "babel 1" ... (time
and mean difference with the reference), ../tools/cmp.py and show.py (pictures), ../tools/prof.sh (profile), ../tools/dump.py (PDF).

## Huge contents
Pages with 3 MB or more of packed content go through `Ctx.flood` (flood.blood) first; if it says no, the ordinary path starts over.
`SANGRIA_PLAIN=1` (engine.render_as) turns it off, to compare.
- scan.blood: `codec.inflate_rows` hands each worker the bytes it has just inflated, and a `Scan` reads, interprets and draws them
  there. A stretch starts after a painting operator near its beginning, supposing a graphics state guessed from the first 256 KB. When
  stretches are joined, the text before that start is read by the one before (it has to end on the same byte), and every field that was
  used without having been set is compared. Anything that does not hold makes the scan `bad`.
- Things about the size of a pixel go to films (speck.blood): exact area coverage composited in order on sparse tiles. "Over" is
  associative, so a film per stretch, laid later, is the same as painting one by one. Films without a known color take it from the
  graphics state later. Long paths with a pen up to 1/8 pixel wide become lengths per pixel, added across stretches and multiplied by
  the width (coverage is added, not joined, where lines meet: at most `DENSE`). Same-colored things that touch are samples
  (stamp.blood), joined across stretches.
- Everything else stays as text, with only the state operators it needs, and `Ctx.follow` runs it through the ordinary interpreter in
  its place between the films.
- To check a change: small abysses (`generar.py abismo --niveles 8`) at 252 px, and random contents, against SANGRIA_PLAIN.
