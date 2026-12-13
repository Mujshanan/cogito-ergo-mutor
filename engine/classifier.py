"""Tiny deterministic classifier for the manuscript's generated identity.

The synthetic corpus is authored for this artwork. The model is not a model
of consciousness, personality, or human psychology. Its probability vector
also continuously conditions MetaFont's glyph construction parameters.
"""
from __future__ import annotations

import hashlib
import json
import math

LABELS = ("SURGE", "MEMINI", "REDEO")
# (time-of-day fraction, day-of-month fraction, label index)
TRAINING = (
    (0.05, 0.10, 1), (0.15, 0.25, 1), (0.25, 0.80, 1),
    (0.35, 0.20, 0), (0.45, 0.35, 0), (0.55, 0.60, 0),
    (0.65, 0.15, 2), (0.80, 0.45, 2), (0.95, 0.90, 2),
    (0.10, 0.95, 1), (0.72, 0.75, 2), (0.50, 0.05, 0),
)
FEATURES = 3  # bias, time of day, day of month

# (stroke multiplier, horizontal scale, MetaFont slant tangent).
# These are artistic controls, not inferred psychological properties.
GLYPH_PROFILES = {
    "SURGE": (1.12, 1.06, 0.00),
    "MEMINI": (0.92, 1.00, 0.00),
    "REDEO": (1.00, 0.94, 0.12),
}


def _softmax(logits: list[float]) -> list[float]:
    peak = max(logits)
    exps = [math.exp(x - peak) for x in logits]
    total = sum(exps)
    return [x / total for x in exps]


def train(steps: int = 700, rate: float = 0.35) -> list[list[float]]:
    """Train a tiny softmax regression model deterministically from zero weights."""
    weights = [[0.0] * FEATURES for _ in LABELS]
    for _ in range(steps):
        gradients = [[0.0] * FEATURES for _ in LABELS]
        for tod, day, target in TRAINING:
            x = (1.0, tod, day)
            probabilities = _softmax([
                sum(wi * xi for wi, xi in zip(row, x)) for row in weights
            ])
            for label in range(len(LABELS)):
                error = probabilities[label] - (1.0 if label == target else 0.0)
                for j, value in enumerate(x):
                    gradients[label][j] += error * value / len(TRAINING)
        for label in range(len(LABELS)):
            for j in range(FEATURES):
                weights[label][j] -= rate * gradients[label][j]
    return weights


def predict(tod: float, day_fraction: float) -> dict:
    if not (0.0 <= tod <= 1.0 and 0.0 <= day_fraction <= 1.0):
        raise ValueError("Classifier inputs must be normalized to [0, 1].")
    weights = train()
    x = (1.0, tod, day_fraction)
    raw = _softmax([
        sum(wi * xi for wi, xi in zip(row, x)) for row in weights
    ])
    probabilities = {
        label: round(raw[i], 12) for i, label in enumerate(LABELS)
    }
    winner = max(range(len(LABELS)), key=raw.__getitem__)

    # Expected style is a continuous mixture of all three class profiles.
    glyph_parameters = {
        key: round(sum(raw[i] * GLYPH_PROFILES[label][j]
                       for i, label in enumerate(LABELS)), 12)
        for j, key in enumerate(
            ("stroke_scale", "width_scale", "slant_tangent")
        )
    }
    training_payload = json.dumps(TRAINING, separators=(",", ":"))
    return {
        "identity": LABELS[winner],
        "probabilities": probabilities,
        "glyph_parameters": glyph_parameters,
        "model": "softmax-regression-3x3-v2",
        "training_examples": len(TRAINING),
        "training_data": "synthetic-artwork-corpus",
        "training_data_sha256": hashlib.sha256(
            training_payload.encode("utf-8")
        ).hexdigest(),
    }
