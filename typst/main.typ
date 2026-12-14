// The Sentient Manuscript — Typst edition.
#import "state.typ": build_timestamp, build_mode, state_coordinate, illustration_stroke, illustration_slant, identity, model_id, p_aurora, p_surge, p_memini, p_redeo, p_vesper, p_nox, glyph_width, glyph_slant, glyph_stroke_scale, glyph_sun_terminal, historical_state, historical_probability, gaussian_state, gaussian_probability, solar_state, solar_probability, edition_record_block

#set page(paper: "a4", margin: (x: 25mm, y: 23mm))
#set text(font: "Libertinus Serif", size: 11pt, fill: rgb("#24201d"))
#set par(justify: true, leading: 0.72em)
#set heading(numbering: none)
#show heading.where(level: 1): it => block(
  above: 1.2em, below: 0.55em,
  text(fill: rgb("#873b32"), weight: "semibold", size: 16pt)[#it.body],
)

#align(center)[
  #v(22mm)
  #text(fill: rgb("#873b32"), size: 15pt, weight: "medium", tracking: 2pt)[COGITO ERGO MUTOR]
  #v(9mm)
  #text(size: 29pt, weight: "bold")[The Sentient Manuscript]
  #v(5mm)
  #text(size: 12pt, style: "italic")[An experimental document that observes time and records its own transformations]
  #v(15mm)
  #image("../build/temporal_scene-1.svg", width: 82%)
  #v(1fr)
  #text(size: 10pt, weight: "semibold", tracking: 1pt)[EDITION RECORD]
  #v(2mm)
  #text(size: 9pt)[Compiled: #build_timestamp]
  #text(size: 9pt)[Civil time zone: Africa/Khartoum]
  #text(size: 9pt)[Build mode: #build_mode]
  #v(5mm)
  #text(style: "italic")[Cogito, ergo mutor.]
  #v(12mm)
]

#pagebreak()

= Prooemium

This manuscript is presented as an experiment in computational authorship. Its visible state is generated at compilation; it does not execute code while being read. The page therefore records a moment rather than continuously observing the reader.

= De Tempore

The solar figure is parameterized by a normalized state coordinate in $[0, 1]$, computed as the probability-weighted position of the six states in their declared order. Its stroke and slant are taken from the same applied glyph parameters used by MetaFont.

#align(center)[
  #table(
    columns: (1fr, 1fr), stroke: none, inset: 5pt,
    [Six-state coordinate], [#text(font: "DejaVu Sans Mono")[#state_coordinate]],
    [Applied glyph weight], [#text(font: "DejaVu Sans Mono")[#illustration_stroke]],
    [Applied glyph slant], [#text(font: "DejaVu Sans Mono")[#illustration_slant]°],
  )
]

A frozen edition derives its state from SOURCE_DATE_EPOCH. A live edition uses the current civil time in the declared time zone. The complete state is calculated once per build and reused by every generated component.

= Experimentum

The six-state classifier selects the manuscript's present state. In its deterministic baseline, Gaussian affinity of local hour to six state centres is normalized to a probability vector. The solar-conditioned variant is a small 4–16–6 multilayer perceptron trained on soft labels derived from idealized solar geometry for Khartoum. It is a distillation of an astronomical calculation, not evidence of understanding. The earlier twelve-example synthetic classifier is retained as a historical baseline: its labels encode the authors' intentions rather than measurements. No variant measures consciousness, mood, or identity.

#align(center)[
  #text(font: "Sentient", size: 22pt, weight: "regular", fill: rgb("#873b32"))[#identity]
  #table(
    columns: (1fr, 1fr), stroke: none, inset: 4pt,
    [AURORA], [#p_aurora],
    [SURGE], [#p_surge],
    [MEMINI], [#p_memini],
    [REDEO], [#p_redeo],
    [VESPER], [#p_vesper],
    [NOX], [#p_nox],
  )
]

The probabilities are a declared conditioning signal: they select the manuscript's displayed state and blend its glyph-construction parameters. The model identifier, seed where applicable, probability vector, blended parameters, timestamp, timezone, and SHA-256 digest are printed in the edition record.

= Six-State Classifier Experiment

The extended experimental state set is AURORA, SURGE, MEMINI, REDEO, VESPER, and NOX. Two six-state conditioning procedures are evaluated independently: a deterministic Gaussian-affinity rule over local-hour centres, and a seeded 4–16–6 multilayer perceptron distilled from idealized solar-elevation soft labels for Khartoum. The MLP uses four trigonometric solar-geometry features, a hyperbolic-tangent hidden layer, and a softmax output. Its weights are stored in the repository with seed 42. The six-state glyph profiles specify stroke weight, slant, solar-terminal treatment, and spacing; probability-weighted mixtures produce continuous construction parameters.

The annual comparison samples both procedures at 18:30 Africa/Khartoum for every date in the selected year. Agreement, disagreement, and mean Jensen–Shannon divergence describe differences between the procedures; they do not establish predictive accuracy because neither model is compared against an independent ground-truth identity. For 2026, the winning state agrees on all 365 dates (agreement 1.000), while the mean probability divergence is 0.141 bits.

At 20:19 Africa/Khartoum on 13 December 2026, the three procedures produce the following distinct outputs. The disagreement is preserved as an observation; no classifier is forced to inherit another's label.

#align(center)[
  #table(
    columns: (2.1fr, 1fr, 0.8fr),
    inset: 5pt, stroke: 0.35pt + rgb("#c9bdb4"),
    [Procedure], [Selected state], [Probability],
    [Legacy synthetic softmax · 12 authored examples], [#historical_state], [#historical_probability],
    [Deterministic Gaussian-hour rule], [#gaussian_state], [#gaussian_probability],
    [Solar-geometry MLP · 4–16–6], [#solar_state], [#solar_probability],
  )
]

The solar model's idealized elevation at this timestamp is −37.599°.

The six state prototypes are hand-authored design controls, not inferred psychological traits.

#align(center)[
  #table(
    columns: (1.2fr, 0.7fr, 0.7fr, 1fr, 0.7fr),
    inset: 3pt, stroke: 0.35pt + rgb("#c9bdb4"),
    [State], [Weight], [Slant], [Sun terminal], [Spacing],
    [AURORA], [0.950], [0.020], [0.900], [1.040],
    [SURGE], [1.120], [0.000], [0.750], [0.940],
    [MEMINI], [0.920], [0.000], [0.500], [1.000],
    [REDEO], [1.000], [0.120], [0.400], [0.940],
    [VESPER], [0.980], [0.080], [0.250], [1.060],
    [NOX], [1.080], [0.040], [0.100], [1.100],
  )
]

For the 2026 annual comparison at 18:30, the two procedures select VESPER on all 365 sampled dates (agreement 1.000; disagreement 0.000). Their probability distributions nevertheless differ: the mean Jensen–Shannon divergence is 0.141 bits, ranging from 0.106 to 0.169 bits. This is a quantitative measure of conditioning-signal divergence, not predictive accuracy.

#figure(
  image("../build/rule_vs_solar_annual.png", width: 100%),
  caption: [Daily Jensen–Shannon divergence between the Gaussian-hour rule and solar MLP at 18:30 Africa/Khartoum.]
)


#align(center)[
  #table(
    columns: (1fr, 1fr), stroke: none, inset: 4pt,
    [Glyph stroke multiplier], [#glyph_stroke_scale],
    [Glyph spacing multiplier], [#glyph_width],
    [Glyph slant tangent], [#glyph_slant],
    [Solar terminal parameter], [#glyph_sun_terminal],
  )
]

The chosen phrase is: #text(style: "italic")[#if identity == "AURORA" [I awaken at the edge of light.] else if identity == "SURGE" [I rise with the day.] else if identity == "MEMINI" [I remember the previous page.] else if identity == "REDEO" [I return under another name.] else if identity == "VESPER" [I remain where the light withdraws.] else [I persist without the sun.]]

= De Mutatione

The manuscript changes between editions, not within a static PDF viewer. A future edition may expose precomputed visual states through PDF optional-content groups. Such controls will be documented only after reader-level compatibility tests.

= De Memoria

The manuscript retains an edition record containing the timezone, timestamp, selected state, probability vector, blended glyph parameters, model identifier, seed, and canonical record digest. The digest is computed from UTF-8 JSON with lexicographically sorted keys and compact separators, before the digest field is added; probabilities and blended parameters are rounded to three decimal places in the record. The archive is not yet a memory in the human sense. It is, at present, a disciplined collection of previous states.

#box(width: 100%, inset: 7pt, stroke: 0.5pt + rgb("#b9aaa0"))[
  #text(size: 8pt, weight: "semibold")[EDITION RECORD — #model_id]
  #edition_record_block
]

= Observationes

The author has observed that the page has changed without receiving permission.

The manuscript declines to comment on this allegation.

This paragraph appears in the previous edition. The manuscript denies remembering it.


= Related Work: Parametric and Learned Typography

Programmable type design provides the historical foundation for this experiment. Knuth's account of METAFONT describes a language in which a typeface is specified through geometric constructions and parameters, while *Computer Modern Typefaces* documents the design results and their underlying system (@knuth1986metafont; @knuth1986cm). Haralambous demonstrates that METAFONT can also be used to parameterize existing PostScript designs, varying properties such as weight and width (@haralambous1993parametrization). These works motivate treating glyph construction as an explicit, inspectable part of the manuscript's build process.

Learned typography introduces a different approach to the relationship between character structure and visual style. Srivatsan et al. factor glyph content and font style into separate latent representations, then extend this direction to scalable reconstruction through dual latent manifolds (@srivatsan2019deep; @srivatsan2021scalable). More recent work explores neural variation of glyph outlines, differentiable variable-font systems, and semantic vector typography with explicit structural constraints (@benedek2026niv; @parikh2026differentiable; @yu2026vecdesigner). These studies provide relevant comparisons for future extensions in which a learned model could control a larger, structurally constrained glyph design space.

Typography also appears as a measurable surface of machine-generated text. *SurfacePrint* studies typographic and formatting features as signals for distinguishing language-model outputs (@zhang2026surfaceprint). The Agent-Native Research Artifact proposal, meanwhile, argues for preserving executable specifications, exploration history, and evidence alongside a research narrative (@liu2026ara). The latter informs this project's emphasis on build manifests and reproducible edition records.

The present implementation is deliberately narrower than neural font generation. Its classifier selects or blends parameters for a small, hand-authored MetaFont glyph family; it does not learn glyph geometry from a font corpus, infer a general typographic latent space, or claim that the manuscript possesses awareness. The cited neural methods are therefore related work and possible future directions, not descriptions of functionality already implemented.

= Conclusio

If two editions differ in appearance but share their text and construction rules, the question of whether they are the same manuscript remains open.

#v(1em)
#align(right)[#text(style: "italic", fill: rgb("#873b32"))[End of the present edition.]]

#bibliography("../references.bib", style: "ieee")
