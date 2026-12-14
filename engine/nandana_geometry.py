"""Deterministic spherical-horizon reconstruction for the Nandana record.

The model assumes a spherical Earth, a radial mountain-height measurement,
a straight tangent sightline, and a dip angle measured below the local
horizontal. It does not model refraction, terrain, instrument error, or
uncertainty not supplied by the historical sources.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass
import math


@dataclass(frozen=True)
class RadiusResult:
    height_cubits: float
    dip_arcminutes: float
    radius_cubits: float
    d_radius_d_height: float
    d_radius_d_dip_arcminute: float
    relative_sensitivity_height: float
    relative_sensitivity_dip_arcminute: float


def radius_from_horizon_dip(height: float, dip_arcminutes: float) -> RadiusResult:
    """Compute R = h*cos(alpha)/(1-cos(alpha)) and analytic sensitivities."""
    if not math.isfinite(height) or height <= 0:
        raise ValueError("height must be finite and positive")
    if not math.isfinite(dip_arcminutes) or not 0 < dip_arcminutes < 90 * 60:
        raise ValueError("dip_arcminutes must be finite and between 0 and 5400")

    alpha = math.radians(dip_arcminutes / 60.0)
    cosine = math.cos(alpha)
    sine = math.sin(alpha)
    denominator = 1.0 - cosine
    radius = height * cosine / denominator

    # Partial derivatives with alpha expressed in radians, then convert
    # the angular derivative to the caller's arcminute unit.
    d_radius_d_height = cosine / denominator
    d_radius_d_alpha = -height * sine / (denominator * denominator)
    d_radius_d_arcminute = d_radius_d_alpha * math.pi / 10800.0

    return RadiusResult(
        height_cubits=height,
        dip_arcminutes=dip_arcminutes,
        radius_cubits=radius,
        d_radius_d_height=d_radius_d_height,
        d_radius_d_dip_arcminute=d_radius_d_arcminute,
        relative_sensitivity_height=(height / radius) * d_radius_d_height,
        relative_sensitivity_dip_arcminute=(
            dip_arcminutes / radius
        ) * d_radius_d_arcminute,
    )


def radius_from_half_angle(height: float, dip_arcminutes: float) -> float:
    """Independent half-angle identity: R = h*(1/(2*sin²(alpha/2))-1)."""
    if not math.isfinite(height) or height <= 0:
        raise ValueError("height must be finite and positive")
    if not math.isfinite(dip_arcminutes) or not 0 < dip_arcminutes < 90 * 60:
        raise ValueError("dip_arcminutes must be finite and between 0 and 5400")
    half_alpha = math.radians(dip_arcminutes / 60.0) / 2.0
    sine_half = math.sin(half_alpha)
    return height * (1.0 / (2.0 * sine_half * sine_half) - 1.0)


def result_dict(result: RadiusResult) -> dict[str, float]:
    """Return a JSON-ready result with stable field names."""
    return asdict(result)
