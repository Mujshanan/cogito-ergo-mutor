# COGITO ERGO MUTOR
## The Sentient Manuscript

*Cogito, ergo mutor* — I think, therefore I change.

An experimental, scholarly-looking manuscript that records its own build time and transforms its generative lettering and illustration between editions.

![First-page preview of The Sentient Manuscript](preview/cover.png)

## Production architecture

The project uses four essential tools:

- **Python** — computes the edition state, trains and evaluates a tiny deterministic classifier, derives continuous glyph parameters, orchestrates the build, and records provenance.
- **MetaFont** — constructs the actual glyph outlines. The classifier probability vector controls pen width, horizontal scale, and slant.
- **MetaPost** — generates temporal vector illustrations from the same edition state.
- **Typst** — composes the manuscript and publishes the PDF using the generated MetaFont-derived font.

The pipeline is: Python model/state -> MetaFont glyph construction + MetaPost illustration -> TTF conversion -> Typst publication. The TTF is intended to preserve MetaFont-generated outlines; conversion fidelity and font embedding remain acceptance tests, not assumed facts.

## What the prototype does

- Computes a normalized temporal parameter from the build time in `Africa/Khartoum`.
- Supports frozen builds using `SOURCE_DATE_EPOCH` and live builds using the current clock.
- Retains the original three-class softmax-regression model from twelve authored synthetic examples as a historical baseline.
- Adds six-state Gaussian-hour and solar-conditioned MLP classifiers (4–16–6, seed 42), with versioned JSON weights and four blended glyph parameters.
- Runs an annual rule-versus-model comparison at 18:30 Africa/Khartoum, reporting agreement, disagreement, and Jensen–Shannon divergence; the result is model divergence, not accuracy.
- The legacy production build selects SURGE, MEMINI, or REDEO. The six-state classifier experiment covers AURORA, SURGE, MEMINI, REDEO, VESPER, and NOX.
- Uses the full probability vector to continuously condition MetaFont pen width, glyph width, and slant; the winning label alone does not determine the glyph geometry.
- Generates a temporal solar illustration in MetaPost.
- Composes the selectable manuscript text and generated identity lettering in Typst.
- Writes a manifest containing source hashes, generated-artifact hashes, model/training-data identity, Git revision, and tool versions.

The classifier is an artistic control system, not a model of consciousness, personality, or human psychology. The synthetic examples are not a scientifically validated dataset.

This is a **static PDF per build**. Python, MetaFont, and MetaPost do not execute inside a PDF reader. The document does not continuously change after it is opened. Optional-content layers and reader interactions remain future work, subject to compatibility tests.

## Build locally

Install Python 3.10+, Typst CLI, MetaPost, MetaFont/mftrace, FontForge, `epstopdf`, and Poppler tools. On Ubuntu:

```bash
sudo apt-get update
sudo apt-get install -y python3 python3-pip cargo texlive-metapost \
  texlive-font-utils mftrace fontforge potrace ghostscript poppler-utils qpdf
cargo install typst-cli --locked
python3 -m pip install -r requirements.txt
```

The root-level Python command is the user-facing interface. It creates the PDF and its provenance manifest in one execution.

Default frozen edition:

```bash
python3 run_pipeline.py
```

Live edition:

```bash
python3 run_pipeline.py --mode live
```

Choose the conditioning model (the default is the solar MLP):

```bash
python3 run_pipeline.py --model solar_mlp
python3 run_pipeline.py --model gaussian
```

Rebuild a fixed edition timestamp, including the regression timestamp used in CI:

```bash
python3 run_pipeline.py --mode live --timestamp '2026-12-13T20:19:00+02:00' --output editions/night-check.pdf
```

Choose a specific manuscript identity (this overrides the model's winning label and uses that identity's authored glyph profile):

```bash
python3 run_pipeline.py --identity AURORA
python3 run_pipeline.py --identity SURGE
python3 run_pipeline.py --identity MEMINI
python3 run_pipeline.py --identity REDEO
python3 run_pipeline.py --identity VESPER
python3 run_pipeline.py --identity NOX
```

Choose a custom PDF destination:

```bash
python3 run_pipeline.py --output editions/edition-001.pdf
```

Combine options:

```bash
python3 run_pipeline.py --mode frozen --identity MEMINI --output editions/memini.pdf
```

Use `python3 run_pipeline.py --help` to inspect the command-line options.

The default PDF is written to `output/sentient-manuscript.pdf`. The provenance and hash manifest is written to `build/run_manifest.json`.

## Tests and validation

```bash
python3 -m pytest -q
qpdf --check output/sentient-manuscript.pdf
pdffonts output/sentient-manuscript.pdf
pdftotext -layout output/sentient-manuscript.pdf -
```

Acceptance requires confirming that the generated Sentient font is embedded, the identity text remains extractable, and the font outlines visibly reflect the MetaFont parameters.

## Project structure

- `engine/` — six-state profiles, deterministic and solar MLP inference, saved model weights, and the archived synthetic classifier.
- `metafont/` — source glyph construction.
- `metapost/` — generative vector illustration.
- `typst/` — manuscript source, cited related-work section, bibliography rendering, and generated build state.
- `references.bib` — bibliography covering programmable type design, learned font representations, variable fonts, semantic typography, and reproducible research artifacts.
- `scripts/` — Python build orchestration and annual classifier-comparison experiment.
- `tests/` — production and isolated prototype contract tests.
- `prototype/` — optional Python-native Matplotlib PDF experiment; separate from the four-engine production build.
- `output/` — generated PDF (not committed).
- `.github/workflows/` — automated build and PDF checks.

The previous XeLaTeX source is retained temporarily as a migration reference; it is not part of the primary build path.

## Python-native prototype

An optional Matplotlib-based experiment lives in `prototype/`. It explores six temporal identities (AURORA, SURGE, MEMINI, REDEO, VESPER, NOX), Gaussian state affinities, blended visual parameters, and a hashed JSON edition record. It is not the production publisher and does not use MetaFont for its vector-path lettering. See [`prototype/README.md`](prototype/README.md).

## Roadmap

1. **Prototype** — timestamped manuscript, classifier, MetaPost scene, and MetaFont-generated identity lettering.
2. **Typography validation** — verify glyph coverage, metrics, visual fidelity, font embedding, and text extraction.
3. **Reproducibility** — compare independent frozen builds and normalize any remaining nondeterministic font/PDF metadata.
4. **Visual development** — expand the glyph repertoire and create more expressive classifier-conditioned styles.
5. **Reader interaction** — investigate optional-content PDF layers and compatibility across readers.
6. **Publication** — release a documented, reproducible digital-art experiment.

## Status

The six-state model-selection build, canonical hashed edition record, annual classifier-comparison experiment, and fixed-time night-edition regression are implemented on the development branch. Their acceptance remains conditional on the current CI run and the visual/font checks. MetaFont compilation, TTF conversion, Typst font discovery, visual fidelity, PDF embedding, and frozen-build reproducibility remain explicit validation gates.
