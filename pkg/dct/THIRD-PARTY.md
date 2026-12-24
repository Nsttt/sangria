# Third-party material in pkg/dct

- `idct.blood`: the 8x8 butterfly over eight SIMD columns (`pass8`, `pass8_top`) is adapted from
  `pkg/image/jpeg/idct.blood` of the Blood repository (MIT). It computes the integer transform of
  libjpeg's `jidctint`; the 4x4 and 2x2 transforms follow the constants of `jidctred`.
- `huff.blood`: the example Huffman tables of ITU-T T.81 annex K.3, copied from
  `pkg/image/jpeg/entropy.blood` of the Blood repository (MIT).
- `fixtures_tests.blood`: test images drawn by a script and compressed with cjpeg. No third-party
  content.
