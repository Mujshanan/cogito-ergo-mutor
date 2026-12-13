// The Celestial Order — presentation frontispiece
// Standalone 16:9 Typst page. Build with:
// typst compile presentation/frontispiece.typ output/celestial-order-frontispiece.pdf

#set page(
  width: 13.333in,
  height: 7.5in,
  margin: 0pt,
  fill: rgb("#f1e7d2"),
)
#set text(font: "Libertinus Serif", fill: rgb("#2b241e"))
#set par(leading: 0.78em)

#let ink = rgb("#2b241e")
#let red = rgb("#873b32")
#let blue = rgb("#536675")
#let gold = rgb("#ad8b55")
#let paper = rgb("#f1e7d2")

// Fine outer folio frame.
#place(top + left, dx: 0.34in, dy: 0.30in)[
  #rect(width: 12.65in, height: 6.90in, stroke: 0.65pt + gold, radius: 1pt)
]
#place(top + left, dx: 0.43in, dy: 0.39in)[
  #rect(width: 12.47in, height: 6.72in, stroke: 0.25pt + rgb("#c7b48e"), radius: 1pt)
]

// Left title field.
#place(top + left, dx: 1.12in, dy: 1.18in)[
  #text(font: "DejaVu Sans Mono", size: 8pt, tracking: 1.5pt, fill: red)[COGITO ERGO MUTOR  /  A MANUSCRIPT EXPERIMENT]
]
#place(top + left, dx: 1.10in, dy: 2.05in)[
  #text(size: 31pt, weight: "regular")[The Celestial]
]
#place(top + left, dx: 1.10in, dy: 2.64in)[
  #text(size: 31pt, weight: "regular")[Order]
]
#place(top + left, dx: 1.13in, dy: 3.43in)[
  #text(size: 13pt, style: "italic", fill: red)[De Ordine Caelesti]
]
#place(top + left, dx: 1.13in, dy: 4.08in)[
  #rect(width: 2.65in, height: 1.1pt, fill: gold)
]
#place(top + left, dx: 1.13in, dy: 4.38in)[
  #text(size: 10.5pt, fill: blue)[A visual history of describing,]
]
#place(top + left, dx: 1.13in, dy: 4.66in)[
  #text(size: 10.5pt, fill: blue)[measuring, and interpreting the heavens.]
]
#place(bottom + left, dx: 1.13in, dy: -0.83in)[
  #text(size: 8pt, fill: ink)[Inspired by the astronomical learning of al-Biruni]
]

// Celestial diagram: concentric engraved circles and geometric axes.
#place(center, dx: 3.05in, dy: 0.03in)[
  #circle(radius: 2.12in, stroke: 0.8pt + ink, fill: none)
]
#place(center, dx: 3.05in, dy: 0.03in)[
  #circle(radius: 1.94in, stroke: 0.35pt + gold, fill: none)
]
#place(center, dx: 3.05in, dy: 0.03in)[
  #circle(radius: 1.48in, stroke: 0.7pt + red, fill: none)
]
#place(center, dx: 3.05in, dy: 0.03in)[
  #circle(radius: 1.27in, stroke: 0.35pt + blue, fill: none)
]
#place(center, dx: 3.05in, dy: 0.03in)[
  #circle(radius: 0.66in, stroke: 0.55pt + gold, fill: none)
]
#place(center, dx: 3.05in, dy: 0.03in)[
  #circle(radius: 0.08in, fill: red, stroke: none)
]

// Cardinal axes and diagonal construction lines.
#place(center, dx: 3.05in, dy: 0.03in)[
  #line(start: (-2.28in, 0pt), end: (2.28in, 0pt), stroke: 0.35pt + gold, fill: none)
]
#place(center, dx: 3.05in, dy: 0.03in)[
  #line(start: (0pt, -2.28in), end: (0pt, 2.28in), stroke: 0.35pt + gold, fill: none)
]
#place(center, dx: 3.05in, dy: 0.03in)[
  #line(start: (-1.55in, -1.55in), end: (1.55in, 1.55in), stroke: 0.25pt + blue)
]
#place(center, dx: 3.05in, dy: 0.03in)[
  #line(start: (-1.55in, 1.55in), end: (1.55in, -1.55in), stroke: 0.25pt + blue)
]

// Four small orbital markers.
#place(center, dx: 3.05in, dy: 0.03in)[
  #circle(radius: 2.12in, stroke: none)
  #place(center + top)[#circle(radius: 0.045in, fill: red, stroke: none)]
  #place(center + bottom)[#circle(radius: 0.045in, fill: red, stroke: none)]
  #place(center + left)[#circle(radius: 0.045in, fill: red, stroke: none)]
  #place(center + right)[#circle(radius: 0.045in, fill: red, stroke: none)]
]

// Marginal labels and folio.
#place(top + right, dx: -1.12in, dy: 1.18in)[
  #align(right)[#text(font: "DejaVu Sans Mono", size: 7pt, fill: blue)[SPHAERA / I]]
]
#place(bottom + right, dx: -1.12in, dy: -0.84in)[
  #align(right)[#text(font: "DejaVu Sans Mono", size: 7pt, fill: blue)[FIG. 01  ·  FRONTISPIECE]]
]
#place(bottom + center, dy: -0.43in)[
  #text(size: 8pt, style: "italic", fill: red)[Cogito, ergo mutor.]
]
