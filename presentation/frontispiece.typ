// The Celestial Order — vertical presentation frontispiece
// A4 portrait page. Build with:
// typst compile presentation/frontispiece.typ output/celestial-order-frontispiece.pdf

#set page(
  width: 8.267in,
  height: 11.693in,
  margin: 0pt,
  fill: rgb("#f1e7d2"),
)
#set text(font: "Libertinus Serif", fill: rgb("#2b241e"))
#set par(leading: 0.8em)

#let ink = rgb("#2b241e")
#let red = rgb("#873b32")
#let blue = rgb("#536675")
#let gold = rgb("#ad8b55")

// Fine double folio frame.
#place(top + left, dx: 0.28in, dy: 0.28in)[
  #rect(width: 7.707in, height: 11.133in, stroke: 0.65pt + gold, radius: 1pt)
]
#place(top + left, dx: 0.37in, dy: 0.37in)[
  #rect(width: 7.527in, height: 10.953in, stroke: 0.25pt + rgb("#c7b48e"), radius: 1pt)
]

// Imprint and title field.
#place(top + left, dx: 0.55in, dy: 0.92in)[
  #box(width: 7.167in)[
    #align(center)[
      #text(font: "DejaVu Sans Mono", size: 7.5pt, tracking: 1.3pt, fill: red)[COGITO ERGO MUTOR  /  A MANUSCRIPT EXPERIMENT]
    ]
  ]
]
#place(top + left, dx: 0.55in, dy: 1.55in)[
  #box(width: 7.167in)[
    #align(center)[#text(size: 29pt, weight: "regular")[The Celestial Order]]
  ]
]
#place(top + left, dx: 0.55in, dy: 2.18in)[
  #box(width: 7.167in)[
    #align(center)[#text(size: 13pt, style: "italic", fill: red)[De Ordine Caelesti]]
  ]
]
#place(top + left, dx: 1.45in, dy: 2.72in)[
  #rect(width: 5.367in, height: 1pt, fill: gold)
]
#place(top + left, dx: 0.80in, dy: 3.00in)[
  #box(width: 6.667in)[
    #align(center)[
      #text(size: 10pt, fill: blue)[A visual history of describing, measuring,]
      #linebreak()
      #text(size: 10pt, fill: blue)[and interpreting the heavens.]
    ]
  ]
]

// Central geometrical celestial emblem.
#place(center, dy: 0.45in)[
  #circle(radius: 2.05in, stroke: 0.8pt + ink, fill: none)
]
#place(center, dy: 0.45in)[
  #circle(radius: 1.87in, stroke: 0.35pt + gold, fill: none)
]
#place(center, dy: 0.45in)[
  #circle(radius: 1.43in, stroke: 0.7pt + red, fill: none)
]
#place(center, dy: 0.45in)[
  #circle(radius: 1.22in, stroke: 0.35pt + blue, fill: none)
]
#place(center, dy: 0.45in)[
  #circle(radius: 0.62in, stroke: 0.55pt + gold, fill: none)
]
#place(center, dy: 0.45in)[
  #circle(radius: 0.075in, fill: red, stroke: none)
]

// Axes and diagonal construction lines.
#place(center, dy: 0.45in)[
  #line(start: (-2.18in, 0pt), end: (2.18in, 0pt), stroke: 0.35pt + gold)
]
#place(center, dy: 0.45in)[
  #line(start: (0pt, -2.18in), end: (0pt, 2.18in), stroke: 0.35pt + gold)
]
#place(center, dy: 0.45in)[
  #line(start: (-1.48in, -1.48in), end: (1.48in, 1.48in), stroke: 0.25pt + blue)
]
#place(center, dy: 0.45in)[
  #line(start: (-1.48in, 1.48in), end: (1.48in, -1.48in), stroke: 0.25pt + blue)
]

// Four cardinal markers.
#place(center, dy: 0.45in)[
  #place(top)[#circle(radius: 0.045in, fill: red, stroke: none)]
  #place(bottom)[#circle(radius: 0.045in, fill: red, stroke: none)]
  #place(left)[#circle(radius: 0.045in, fill: red, stroke: none)]
  #place(right)[#circle(radius: 0.045in, fill: red, stroke: none)]
]

// Historical attribution and folio.
#place(bottom + left, dx: 0.72in, dy: -1.55in)[
  #box(width: 6.827in)[
    #align(center)[
      #text(size: 10pt, fill: ink)[Inspired by the astronomical learning of al-Biruni]
      #v(0.16in)
      #text(size: 8pt, style: "italic", fill: red)[Cogito, ergo mutor.]
    ]
  ]
]
#place(bottom + right, dx: -0.65in, dy: -0.62in)[
  #text(font: "DejaVu Sans Mono", size: 7pt, fill: blue)[FOLIO 01]
]
