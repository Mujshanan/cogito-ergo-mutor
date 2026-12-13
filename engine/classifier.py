"""Tiny deterministic multinomial classifier for manuscript identity.

The training examples are deliberately synthetic and authored for this artwork.
This is an experimental 3-class model, not a claim about human psychology.
"""
from __future__ import annotations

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
    probabilities = _softmax([
        sum(wi * xi for wi, xi in zip(row, x)) for row in weights
    ])
    winner = max(range(len(LABELS)), key=probabilities.__getitem__)
    return {
        "identity": LABELS[winner],
        "probabilities": {
            label: round(probabilities[i], 12)
            for i, label in enumerate(LABELS)
        },
        "model": "softmax-regression-3x3-v1",
        "training_examples": len(TRAINING),
        "training_data": "synthetic-artwork-corpus",
    }
