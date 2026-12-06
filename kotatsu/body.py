"""Shared anthropometric body model for the 3-D view's people (kotatsu/sleeper.py and kotatsu/scenes.py).

Segment lengths and radii are fractions of stature H (Winter, Biomechanics and Motor Control of Human
Movement), scaled in girth by g so the body's volume matches its mass at 1010 kg/m3. Every emitted part
carries an explicit "name" ("head", "torso", "hips", "neck", "arm", "hand", "leg", "foot") so clipping and
scene code never have to guess what a part is from its material or shape.
"""
from __future__ import annotations

import math

SEGMENTS = {
    "thigh": 0.245, "shank": 0.246, "foot": 0.152,
    "upper_arm": 0.186, "forearm": 0.146, "hand": 0.108,
    "r_thigh": 0.040, "r_shank": 0.026,
    "r_upper": 0.026, "r_fore": 0.020, "r_neck": 0.030,
    "pelvis_r": (0.061, 0.097, 0.085),   # depth (x), half-width (y), half-height (z)
    "chest_r": (0.069, 0.105, 0.130),
    "head_r": (0.055, 0.044, 0.064),
    "hand_r": (0.054, 0.026, 0.012),
}


class Builder:
    """Collects named capsules and ellipsoids for one figure."""

    def __init__(self, H: float, g: float):
        self.H = H
        self.g = g
        self.parts: list[dict] = []

    def cap(self, name: str, a, b, r: float, mat: str) -> None:
        self.parts.append({"name": name, "kind": "capsule",
                           "a": [float(v) for v in a], "b": [float(v) for v in b], "r": float(r), "mat": mat})

    def ell(self, name: str, c, r, mat: str, yaw: float = 0.0, pitch: float = 0.0, roll: float = 0.0) -> None:
        q = {"name": name, "kind": "ellipsoid",
             "c": [float(v) for v in c], "r": [float(v) for v in r], "yaw": float(yaw), "mat": mat}
        if abs(pitch) > 1e-6:
            q["pitch"] = float(pitch)
        if abs(roll) > 1e-6:
            q["roll"] = float(roll)
        self.parts.append(q)


def volume(parts: list[dict]) -> float:
    """Total volume (mm3) of a figure's capsules and ellipsoids."""
    v = 0.0
    for q in parts:
        if q["kind"] == "capsule":
            ln = math.dist(q["a"], q["b"])
            v += math.pi * q["r"] ** 2 * ln + 4 / 3 * math.pi * q["r"] ** 3
        else:
            v += 4 / 3 * math.pi * q["r"][0] * q["r"][1] * q["r"][2]
    return v
