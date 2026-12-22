"""Deflection of a stepped shaft, with support movement separated from bending.

A dial gauge under a loaded shaft reads bending plus any movement of the supports.
Comparing that reading with beam theory for rigid supports makes the shaft look softer
than it is. These functions predict the shaft and remove the support movement.
Units: N, mm and MPa.
"""

from __future__ import annotations

import numpy as np


def second_moment(diameter: float) -> float:
    """Second moment of area (mm^4) of a solid round section."""
    return np.pi * diameter**4 / 64


def point_load_deflection(
    x, span: float, load: float, at: float, modulus: float, inertia: float
) -> np.ndarray:
    """Exact downward deflection of a uniform, simply supported beam with one load."""
    if not 0 < at < span:
        raise ValueError("the load must lie between the supports")
    x = np.asarray(x, dtype=float)
    b = span - at
    left = load * b * x * (span**2 - b**2 - x**2) / (6 * span * modulus * inertia)
    y = span - x
    right = load * at * y * (span**2 - at**2 - y**2) / (6 * span * modulus * inertia)
    return np.where(x <= at, left, right)


def solve_shaft(
    positions,
    diameters,
    loads: dict[float, float],
    supports: tuple[float, float],
    modulus: float = 207_000.0,
    support_stiffness: float | None = None,
    elements_per_section: int = 8,
) -> tuple[np.ndarray, np.ndarray]:
    """Return position and downward deflection of a stepped shaft by finite elements.

    ``positions`` are the section ends, one more than ``diameters``. ``loads`` maps
    position to downward force. ``support_stiffness`` (N/mm) lets the supports yield;
    leave it out for rigid supports.
    """
    ends = np.asarray(positions, dtype=float)
    diameters = np.asarray(diameters, dtype=float)
    if ends.size != diameters.size + 1 or np.any(np.diff(ends) <= 0) or np.any(diameters <= 0):
        raise ValueError("positions must increase and number one more than the diameters")
    points = [*loads, *supports]
    if min(points) < ends[0] or max(points) > ends[-1] or supports[0] == supports[1]:
        raise ValueError("loads and two different supports must lie on the shaft")
    if support_stiffness is not None and support_stiffness <= 0:
        raise ValueError("support_stiffness must be positive")
    mesh = [np.linspace(a, b, elements_per_section + 1) for a, b in zip(ends, ends[1:])]
    nodes = np.unique(np.round(np.concatenate([*mesh, points]), 9))
    size = 2 * nodes.size
    stiffness, force = np.zeros((size, size)), np.zeros(size)
    for i, length in enumerate(np.diff(nodes)):
        section = np.searchsorted(ends, nodes[i] + length / 2) - 1
        k = modulus * second_moment(diameters[section]) / length**3
        element = k * np.array(
            [
                [12, 6 * length, -12, 6 * length],
                [6 * length, 4 * length**2, -6 * length, 2 * length**2],
                [-12, -6 * length, 12, -6 * length],
                [6 * length, 2 * length**2, -6 * length, 4 * length**2],
            ]
        )
        stiffness[2 * i : 2 * i + 4, 2 * i : 2 * i + 4] += element
    for position, load in loads.items():
        force[2 * np.abs(nodes - position).argmin()] += load
    held = [2 * int(np.abs(nodes - s).argmin()) for s in supports]
    free = np.arange(size)
    if support_stiffness is None:
        free = np.setdiff1d(free, held)
    else:
        stiffness[held, held] += support_stiffness
    motion = np.zeros(size)
    motion[free] = np.linalg.solve(stiffness[np.ix_(free, free)], force[free])
    return nodes, motion[::2]


def remove_support_movement(
    x, readings, supports: tuple[float, float], movement: tuple[float, float]
) -> np.ndarray:
    """Subtract the straight-line motion caused by the two supports moving."""
    (a, b), (da, db) = supports, movement
    if a == b:
        raise ValueError("the supports must be at different positions")
    x = np.asarray(x, dtype=float)
    return np.asarray(readings, dtype=float) - (da + (db - da) * (x - a) / (b - a))


def fitted_modulus(readings, predicted, assumed_modulus: float) -> float:
    """Modulus that best scales the predicted deflections to the readings."""
    y, p = np.asarray(readings, dtype=float), np.asarray(predicted, dtype=float)
    scale = float(p @ y / (p @ p))
    if scale <= 0:
        raise ValueError("readings and prediction have opposite signs")
    return assumed_modulus / scale
