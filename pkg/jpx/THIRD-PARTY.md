# Third-party material in pkg/jpx

No third-party code or data. The code follows ITU-T T.800; its tables (MQ states, contexts, colour
matrices, filter coefficients) are the standard's.

- `block.blood` packs a column's significance, sign and pass flags in one word laid out as in
  OpenJPEG (BSD-2-Clause). Only the layout is shared.
- `wavelet.blood` scales the 9/7 high-pass bands by 2/K and drops the subband gain from the step
  size, the convention OpenJPEG uses, so that rounding comes out the same.
- `fixtures_tests.blood`: codestreams made by a small encoder written for these tests.
