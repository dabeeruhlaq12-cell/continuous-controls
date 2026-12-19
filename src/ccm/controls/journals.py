"""General ledger controls: round sums, posting time and Benford conformity."""

from __future__ import annotations

from datetime import timedelta

import pandas as pd

from ccm import benford
from ccm.config import Thresholds
from ccm.controls.base import ControlSpec, Finding, control, rows
from ccm.data import Dataset
from ccm.money import format_inr


def manual_heads(ds: Dataset) -> pd.DataFrame:
    je = ds["journal_entries"]
    man = je[je["source"] == "MANUAL"]
    heads = (
        man.groupby("je_id")
        .agg(
            posted_by=("posted_by", "first"),
            posted_at=("posted_at", "first"),
            approved_by=("approved_by", "first"),
            description=("description", "first"),
            amount=("debit", "sum"),
            debit_accounts=("account", lambda s: ",".join(sorted(set(man.loc[s.index][man.loc[s.index, "debit"] > 0]["account"])))),
        )
        .reset_index()
    )
    return heads


def _acct_label(accounts: pd.DataFrame, a: str) -> str:
    return f"{a} {accounts.loc[a, 'name']}"


GL01 = ControlSpec(
    "GL-01",
    "Round-sum manual journals",
    "Record to report",
    "Manual journals reflect real, supported amounts.",
    "Estimates, plugs and fabricated entries tend to use round numbers; a one-off round entry to suspense or "
    "miscellaneous near a quarter-end is a classic earnings-management or concealment signal.",
    "Accuracy, valuation",
    "Manual journals at or above the minimum amount whose total is an exact multiple of the rounding unit. "
    "Entries recurring with the same accounts and amount in at least the minimum number of months are standard "
    "entries and are excluded. High severity for suspense or miscellaneous accounts, or the last three days of a quarter.",
    "journal_entries",
    "Obtain the calculation and support for the amount; check for reversal in the next period; ask who requested it.",
)


@control(GL01)
def round_sums(ds: Dataset, th: Thresholds) -> tuple[list[Finding], int, str]:
    heads = manual_heads(ds)
    heads["month"] = heads["posted_at"].dt.to_period("M")
    recurring = heads.groupby(["debit_accounts", "amount"])["month"].nunique()
    accounts = ds["gl_accounts"].set_index("account")
    findings = []
    for r in heads.itertuples():
        if r.amount < th.round_min_amount or abs(r.amount / th.round_unit - round(r.amount / th.round_unit)) > 1e-9:
            continue
        if recurring.get((r.debit_accounts, r.amount), 0) >= th.recurring_min_months:
            continue
        accts = r.debit_accounts.split(",")
        sensitive = any(accounts.loc[a, "is_suspense"] or a == "5900" for a in accts if a in accounts.index)
        d = r.posted_at
        q_end = pd.Timestamp(d.year, ((d.month - 1) // 3 + 1) * 3, 1) + pd.offsets.MonthEnd(0)
        late_quarter = (q_end.normalize() - d.normalize()).days <= 2
        lines = [
            f"Manual journal {r.je_id} for {format_inr(r.amount)} (an exact multiple of {format_inr(th.round_unit, 0)}) posted by {r.posted_by} "
            f"on {r.posted_at:%d %b %Y %H:%M}, approved by {r.approved_by or 'nobody'}.",
            f"Debit account(s): {', '.join(_acct_label(accounts, a) for a in accts if a in accounts.index)}. Description: '{r.description}'.",
            "The same accounts and amount do not recur in other months, so this is not a standard entry.",
        ]
        if late_quarter:
            lines.append(f"Posted within three days of the quarter-end {q_end:%d %b %Y}.")
        findings.append(
            Finding(
                "GL-01",
                f"Round-sum journal {r.je_id} for {format_inr(r.amount, 0)}",
                "high" if sensitive or late_quarter else "medium",
                float(r.amount),
                {"journal_entries": [r.je_id]},
                lines,
                {"journal_entries": rows(ds["journal_entries"], "je_id", [r.je_id])},
                {"users": [r.posted_by]},
            )
        )
    return findings, len(heads), "manual journals"


GL02 = ControlSpec(
    "GL-02",
    "Manual journals at unusual times",
    "Record to report",
    "Manual journals are posted during normal working time or, at month-end close, with independent approval.",
    "Entries made at night, on Sundays or holidays, when no one else is watching, are a common sign of override or concealment.",
    "Occurrence",
    "Manual journals posted on a weekend day, a company holiday, or outside business hours. Weekend or holiday "
    "entries inside the month-end close window, within business hours and approved by a different user, are "
    "expected close activity and are excluded.",
    "journal_entries",
    "Ask the poster why the entry was made then; check the access log for the session; review the entry's support and whether it was reversed.",
)


def in_close_window(ts: pd.Timestamp, th: Thresholds) -> bool:
    d = ts.normalize()
    month_end = d + pd.offsets.MonthEnd(0)
    return (month_end - d).days < th.close_days_before_month_end or d.day <= th.close_days_after_month_start


@control(GL02)
def odd_hours(ds: Dataset, th: Thresholds) -> tuple[list[Finding], int, str]:
    heads = manual_heads(ds)
    holidays = {pd.Timestamp(d).normalize(): n for d, n in zip(ds["holidays"]["date"], ds["holidays"]["name"], strict=True)}
    findings = []
    for r in heads.itertuples():
        ts = r.posted_at
        reasons = []
        if ts.weekday() in th.weekend_days:
            reasons.append(f"a {ts:%A} (non-working day)")
        if ts.normalize() in holidays:
            reasons.append(f"a company holiday ({holidays[ts.normalize()]})")
        hour = ts.hour + ts.minute / 60
        after_hours = hour < th.business_start_hour or hour >= th.business_end_hour
        if after_hours:
            reasons.append(f"outside business hours ({th.business_start_hour:02d}:00-{th.business_end_hour:02d}:00)")
        if not reasons:
            continue
        independent = r.approved_by is not None and r.approved_by != r.posted_by
        if not after_hours and in_close_window(ts, th) and independent:
            continue
        severity = "high" if hour < 5 or not independent else "medium"
        lines = [
            f"Manual journal {r.je_id} for {format_inr(r.amount)} was posted by {r.posted_by} at {ts:%H:%M} on {ts:%A %d %b %Y}, "
            + " and ".join(reasons)
            + ".",
            f"Approved by {r.approved_by}." if independent else "It has no independent approval.",
            "It falls inside the month-end close window." if in_close_window(ts, th) else "It is outside the month-end close window.",
        ]
        log = ds["access_log"]
        session = log[(log["user_id"] == r.posted_by) & (log["ts"] >= ts - timedelta(hours=3)) & (log["ts"] <= ts + timedelta(hours=3))]
        findings.append(
            Finding(
                "GL-02",
                f"Journal {r.je_id} posted {ts:%a %d %b %H:%M}",
                severity,
                float(r.amount),
                {"journal_entries": [r.je_id]},
                lines,
                {"journal_entries": rows(ds["journal_entries"], "je_id", [r.je_id]), "access_log": session},
                {"users": [r.posted_by]},
            )
        )
    return findings, len(heads), "manual journals"


GL03 = ControlSpec(
    "GL-03",
    "Benford first-digit conformity",
    "Record to report",
    "Amounts entered by each person follow the distribution of naturally occurring financial data.",
    "Invented amounts (fictitious journals or invoices) rarely follow Benford's law; one person's entries deviating strongly is a lead for targeted testing.",
    "Occurrence, accuracy",
    "For each person's manual journals and each AP clerk's posted invoices, with at least the minimum count: "
    "first-digit distribution against Benford, excess MAD (MAD minus the MAD expected from sample size) and a "
    "chi-square test. A population above the excess-MAD threshold with a p-value below the cut-off is an exception.",
    "populations",
    "Select the entries with the most over-represented leading digits for vouching; interview the preparer.",
)


@control(GL03)
def benford_test(ds: Dataset, th: Thresholds) -> tuple[list[Finding], int, str]:
    heads = manual_heads(ds)
    pops = [
        (f"manual_je_poster:{u}", "manual journals posted by", u, g["amount"], g["je_id"], "journal_entries", "je_id") for u, g in heads.groupby("posted_by")
    ]
    inv = ds["invoices"]
    pops += [
        (f"invoice_poster:{u}", "invoices posted by", u, g["gross_amount"], g["invoice_id"], "invoices", "invoice_id") for u, g in inv.groupby("posted_by")
    ]
    findings = []
    tested = 0
    for key, label, user, amounts, ids, table, col in pops:
        n = int((amounts >= 10).sum())
        if n < th.benford_min_n:
            continue
        tested += 1
        obs = benford.counts(amounts)
        m = benford.mad(obs)
        excess = m - benford.expected_mad(n)
        stat, p = benford.chi_square(obs)
        if excess < th.benford_excess_mad or p > th.benford_max_p:
            continue
        z = benford.z_scores(obs)
        actual = obs / obs.sum()
        digit_table = pd.DataFrame(
            {"digit": benford.DIGITS, "expected_share": benford.EXPECTED.round(4), "actual_share": actual.round(4), "count": obs.astype(int), "z": z.round(2)}
        )
        over = [int(d) for d in benford.DIGITS[(actual > benford.EXPECTED) & (z > 1.96)]]
        sample_ids = [i for i, a in zip(ids, amounts, strict=True) if benford.first_digit(a) in over][:25]
        lines = [
            f"{n} {label} {user}: MAD {m:.4f} ({benford.nigrini_band(m)} on Nigrini's bands), expected from sample size alone {benford.expected_mad(n):.4f}, "
            f"excess {excess:.4f} (threshold {th.benford_excess_mad}).",
            f"Chi-square {stat:.1f} on 8 degrees of freedom, p = {p:.2e}.",
            f"Over-represented leading digit(s): {', '.join(map(str, over)) or 'none significant'}; under-represented: "
            f"{', '.join(str(int(d)) for d in benford.DIGITS[(actual < benford.EXPECTED) & (z > 1.96)]) or 'none significant'}.",
        ]
        findings.append(
            Finding(
                "GL-03",
                f"Amounts {label} {user} deviate from Benford's law",
                "medium",
                0.0,
                {"populations": [key]},
                lines,
                {"first_digit_test": digit_table, table: rows(ds[table], col, sample_ids)},
                {"users": [user]},
                {"mad": m, "excess_mad": excess, "p": p, "n": n},
            )
        )
    return findings, tested, "populations (one per person) with enough entries to test"
