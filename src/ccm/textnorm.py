"""Normalisation and similarity helpers for invoice numbers, names and addresses."""

from __future__ import annotations

import re

# Characters that scanners and typists swap. Applied to both sides of a comparison.
_CONFUSABLE = str.maketrans({"O": "0", "Q": "0", "D": "0", "I": "1", "L": "1", "S": "5", "B": "8", "Z": "2"})
_FY_RE = re.compile(r"20(\d\d)[-/](\d\d)")
_ADDR_ABBREV = {
    "rd": "road",
    "st": "street",
    "marg": "road",
    "no": "number",
    "opp": "opposite",
    "nr": "near",
    "ngr": "nagar",
    "sec": "sector",
    "ind": "industrial",
    "indl": "industrial",
    "ph": "phase",
}
_NAME_NOISE = {"pvt", "private", "ltd", "limited", "llp", "co", "and", "the", "m/s", "ms"}


def invoice_key(number: str) -> str:
    """Exact-duplicate key: upper case with spaces removed."""
    return re.sub(r"\s+", "", str(number)).upper()


def normalise_invoice_no(number: str) -> str:
    """Fuzzy key: fold financial-year tokens, confusable characters, separators and leading zeros."""
    s = str(number).upper().translate(_CONFUSABLE)
    s = _FY_RE.sub(r"\1\2", s)
    parts = re.findall(r"[0-9]+|[A-Z]+", s)
    return "".join(p.lstrip("0") or "0" if p.isdigit() else p for p in parts)


def levenshtein(a: str, b: str) -> int:
    if a == b:
        return 0
    if len(a) < len(b):
        a, b = b, a
    previous = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        current = [i]
        for j, cb in enumerate(b, 1):
            current.append(min(previous[j] + 1, current[j - 1] + 1, previous[j - 1] + (ca != cb)))
        previous = current
    return previous[-1]


def similarity(a: str, b: str) -> float:
    """1 - normalised edit distance, in [0, 1]."""
    if not a and not b:
        return 1.0
    return 1.0 - levenshtein(a, b) / max(len(a), len(b))


def address_tokens(address: str) -> frozenset[str]:
    s = re.sub(r"[^a-z0-9 ]", " ", str(address).lower())
    tokens = [_ADDR_ABBREV.get(t, t) for t in s.split()]
    return frozenset(t for t in tokens if t)


def address_match(a: str, b: str, threshold: float = 0.8) -> bool:
    """Token-set Jaccard on normalised addresses, requiring the same 6-digit PIN code."""
    ta, tb = address_tokens(a), address_tokens(b)
    pins_a = {t for t in ta if len(t) == 6 and t.isdigit()}
    pins_b = {t for t in tb if len(t) == 6 and t.isdigit()}
    if not pins_a or pins_a != pins_b:
        return False
    return len(ta & tb) / max(1, len(ta | tb)) >= threshold


def name_key(name: str) -> str:
    s = re.sub(r"[^a-z0-9 ]", " ", str(name).lower())
    return " ".join(t for t in s.split() if t not in _NAME_NOISE)
