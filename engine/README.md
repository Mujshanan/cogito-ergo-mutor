# Six-state classifier engine

The active state vocabulary is AURORA, SURGE, MEMINI, REDEO, VESPER, and NOX. Authored glyph prototypes live in `state_profiles.json` and define weight, slant, sun-terminal treatment, and spacing. The classifier returns a six-element probability vector; its probability-weighted profile mixture supplies continuous glyph parameters.

Two model variants are available:

- `gaussian_hour_v1`: deterministic Gaussian affinities to six local-hour centres.
- `solar_mlp_4x16x6_v1`: a 4–16–6 multilayer perceptron using four trigonometric solar-geometry features, trained on idealized Khartoum solar-elevation soft labels. Seed 42 and trained weights are stored in `solar_mlp_weights.json`.

Run the annual comparison with `python scripts/compare_classifiers.py --year 2026 --hour 18.5`. It writes daily probability vectors, agreement and disagreement rates, mean Jensen–Shannon divergence, a night-check report, and the annual figure. This is a comparison of conditioning procedures, not an accuracy evaluation against ground truth.

The original twelve-example three-class softmax classifier remains available as `synthetic_softmax_v1` for historical comparison only. None of these models measures mood, consciousness, or human identity.

## Historical source mode

The al-Biruni mode is a source-conditioned visual encoding, not a historical-observation simulator. Its first record describes the geared lunar calendar (moon box) in *Isti'ab al-wujuh al-mumkina fi sanat al-asturlab*. This is a different work from *Kitab al-Tafhim*.

Run the edition with:

```bash
python run_pipeline.py --mode frozen --source biruni
```

The source record is `research/records/al-biruni-mechanical-calendar.json`; its structure is described by `research/schemas/historical-observation.schema.json`. The edition's release timestamp remains the frozen build timestamp. The historical record has no asserted composition date or observation timestamp. Its source digest and identifier are included in the edition record and build manifest.

The six-state vector is produced by the deterministic `biruni_mechanical_calendar_visual_v1` adapter. Its channels are documented feature encodings (gear count, odd-tooth fraction, and relative cycle comparisons). The normalized values are used only as an artistic control signal. They are not probabilities of historical truth, confidence estimates, or claims about al-Biruni's mental state.