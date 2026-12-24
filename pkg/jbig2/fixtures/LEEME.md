# Flujos JBIG2 de SerenityOS

111 flujos JBIG2 de las [pruebas de SerenityOS](https://github.com/SerenityOS/serenity/tree/master/Tests/LibGfx/test-inputs/jbig2/json)
(revisión `df40f5b88efb3f582`), con licencia BSD de dos cláusulas (ver `LICENSE`). Se han sacado, sin tocarlos, de
los PDFs en que los reparte [pdfium_tests](https://pdfium.googlesource.com/pdfium_tests) (`third_party/jbig2`).

- `<variante>.jb2`: lo que va dentro del stream con `/JBIG2Decode`. Si la variante usa `/JBIG2Globals`, su parte
  común va en `<variante>.globales.jb2`.
- `imagen.pbm`: el dibujo. Las 111 codifican **el mismo** (399×400, un bit por píxel), cada una con otra parte de la
  norma (ITU-T T.88): por eso se puede juzgar sin ningún lector de referencia.

`conforme.py` los reparte en siete pruebas (`jbig2_*`), una rejilla por prueba.
