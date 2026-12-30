# Sangría

[![BloodPkg](https://bloodpkg.org/badge/nsttt/sangria.svg)](https://bloodpkg.org/pkg/nsttt/sangria/)

A PDF renderer written from scratch in [Blood](https://blood-lang.org), for the [PDF arena](https://pdf-arena.com). It has its own
parser, Deflate, fonts, codecs (JPEG, JPEG 2000, JBIG2, CCITT, LZW), rasterizer, transparency and shadings, and links no library.

It opens any PDF you give it. The fast routes for enormous documents check a property of the content that makes them right, and leave
everything else to the general interpreter: [DESIGN.md](DESIGN.md) says which property each one checks.

## Build

You need Blood 0.0.21 and Clang 16 or later (Xcode's command line tools are enough on macOS).

```sh
blood build app.main --opt 3 -o ./sangria
```

## Use

```sh
./sangria FILE.pdf SIDE_PX PREFIX PAGE [PAGE...]
```

It draws each page to `PREFIX_pN.ppm` with its longest side `SIDE_PX` pixels long, and prints one JSON line per step, in the arena's
protocol. `SANGRIA_PLAIN=1` draws huge contents by the general route, to compare it with the fast one.

## Layout

| Package | What it does |
|---|---|
| `pkg/cos` | objects, cross-reference tables and their repair, encryption, page tree |
| `pkg/codec`, `pkg/dct`, `pkg/jpx`, `pkg/jbig2` | byte filters and image codecs |
| `pkg/font` | TrueType, CFF, Type 1, CMaps, substitutes |
| `pkg/color`, `pkg/jit` | color spaces, functions and their ARM64 compiler, shadings |
| `pkg/rast` | coverage rasterizer, stroker and dasher |
| `pkg/engine` | content interpreter, display list, band renderer |
| `app` | the command |

Tests: `blood test` runs those of every package.

## License

[MIT](LICENSE). Data from others and its licenses are in [THIRD-PARTY.md](THIRD-PARTY.md).
