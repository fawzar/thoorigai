# Fawzar Brush

**A bold, forward-leaning Unicode Tamil and Latin display font.**

![Actual Fawzar Brush font specimen](documentation/specimen.png)

Fawzar Brush is a new, brush-inspired adaptation of the open-source Noto Sans Tamil and Noto Sans foundations. Its compact proportions, rising stroke endings and energetic forward lean are intended for posters, thumbnails, headlines, sports graphics, and branding. It is a clean, installable interpretation of the visual reference, not a tracing or exact copy of the reference font.

## Download

- [TrueType OpenType font](fonts/ttf/FawzarBrush-Bold.ttf) — install on macOS, Windows or Linux
- [WOFF2 webfont](fonts/webfonts/FawzarBrush-Bold.woff2) — self-host on websites
- [Live specimen](index.html) — open locally or deploy with GitHub Pages
- [Tamil glyph chart](documentation/tamil-glyph-chart.png)
- [Unicode mapping CSV](documentation/unicode-coverage.csv)

Version 1.000 • single bold display style (weight 700) • intrinsic slant, CSS style normal.

### Native Unicode support

- All 72 assigned code points in the main Unicode Tamil block, U+0B80–U+0BFF (unassigned slots intentionally excluded).
- 12 vowels, 18 consonants, aytham, mei and all 216 classical uyirmei combinations, additional Grantha consonants, their vowel forms, Tamil digits and signs.
- 1,596 total Unicode mappings and 2,103 glyphs; Basic Latin/ASCII, Latin Extended-A/B, IPA and Latin Extended-C/D letters (such as ɓ ɗ ɛ ɔ ə), spacing accents, punctuation, currency and mathematical symbols.
- Combining accents and Tamil signs typed on their own sit correctly on the dotted circle (◌).
- OpenType GSUB, GPOS and GDEF retained; Tamil text is editable, searchable and copyable rather than a picture or a legacy encoding.
- Historical Tamil Supplement characters (U+11FC0–U+11FFF) are not included.

## Web use

Copy the webfont folder to your site and add:

```css
@font-face {
  font-family: "Fawzar Brush";
  src: url("./fonts/webfonts/FawzarBrush-Bold.woff2") format("woff2");
  font-weight: 700;
  font-style: normal;
  font-display: swap;
}
.heading { font: 700 3rem/1.25 "Fawzar Brush", sans-serif; }
```

For Photoshop, Illustrator, Canva uploads (where permitted by the platform), and desktop publishing, install the TTF. Do not manually substitute characters; type Tamil normally using a Unicode keyboard.

## Sources and build

The editable sources are `sources/FawzarBrush-Bold.ufo` (outlines and advances) and `sources/FawzarBrush-Bold.ttx` (complete editable TrueType and OpenType layout). The TTX companion is essential: it contains the complex script substitutions, anchors, and other tables; the UFO alone is not sufficient to compile the Tamil shaping logic.

To build on Linux/macOS with Python 3.10+:

```sh
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python scripts/rebuild_from_ufo.py
python scripts/test_font.py
```

The tests require an installed HarfBuzz shared library (`libharfbuzz0b` on Debian/Ubuntu; `brew install harfbuzz` on macOS). Install the system library before running the tests. On Apple Silicon Macs, run the tests as `DYLD_FALLBACK_LIBRARY_PATH=/opt/homebrew/lib python scripts/test_font.py` so Python can find Homebrew's HarfBuzz. GitHub Actions is configured to build and run the tests automatically on push or pull request.

To regenerate the original brush adaptation from the bundled, credited upstream fonts:

```sh
python scripts/build.py
python scripts/export_ufo.py
```

This resets derivative glyph edits. For normal design work, edit the UFO, maintain corresponding TTX encoding and positioning details, and run the first build commands instead.
You can also edit the TTX directly and regenerate the TTF using `fonttools ttx`; keep the UFO in sync before using the UFO rebuild path.

## GitHub publishing

1. Create a public GitHub repository (suggested slug: **fawzar-brush**).
2. Extract the zip and upload the **contents** of this folder to the repository root, including the hidden `.github` folder.
3. Commit the files; create a release tagged `v1.0.0` containing the TTF and WOFF2 if desired.
4. To host the interactive specimen, go to Settings → Pages, choose the main branch and root folder.
5. For direct webfont hosting use your GitHub Pages URL, not an invented Google Fonts API URL.

## Google Fonts (not submitted)

The `google-fonts/` directory contains a draft METADATA.pb, description, and a preflight checklist. A GitHub font project is not automatically listed in Google Fonts. Their onboarding review includes originality/design quality, licensing, source/build conventions, coverage and the Google Fonts QA profile. This is an OFL-licensed derivative and its eligibility for onboarding is uncertain; substantial independent design and a native Tamil typography review may be needed. This font is published on GitHub only and has not been submitted to Google Fonts. A fontbakery `check-googlefonts` run on version 1.000 reports 0 errors and 2 failures, both for rare African and phonetic Latin characters outside this font's Tamil and English scope.

See [Google Fonts onboarding](https://googlefonts.github.io/gf-guide/onboarding.html), [metadata documentation](https://googlefonts.github.io/gf-guide/metadata.html) and the [QA guide](https://googlefonts.github.io/gf-guide/quality.html).

## License and credits

SIL Open Font License 1.1 — see [OFL.txt](OFL.txt). You may use, share, modify, embed and redistribute this font under that license. This derivative retains the original Noto copyright notices and uses its own new family name. The upstream fonts are bundled for reproducibility under their OFL license. See [AUTHORS.txt](AUTHORS.txt).
