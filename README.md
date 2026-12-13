# COGITO ERGO MUTOR
## The Sentient Manuscript

*Cogito, ergo mutor* — I think, therefore I change.

An experimental, scholarly-looking manuscript that records its own build time and transforms its generative illustration between editions. It is built with MetaPost, XeLaTeX, and Python, with GitHub Actions providing a repeatable build and basic PDF validation.

## What this first milestone does

- Generates a temporal solar illustration in MetaPost.
- Computes a normalized temporal parameter from the build date and time in `Africa/Khartoum`.
- Supports a frozen build using `SOURCE_DATE_EPOCH` and a live build using the current clock.
- Embeds the build timestamp and temporal parameter in the PDF as selectable text.
- Builds and checks the PDF in GitHub Actions.

This is a **static PDF per build**. MetaPost and Python do not execute inside a PDF reader. The document does not continuously change after it is opened. Optional-content layers and other reader interactions are future milestones, subject to compatibility tests.

## Build locally

Install Python 3.10+ and the TeX tools: XeLaTeX, MetaPost, `epstopdf`, and Poppler or qpdf for validation. On Ubuntu:

```bash
sudo apt-get update
sudo apt-get install -y python3 python3-venv texlive-xetex texlive-metapost \
  texlive-latex-extra texlive-fonts-recommended ghostscript poppler-utils qpdf
python3 -m pip install -r requirements.txt
```

Frozen edition (uses the supplied epoch, or the project's documented default):

```bash
SOURCE_DATE_EPOCH=1797185940 python3 scripts/build.py --mode frozen
```

Live edition:

```bash
env -u SOURCE_DATE_EPOCH python3 scripts/build.py --mode live
```

The PDF is written to `output/sentient-manuscript.pdf`.

## Tests

```bash
python3 -m pytest -q
qpdf --check output/sentient-manuscript.pdf
pdftotext -layout output/sentient-manuscript.pdf -
```

## Project structure

- `metapost/` — generative vector illustrations.
- `document/` — manuscript source.
- `scripts/` — deterministic build orchestration.
- `tests/` — parameter and build-contract tests.
- `.github/workflows/` — automated build and PDF checks.

## Roadmap

1. **v0.1** — timestamped manuscript and temporal MetaPost illustration.
2. **v0.2** — MetaFont lettering and verified typography variants.
3. **v0.3** — six precomputed visual states.
4. **v0.4** — optional-content PDF layers and reader compatibility tests.
5. **v1.0** — documented, reproducible digital-art publication.

## Status

Early experimental prototype. The CI build is the first integration check; reproducibility, font substitution, accessibility, and PDF-layer behaviour must be independently tested before being described as verified.
