# Tiny identity model

The manuscript uses a deliberately small three-class softmax-regression model.
It is trained deterministically from 12 hand-authored synthetic examples and
classifies the current temporal inputs as SURGE, MEMINI, or REDEO.

This is a generative-art mechanism, not a scientifically validated model of
mood, consciousness, or human identity. The training corpus and fixed training
procedure are versioned in source so a frozen build can reproduce its result.

The model chooses the manuscript's identity and phrase. MetaFont is intended
to construct the letterforms used to render that text; it is not being treated
as a natural-language model.
