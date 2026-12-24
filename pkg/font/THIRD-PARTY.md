# Third-party data in pkg/font

The code of this package is original. The constants in `*_data.blood` come from the data below, packed by
`gen/generate.py` from what `gen/fetch.sh` downloads.

| Constants | Source | License |
|---|---|---|
| `subst_data.blood`: 14 CFF fonts | PDFium, `core/fxge/fontdata/chromefontdata` (Foxit fonts), https://pdfium.googlesource.com/pdfium | BSD 3-clause (A) |
| `cmap_data.blood`: predefined CMaps | https://github.com/adobe-type-tools/cmap-resources | BSD 3-clause (B) |
| `cmap_data.blood`: CID to Unicode | https://github.com/adobe-type-tools/mapping-resources-pdf | BSD 3-clause (B) |
| `names_data.blood`: Adobe Glyph List, ITC Zapf Dingbats names | https://github.com/adobe-type-tools/agl-aglfn | BSD 3-clause (B) |
| `names_data.blood`: widths, Standard, Symbol and ZapfDingbats encodings | Adobe Core 14 AFM files, as shipped by Matplotlib | Adobe AFM notice (C) |
| `names_data.blood`: CFF standard strings and expert charsets, order of the `post` names | fontTools, `cffLib` and `standardGlyphOrder`, https://github.com/fonttools/fonttools | MIT (D) |
| `names_data.blood`: WinAnsi, MacRoman, MacExpert and PDFDoc encodings (ISO 32000 Annex D) | ReportLab, `pdfbase/_fontdata_enc_*.py` | BSD 3-clause (E) |

## A. PDFium

Copyright 2014 The PDFium Authors. Original font data copyright 2014 Foxit Software Inc. http://www.foxitsoftware.com

## B. Adobe

Copyright 1990-2023 Adobe. All rights reserved. (CMap resources; mapping resources: 1990-2019; glyph lists: 2002-2019.)

## E. ReportLab

Copyright (c) 2000-2024, ReportLab Inc. All rights reserved.

## Text of the BSD 3-clause license (A, B and E)

Redistribution and use in source and binary forms, with or without modification, are permitted provided that the
following conditions are met:

* Redistributions of source code must retain the above copyright notice, this list of conditions and the following
  disclaimer.
* Redistributions in binary form must reproduce the above copyright notice, this list of conditions and the following
  disclaimer in the documentation and/or other materials provided with the distribution.
* Neither the name of the copyright holder nor the names of its contributors may be used to endorse or promote products
  derived from this software without specific prior written permission. (A: "Neither the name of Google Inc.", B: "Neither
  the name of Adobe", E: "Neither the name of the company".)

THIS SOFTWARE IS PROVIDED BY THE COPYRIGHT HOLDERS AND CONTRIBUTORS "AS IS" AND ANY EXPRESS OR IMPLIED WARRANTIES,
INCLUDING, BUT NOT LIMITED TO, THE IMPLIED WARRANTIES OF MERCHANTABILITY AND FITNESS FOR A PARTICULAR PURPOSE ARE
DISCLAIMED. IN NO EVENT SHALL THE COPYRIGHT HOLDER OR CONTRIBUTORS BE LIABLE FOR ANY DIRECT, INDIRECT, INCIDENTAL,
SPECIAL, EXEMPLARY, OR CONSEQUENTIAL DAMAGES (INCLUDING, BUT NOT LIMITED TO, PROCUREMENT OF SUBSTITUTE GOODS OR SERVICES;
LOSS OF USE, DATA, OR PROFITS; OR BUSINESS INTERRUPTION) HOWEVER CAUSED AND ON ANY THEORY OF LIABILITY, WHETHER IN
CONTRACT, STRICT LIABILITY, OR TORT (INCLUDING NEGLIGENCE OR OTHERWISE) ARISING IN ANY WAY OUT OF THE USE OF THIS
SOFTWARE, EVEN IF ADVISED OF THE POSSIBILITY OF SUCH DAMAGE.

## C. Adobe Core 14 AFM

Copyright (c) 1985, 1987, 1989, 1990, 1997 Adobe Systems Incorporated. All Rights Reserved. The widths and encodings were
extracted and repacked; no AFM file is distributed here.

This file and the 14 PostScript(R) AFM files it accompanies may be used, copied, and distributed for any purpose and
without charge, with or without modification, provided that all copyright notices are retained; that the AFM files are not
distributed without this file; that all modifications to this file or any of the AFM files are prominently noted in the
modified file(s); and that this paragraph is not modified. Adobe Systems has no responsibility or obligation to support the
use of the AFM files.

## D. fontTools

MIT License. Copyright (c) 2017 Just van Rossum

Permission is hereby granted, free of charge, to any person obtaining a copy of this software and associated documentation
files (the "Software"), to deal in the Software without restriction, including without limitation the rights to use, copy,
modify, merge, publish, distribute, sublicense, and/or sell copies of the Software, and to permit persons to whom the
Software is furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all copies or substantial portions of the
Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR IMPLIED, INCLUDING BUT NOT LIMITED TO THE
WARRANTIES OF MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE AUTHORS OR
COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE,
ARISING FROM, OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE SOFTWARE.
