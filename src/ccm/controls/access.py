"""Access controls: segregation of duties (assigned and exercised) and leavers' activity."""

from __future__ import annotations

from collections import defaultdict
from typing import Any

import pandas as pd

from ccm.config import Thresholds
from ccm.controls.base import ControlSpec, Finding, audit_period, control, perms_by_role, rows
from ccm.data import Dataset
from ccm.money import format_inr
from ccm.policy import SOD_RULES

SOD01 = ControlSpec(
    "SOD-01",
    "Conflicting access assigned",
    "Access management",
    "No user holds two permissions that together let them complete a sensitive process alone, unless a documented mitigating control covers the period.",
    "One person can create and pay a vendor, raise and approve a PO, or post and approve a journal.",
    "Authorisation",
    "Expand each user's role assignments to permissions with their validity dates. For every rule in the SoD "
    "rule set, find the days in the audit period when the user held both permissions. Days covered by a "
    "mitigation for that user and rule are removed. Any remaining overlap is an exception.",
    "users",
    "Remove one side of the conflict, or document a mitigating control with an owner and a review of the user's activity during the overlap.",
)


def _intervals(ds: Dataset) -> dict[str, list[tuple[pd.Timestamp, pd.Timestamp, str, str]]]:
    perms = perms_by_role(ds)
    out: dict[str, list[tuple[pd.Timestamp, pd.Timestamp, str, str]]] = defaultdict(list)
    for r in ds["user_roles"].itertuples():
        for p in perms.get(r.role_id, set()):
            out[r.user_id].append((r.valid_from, r.valid_to, p, r.role_id))
    return out


def _mitigated(ds: Dataset) -> dict[tuple[str, str], list[tuple[pd.Timestamp, pd.Timestamp]]]:
    out: dict[tuple[str, str], list[tuple[pd.Timestamp, pd.Timestamp]]] = defaultdict(list)
    for m in ds["mitigations"].itertuples():
        out[(m.user_id, m.rule_id)].append((m.valid_from, m.valid_to))
    return out


def _covered(windows: list[tuple[pd.Timestamp, pd.Timestamp]], start: pd.Timestamp, end: pd.Timestamp) -> bool:
    return any(a <= start and end <= b for a, b in windows)


@control(SOD01)
def assigned_conflicts(ds: Dataset, th: Thresholds) -> tuple[list[Finding], int, str]:
    p_start, p_end = audit_period(ds)
    ivals = _intervals(ds)
    mit = _mitigated(ds)
    users = ds["users"].set_index("user_id")
    findings = []
    for user, spans in sorted(ivals.items()):
        hits: list[dict[str, Any]] = []
        for rule in SOD_RULES:
            a = [s for s in spans if s[2] == rule["perm_a"]]
            b = [s for s in spans if s[2] == rule["perm_b"]]
            for sa in a:
                for sb in b:
                    start = max(sa[0], sb[0], p_start)
                    end = min(sa[1], sb[1], p_end)
                    disabled = users.loc[user, "disabled_at"]
                    if pd.notna(disabled):
                        end = min(end, disabled.normalize())
                    if start > end or _covered(mit.get((user, rule["rule_id"]), []), start, end):
                        continue
                    hits.append({"rule": rule, "start": start, "end": end, "roles": {sa[3], sb[3]}})
        if not hits:
            continue
        lines = [f"User {user} ({users.loc[user, 'username']}) held conflicting permissions during the audit period:"]
        seen = set()
        for h in hits:
            k = (h["rule"]["rule_id"], h["start"], h["end"])
            if k in seen:
                continue
            seen.add(k)
            days = (h["end"] - h["start"]).days + 1
            lines.append(
                f"{h['rule']['rule_id']} {h['rule']['perm_a']} + {h['rule']['perm_b']} ({h['rule']['description']}) "
                f"from {h['start']:%d %b %Y} to {h['end']:%d %b %Y} ({days} days) via role(s) {', '.join(sorted(h['roles']))}."
            )
        severity = "high" if any(h["rule"]["risk"] == "high" for h in hits) else "medium"
        role_ids = set().union(*(h["roles"] for h in hits))
        findings.append(
            Finding(
                "SOD-01",
                f"{users.loc[user, 'username']} holds {len(seen)} conflicting permission pair(s)",
                severity,
                0.0,
                {"users": [user]},
                lines,
                {"user_roles": rows(ds["user_roles"], "user_id", [user]), "role_permissions": rows(ds["role_permissions"], "role_id", role_ids)},
                {"users": [user]},
                {"rules": sorted({h["rule"]["rule_id"] for h in hits})},
            )
        )
    return findings, len(ivals), "users with role assignments"


SOD02 = ControlSpec(
    "SOD-02",
    "Conflicting duties exercised",
    "Access management",
    "The same person does not perform two conflicting steps on the same transaction.",
    "A conflict that is not just assigned but used: someone approved their own PO, paid an invoice they posted, "
    "or paid a vendor whose master data they had just changed.",
    "Authorisation, occurrence",
    "Join the user on each step of a document chain: PO creator and approver, PO creator and goods-receipt poster, "
    "goods-receipt and invoice poster, invoice poster and payment releaser, vendor creator or recent vendor "
    "changer and payment releaser, journal poster and approver. Steps inside a mitigation window are excluded.",
    "payments",
    "Review the transaction's substance with the business owner; confirm the goods, services or adjustment were genuine; remove the conflicting access.",
)


@control(SOD02)
def exercised_conflicts(ds: Dataset, th: Thresholds) -> tuple[list[Finding], int, str]:
    mit = _mitigated(ds)
    findings: list[Finding] = []
    pop = 0

    def mitigated(user: str, rule: str, ts: pd.Timestamp) -> bool:
        return _covered(mit.get((user, rule), []), ts.normalize(), ts.normalize())

    def add(
        rule: str,
        title: str,
        user: str,
        ts: pd.Timestamp,
        keys: dict[str, list[str]],
        lines: list[str],
        ev: dict[str, pd.DataFrame],
        amount: float,
        vendor: str | None,
    ) -> None:
        if mitigated(user, rule, ts):
            return
        findings.append(
            Finding(
                "SOD-02",
                title,
                "high",
                amount,
                keys,
                [f"Rule {rule}.", *lines],
                ev,
                {"users": [user], **({"vendors": [vendor]} if vendor else {})},
                {"rule": rule},
            )
        )

    po = ds["purchase_orders"]
    pop += len(po)
    for r in po[po["created_by"] == po["approved_by"]].itertuples():
        add(
            "SOD-R03",
            f"{r.created_by} approved own PO {r.po_id}",
            r.created_by,
            r.approved_at,
            {"purchase_orders": [r.po_id]},
            [f"PO {r.po_id} was created by {r.created_by} on {r.created_at:%d %b %Y %H:%M} and approved by the same user on {r.approved_at:%d %b %Y %H:%M}."],
            {"purchase_orders": rows(po, "po_id", [r.po_id])},
            float(r.total_amount),
            r.vendor_id,
        )
    grn = ds["goods_receipts"].merge(po[["po_id", "created_by", "vendor_id"]], on="po_id")
    for r in grn[grn["posted_by"] == grn["created_by"]].itertuples():
        add(
            "SOD-R04",
            f"{r.posted_by} received goods on own PO {r.po_id}",
            r.posted_by,
            r.posted_at,
            {"purchase_orders": [r.po_id]},
            [f"Goods receipt {r.grn_id} for PO {r.po_id} was posted by {r.posted_by}, who also created the PO."],
            {"goods_receipts": rows(ds["goods_receipts"], "grn_id", [r.grn_id]), "purchase_orders": rows(po, "po_id", [r.po_id])},
            0.0,
            r.vendor_id,
        )
    il = ds["invoice_lines"].dropna(subset=["grn_id"]).merge(ds["invoices"][["invoice_id", "posted_by", "posted_at"]], on="invoice_id")
    il = il.merge(ds["goods_receipts"][["grn_id", "posted_by"]].rename(columns={"posted_by": "grn_by"}), on="grn_id")
    for (inv, user), g in il[il["posted_by"] == il["grn_by"]].groupby(["invoice_id", "posted_by"]):
        ts = g["posted_at"].iloc[0]
        add(
            "SOD-R09",
            f"{user} posted invoice {inv} on own goods receipt",
            user,
            ts,
            {"invoices": [inv]},
            [f"Invoice {inv} was posted by {user}, who also posted goods receipt(s) {', '.join(sorted(g['grn_id']))}."],
            {"invoice_lines": g},
            0.0,
            None,
        )
    pays = ds["payments"].merge(ds["invoices"][["invoice_id", "posted_by", "posted_at"]], on="invoice_id")
    pop += len(pays)
    for r in pays[pays["posted_by"] == pays["released_by"]].itertuples():
        add(
            "SOD-R05",
            f"{r.released_by} paid invoice they posted ({r.invoice_id})",
            r.released_by,
            r.paid_at,
            {"payments": [r.payment_id]},
            [
                f"Invoice {r.invoice_id} was posted by {r.posted_by} on {r.posted_at:%d %b %Y} and payment {r.payment_id} of {format_inr(r.amount)} was released by the same user on {r.paid_at:%d %b %Y}."
            ],
            {"invoices": rows(ds["invoices"], "invoice_id", [r.invoice_id]), "payments": rows(ds["payments"], "payment_id", [r.payment_id])},
            float(r.amount),
            r.vendor_id,
        )
    vend = ds["vendors"].set_index("vendor_id")
    changes = ds["vendor_changes"]
    for r in ds["payments"].itertuples():
        if vend.loc[r.vendor_id, "created_by"] == r.released_by:
            add(
                "SOD-R02",
                f"{r.released_by} paid vendor they created ({r.vendor_id})",
                r.released_by,
                r.paid_at,
                {"payments": [r.payment_id]},
                [f"Vendor {r.vendor_id} was created by {r.released_by}, who released payment {r.payment_id} on {r.paid_at:%d %b %Y}."],
                {"vendors": rows(ds["vendors"], "vendor_id", [r.vendor_id]), "payments": rows(ds["payments"], "payment_id", [r.payment_id])},
                float(r.amount),
                r.vendor_id,
            )
    window = pd.Timedelta(days=th.vendor_change_window_days)
    merged = changes.merge(ds["payments"], on="vendor_id")
    hit = merged[
        (merged["changed_by"] == merged["released_by"]) & (merged["paid_at"] >= merged["changed_at"]) & (merged["paid_at"] <= merged["changed_at"] + window)
    ]
    for (pay, user), g in hit.groupby(["payment_id", "released_by"]):
        r = g.iloc[0]
        add(
            "SOD-R01",
            f"{user} changed vendor {r['vendor_id']} then released its payment",
            user,
            r["paid_at"],
            {"payments": [pay], "vendor_changes": list(g["change_id"])},
            [
                f"{user} changed vendor {r['vendor_id']} field(s) {', '.join(sorted(set(g['field'])))} on {g['changed_at'].min():%d %b %Y} "
                f"and released payment {pay} of {format_inr(r['amount'])} to that vendor on {r['paid_at']:%d %b %Y}."
            ],
            {"vendor_changes": rows(changes, "change_id", g["change_id"]), "payments": rows(ds["payments"], "payment_id", [pay])},
            float(r["amount"]),
            r["vendor_id"],
        )
    je = ds["journal_entries"]
    heads = (
        je[je["source"] == "MANUAL"]
        .groupby("je_id")
        .agg(posted_by=("posted_by", "first"), approved_by=("approved_by", "first"), posted_at=("posted_at", "first"), amount=("debit", "sum"))
    )
    pop += len(heads)
    for jid, r in heads[heads["posted_by"] == heads["approved_by"]].iterrows():
        add(
            "SOD-R06",
            f"{r['posted_by']} approved own journal {jid}",
            r["posted_by"],
            r["posted_at"],
            {"journal_entries": [str(jid)]},
            [f"Journal {jid} for {format_inr(r['amount'])} was posted and approved by {r['posted_by']}."],
            {"journal_entries": rows(je, "je_id", [jid])},
            float(r["amount"]),
            None,
        )
    return findings, pop, "POs, payments and manual journals checked for same-user steps"


AC03 = ControlSpec(
    "AC-03",
    "Activity by leavers' accounts",
    "Access management",
    "Access is removed when an employee leaves, and no one uses a leaver's account.",
    "A leaver's account stays active and is used, by the leaver or by someone who knows the password, to post transactions nobody can be held to account for.",
    "Occurrence, authorisation",
    "Join users to the HR master. Any access-log event (log-in or transaction) dated after the employee's termination date is an exception.",
    "users",
    "Disable the account now; find out who used it (terminal, IP, CCTV); review every document it posted after "
    "the leaving date; fix the HR-to-IT leaver process.",
)


@control(AC03)
def leaver_activity(ds: Dataset, th: Thresholds) -> tuple[list[Finding], int, str]:
    users = ds["users"].merge(ds["employees"][["emp_id", "name", "term_date"]], on="emp_id", how="left")
    leavers = users[users["term_date"].notna()]
    log = ds["access_log"]
    findings = []
    for r in leavers.itertuples():
        after = log[(log["user_id"] == r.user_id) & (log["ts"].dt.normalize() > r.term_date)]
        if after.empty:
            continue
        tcodes = after[after["event"] == "TCODE"]
        lines = [
            f"Employee {r.emp_id} ({r.name}) left on {r.term_date:%d %b %Y}; user {r.user_id} "
            f"{'was never disabled' if pd.isna(r.disabled_at) else f'was disabled on {r.disabled_at:%d %b %Y}'}.",
            f"{len(after)} access-log event(s) after the leaving date, from {after['ts'].min():%d %b %Y %H:%M} to {after['ts'].max():%d %b %Y %H:%M}.",
        ]
        lines += [f"{t.ts:%d %b %Y %H:%M} {t.detail}" for t in tcodes.itertuples()]
        findings.append(
            Finding(
                "AC-03",
                f"Leaver {r.user_id} active {(after['ts'].min().normalize() - r.term_date).days} day(s) after leaving",
                "high" if len(tcodes) else "medium",
                0.0,
                {"users": [r.user_id]},
                lines,
                {"users": rows(ds["users"], "user_id", [r.user_id]), "employees": rows(ds["employees"], "emp_id", [r.emp_id]), "access_log": after},
                {"users": [r.user_id]},
            )
        )
    return findings, len(leavers), "user accounts of employees who left"
