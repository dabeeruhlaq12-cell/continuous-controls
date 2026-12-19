"""Risk score for each finding and a ranking of vendors and users.

risk = severity weight x (1 + log10(1 + amount at risk / 10,000)) + anomaly bonus

The amount term grows slowly, so a high-severity access conflict with no money attached still outranks
a medium finding of a few thousand rupees, while large exposures rise to the top. The anomaly bonus
(up to +1) is the highest isolation-forest percentile among the payments and journals the finding
cites. Weights are judgement calls, documented here so a reviewer can change them.
"""

from __future__ import annotations

import math
from collections import defaultdict

import pandas as pd

from ccm.controls.base import SEVERITY_WEIGHT, ControlResult, Finding


def score_findings(results: list[ControlResult], anomaly: dict[str, pd.Series] | None, use_anomaly: bool = True) -> list[Finding]:
    pct = {k: v.rank(pct=True) for k, v in (anomaly or {}).items()}
    ranked = []
    for r in results:
        for f in r.findings:
            a = 0.0
            for table, ids in f.keys.items():
                if table in pct:
                    vals = pct[table].reindex(ids).dropna()
                    if len(vals):
                        a = max(a, float(vals.max()))
            f.anomaly = a
            f.risk_score = round(SEVERITY_WEIGHT[f.severity] * (1 + math.log10(1 + max(f.amount_at_risk, 0) / 10_000)) + (a if use_anomaly else 0.0), 4)
            ranked.append(f)
    ranked.sort(key=lambda f: (-f.risk_score, f.finding_id))
    return ranked


def entity_ranking(findings: list[Finding], kind: str) -> pd.DataFrame:
    """Sum finding risk per vendor or user. ``kind`` is "vendors" or "users"."""
    col = kind[:-1]
    risk: dict[str, float] = defaultdict(float)
    count: dict[str, int] = defaultdict(int)
    amount: dict[str, float] = defaultdict(float)
    controls: dict[str, set[str]] = defaultdict(set)
    for f in findings:
        for e in f.entities.get(kind, []):
            risk[e] += f.risk_score
            count[e] += 1
            amount[e] += f.amount_at_risk
            controls[e].add(f.control_id)
    table = pd.DataFrame(
        [
            {col: e, "risk": round(risk[e], 2), "findings": count[e], "amount_at_risk": round(amount[e], 2), "controls": ", ".join(sorted(controls[e]))}
            for e in risk
        ],
        columns=[col, "risk", "findings", "amount_at_risk", "controls"],
    )
    return table.sort_values(["risk", col], ascending=[False, True]).reset_index(drop=True)
