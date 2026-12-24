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
area: images averaged exactly over page pixels, one row at a time, from memory or straight from the decoder (codec.inflate_rows), so
a picture of any size takes no memory; images turned at an angle, drawn again, with color keys or with an opacity of their own go in
blocks (image) under a few samples per pixel (taps). Form tiles and soft masks are only noted down while the content runs: lazy
flattens all their shapes at once and then draws the tiles by levels. cos/spine: page trees a million levels deep.
Scoring: ../tools/score.py (--sets everyday real conformance stability; add --case NAME), ../tools/mon.sh BINARY "babel 1" ... (time
and mean difference with the reference), ../tools/cmp.py and show.py (pictures), ../tools/prof.sh (profile), ../tools/dump.py (PDF).

## Nested content
- cell.blood: a pattern cell is drawn once on a multiple of its device size and convolved, wrapping around, with the parallelogram a
  pixel covers in it; one linear look-up per pixel then gives the mean over that pixel. When a pixel is a whole number of texels the
  look-ups fall on exact means. Cells under 0.3 page pixels (`DUST`, through `Ctx.grain`) are only their mean color. Uncolored cells are
  drawn in white and tinted, if the result is indeed all white. Cells of 64 pixels or more, or a few, are still run in place.
- fine.blood: three or more isolated blending groups nested in one another are composed at 4 x 4 samples per pixel, band by band
  (`Source.Fine`), with inner groups as mipmapped textures (`Ctx.grouped`) and soft masks worked out at page resolution (`SoftMask.step`).
  Blending is not linear, so mixing means is not the mean of the mix. Knockout groups never become textures.
- Small forms used often (`Ctx.tile`) are read with four linear look-ups per pixel (`Source.Quad`).
- Known gap: two cells run in place that meet inside a pixel let the backdrop through (thin lines along big turned cells).
