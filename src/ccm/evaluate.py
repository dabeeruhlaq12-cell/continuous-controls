"""Score control findings against the seeded ground truth.

A finding *detects* a seeded failure when they share at least one record id in any table (a payment,
an invoice, a PO, a user, a population). Recall per control counts failures detected by the control
they were seeded for. Strict precision counts findings that hit a failure seeded for the same
control; lenient precision also accepts a hit on a failure seeded for another control.
"""

from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass, field
from typing import Any

from ccm.controls.base import ControlResult, Finding
from ccm.synth.generate import GroundTruth


def overlaps(a: dict[str, list[str]], b: dict[str, list[str]]) -> bool:
    return any(set(a[t]) & set(b[t]) for t in a.keys() & b.keys())


@dataclass
class ControlScore:
    control_id: str
    seeded: int = 0
    detected: int = 0
    findings: int = 0
    tp_strict: int = 0
    tp_lenient: int = 0
    decoy_hits: int = 0
    by_difficulty: dict[str, list[int]] = field(default_factory=lambda: defaultdict(lambda: [0, 0]))
    missed: list[dict[str, Any]] = field(default_factory=list)
    false_positives: list[str] = field(default_factory=list)

    @property
    def recall(self) -> float | None:
        return self.detected / self.seeded if self.seeded else None

    @property
    def precision(self) -> float | None:
        return self.tp_strict / self.findings if self.findings else None

    @property
    def precision_lenient(self) -> float | None:
        return self.tp_lenient / self.findings if self.findings else None

    def merge(self, other: ControlScore) -> None:
        for name in ("seeded", "detected", "findings", "tp_strict", "tp_lenient", "decoy_hits"):
            setattr(self, name, getattr(self, name) + getattr(other, name))
        for k, (h, n) in other.by_difficulty.items():
            self.by_difficulty[k][0] += h
            self.by_difficulty[k][1] += n
        self.missed += other.missed
        self.false_positives += other.false_positives


def label(finding: Finding, gt: GroundTruth) -> str:
    """'tp' (seeded for this control), 'other' (seeded for another), 'decoy' or 'fp'."""
    hits = [f for f in gt.failures if overlaps(finding.keys, f["keys"])]
    if any(f["control_id"] == finding.control_id for f in hits):
        return "tp"
    if hits:
        return "other"
    if any(overlaps(finding.keys, d["keys"]) for d in gt.decoys):
        return "decoy"
    return "fp"


def score(results: list[ControlResult], gt: GroundTruth) -> dict[str, ControlScore]:
    out: dict[str, ControlScore] = {}
    by_control: dict[str, list[Finding]] = {r.spec.control_id: r.findings for r in results}
    for cid, findings in by_control.items():
        s = ControlScore(cid)
        s.findings = len(findings)
        for f in findings:
            lab = label(f, gt)
            s.tp_strict += lab == "tp"
            s.tp_lenient += lab in ("tp", "other")
            s.decoy_hits += lab == "decoy"
            if lab in ("fp", "decoy"):
                s.false_positives.append(f"{f.finding_id} [{lab}] {f.title}")
        for fail in gt.failures:
            if fail["control_id"] != cid:
                continue
            s.seeded += 1
            hit = any(overlaps(f.keys, fail["keys"]) for f in findings)
            s.detected += hit
            s.by_difficulty[fail["difficulty"]][0] += hit
            s.by_difficulty[fail["difficulty"]][1] += 1
            if not hit:
                s.missed.append({"seed": gt.seed, **fail})
        out[cid] = s
    return out


def detected_by_any(results: list[ControlResult], gt: GroundTruth) -> tuple[int, int]:
    findings = [f for r in results for f in r.findings]
    hit = sum(any(overlaps(f.keys, fail["keys"]) for f in findings) for fail in gt.failures)
    return hit, len(gt.failures)


def precision_at_k(ranked: list[Finding], gt: GroundTruth, k: int) -> float:
    top = ranked[:k]
    return sum(label(f, gt) in ("tp", "other") for f in top) / max(1, len(top))
