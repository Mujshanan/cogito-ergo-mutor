# Python-native visual prototype

This directory contains an experimental, self-contained Python PDF generator.
It is deliberately separate from the production pipeline at the repository
root. It does **not** replace Python orchestration + MetaFont + MetaPost + Typst.

## Install

From the repository root:

```bash
python3 -m venv .venv-prototype
. .venv-prototype/bin/activate
python -m pip install -r prototype/requirements.txt
```

## Generate an edition

```bash
python prototype/python_native_edition.py
python prototype/python_native_edition.py --hour 13.0
python prototype/python_native_edition.py --hour 22 --tz Africa/Khartoum \
  --output prototype/output/nox.pdf
```

The script writes a PDF and a sibling JSON provenance record. The JSON record
contains the state probabilities, blended style parameters, source hash, PDF
hash, and a canonical record hash. Use `--record` to choose another record path.

## Model and limitations

The six states are AURORA, SURGE, MEMINI, REDEO, VESPER, and NOX. State
affinities are deterministic Gaussian functions of time-of-day. Their
normalized values are blended into continuous stroke weight, slant, sun, and
spacing parameters.

This is a deterministic rule-based classifier, **not trained machine learning**.
The letters are custom Matplotlib vector paths, **not MetaFont glyphs**. The
prototype is useful for visual experiments and parameter exploration; it is
not evidence of consciousness, psychology, or general intelligence.

The hour override makes the temporal input reproducible. For strict byte-for-byte
PDF reproducibility, pin the Python/Matplotlib/font environment and compare
independent builds; the provenance record does not itself guarantee that PDFs
from different environments will be identical.
