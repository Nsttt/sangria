#!/bin/sh
# Downloads the third-party data that generate.py turns into Blood constants. Usage: fetch.sh DIR (a new, empty one).
set -e
D=$1; mkdir -p "$D/fontdata" "$D/afm" "$D/enc"; cd "$D"
G=https://github.com/adobe-type-tools; R=https://raw.githubusercontent.com
curl -fsSL "https://pdfium.googlesource.com/pdfium/+archive/refs/heads/main/core/fxge/fontdata/chromefontdata.tar.gz" | tar xz -C fontdata
for r in cmap-resources mapping-resources-pdf agl-aglfn; do curl -fsSL "$G/$r/archive/refs/heads/master.tar.gz" | tar xz; done
for f in Courier Helvetica Helvetica-Bold Times-Roman Times-Bold Times-BoldItalic Times-Italic Symbol ZapfDingbats; do
  curl -fsSL -o "afm/$f.afm" "$R/matplotlib/matplotlib/main/lib/matplotlib/mpl-data/fonts/pdfcorefonts/$f.afm"
done
curl -fsSL -o enc/cfflib.txt "$R/fonttools/fonttools/main/Lib/fontTools/cffLib/__init__.py"
curl -fsSL -o enc/macorder.txt "$R/fonttools/fonttools/main/Lib/fontTools/ttLib/standardGlyphOrder.py"
for e in macexpert pdfdoc winansi macroman; do
  curl -fsSL -o "enc/$e.txt" "$R/MrBitBucket/reportlab-mirror/master/src/reportlab/pdfbase/_fontdata_enc_$e.py"
done
