# Preflight for a possible Google Fonts submission

This repository is ready for GitHub upload, not certified for Google Fonts publication.

## Completed locally
- [x] Named static TTF and matching WOFF2
- [x] OFL 1.1 and original author notices
- [x] Editable outline UFO and complete TTX plus one-command reproducible build
- [x] Tamil Unicode block coverage (72 assigned code points)
- [x] 330 HarfBuzz shaping strings including 299 consonant/vowel-sign sequences
- [x] Tested NFC/NFD equivalence and TTF/WOFF2 outline, metrics and layout parity
- [x] Basic ASCII coverage

## Before submitting
- [ ] Publish the GitHub repository, verify a unique family name.
- [ ] Review eligibility of the derivative against Google Fonts' originality/design requirements; further original contour design may be necessary.
- [ ] Obtain native Tamil type-design review, peer feedback, spacing/kerning and visual review.
- [ ] Validate the Google Fonts Latin Core glyphset and Tamil requirements using current tooling.
- [ ] Run Fontspector's googlefonts profile (not run in this package) and resolve issues; review outline quality, hinting, line metrics and metadata.
- [ ] Confirm source/build approach (UFO outline source + TTX layout companion) with onboarding reviewers.
- [ ] Confirm contributors/copyright holders have completed any required CLA.
- [ ] File an onboarding request at https://github.com/google/fonts/issues; provide repository URL, exact commit, and source files.
- [ ] Let the onboarding team populate official METADATA.pb source and date information.

References: https://googlefonts.github.io/gf-guide/onboarding.html
