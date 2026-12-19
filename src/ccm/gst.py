"""GSTIN and PAN checks used by the vendor master tests.

A GSTIN is 15 characters: a 2-digit state code, the holder's 10-character PAN, an entity
number, the letter ``Z`` and a check character computed with the mod-36 scheme below.
"""

from __future__ import annotations

import re

_ALPHABET = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ"
_PAN_RE = re.compile(r"^[A-Z]{5}[0-9]{4}[A-Z]$")
_GSTIN_RE = re.compile(r"^[0-9]{2}[A-Z]{5}[0-9]{4}[A-Z][1-9A-Z]Z[0-9A-Z]$")

STATE_CODES = {
    "07": "Delhi",
    "08": "Rajasthan",
    "23": "Madhya Pradesh",
    "24": "Gujarat",
    "27": "Maharashtra",
    "29": "Karnataka",
    "33": "Tamil Nadu",
}


def gstin_check_char(first14: str) -> str:
    """Return the check character for the first 14 characters of a GSTIN."""
    total = 0
    for i, ch in enumerate(first14.upper()):
        value = _ALPHABET.index(ch)
        product = value * (2 if i % 2 else 1)
        total += product // 36 + product % 36
    return _ALPHABET[(36 - total % 36) % 36]


def make_gstin(state_code: str, pan: str, entity: str = "1") -> str:
    body = f"{state_code}{pan}{entity}Z"
    return body + gstin_check_char(body)


def is_valid_pan(pan: str) -> bool:
    return bool(_PAN_RE.match(pan or ""))


def gstin_problems(gstin: str | None, pan: str | None = None, state_code: str | None = None) -> list[str]:
    """List what is wrong with a GSTIN. An empty list means it passed every check."""
    if not gstin:
        return []
    g = gstin.strip().upper()
    problems: list[str] = []
    if not _GSTIN_RE.match(g):
        return ["GSTIN is not in the 15-character format"]
    if gstin_check_char(g[:14]) != g[14]:
        problems.append(f"GSTIN check character is {g[14]}, expected {gstin_check_char(g[:14])}")
    if pan and g[2:12] != pan.strip().upper():
        problems.append(f"PAN inside GSTIN ({g[2:12]}) differs from vendor PAN ({pan})")
    if state_code and g[:2] != str(state_code).zfill(2):
        problems.append(f"GSTIN state code {g[:2]} differs from vendor state {str(state_code).zfill(2)}")
    return problems
