"""Auditor-ready evidence packs and the working-paper index.

Each exception gets a Markdown file a reviewer can read and a JSON file a tool can load. Both carry the
control's objective and procedure, the reasoning, every supporting row, the thresholds used and SHA-256
fingerprints of the source tables, so the result can be reproduced from the same extract.
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any

import pandas as pd

from ccm import __version__
from ccm.config import Thresholds
from ccm.controls.base import ControlResult, Finding
from ccm.data import Dataset
from ccm.money import format_inr

MAX_ROWS = 60


def _cell(v: Any) -> str:
    if v is None or (isinstance(v, float) and pd.isna(v)) or v is pd.NaT:
        return ""
    if isinstance(v, pd.Timestamp):
        return v.strftime("%Y-%m-%d") if v == v.normalize() else v.strftime("%Y-%m-%d %H:%M")
    if isinstance(v, float):
        return format_inr(v, symbol=False) if abs(v) >= 1 or v == 0 else f"{v:.4f}"
    try:
        if pd.isna(v):
            return ""
    except (TypeError, ValueError):
        pass
    return str(v).replace("|", "\\|")


def md_table(df: pd.DataFrame, max_rows: int = MAX_ROWS) -> str:
    if df.empty:
        return "_No rows._\n"
    shown = df.head(max_rows)
    out = ["| " + " | ".join(map(str, shown.columns)) + " |", "|" + "---|" * len(shown.columns)]
    out += ["| " + " | ".join(_cell(v) for v in row) + " |" for row in shown.itertuples(index=False)]
    if len(df) > max_rows:
        out.append(f"\n_{len(df) - max_rows} more row(s) in the JSON file._")
    return "\n".join(out) + "\n"


def _records(df: pd.DataFrame) -> list[dict[str, Any]]:
    return [{k: _cell(v) for k, v in r.items()} for r in df.to_dict(orient="records")]


def finding_json(f: Finding, result: ControlResult, ds: Dataset, th: Thresholds) -> dict[str, Any]:
    body = {
        "finding_id": f.finding_id,
        "control_id": f.control_id,
        "control": result.spec.name,
        "title": f.title,
        "severity": f.severity,
        "risk_score": f.risk_score,
        "anomaly_percentile": round(f.anomaly, 4),
        "amount_at_risk_inr": round(f.amount_at_risk, 2),
        "keys": f.keys,
        "entities": f.entities,
        "reasoning": f.reasoning,
        "attributes": {k: v if not isinstance(v, float) else round(v, 6) for k, v in f.attributes.items()},
        "evidence": {name: _records(df) for name, df in f.evidence.items()},
        "procedure": result.spec.procedure,
        "thresholds": th.as_dict(),
        "source": {"dataset_fingerprint": ds.fingerprint, "tables": {k: ds.fingerprints[k] for k in sorted(f.evidence) if k in ds.fingerprints}},
        "tool": f"continuous-controls {__version__}",
    }
    body["content_sha256"] = hashlib.sha256(json.dumps(body, sort_keys=True, default=str).encode()).hexdigest()
    return body


def finding_markdown(f: Finding, result: ControlResult, body: dict[str, Any]) -> str:
    s = result.spec
    out = [
        f"# {f.finding_id}: {f.title}",
        "",
        "| | |",
        "|---|---|",
        f"| Control | {s.control_id} {s.name} ({s.process}) |",
        f"| Severity | {f.severity} |",
        f"| Risk score | {f.risk_score:.2f} (anomaly percentile {f.anomaly:.2f}) |",
        f"| Amount at risk | {format_inr(f.amount_at_risk)} |",
        f"| Assertion | {s.assertion} |",
        f"| Records | {'; '.join(f'{t}: {chr(44).join(ids)}' for t, ids in sorted(f.keys.items()))} |",
        "",
        "## Control objective",
        "",
        s.objective,
        "",
        "## What could go wrong",
        "",
        s.risk,
        "",
        "## Test performed",
        "",
        s.procedure,
        "",
        "## Condition found",
        "",
        *[f"- {line}" for line in f.reasoning],
        "",
        "## Supporting records",
        "",
    ]
    for name, df in f.evidence.items():
        fp = body["source"]["tables"].get(name)
        out += [f"### {name}" + (f" (source SHA-256 `{fp[:16]}…`)" if fp else ""), "", md_table(df)]
    out += [
        "## Suggested follow-up",
        "",
        s.follow_up,
        "",
        "## Reproducibility",
        "",
        f"- Dataset fingerprint: `{body['source']['dataset_fingerprint']}`",
        f"- Tool: {body['tool']}; thresholds are listed in the JSON file.",
        f"- Evidence content SHA-256: `{body['content_sha256']}`",
        "",
        "## Review",
        "",
        "Prepared by: continuous-controls (automated test). The result is a lead for an auditor, not a conclusion.",
        "",
        "Reviewed by: ____________________  Date: __________  Conclusion: ☐ exception confirmed ☐ explained (attach support)",
        "",
    ]
    return "\n".join(out)


def write_packs(
    results: list[ControlResult], ranked: list[Finding], ds: Dataset, th: Thresholds, out: Path, vendors_rank: pd.DataFrame, users_rank: pd.DataFrame
) -> None:
    out.mkdir(parents=True, exist_ok=True)
    by_id = {f.finding_id: r for r in results for f in r.findings}
    for f in ranked:
        r = by_id[f.finding_id]
        folder = out / "evidence" / f.control_id
        folder.mkdir(parents=True, exist_ok=True)
        body = finding_json(f, r, ds, th)
        (folder / f"{f.finding_id}.json").write_text(json.dumps(body, indent=2, default=str) + "\n")
        (folder / f"{f.finding_id}.md").write_text(finding_markdown(f, r, body))
    pd.DataFrame(
        [
            {
                "rank": i + 1,
                "finding_id": f.finding_id,
                "control_id": f.control_id,
                "severity": f.severity,
                "risk_score": f.risk_score,
                "amount_at_risk": round(f.amount_at_risk, 2),
                "title": f.title,
                "records": "; ".join(f"{t}:{','.join(ids)}" for t, ids in sorted(f.keys.items())),
            }
            for i, f in enumerate(ranked)
        ]
    ).to_csv(out / "exceptions.csv", index=False)
    vendors_rank.to_csv(out / "vendor_risk.csv", index=False)
    users_rank.to_csv(out / "user_risk.csv", index=False)
    (out / "WORKPAPER.md").write_text(workpaper(results, ranked, ds, th, vendors_rank, users_rank))


def workpaper(results: list[ControlResult], ranked: list[Finding], ds: Dataset, th: Thresholds, vendors_rank: pd.DataFrame, users_rank: pd.DataFrame) -> str:
    pays = ds["payments"]["paid_at"]
    out = [
        "# Continuous controls monitoring: working paper",
        "",
        f"Data period: {pays.min():%d %b %Y} to {pays.max():%d %b %Y}. Dataset fingerprint `{ds.fingerprint}`. Tool continuous-controls {__version__}.",
        "",
        "Each exception below is a lead for follow-up, with its supporting rows in `evidence/`. "
        "Whether a control is effective is the auditor's conclusion after that follow-up, not this tool's.",
        "",
        "## Summary",
        "",
        "| Control | Test | Population tested | Exceptions | High | Amount at risk | Result |",
        "|---|---|---|---|---|---|---|",
    ]
    for r in results:
        high = sum(f.severity == "high" for f in r.findings)
        amt = sum(f.amount_at_risk for f in r.findings)
        result = "Exceptions noted" if r.findings else "No exceptions noted"
        out.append(
            f"| {r.spec.control_id} | {r.spec.name} | {r.population:,} {r.population_desc} | {len(r.findings)} | {high} | {format_inr(amt, 0)} | {result} |"
        )
    out += ["", "## Highest-risk exceptions", "", "| Rank | Finding | Control | Severity | Risk | Amount at risk |", "|---|---|---|---|---|---|"]
    for i, f in enumerate(ranked[:30], 1):
        out.append(
            f"| {i} | [{f.title}](evidence/{f.control_id}/{f.finding_id}.md) | {f.control_id} | {f.severity} | {f.risk_score:.2f} | {format_inr(f.amount_at_risk, 0)} |"
        )
    out += ["", "## Vendors with the most risk", "", md_table(vendors_rank.head(15)), "## Users with the most risk", "", md_table(users_rank.head(15))]
    for r in results:
        out += [f"## {r.spec.control_id} {r.spec.name}", "", f"**Objective.** {r.spec.objective}", "", f"**Procedure.** {r.spec.procedure}", ""]
        if not r.findings:
            out += ["No exceptions noted.", ""]
            continue
        for f in sorted(r.findings, key=lambda x: -x.risk_score):
            out.append(f"- [{f.finding_id}](evidence/{f.control_id}/{f.finding_id}.md) {f.severity}, {format_inr(f.amount_at_risk, 0)}: {f.title}")
        out.append("")
    out += ["## Thresholds used", "", "```json", json.dumps(th.as_dict(), indent=2), "```", ""]
    return "\n".join(out)
