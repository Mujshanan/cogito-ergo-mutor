// The Celestial Order — seven portrait presentation panels
// Build: typst compile presentation/panels.typ output/celestial-order-panels.pdf

#set page(
  width: 8.267in,
  height: 11.693in,
  margin: (left: 0.78in, right: 0.78in, top: 0.72in, bottom: 0.72in),
  fill: rgb("#f1e7d2"),
)
#set text(font: "Libertinus Serif", fill: rgb("#2b241e"))
#set par(leading: 0.9em, justify: false)

#let ink = rgb("#2b241e")
#let red = rgb("#873b32")
#let blue = rgb("#536675")
#let gold = rgb("#ad8b55")
#let pale = rgb("#d9c9a8")

#let frame(n) = [
  #place(top + left, dx: -0.43in, dy: -0.37in)[
    #rect(width: 7.407in, height: 10.953in, stroke: 0.55pt + gold, radius: 1pt)
  ]
  #place(top + left, dx: -0.34in, dy: -0.28in)[
    #rect(width: 7.227in, height: 10.773in, stroke: 0.25pt + pale, radius: 1pt)
  ]
  #place(bottom + right, dx: 0.0in, dy: 0.0in)[
    #text(font: "DejaVu Sans Mono", size: 7pt, fill: blue)[FOLIO #n]
  ]
]

#let heading(n, title, subtitle) = [
  #text(font: "DejaVu Sans Mono", size: 8pt, tracking: 1.1pt, fill: red)[PANEL #n  /  THE CELESTIAL ORDER]
  #v(0.18in)
  #text(size: 27pt, weight: "regular")[#title]
  #v(0.10in)
  #text(size: 10pt, style: "italic", fill: blue)[#subtitle]
  #v(0.18in)
  #rect(width: 100%, height: 0.8pt, fill: gold)
  #v(0.22in)
]

#let caption(label, note) = [
  #v(0.10in)
  #text(font: "DejaVu Sans Mono", size: 8pt, tracking: 0.6pt, fill: red)[#label]
  #v(0.05in)
  #text(size: 9.5pt, fill: blue)[#note]
]

#let bodytext(body) = text(size: 12pt, fill: ink)[#body]

#frame("02")
#heading("02", "The Question", "How can the heavens be described, measured, and interpreted?")
#align(center)[#text(size: 14pt, style: "italic")[“What can be known by observation, and what is constructed by model?”]]
#v(0.16in)
#align(center)[#image("figures/question.svg", width: 4.65in)]
#v(0.16in)
#v(0.28in)
#bodytext[
The study of the heavens joined several kinds of work: observing recurring appearances, measuring angles and intervals, constructing geometrical descriptions, and interpreting what celestial configurations were thought to signify.
]
#v(0.16in)
#bodytext[
This presentation follows those activities as a history of learning. It does not treat historical astrological predictions as scientifically established.
]
#caption("HISTORICAL FRAME", "A modern visual sequence inspired by al-Bīrūnī’s 1029 instructional work; not a reconstruction of its original chapter order.")
#pagebreak()

#frame("03")
#heading("03", "The Language of Measurement", "Geometry, number, ratio, and angular measure")
#align(center)[#image("figures/measurement.svg", width: 4.65in)]
#v(0.16in)
#caption("A GEOMETRICAL VOCABULARY", "Circle • arc • chord • angle • proportion")
#v(0.22in)
#grid(columns: (1fr, 1fr), gutter: 0.16in,
  [#text(size: 19pt, fill: red)[360°] #v(0.05in) #bodytext[One complete revolution, divided into degrees.],
  ],
  [#text(size: 19pt, fill: red)[1 : 2] #v(0.05in) #bodytext[A ratio expresses a relation between magnitudes.],
  ],
  [#text(size: 19pt, fill: red)[r] #v(0.05in) #bodytext[A radius links the centre to every point on a circle.],
  ],
  [#text(size: 19pt, fill: red)[∠] #v(0.05in) #bodytext[An angle describes separation around a reference point.],
  ],
)
#v(0.22in)
#bodytext[
Number makes comparison possible; geometry makes spatial relations explicit. Tables, instruments, and diagrams turn these abstractions into repeatable procedures.
]

#pagebreak()

#frame("04")
#heading("04", "The Architecture of the Heavens", "A spherical framework for locating celestial appearances")
#align(center)[#image("figures/celestial-sphere.svg", width: 4.65in)]
#v(0.16in)
#caption("REFERENCE CIRCLES AND PLANES", "Schematic celestial sphere; orientation is illustrative, not a scale rendering.")
#v(0.18in)
#grid(columns: (1fr, 1fr), gutter: 0.14in,
  [#bodytext[*Celestial poles*#linebreak()Points where the rotation axis meets the sphere.]],
  [#bodytext[*Celestial equator*#linebreak()Projection of Earth's equatorial plane.]],
  [#bodytext[*Horizon*#linebreak()The observer’s local boundary between sky and ground.]],
  [#bodytext[*Meridian*#linebreak()A great circle through the poles and local zenith.]],
  [#bodytext[*Ecliptic*#linebreak()The apparent annual path of the Sun on the celestial sphere.]],
  [#bodytext[*Zenith*#linebreak()The point directly above the observer.]],
)
#caption("HISTORICAL CAUTION", "Historical cosmological descriptions are presented in their own conceptual setting; modern astronomy uses different physical explanations.")
#pagebreak()

#frame("05")
#heading("05", "Motions and Models", "How mathematical constructions represented apparent motion")
#align(center)[#image("figures/planetary-model.svg", width: 4.65in)]
#v(0.16in)
#caption("DEFERENT AND EPICYCLE", "A schematic of a historical geometrical device used in some planetary models; not a modern orbit diagram.")
#v(0.2in)
#bodytext[
Astronomers developed mathematical models to organise observations of changing planetary positions. In some traditions, combinations of circular motions—such as deferents and epicycles—provided a calculational account of apparent irregularities.
]
#v(0.16in)
#bodytext[
A model is a structured representation: its geometrical success must not be confused with a literal picture of the physical mechanism.
]
#caption("INTERPRETIVE KEY", "Historical mathematical model ≠ modern physical account of planetary motion.")
#pagebreak()

#frame("06")
#heading("06", "Instruments, Time and Observation", "From measured altitude to calendars and celestial events")
#align(center)[#image("figures/astrolabe.svg", width: 4.65in)]
#v(0.16in)
#caption("ASTROLABE — SCHEMATIC", "A conceptual instrument study; not a fabrication drawing or a claim about one specific surviving instrument.")
#v(0.18in)
#grid(columns: (1fr, 1fr), gutter: 0.14in,
  [#bodytext[*Timekeeping*#linebreak()Calendars relate cycles and dates to observed celestial patterns.]],
  [#bodytext[*Eclipses*#linebreak()Prediction depends on modelling the geometry of Sun, Earth, and Moon.]],
  [#bodytext[*Parallax*#linebreak()A change in apparent direction caused by a change in viewpoint.]],
  [#bodytext[*Altitude*#linebreak()Angular height above a chosen horizon.]],
)
#v(0.18in)
#bodytext[
Instruments connect geometrical knowledge to observation. Their scales and procedures require careful historical identification; this page uses a schematic rather than an unverified reconstruction.
]

#pagebreak()

#frame("07")
#heading("07", "From Calculation to Interpretation", "A historical boundary between computed positions and astrological judgment")
#grid(columns: (1fr, 0.12fr, 1fr), gutter: 0.10in,
  [#rect(width: 100%, height: 1.05in, fill: rgb("#e7dcc4"), stroke: 0.65pt + gold, radius: 2pt)
   #align(center + horizon)[#text(size: 14pt, fill: blue)[CALCULATION]]
   #align(center)[#text(size: 9pt)[Positions • angles • cycles]],
  ],
  [#align(center)[#text(size: 18pt, fill: red)[→]]],
  [#rect(width: 100%, height: 1.05in, fill: rgb("#e7dcc4"), stroke: 0.65pt + gold, radius: 2pt)
   #align(center + horizon)[#text(size: 14pt, fill: red)[INTERPRETATION]]
   #align(center)[#text(size: 9pt)[Meaning • doctrine • judgment]],
  ],
)
#v(0.30in)
#bodytext[
Historical works could place mathematical astronomy and judicial astrology within a shared field of learning. Yet calculating a celestial configuration and assigning it a human or terrestrial meaning are different intellectual operations.
]
#v(0.16in)
#bodytext[
This presentation describes astrological doctrines as part of the history of ideas. Their causal and predictive claims are not established scientific knowledge.
]
#caption("READING DISTINCTION", "A computed position is a result within a mathematical procedure; an astrological judgment adds an interpretive doctrine.")
#pagebreak()

#frame("08")
#heading("08", "Colophon", "A changing manuscript")
#align(center)[#image("figures/colophon.svg", width: 4.65in)]
#v(0.16in)
#v(0.28in)
#align(center)[
  #text(size: 20pt, style: "italic")[Cogito, ergo mutor.]
  #v(0.16in)
  #text(size: 11pt, fill: blue)[I think; therefore I change.]
]
#v(0.30in)
#bodytext[
The heavens were measured, modelled, and interpreted. This presentation records a history of methods and ideas while remaining open to correction as its sources, diagrams, and visual state are refined.
]
#v(0.18in)
#bodytext[
The manuscript’s changing states are a designed metaphor, not a claim of consciousness.
]
#caption("HISTORICAL ANCHOR", "Abū Rayḥān al-Bīrūnī, Kitāb al-Tafhīm li-awāʾil ṣināʿat al-tanjīm (Ghazna, 420 AH / 1029 CE).")

