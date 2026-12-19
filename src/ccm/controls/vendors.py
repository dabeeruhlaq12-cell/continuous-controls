"""Vendor master controls: bank changes before payment and ghost vendors."""

from __future__ import annotations

from collections import defaultdict

import pandas as pd

from ccm.config import Thresholds
from ccm.controls.base import ControlSpec, Finding, control, rows
from ccm.data import Dataset
from ccm.gst import gstin_problems
from ccm.money import format_inr
from ccm.textnorm import address_match

VM01 = ControlSpec(
    "VM-01",
    "Vendor bank account changed shortly before payment",
    "Vendor master",
    "Changes to vendor bank details are genuine, authorised and independently verified before money goes out.",
    "A fraudster (inside or outside, often by a spoofed email from the 'vendor') switches the bank account, a "
    "payment run pays the new account, and the account is switched back to hide the trail.",
    "Occurrence, authorisation",
    "For each bank-account change, find payments to that vendor within the window that went to the new account. "
    "High severity when the change was reversed within the revert window; medium when the change carries no "
    "change-request reference. Changes that return a vendor to an account it used before are not counted as new changes.",
    "payments",
    "Call the vendor on a number from the original onboarding file (not the change request) to confirm the account; "
    "trace the money with the bank; review who made and approved the change.",
)


@control(VM01)
def bank_change_before_payment(ds: Dataset, th: Thresholds) -> tuple[list[Finding], int, str]:
    ch = ds["vendor_changes"]
    bank = ch[ch["field"] == "bank_account"].sort_values("changed_at")
    pays = ds["payments"]
    vend = ds["vendors"].set_index("vendor_id")
    window = pd.Timedelta(days=th.bank_change_window_days)
    revert_window = pd.Timedelta(days=th.bank_revert_days)
    findings = []
    for vendor, grp in bank.groupby("vendor_id"):
        history = list(grp.itertuples())
        known: set[str] = set()
        for i, c in enumerate(history):
            known.add(str(c.old_value))
            if str(c.new_value) in known:
                continue  # a return to an earlier account
            later = history[i + 1 :]
            revert = next((x for x in later if x.new_value == c.old_value and x.changed_at - c.changed_at <= revert_window), None)
            if revert is None and c.request_ref is not None:
                continue
            hit = pays[
                (pays["vendor_id"] == vendor)
                & (pays["paid_at"] >= c.changed_at)
                & (pays["paid_at"] <= c.changed_at + window)
                & (pays["bank_account"] == c.new_value)
            ]
            for p in hit.itertuples():
                lag = (p.paid_at - c.changed_at).total_seconds() / 86400
                lines = [
                    f"Vendor {vendor} ({vend.loc[vendor, 'name']}): bank account changed from {c.old_value} to {c.new_value} "
                    f"by {c.changed_by} on {c.changed_at:%d %b %Y %H:%M}, {'with request ' + c.request_ref if c.request_ref else 'with no change-request reference'}.",
                    f"Payment {p.payment_id} of {format_inr(p.amount)} went to the new account {lag:.1f} day(s) later, released by {p.released_by}.",
                ]
                if revert is not None:
                    lines.append(
                        f"The account was switched back to {c.old_value} by {revert.changed_by} on {revert.changed_at:%d %b %Y}, "
                        f"{(revert.changed_at - c.changed_at).days} days after the first change."
                    )
                ids = [c.change_id] + ([revert.change_id] if revert is not None else [])
                findings.append(
                    Finding(
                        "VM-01",
                        f"{vend.loc[vendor, 'name']}: paid to a new bank account {lag:.0f} day(s) after it was changed",
                        "high" if revert is not None else "medium",
                        float(p.amount),
                        {"payments": [p.payment_id], "vendor_changes": ids},
                        lines,
                        {"vendor_changes": rows(ch, "vendor_id", [vendor]), "payments": rows(pays, "payment_id", [p.payment_id])},
                        {"vendors": [vendor], "users": sorted({c.changed_by, p.released_by})},
                        {"reverted": revert is not None},
                    )
                )
    return findings, len(bank), "vendor bank-account changes"


VM02 = ControlSpec(
    "VM-02",
    "Ghost and duplicate vendor indicators",
    "Vendor master",
    "Every vendor is a real, independent business, set up once.",
    "A fictitious vendor that pays an employee, or a second record for an existing supplier used to bill twice.",
    "Existence, occurrence",
    "Score each paid vendor on indicators: bank account (current or any held earlier, from the change log) or "
    "address matching an employee, bank account or PAN shared with an older vendor record, GSTIN check-character, PAN or state mismatch, large spend with no GSTIN, "
    "first payment within days of creation, and spend mostly without POs. Vendors at or above the score "
    "threshold are exceptions; when two records share details only the newer one is scored for it.",
    "vendors",
    "Verify the vendor's existence (GST portal lookup, site visit, MCA record); compare its bank account and address "
    "with HR records; block the record until cleared.",
)

WEIGHTS = {
    "employee_bank": 3.0,
    "employee_address": 2.0,
    "shared_bank": 1.5,
    "shared_pan": 1.0,
    "gstin_check": 1.5,
    "gstin_pan": 1.0,
    "gstin_state": 0.5,
    "unregistered_spend": 1.0,
    "fast_first_payment": 0.75,
    "mostly_non_po": 0.75,
}


@control(VM02)
def ghost_vendors(ds: Dataset, th: Thresholds) -> tuple[list[Finding], int, str]:
    vend = ds["vendors"].sort_values(["created_at", "vendor_id"])
    emp = ds["employees"]
    pays = ds["payments"]
    inv = ds["invoices"]
    paid = pays.groupby("vendor_id")["amount"].sum()
    first_pay = pays.groupby("vendor_id")["paid_at"].min()
    nonpo = pays.merge(inv[["invoice_id", "po_id"]], on="invoice_id")
    nonpo_share = nonpo.assign(np=nonpo["po_id"].isna() * nonpo["amount"]).groupby("vendor_id")["np"].sum() / paid
    emp_bank = {str(e.bank_account): e.emp_id for e in emp.itertuples()}
    # Every account a vendor has held: the master plus old and new values in its change history.
    held: dict[str, set[str]] = defaultdict(set)
    for v in vend.itertuples():
        held[v.vendor_id].add(str(v.bank_account))
    ch = ds["vendor_changes"]
    for c in ch[ch["field"] == "bank_account"].itertuples():
        held[c.vendor_id].update({str(c.old_value), str(c.new_value)})
    period_start = pays["paid_at"].min().normalize()
    seen_bank: dict[str, str] = {}
    seen_pan: dict[str, str] = {}
    signals: dict[str, list[tuple[str, str]]] = defaultdict(list)
    for v in vend.itertuples():
        vid = v.vendor_id
        for acct in sorted(held[vid]):
            if acct in emp_bank:
                signals[vid].append(("employee_bank", f"Bank account {acct} is employee {emp_bank[acct]}'s salary account."))
                break
        for e in emp.itertuples():
            if address_match(v.address, e.address):
                signals[vid].append(("employee_address", f"Address '{v.address}' matches employee {e.emp_id}'s address '{e.address}'."))
                break
        shared = sorted(a for a in held[vid] if a in seen_bank)
        if shared:
            signals[vid].append(("shared_bank", f"Bank account {shared[0]} is also held, now or earlier, by older vendor {seen_bank[shared[0]]}."))
        for acct in held[vid]:
            seen_bank.setdefault(acct, vid)
        if v.pan and v.pan in seen_pan:
            signals[vid].append(("shared_pan", f"PAN {v.pan} is already used by older vendor {seen_pan[v.pan]}."))
        elif v.pan:
            seen_pan[v.pan] = vid
        for p in gstin_problems(v.gstin, v.pan, v.state_code):
            kind = "gstin_check" if "check character" in p else "gstin_pan" if "PAN" in p else "gstin_state"
            signals[vid].append((kind, p))
        spend = float(paid.get(vid, 0.0))
        if not v.gstin and spend > th.unregistered_spend_limit:
            signals[vid].append(("unregistered_spend", f"No GSTIN, yet paid {format_inr(spend)} in the period."))
        if v.created_at >= period_start and vid in first_pay.index:
            lag = (first_pay[vid] - v.created_at).days
            if lag <= th.new_vendor_fast_payment_days:
                signals[vid].append(("fast_first_payment", f"Created {v.created_at:%d %b %Y} and first paid {lag} day(s) later."))
        if float(nonpo_share.get(vid, 0.0)) >= 0.8:
            signals[vid].append(("mostly_non_po", f"{float(nonpo_share[vid]):.0%} of payments were for invoices with no purchase order."))
    findings = []
    for vid, sig in signals.items():
        if vid not in paid.index:
            continue
        score = sum(WEIGHTS[k] for k, _ in {k: m for k, m in sig}.items())
        if score < th.ghost_score_threshold:
            continue
        v = vend.set_index("vendor_id").loc[vid]
        lines = [f"Vendor {vid} ({v['name']}) scored {score:.2f} against a threshold of {th.ghost_score_threshold:.2f}; paid {format_inr(float(paid[vid]))}."]
        lines += [f"[+{WEIGHTS[k]:.2f}] {m}" for k, m in sig]
        matches = emp[emp["emp_id"].isin([m.split("employee ")[1].split("'")[0] for k, m in sig if k.startswith("employee")])]
        findings.append(
            Finding(
                "VM-02",
                f"{v['name']}: ghost or duplicate vendor indicators (score {score:.2f})",
                "high" if score >= 3 else "medium",
                float(paid[vid]),
                {"vendors": [vid]},
                lines,
                {"vendors": rows(vend, "vendor_id", [vid]), "payments": rows(pays, "vendor_id", [vid]), "employees": matches},
                {"vendors": [vid], "users": [str(v["created_by"])]},
                {"score": score, "signals": [k for k, _ in sig]},
            )
        )
    return findings, int(paid.shape[0]), "vendors paid in the period"
