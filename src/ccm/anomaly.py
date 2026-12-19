"""Unsupervised anomaly scores for payments and manual journals.

An isolation forest (Liu, Ting and Zhou, 2008) written in NumPy so the package has no machine-learning
dependency. It needs no labels: points that random axis-aligned cuts isolate quickly get high scores.
The scores feed the risk ranking; they are never a finding on their own, and the evaluation reports
how well they separate seeded failures from ordinary activity.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd

from ccm.data import Dataset

EULER = 0.5772156649


def _c(n: float) -> float:
    if n <= 1:
        return 0.0
    if n == 2:
        return 1.0
    return 2.0 * (np.log(n - 1) + EULER) - 2.0 * (n - 1) / n


@dataclass
class _Node:
    feature: int = -1
    split: float = 0.0
    left: _Node | None = None
    right: _Node | None = None
    size: int = 0


class IsolationForest:
    def __init__(self, n_trees: int = 150, sample_size: int = 256, seed: int = 0) -> None:
        self.n_trees, self.sample_size, self.seed = n_trees, sample_size, seed
        self.trees: list[_Node] = []
        self.psi = sample_size

    def fit(self, x: np.ndarray) -> IsolationForest:
        rng = np.random.default_rng(self.seed)
        self.psi = min(self.sample_size, len(x))
        limit = int(np.ceil(np.log2(max(self.psi, 2))))
        self.trees = []
        for _ in range(self.n_trees):
            idx = rng.choice(len(x), size=self.psi, replace=False)
            self.trees.append(self._grow(x[idx], 0, limit, rng))
        return self

    def _grow(self, x: np.ndarray, depth: int, limit: int, rng: np.random.Generator) -> _Node:
        if depth >= limit or len(x) <= 1:
            return _Node(size=len(x))
        spread = x.max(axis=0) - x.min(axis=0)
        candidates = np.flatnonzero(spread > 0)
        if candidates.size == 0:
            return _Node(size=len(x))
        f = int(rng.choice(candidates))
        split = float(rng.uniform(x[:, f].min(), x[:, f].max()))
        mask = x[:, f] < split
        return _Node(f, split, self._grow(x[mask], depth + 1, limit, rng), self._grow(x[~mask], depth + 1, limit, rng))

    def _path(self, row: np.ndarray, node: _Node, depth: int) -> float:
        while node.left is not None and node.right is not None:
            node = node.left if row[node.feature] < node.split else node.right
            depth += 1
        return depth + _c(node.size)

    def score(self, x: np.ndarray) -> np.ndarray:
        """Anomaly score in (0, 1); values well above 0.5 are unusual."""
        lengths = np.array([[self._path(r, t, 0) for t in self.trees] for r in x]).mean(axis=1)
        return 2.0 ** (-lengths / _c(self.psi))


def _robust_z(values: pd.Series, groups: pd.Series) -> pd.Series:
    med = values.groupby(groups).transform("median")
    mad = (values - med).abs().groupby(groups).transform("median").replace(0, np.nan)
    return ((values - med) / (1.4826 * mad)).fillna(0.0).clip(-10, 10)


def payment_features(ds: Dataset) -> pd.DataFrame:
    p = ds["payments"].merge(ds["invoices"][["invoice_id", "invoice_date", "posted_at", "po_id"]], on="invoice_id")
    v = ds["vendors"].set_index("vendor_id")
    ch = ds["vendor_changes"]
    bank = ch[ch["field"] == "bank_account"]
    log_amt = np.log10(p["amount"].clip(lower=1))
    recent_change = []
    for r in p.itertuples():
        b = bank[(bank["vendor_id"] == r.vendor_id) & (bank["changed_at"] <= r.paid_at) & (bank["changed_at"] >= r.paid_at - pd.Timedelta(days=30))]
        recent_change.append(float(len(b) > 0))
    counts = p.groupby("vendor_id")["payment_id"].transform("count")
    feats = pd.DataFrame(
        {
            "log_amount": log_amt,
            "amount_z_in_vendor": _robust_z(log_amt, p["vendor_id"]),
            "days_invoice_to_pay": (p["paid_at"] - p["invoice_date"]).dt.days.clip(-5, 200),
            "days_post_to_pay": (p["paid_at"] - p["posted_at"]).dt.days.clip(-5, 200),
            "vendor_age_days": (p["paid_at"] - p["vendor_id"].map(v["created_at"])).dt.days.clip(0, 3650),
            "non_po": p["po_id"].isna().astype(float),
            "bank_change_30d": recent_change,
            "log_vendor_payments": np.log1p(counts),
            "round_thousand": ((p["amount"] % 1000) == 0).astype(float),
        }
    )
    feats.index = p["payment_id"].values
    return feats


def journal_features(ds: Dataset) -> pd.DataFrame:
    je = ds["journal_entries"]
    man = je[je["source"] == "MANUAL"]
    holidays = set(pd.to_datetime(ds["holidays"]["date"]).dt.normalize())
    heads = man.groupby("je_id").agg(
        posted_by=("posted_by", "first"),
        posted_at=("posted_at", "first"),
        approved_by=("approved_by", "first"),
        amount=("debit", "sum"),
        lines=("line_no", "count"),
    )
    debit_acct = man[man["debit"] > 0].groupby("je_id")["account"].first()
    heads["account"] = debit_acct
    pair_freq = heads.groupby(["posted_by", "account"])["amount"].transform("count") / heads.groupby("posted_by")["amount"].transform("count")
    ts = heads["posted_at"]
    month_end = ts.dt.normalize() + pd.offsets.MonthEnd(0)
    suspense = set(ds["gl_accounts"].loc[ds["gl_accounts"]["is_suspense"], "account"])
    feats = pd.DataFrame(
        {
            "log_amount": np.log10(heads["amount"].clip(lower=1)),
            "hour": ts.dt.hour + ts.dt.minute / 60,
            "non_working_day": ((ts.dt.day_of_week == 6) | ts.dt.normalize().isin(holidays)).astype(float),
            "round_10k": ((heads["amount"] % 10_000) == 0).astype(float),
            "account_rarity_for_user": 1 - pair_freq,
            "days_to_month_end": (month_end - ts.dt.normalize()).dt.days,
            "unapproved": heads["approved_by"].isna().astype(float),
            "lines": heads["lines"].astype(float),
            "suspense_or_misc": heads["account"].isin(suspense | {"5900"}).astype(float),
        }
    )
    return feats


def score_transactions(ds: Dataset, seed: int = 0) -> dict[str, pd.Series]:
    out = {}
    for name, feats in (("payments", payment_features(ds)), ("journal_entries", journal_features(ds))):
        x = feats.to_numpy(dtype=float)
        x = (x - x.mean(axis=0)) / np.where(x.std(axis=0) > 0, x.std(axis=0), 1)
        model = IsolationForest(seed=seed).fit(x)
        out[name] = pd.Series(model.score(x), index=feats.index, name="anomaly")
    return out
