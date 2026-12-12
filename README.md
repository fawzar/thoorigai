# Thoorigai

**A forward-leaning, brush-inspired display font for Tamil and Latin.**

![Thoorigai specimen](documentation/specimen.png)

Thoorigai (தூரிகை, "paintbrush") is a brush-inspired adaptation of the open-source Noto Sans Tamil and Noto Sans fonts. Its letters are narrowed, set at a forward lean and given a gentle, pressure-like swell along their strokes, for posters, thumbnails, headlines, sports graphics and branding.

## Download

- [TrueType font](fonts/ttf/Thoorigai-Regular.ttf): install on macOS, Windows or Linux
- [WOFF2 webfont](fonts/webfonts/Thoorigai-Regular.woff2): self-host on websites
- [Live specimen](index.html): open locally or publish with GitHub Pages
- [Tamil glyph chart](documentation/tamil-glyph-chart.png)
- [Unicode mapping CSV](documentation/unicode-coverage.csv)

Version 1.000 • single display style (Regular, weight 400) • intrinsic slant, CSS style normal.

### Unicode support

- All 72 assigned code points in the main Unicode Tamil block, U+0B80–U+0BFF.
- 12 vowels, 18 consonants, aytham, mei and all 216 uyirmei combinations, Grantha consonants and their vowel forms, Tamil digits and signs.
- 1,950 Unicode mappings and 2,460 glyphs. The Latin covers the Google Fonts Latin Core character set, Latin Extended-A/B, IPA, Latin Extended-C/D/E (such as ɓ ɗ ɛ ɔ ə), spacing accents, punctuation, currency and mathematical symbols.
- Combining accents sit correctly on extended letters (ɔ̃, ɛ́) and on the dotted circle (◌).
- OpenType GSUB, GPOS and GDEF are kept from Noto, so Tamil text is real Unicode: editable, searchable and copyable.
- Historical Tamil Supplement characters (U+11FC0–U+11FFF) are not included.

## Web use

Copy the webfont folder to your site and add:

```css
@font-face {
  font-family: "Thoorigai";
  src: url("./fonts/webfonts/Thoorigai-Regular.woff2") format("woff2");
  font-weight: 400;
  font-style: normal;
  font-display: swap;
}
.heading { font: 400 3rem/1.25 "Thoorigai", sans-serif; }
```

For Photoshop, Illustrator, Canva uploads and desktop publishing, install the TTF. Type Tamil normally with a Unicode keyboard.

## Sources and build

The editable sources are `sources/Thoorigai-Regular.ufo` (outlines and advances) and `sources/Thoorigai-Regular.ttx` (the complete TrueType and OpenType layout). The TTX is essential: it holds the Tamil substitutions, anchors and other tables that the UFO alone cannot compile.

To build on Linux or macOS with Python 3.10+:

```sh
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python scripts/rebuild_from_ufo.py
python scripts/test_font.py
```

The tests need the HarfBuzz shared library (`libharfbuzz0b` on Debian/Ubuntu; `brew install harfbuzz` on macOS). On Apple Silicon Macs, run the tests as `DYLD_FALLBACK_LIBRARY_PATH=/opt/homebrew/lib python scripts/test_font.py`. GitHub Actions builds and tests the font on every push and pull request.

To regenerate the font from the bundled, credited upstream Noto fonts:

```sh
python scripts/build.py
python scripts/export_ufo.py
```

`scripts/build.py` merges Noto Sans Tamil Bold and the Latin of Noto Sans Bold, applies the brush transformation to every outline and to the GPOS anchors and kerning, adds accent positions for extended Latin letters and the dotted circle, and sets the names and metrics. This resets any hand edits to the UFO; for normal design work, edit the UFO and run the first set of commands.

## License and credits

SIL Open Font License 1.1: see [OFL.txt](OFL.txt). The license is also available with a FAQ at https://openfontlicense.org

Thoorigai is derived from Noto Sans Tamil (Jelle Bosma and the Monotype Design Team) and Noto Sans (the Monotype Design Team), Copyright 2022 The Noto Project Authors, under the SIL Open Font License 1.1. The upstream fonts are bundled in `sources/upstream` for reproducibility. See [AUTHORS.txt](AUTHORS.txt) and [CONTRIBUTORS.txt](CONTRIBUTORS.txt).
