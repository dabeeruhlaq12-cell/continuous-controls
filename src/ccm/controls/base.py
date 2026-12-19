"""Control specifications, findings and the registry that runs them."""

from __future__ import annotations

import hashlib
from collections.abc import Callable
from dataclasses import dataclass, field
from typing import Any

import pandas as pd

from ccm.config import Thresholds
from ccm.data import Dataset

SEVERITY_WEIGHT = {"high": 3.0, "medium": 2.0, "low": 1.0}


@dataclass(frozen=True)
class ControlSpec:
    control_id: str
    name: str
    process: str
    objective: str
    risk: str
    assertion: str
    procedure: str
    key_table: str
    follow_up: str


@dataclass
class Finding:
    control_id: str
    title: str
    severity: str
    amount_at_risk: float
    keys: dict[str, list[str]]
    reasoning: list[str]
    evidence: dict[str, pd.DataFrame] = field(default_factory=dict)
    entities: dict[str, list[str]] = field(default_factory=dict)  # vendors / users, for ranking
    attributes: dict[str, Any] = field(default_factory=dict)
    risk_score: float = 0.0
    anomaly: float = 0.0

    @property
    def finding_id(self) -> str:
        canon = "|".join(f"{t}:{','.join(sorted(ids))}" for t, ids in sorted(self.keys.items()))
        return f"{self.control_id}-{hashlib.sha1(canon.encode()).hexdigest()[:8]}"


@dataclass
class ControlResult:
    spec: ControlSpec
    findings: list[Finding]
    population: int
    population_desc: str


ControlFn = Callable[[Dataset, Thresholds], tuple[list[Finding], int, str]]
REGISTRY: list[tuple[ControlSpec, ControlFn]] = []


def control(spec: ControlSpec) -> Callable[[ControlFn], ControlFn]:
    def wrap(fn: ControlFn) -> ControlFn:
        REGISTRY.append((spec, fn))
        return fn

    return wrap


def rows(df: pd.DataFrame, column: str, ids: Any) -> pd.DataFrame:
    wanted = set(ids)
    return df[df[column].isin(wanted)].copy()


def perms_by_role(ds: Dataset) -> dict[str, set[str]]:
    out: dict[str, set[str]] = {}
    for r in ds["role_permissions"].itertuples():
        out.setdefault(str(r.role_id), set()).add(str(r.permission))
    return out


def audit_period(ds: Dataset) -> tuple[pd.Timestamp, pd.Timestamp]:
    stamps = pd.concat([ds["invoices"]["posted_at"], ds["journal_entries"]["posted_at"], ds["payments"]["paid_at"]])
    return stamps.min().normalize(), stamps.max().normalize()
