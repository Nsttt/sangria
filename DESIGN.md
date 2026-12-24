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
engine: interp.blood (operators), lex/tape (tokenizers), reel (big contents tokenized while they are unpacked), lazy and heap
(parallel flattening), scene/band/blend (display list, bands, compositing), relate (shape against box), image, text, res, engine.

Geometry kernels. Each one checks something that makes it exact and leaves the rest to the general code:
- march + dots: figures (`x y m x y l S`, small `re f`, small polygons) that repeat at a constant whole step are compared as text
  with the one before and kept as first figure, step and count. All the runs of one color that follow one another are one item
  (`Dabs`), drawn into 8 x 8 bits per pixel, so overlaps count once. Only opaque plain color, round pens under a similarity,
  segments shorter than an eighth of a sample, polygons up to 6 pixels.
- peel, chain, ring, shave: `path W n color rectangle f` again and again. The tokenizer folds the repeats (peel), chain joins them
  with those of the display list, ring proves that an outline is a disc within 0.01 pixels (Bernstein bounds of the squared
  distance to its center) or a star (every edge turns the same way around the center, once), and shave cuts 8 sample rows at a
  time, skipping groups of 32 clips whose common inner disc holds all that is left. Anything else goes by windings.
- strips: shapes whose only edges in view are parallel lines, side by side, become one item whose color depends on the position
  along the normal; each pixel gets the exact area of each strip. Used for lines of unseen dashes; when what is left out would
  show (runs or clips with contrast that cross) the page is still drawn with 64 samples per pixel.
- knock: knockout groups, with shape apart from opacity. pen: what one stroke may cost, and dashes of closed paths.
- Shadings painted twice in the same place (page and soft mask) are read, prepared and painted once.

Images and page trees:
area: images averaged exactly over page pixels, one row at a time, from memory or straight from the decoder (codec.inflate_rows), so
a picture of any size takes no memory; images turned at an angle, drawn again, with color keys or with an opacity of their own go in
blocks (image) under a few samples per pixel (taps). Form tiles and soft masks are only noted down while the content runs: lazy
flattens all their shapes at once and then draws the tiles by levels. cos/spine: page trees a million levels deep.
Tests that break every assumption: chain_tests, march_tests, strips_tests, tape_tests.
Scoring: ../tools/score.py (--sets everyday real conformance stability; add --case NAME), ../tools/mon.sh BINARY "babel 1" ... (time
and mean difference with the reference), ../tools/cmp.py and show.py (pictures), ../tools/prof.sh (profile), ../tools/dump.py (PDF).

Time: interpretation stops 15 s after the page began (up to 30 s for content that is really there), flattening at 30 s and drawing
at 35 s (`Book.deadline`, looked at by every band). Whatever may take long asks `Ctx.late` first. Memory: `MOST_EDGES`, `MAX_ITEMS`.

## Nested content
- cell.blood: a pattern cell is drawn once on a multiple of its device size and convolved, wrapping around, with the parallelogram a
  pixel covers in it; one linear look-up per pixel then gives the mean over that pixel. When a pixel is a whole number of texels the
  look-ups fall on exact means. Cells under 0.3 page pixels (`DUST`, through `Ctx.grain`) are only their mean color. Uncolored cells are
  drawn in white and tinted, if the result is indeed all white. Cells of 64 pixels or more, or a few, are still run in place.
- fine.blood: three or more isolated blending groups nested in one another are composed at 4 x 4 samples per pixel, band by band
  (`Source.Fine`), with inner groups as mipmapped textures (`Ctx.grouped`) and soft masks worked out at page resolution (`SoftMask.step`).
  Blending is not linear, so mixing means is not the mean of the mix. Knockout groups never become textures.
- Small forms used often (`Ctx.tile`) are read with four linear look-ups per pixel (`Source.Quad`).
- seam.blood: cells run in place leave alone the pixels they do not fill; those are worked out apart, each cell on its own as if the
  pixel ended where the cell does (coverages divided by the cell's share of the pixel), and added by the share each one has. Not
  for cells that overlap or blend, nor more than three patterns deep. Two shapes of the same cell that touch still show what is behind.

## Huge contents
Pages with 3 MB or more of packed content go through `Ctx.flood` (flood.blood) first; if it says no, the ordinary path starts over.
`SANGRIA_PLAIN=1` (engine.render_as) turns it off, to compare.
- scan.blood: `codec.inflate_rows` hands each worker the bytes it has just inflated, and a `Scan` reads, interprets and draws them
  there. A stretch starts after a painting operator near its beginning, supposing a graphics state guessed from the first 256 KB (up to
  4 MB, across streams, while it is mostly big things). One that starts inside a path keeps its source too, in case the pen is wide. When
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

## Text and annotations
- A font that is not embedded, or whose program does not parse (the one of bug1050040 lost a byte on the way, so `head`, `loca` and
  `maxp` are one byte off and every judge refuses it too), is drawn with the font of this machine that has its name (font/system: Arial, Times New Roman and
  Courier New are not Helvetica, Times and Courier), and else with a built-in one. TrueType instructions are not run: against the
  judges at 800 and 1200 px our text has the same weight and place as MuPDF's and Poppler's; PDFKit and PDFium only draw it bolder.
- Substitutes of composite fonts find their letters by collection, by /ToUnicode (`bfchar`, `bfrange`: CMap.parse) and last by the glyph
  numbers of Windows fonts. In vertical writing they take their vertical forms (font/gsub) and are not squeezed.
- Simple TrueType fonts with the local name of a Chinese, Korean or Japanese system font hold two-byte codes (font/local).
- notes, notes_text: annotations and fields without /AP. Each writes a short content stream that `Ctx.run` draws, on a budget
  (`NOTE_CONTENT`, `NOTE_TEXT`). Text gets a font made on the spot, with /Differences for the letters it needs; Arabic letters are joined.
  Fields that have an appearance are drawn anew only when the form says /NeedAppearances. Links get no border.

## Long calculator functions
pkg/color/calc_*.blood, with pkg/jit for what needs the system. Everything gives the bits of `run_as_written`; the tests of pkg/jit check it.
- Shadings of type 1 leave functions of 256 KB or more for `Shading.prepare` (`Program.later`, `wake`). wide: straight programs are lexed
  and compiled in pieces, one per core. A piece supposes the state it begins in, from running the tokens before it on unknown whole
  values; when joined, that has to be what the piece before leaves, or everything is compiled again from end to end.
- recur: a whole stretch of integer code in which each new value is the older one plus (or xor) a y^2 + b y + k, modulo m, is also kept as that list. share: the
  GPU (jit/metal, through Objective-C messages) takes points from the beginning and every core from the end. f32 rounds are exact because
  every result stays under 2^24, which is checked for each round when the list is made. One point of every job of the GPU is worked out
  again in whole numbers: that catches a GPU or a compiler that does something else, not a single wrong bit somewhere. If it fails, is
  not there or is late, the cores do it all. Used from 2e10 points x rounds; `gpu_tests` has GPUs that lie, fail and never come.
- spin: loops run in stages. Lanes that stopped or that are in a proven cycle leave after each one, and those left after 500 rounds go,
  with all their variables, to a pool shared by the whole page (plane). If nobody reads the state after the loop, a lane in a cycle needs
  no more rounds; a counter that counted in every round of a cycle, or in none, needs no extra turn.
- `one_limit`: when the only condition is x < constant, the native loop keeps the most x was and looks once per group of rounds.
- Tools: `jit plane|compile|wide|check` time each part.

## Crowds of edges
- rast/dense + steady: tiles with about a hundred edges in every pixel are measured along 4 to 32 lines per row. The exact mean
  winding number of each pixel is known too, so what the lines saw of it says how unlucky they were; the regression of coverage on
  windings over the 15 pixels around, from the lines themselves, takes that error away (a control variate). Lines on a grid of 512
  points; areas have to be summed from f64 crossings, or hundreds of f32 roundings show.
- rast/loops + engine/heap: huge paths whose contours are only triangles and convex quadrilaterals strung together are taken apart.
  Bridges walked both ways vanish and, by the nonzero rule with every loop turning one way, so do copies.
- How far the arena's references are from much denser answers (mean difference, seed 88117): ovillo 0.14, babel 0.5, oraculo 0.35 (a point sample
  of chaos: another order of the same sums changes as much), infinito 0.53 to 0.60, fractal 0.46, cebolla 0.03. We are at 0.29,
  0.45 and 0.7 (page 2), 0.37, 0.37 to 0.55, 0.46 and 0.03: only ovillo and page 2 of babel have something left, and both cost time.

## Speed notes
- keep.blood: `render_with` passes a `Keep` from page to page. A form of the page (1 KB packed or more, nothing inherited but plain color,
  no clip, nothing by name from the page's resources) that the page before also drew in the same place is drawn once on sparse films
  (`Frieze`, 64 MB in all) and laid from then on; fonts and the bands' workers with their buffers go along too. Forms that blend, or
  with strokes of partial coverage, never become films. A band begins with the page's background instead of white (`Backdrop`).
- thin.blood, kiln.blood: groups made only of other groups' textures are composed in half precision, two samples at a time, look-up,
  blend and store in one go. Their textures are put off (`Kiln`) and drawn level by level when all shapes are flat, each level being one
  job for all the workers. Textures of groups live in `Texture.thin`, not in `px`.
- codec/flate_par: a finished piece gives its buffers back before its turn to be merged (`Stage.slim`), so nobody waits for them.
  flate_packed: a big cross-reference stream becomes one word per object, written by whoever unpacks it (`Sec` of kind 3).
- strips_table: the mean color over strips is a function of the position along the normal, so it is tabulated.
- rast/dense_order: the edges of a crowded tile row are sorted from left to right, to walk through the grid of points in order.
- The adapter writes pages with `write_atomic`: `Fs.write` waits for the disk, and the next page finds every worker asleep.
- The machine is never quiet: compare CPU seconds (getrusage) and percentiles of many alternated runs, not single times.
