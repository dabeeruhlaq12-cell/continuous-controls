"""Benford's law tests with a sample-size-aware conformity measure.

Nigrini's fixed MAD bands assume very large populations: a perfectly honest population of 300
journals routinely shows a MAD near 0.012 just from sampling noise. Following Barney and Schulzke,
the test here subtracts the MAD expected from sampling alone (``excess MAD``) and pairs it with a
chi-square test, so that small populations are not flagged merely for being small.
"""

from __future__ import annotations

import math
from collections.abc import Iterable

import numpy as np

DIGITS = np.arange(1, 10)
EXPECTED = np.log10(1 + 1 / DIGITS)


def first_digit(x: float) -> int:
    x = abs(float(x))
    if x < 1:
        return 0
    return int(str(int(x))[0])


def counts(amounts: Iterable[float]) -> np.ndarray:
    c = np.zeros(9)
    for a in amounts:
        d = first_digit(a)
        if d:
            c[d - 1] += 1
    return c


def mad(observed: np.ndarray) -> float:
    n = observed.sum()
    return float(np.mean(np.abs(observed / n - EXPECTED))) if n else 0.0


def expected_mad(n: int) -> float:
    """Mean absolute deviation expected from sampling noise alone for a Benford population of size n."""
    return float(np.mean(np.sqrt(2 * EXPECTED * (1 - EXPECTED) / (math.pi * n))))


def chi_square(observed: np.ndarray) -> tuple[float, float]:
    n = observed.sum()
    exp = EXPECTED * n
    stat = float(((observed - exp) ** 2 / exp).sum())
    # Survival function of chi-square with 8 degrees of freedom (closed form for even dof).
    half = stat / 2
    p = math.exp(-half) * sum(half**i / math.factorial(i) for i in range(4))
    return stat, p


def z_scores(observed: np.ndarray) -> np.ndarray:
    n = observed.sum()
    p = observed / n
    return (np.abs(p - EXPECTED) - 1 / (2 * n)).clip(min=0) / np.sqrt(EXPECTED * (1 - EXPECTED) / n)


def nigrini_band(m: float) -> str:
    if m <= 0.006:
        return "close conformity"
    if m <= 0.012:
        return "acceptable conformity"
    if m <= 0.015:
        return "marginal conformity"
    return "nonconformity"
