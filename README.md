# COGITO ERGO MUTOR
## The Sentient Manuscript

*Cogito, ergo mutor* — I think, therefore I change.

An experimental, scholarly-looking manuscript that records its own build time and transforms its generative illustration between editions.

## Production architecture

The project uses four essential tools:

- **Typst** — manuscript structure, typography, page layout, and final PDF generation.
- **MetaPost** — generative vector illustrations and temporal compositions.
- **MetaFont** — generative construction of the manuscript's custom letterforms; it is a required artistic subsystem.
- **Python** — clock interpretation, a tiny deterministic ML classifier, phrase selection, orchestration, and validation.

The intended pipeline is Python state/model -> MetaFont-generated lettering and MetaPost illustrations -> Typst publication. The first MetaFont identity font is now part of the build: `mftrace` and FontForge convert the MetaFont source to TTF, and Typst is given the generated font directory. The exact font conversion and rendering still require a successful CI run and visual inspection.

## What the current prototype does

- Generates a solar illustration in MetaPost.
- Computes a normalized temporal parameter from the build date and time in `Africa/Khartoum`.
- Supports a frozen build using `SOURCE_DATE_EPOCH` and a live build using the current clock.
- Writes one state record and feeds the same parameters to MetaPost and Typst.
- Embeds the build timestamp, temporal parameter, stroke weight, and slant as selectable text.
- Trains and evaluates a tiny three-class softmax-regression model from 12 synthetic examples, selecting SURGE, MEMINI, or REDEO and recording all three probabilities.\n- Uses MetaFont to construct the uppercase identity glyphs; the generated TTF is supplied to Typst for the selected identity.
- Builds and checks the PDF in GitHub Actions.

This is a **static PDF per build**. Python and MetaPost do not execute inside a PDF reader. The document does not continuously change after it is opened. Optional-content layers and other reader interactions remain future work, subject to compatibility tests.

## Build locally

Install Python 3.10+, Typst CLI, MetaPost, `epstopdf`, and Poppler tools. On Ubuntu, install the system tools and then Typst:

```bash
sudo apt-get update
sudo apt-get install -y python3 python3-pip cargo texlive-metapost \
  texlive-font-utils ghostscript poppler-utils qpdf
cargo install typst-cli --locked
python3 -m pip install -r requirements.txt
```

Frozen edition:

```bash
SOURCE_DATE_EPOCH=1797185940 python3 run_pipeline.py --mode frozen
```

Live edition:

```bash
env -u SOURCE_DATE_EPOCH python3 run_pipeline.py --mode live
```

The PDF is written to `output/sentient-manuscript.pdf`. A hashed run manifest is written to `build/run_manifest.json`.

## Tests

```bash
python3 -m pytest -q
qpdf --check output/sentient-manuscript.pdf
pdftotext -layout output/sentient-manuscript.pdf -
```

## Project structure

- `typst/` — manuscript source and generated build state.
- `metapost/` — generative vector illustrations.
- `scripts/` — Python build orchestration.
- `tests/` — temporal parameter and build-contract tests.
- `output/` — generated PDF (not committed).
- `.github/workflows/` — automated build and PDF checks.

The previous XeLaTeX source is retained temporarily as a migration reference; it is no longer part of the primary build path.

## Roadmap

1. **v0.1** — timestamped manuscript and temporal MetaPost illustration.
2. **v0.2** — six precomputed visual states.
3. **v0.3** — optional-content PDF layers and reader compatibility tests.
4. **v0.4** — MetaFont glyph design and font conversion to a Typst-compatible OpenType font.
5. **v0.5** — ML-conditioned glyph parameters and classifier-selected manuscript text.
6. **v1.0** — documented, reproducible digital-art publication.

## Status

Typst migration and tiny identity-model integration in progress. MetaFont is a required subsystem and its first identity typeface is wired into the build. Font conversion, Typst font discovery, visual fidelity, PDF embedding, and text extraction remain unverified until CI and PDF inspection pass. Reproducibility, typography, accessibility, and PDF-layer behaviour must be independently tested before being described as verified.
