// The Sentient Manuscript — Typst edition.
#import "state.typ": build_timestamp, build_mode, temporal_h, stroke_weight, slant_degrees, identity, p_surge, p_memini, p_redeo, glyph_width, glyph_slant

#let glyph_stroke_scale = p_surge * 1.12 + p_memini * 0.92 + p_redeo * 1.00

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

The solar figure is parameterized by a normalized temporal coordinate $h in [0, 1]$. Its position, scale, and stroke weight are generated from the build timestamp.

#align(center)[
  #table(
    columns: (1fr, 1fr), stroke: none, inset: 5pt,
    [Temporal coordinate], [#text(font: "Libertinus Mono")[#temporal_h]],
    [Illustration stroke], [#text(font: "Libertinus Mono")[#stroke_weight]],
    [Illustration slant angle], [#text(font: "Libertinus Mono")[#slant_degrees]°],
  )
]

A frozen edition derives its state from SOURCE_DATE_EPOCH. A live edition uses the current civil time in the declared time zone. The complete state is calculated once per build and reused by every generated component.

= Experimentum

The tiny three-class classifier selects the manuscript's present identity. Its training corpus contains twelve synthetic examples authored for this artwork; the probabilities are model outputs, not measurements of consciousness.

#align(center)[
  #text(font: "Sentient", size: 22pt, weight: "regular", fill: rgb("#873b32"))[#identity]
  #table(
    columns: (1fr, 1fr), stroke: none, inset: 4pt,
    [SURGE], [#p_surge],
    [MEMINI], [#p_memini],
    [REDEO], [#p_redeo],
  )
]

The full probability vector continuously conditions the custom letterforms, rather than merely choosing a label. MetaFont applies the resulting pen width, horizontal scale, and slant to the glyph outlines.

#align(center)[
  #table(
    columns: (1fr, 1fr), stroke: none, inset: 4pt,
    [Glyph stroke multiplier], [#glyph_stroke_scale],
    [Glyph width scale], [#glyph_width],
    [Glyph slant tangent], [#glyph_slant],
  )
]

The chosen phrase is: #text(style: "italic")[#if identity == "SURGE" [I rise with the day.] else if identity == "MEMINI" [I remember the previous page.] else [I return under another name.]]

= De Mutatione

The manuscript changes between editions, not within a static PDF viewer. A future edition may expose precomputed visual states through PDF optional-content groups. Such controls will be documented only after reader-level compatibility tests.

= De Memoria

The manuscript retains an edition record: the timestamp, temporal coordinate, classifier probabilities, glyph parameters, and source hashes that governed its present appearance. The archive is not yet a memory in the human sense. It is, at present, a disciplined collection of previous states.

= Observationes

The author has observed that the page has changed without receiving permission.

The manuscript declines to comment on this allegation.

This paragraph appears in the previous edition. The manuscript denies remembering it.

= Conclusio

If two editions differ in appearance but share their text and construction rules, the question of whether they are the same manuscript remains open.

#v(1em)
#align(right)[#text(style: "italic", fill: rgb("#873b32"))[End of the present edition.]]
