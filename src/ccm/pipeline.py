"""Run every control, score anomalies, rank findings and write the outputs."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import pandas as pd

from ccm.anomaly import score_transactions
from ccm.config import Thresholds
from ccm.controls import run_all
from ccm.controls.base import ControlResult, Finding
from ccm.data import Dataset
from ccm.evidence import write_packs
from ccm.risk import entity_ranking, score_findings


@dataclass
class RunOutput:
    results: list[ControlResult]
    ranked: list[Finding]
    anomaly: dict[str, pd.Series]
    vendors: pd.DataFrame
    users: pd.DataFrame


def run(ds: Dataset, th: Thresholds | None = None, use_anomaly: bool = True) -> RunOutput:
    th = th or Thresholds()
    results = run_all(ds, th)
    anomaly = score_transactions(ds) if use_anomaly else {}
    ranked = score_findings(results, anomaly)
    return RunOutput(results, ranked, anomaly, entity_ranking(ranked, "vendors"), entity_ranking(ranked, "users"))


def write(out: RunOutput, ds: Dataset, th: Thresholds, path: str | Path) -> None:
    write_packs(out.results, out.ranked, ds, th, Path(path), out.vendors, out.users)
