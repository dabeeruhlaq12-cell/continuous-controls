"""Purchasing controls: split purchase orders and approvals beyond delegated authority."""

from __future__ import annotations

import pandas as pd

from ccm.config import Thresholds
from ccm.controls.base import ControlSpec, Finding, control, perms_by_role, rows
from ccm.data import Dataset
from ccm.money import format_inr

P2P01 = ControlSpec(
    "P2P-01",
    "Split purchase orders",
    "Procure to pay",
    "Purchases are approved at the level their full value requires.",
    "A buyer splits one purchase into several POs that each stay under an approval limit, so a junior approver signs off spend that needed a senior one.",
    "Authorisation",
    "For each buyer and vendor, cluster POs whose consecutive creation dates are within the window. For every "
    "approval limit, a cluster of two or more POs that are each below the limit and at least the minimum share of "
    "it, but add up to more than the limit, is an exception.",
    "purchase_orders",
    "Ask the buyer why the requirement was split; check whether the items were one requisition; re-approve at the "
    "right level and coach or discipline as needed.",
)


def _limits(ds: Dataset) -> list[float]:
    lim = ds["approval_limits"]
    vals = sorted({float(x) for x in lim.loc[lim["doc_type"] == "PO", "limit_inr"] if x < 1e11})
    return vals


@control(P2P01)
def split_orders(ds: Dataset, th: Thresholds) -> tuple[list[Finding], int, str]:
    po = ds["purchase_orders"].sort_values("created_at")
    found: dict[frozenset[str], Finding] = {}
    users = ds["users"].set_index("user_id")["username"]
    for limit in _limits(ds):
        eligible = po[(po["total_amount"] < limit) & (po["total_amount"] >= th.split_min_ratio * limit)]
        for (buyer, vendor), grp in eligible.groupby(["created_by", "vendor_id"]):
            if len(grp) < 2:
                continue
            clusters: list[list[pd.Series]] = []
            current: list[pd.Series] = []
            for _, r in grp.iterrows():
                if current and (r["created_at"] - current[-1]["created_at"]).days > th.split_window_days:
                    clusters.append(current)
                    current = []
                current.append(r)
            clusters.append(current)
            for c in clusters:
                total = sum(float(r["total_amount"]) for r in c)
                if len(c) < 2 or total <= limit:
                    continue
                ids = [str(r["po_id"]) for r in c]
                key = frozenset(ids)
                high = all(float(r["total_amount"]) >= 0.85 * limit for r in c)
                span = (c[-1]["created_at"] - c[0]["created_at"]).days
                lines = [
                    f"Buyer {buyer} ({users.get(buyer, '')}) raised {len(c)} POs to vendor {vendor} within {span} day(s), "
                    f"each below the {format_inr(limit, 0)} approval limit, totalling {format_inr(total)}.",
                ]
                for r in c:
                    lines.append(f"PO {r['po_id']} on {r['created_at']:%d %b %Y %H:%M} for {format_inr(r['total_amount'])}, approved by {r['approved_by']}.")
                lines.append(f"As one order, {format_inr(total)} would have needed an approver with a limit above {format_inr(limit, 0)}.")
                f = Finding(
                    "P2P-01",
                    f"{len(c)} POs to {vendor} totalling {format_inr(total, 0)} (limit {format_inr(limit, 0)})",
                    "high" if high else "medium",
                    total - limit,
                    {"purchase_orders": ids},
                    lines,
                    {"purchase_orders": rows(po, "po_id", ids), "po_lines": rows(ds["po_lines"], "po_id", ids)},
                    {"vendors": [vendor], "users": [buyer]},
                    {"limit": limit, "span_days": span},
                )
                if not any(key <= k for k in found):
                    found = {k: v for k, v in found.items() if not k <= key}
                    found[key] = f
    return list(found.values()), len(po), "purchase orders"


P2P02 = ControlSpec(
    "P2P-02",
    "PO approved beyond delegated authority",
    "Procure to pay",
    "Every PO is approved by someone whose delegated limit covers its value.",
    "A PO is approved by a user without the authority, through a workflow misconfiguration or a manual override.",
    "Authorisation",
    "Join each PO's approver to the delegation-of-authority table and their roles on the approval date. A PO whose "
    "value exceeds the approver's limit, or whose approver held no PO approval permission, is an exception.",
    "purchase_orders",
    "Have the PO ratified by an authorised approver; check the workflow rule that routed it.",
)


@control(P2P02)
def beyond_authority(ds: Dataset, th: Thresholds) -> tuple[list[Finding], int, str]:
    po = ds["purchase_orders"]
    lim = ds["approval_limits"]
    limits = lim[lim["doc_type"] == "PO"].groupby("user_id")["limit_inr"].max()
    perms = perms_by_role(ds)
    ur = ds["user_roles"]
    findings = []
    for r in po.itertuples():
        approver = r.approved_by
        when = r.approved_at.normalize()
        active = ur[(ur["user_id"] == approver) & (ur["valid_from"] <= when) & (ur["valid_to"] >= when)]
        can = any("PO_APPROVE" in perms.get(role, set()) for role in active["role_id"])
        limit = float(limits.get(approver, 0.0))
        problems = []
        if not can:
            problems.append(f"Approver {approver} held no PO approval permission on {when:%d %b %Y}.")
        if r.total_amount > limit:
            problems.append(f"PO value {format_inr(r.total_amount)} exceeds approver {approver}'s limit of {format_inr(limit, 0)}.")
        if not problems:
            continue
        findings.append(
            Finding(
                "P2P-02",
                f"PO {r.po_id} ({format_inr(r.total_amount, 0)}) approved by {approver}",
                "high",
                float(r.total_amount - limit) if r.total_amount > limit else float(r.total_amount),
                {"purchase_orders": [r.po_id]},
                [f"PO {r.po_id} created by {r.created_by}, approved by {approver} on {r.approved_at:%d %b %Y %H:%M}.", *problems],
                {
                    "purchase_orders": rows(po, "po_id", [r.po_id]),
                    "approval_limits": rows(lim, "user_id", [approver]),
                    "user_roles": rows(ur, "user_id", [approver]),
                },
                {"vendors": [r.vendor_id], "users": [approver]},
            )
        )
    return findings, len(po), "purchase orders"
