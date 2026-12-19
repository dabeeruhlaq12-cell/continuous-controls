"""Accounts payable controls: duplicate payments and three-way match."""

from __future__ import annotations

from collections import defaultdict
from typing import Any

import pandas as pd

from ccm.config import Thresholds
from ccm.controls.base import ControlSpec, Finding, control, rows
from ccm.data import Dataset
from ccm.money import format_inr
from ccm.textnorm import invoice_key, normalise_invoice_no, similarity


def paid_invoices(ds: Dataset) -> pd.DataFrame:
    pays = ds["payments"]
    inv = ds["invoices"]
    merged = inv.merge(pays[["payment_id", "invoice_id", "amount", "bank_account", "paid_at", "released_by"]], on="invoice_id")
    return merged.sort_values(["paid_at", "payment_id"]).reset_index(drop=True)


AP01 = ControlSpec(
    "AP-01",
    "Exact duplicate payments",
    "Procure to pay",
    "Each vendor invoice is paid once.",
    "The same invoice is paid twice and the overpayment is never recovered.",
    "Occurrence, accuracy",
    "Among paid invoices, group by vendor, invoice number (case and spaces ignored) and gross amount. "
    "Any group with more than one paid invoice is an exception.",
    "payments",
    "Confirm with the vendor statement which payment was applied; raise a debit note or recovery for the other; "
    "find out why the ERP's duplicate-invoice check did not block the second posting.",
)


@control(AP01)
def exact_duplicates(ds: Dataset, th: Thresholds) -> tuple[list[Finding], int, str]:
    paid = paid_invoices(ds)
    paid["inv_key"] = paid["vendor_invoice_no"].map(invoice_key)
    findings = []
    for (vendor, key, amount), grp in paid.groupby(["vendor_id", "inv_key", "gross_amount"], sort=True):
        if grp["invoice_id"].nunique() < 2:
            continue
        name = ds["vendors"].set_index("vendor_id").loc[vendor, "name"]
        lines = [f"Vendor {vendor} ({name}) invoice number {key} for {format_inr(amount)} was posted {grp['invoice_id'].nunique()} times."]
        for r in grp.itertuples():
            lines.append(
                f"Invoice document {r.invoice_id} posted {r.posted_at:%d %b %Y} by {r.posted_by}; "
                f"paid by {r.payment_id} on {r.paid_at:%d %b %Y} to account {r.bank_account}."
            )
        findings.append(
            Finding(
                "AP-01",
                f"{name}: invoice {key} paid {len(grp)} times",
                "high",
                float(amount) * (len(grp) - 1),
                {"payments": list(grp["payment_id"]), "invoices": list(grp["invoice_id"])},
                lines,
                {"invoices": rows(ds["invoices"], "invoice_id", grp["invoice_id"]), "payments": rows(ds["payments"], "payment_id", grp["payment_id"])},
                {"vendors": [vendor], "users": sorted(set(grp["posted_by"]))},
            )
        )
    return findings, len(paid), "paid vendor invoices"


AP02 = ControlSpec(
    "AP-02",
    "Near-duplicate payments",
    "Procure to pay",
    "An invoice re-keyed with a slightly different number, date or vendor record is not paid again.",
    "Duplicates slip past the ERP's exact-match check because the invoice number was typed differently, "
    "scanned with a character swapped, or billed to a second vendor record for the same supplier.",
    "Occurrence",
    "Compare paid invoices that go to the same vendor or the same bank account, with gross amounts within the "
    "tolerance and invoice dates within the window. Invoice numbers are normalised (financial-year tokens, "
    "0/O and 1/I swaps, separators, leading zeros). A pair is an exception when the normalised numbers are equal, "
    "or similar with the same digit run, unless each invoice is backed by its own, different goods receipt.",
    "payments",
    "Compare both invoice images and the goods received; check the vendor statement; if a second vendor record is "
    "involved, block it and merge history into the original.",
)


def _digits(s: str) -> str:
    runs = [p for p in "".join(c if c.isdigit() else " " for c in s).split() if p]
    return max(runs, key=len).lstrip("0") if runs else ""


def _letter_suffix(a: str, b: str) -> bool:
    """True when one number is the other plus one or two letters, e.g. 24 and 24A (a 're-issued' copy)."""
    short, long_ = sorted((a, b), key=len)
    rest = long_[len(short) :]
    return bool(short) and long_.startswith(short) and 1 <= len(rest) <= 2 and rest.isalpha()


@control(AP02)
def near_duplicates(ds: Dataset, th: Thresholds) -> tuple[list[Finding], int, str]:
    paid = paid_invoices(ds)
    grns = ds["invoice_lines"].dropna(subset=["grn_id"]).groupby("invoice_id")["grn_id"].agg(lambda s: frozenset(s))
    recs: dict[str, dict[str, Any]] = {}
    for r in paid.itertuples():
        recs[r.invoice_id] = {
            "vendor": r.vendor_id,
            "bank": r.bank_account,
            "amount": float(r.gross_amount),
            "date": r.invoice_date,
            "raw": invoice_key(r.vendor_invoice_no),
            "norm": normalise_invoice_no(r.vendor_invoice_no),
            "grns": grns.get(r.invoice_id, frozenset()),
            "payment": r.payment_id,
        }
    groups: dict[tuple[str, str], list[str]] = defaultdict(list)
    for inv, rec in recs.items():
        groups[("vendor", rec["vendor"])].append(inv)
        groups[("bank", rec["bank"])].append(inv)
    seen: set[tuple[str, str]] = set()
    findings = []
    vendors = ds["vendors"].set_index("vendor_id")
    for members in groups.values():
        members.sort(key=lambda i: recs[i]["amount"])
        for i, a in enumerate(members):
            ra = recs[a]
            for b in members[i + 1 :]:
                rb = recs[b]
                if rb["amount"] > ra["amount"] * (1 + th.dup_amount_tolerance):
                    break
                pair = (min(a, b), max(a, b))
                if pair in seen:
                    continue
                seen.add(pair)
                if ra["vendor"] == rb["vendor"] and ra["raw"] == rb["raw"] and ra["amount"] == rb["amount"]:
                    continue  # exact duplicate: AP-01
                gap = abs((ra["date"] - rb["date"]).days)
                if gap > th.dup_date_window_days:
                    continue
                equal = ra["norm"] == rb["norm"]
                sim = similarity(ra["norm"], rb["norm"])
                same_digits = bool(_digits(ra["norm"])) and _digits(ra["norm"]) == _digits(rb["norm"])
                suffixed = _letter_suffix(ra["norm"], rb["norm"])
                if not (equal or suffixed or (same_digits and sim >= th.dup_min_similarity)):
                    continue
                if ra["grns"] and rb["grns"] and not (ra["grns"] & rb["grns"]) and not equal:
                    continue
                first, second = sorted([a, b], key=lambda x: recs[x]["payment"])
                r1, r2 = recs[first], recs[second]
                same_vendor = r1["vendor"] == r2["vendor"]
                exact_amount = r1["amount"] == r2["amount"]
                lines = [
                    f"Invoice {first} ({vendors.loc[r1['vendor'], 'name']}, no. {r1['raw']}, {format_inr(r1['amount'])}, dated {r1['date']:%d %b %Y}) "
                    f"and invoice {second} ({vendors.loc[r2['vendor'], 'name']}, no. {r2['raw']}, {format_inr(r2['amount'])}, dated {r2['date']:%d %b %Y}) "
                    "were both paid.",
                    f"Normalised invoice numbers: {r1['norm']} and {r2['norm']} ({'identical' if equal else 'one is the other plus a letter suffix' if _letter_suffix(r1['norm'], r2['norm']) else f'similarity {sim:.2f}, same digit run'}).",
                    f"Invoice dates are {gap} day(s) apart; amounts {'are identical' if exact_amount else 'differ by less than the tolerance'}.",
                ]
                if not same_vendor:
                    lines.append(f"The two vendor records {r1['vendor']} and {r2['vendor']} were paid to the same bank account {r1['bank']}.")
                if not (r1["grns"] or r2["grns"]):
                    lines.append("Neither invoice references a goods receipt.")
                elif not (r1["grns"] and r2["grns"]):
                    lines.append("Only one of the two invoices references a goods receipt; the other has none.")
                else:
                    lines.append("Both invoices reference the same goods receipt.")
                severity = "high" if exact_amount and (equal or not same_vendor) else "medium"
                findings.append(
                    Finding(
                        "AP-02",
                        f"Possible duplicate: {r1['raw']} / {r2['raw']}",
                        severity,
                        min(r1["amount"], r2["amount"]),
                        {"payments": [r1["payment"], r2["payment"]], "invoices": [first, second]},
                        lines,
                        {
                            "invoices": rows(ds["invoices"], "invoice_id", [first, second]),
                            "payments": rows(ds["payments"], "payment_id", [r1["payment"], r2["payment"]]),
                            "vendors": rows(ds["vendors"], "vendor_id", {r1["vendor"], r2["vendor"]}),
                        },
                        {"vendors": sorted({r1["vendor"], r2["vendor"]})},
                        {"similarity": round(sim, 3), "date_gap_days": gap},
                    )
                )
    return findings, len(paid), "paid vendor invoices"


AP03 = ControlSpec(
    "AP-03",
    "Three-way match breaks that were paid",
    "Procure to pay",
    "Vendors are paid only for goods received, at the price agreed on the purchase order.",
    "Paying for goods never delivered, for more units than were received, or at a price above the PO.",
    "Occurrence, accuracy",
    "For every paid invoice line that references a PO line: compare the cumulative quantity billed with the quantity "
    "received on goods receipts posted before the payment, and the invoice unit price with the PO price plus the "
    "price tolerance. A line with no receipt at all, excess quantity or excess price is an exception.",
    "invoices",
    "Get the delivery challan and gate entry for the missing quantity; get the rate approval for the higher price; "
    "recover the excess from the vendor's next payment.",
)


@control(AP03)
def three_way(ds: Dataset, th: Thresholds) -> tuple[list[Finding], int, str]:
    paid = paid_invoices(ds).drop_duplicates("invoice_id")
    lines = ds["invoice_lines"].dropna(subset=["po_line_no"])
    lines = lines.merge(
        paid[["invoice_id", "po_id", "posted_at", "paid_at", "payment_id", "vendor_id", "net_amount", "gross_amount", "posted_by"]], on="invoice_id"
    )
    lines = lines.merge(
        ds["po_lines"][["po_id", "line_no", "qty", "unit_price"]].rename(columns={"line_no": "po_line_no", "qty": "po_qty", "unit_price": "po_price"}),
        on=["po_id", "po_line_no"],
        how="left",
    )
    grn = ds["goods_receipts"]
    # Cumulative quantity billed per PO line, in posting order (including unpaid invoices posted earlier).
    all_lines = ds["invoice_lines"].dropna(subset=["po_line_no"]).merge(ds["invoices"][["invoice_id", "po_id", "posted_at"]], on="invoice_id")
    all_lines = all_lines.sort_values(["posted_at", "invoice_id"])
    all_lines["cum_billed"] = all_lines.groupby(["po_id", "po_line_no"])["qty"].cumsum()
    lines = lines.merge(all_lines[["invoice_id", "line_no", "cum_billed"]], on=["invoice_id", "line_no"])
    grn_by_line = {k: g for k, g in grn.groupby(["po_id", "line_no"])}
    breaks: dict[str, list[tuple[str, float, Any]]] = defaultdict(list)
    for r in lines.itertuples():
        g = grn_by_line.get((r.po_id, r.po_line_no))
        received = 0.0 if g is None else float(g.loc[g["posted_at"] <= r.paid_at, "qty_received"].sum())
        gst_factor = r.gross_amount / r.net_amount if r.net_amount else 1.0
        if received == 0:
            breaks[r.invoice_id].append(
                (
                    f"Line {r.line_no}: {r.qty:g} units of {r.description} billed and paid with no goods receipt on PO {r.po_id}/{r.po_line_no}.",
                    float(r.qty * r.unit_price * gst_factor),
                    r,
                )
            )
            continue
        if r.cum_billed > received + th.qty_tolerance:
            excess = min(float(r.qty), float(r.cum_billed - received))
            breaks[r.invoice_id].append(
                (
                    f"Line {r.line_no}: {r.cum_billed:g} units billed in total against PO line {r.po_id}/{r.po_line_no} but only {received:g} received before payment.",
                    excess * float(r.unit_price) * gst_factor,
                    r,
                )
            )
        if r.unit_price > r.po_price * (1 + th.price_tolerance):
            pct = (r.unit_price / r.po_price - 1) * 100
            breaks[r.invoice_id].append(
                (
                    f"Line {r.line_no}: invoice price {format_inr(r.unit_price)} is {pct:.1f}% above the PO price {format_inr(r.po_price)} (tolerance {th.price_tolerance:.0%}).",
                    float((r.unit_price - r.po_price) * r.qty) * gst_factor,
                    r,
                )
            )
    findings = []
    for inv, items in sorted(breaks.items()):
        r0 = items[0][2]
        risk = sum(x[1] for x in items)
        no_grn = any("no goods receipt" in x[0] for x in items)
        reasoning = [f"Invoice {inv} (vendor {r0.vendor_id}, PO {r0.po_id}) was paid by {r0.payment_id} on {r0.paid_at:%d %b %Y}."] + [x[0] for x in items]
        findings.append(
            Finding(
                "AP-03",
                f"Invoice {inv}: {len(items)} match break(s)",
                "high" if no_grn or risk > 100_000 else "medium",
                risk,
                {"invoices": [inv], "payments": [r0.payment_id]},
                reasoning,
                {
                    "invoices": rows(ds["invoices"], "invoice_id", [inv]),
                    "invoice_lines": rows(ds["invoice_lines"], "invoice_id", [inv]),
                    "po_lines": rows(ds["po_lines"], "po_id", [r0.po_id]),
                    "goods_receipts": rows(grn, "po_id", [r0.po_id]),
                    "payments": rows(ds["payments"], "payment_id", [r0.payment_id]),
                },
                {"vendors": [r0.vendor_id], "users": [r0.posted_by]},
            )
        )
    return findings, len(lines), "paid invoice lines that reference a PO"
