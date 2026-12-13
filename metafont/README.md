# MetaFont lettering subsystem

MetaFont is a required component of the intended artistic system.

Its role is to construct the actual glyph outlines from parameterized pen
geometry. Python supplies the classifier-selected identity and typographic
parameters; MetaFont uses those parameters to generate the corresponding
letterforms. Typst assembles the resulting text and page.

## Conversion constraint

MetaFont's native outputs are bitmap font data and TFM metrics. Typst accepts
OpenType/TrueType font files through its font search path. The planned
conversion experiment is MetaFont -> GF/PK -> mftrace -> TTF, with FontForge
available for post-processing. This route must be tested for glyph fidelity,
metrics, embedding, and text extraction before it becomes a required release
gate. mftrace documents TTF output when FontForge is installed:
https://github.com/hanwen/mftrace

Do not substitute an unrelated font and claim that MetaFont generated it.
Until the conversion gate passes, the MetaFont subsystem is explicitly
experimental and the manuscript must disclose that limitation.
