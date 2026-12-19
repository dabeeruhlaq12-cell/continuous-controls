"""Thresholds for every control test. Override any of them with ``ccm run --config file.json``."""

from __future__ import annotations

import json
from dataclasses import asdict, dataclass, fields
from pathlib import Path


@dataclass
class Thresholds:
    # AP-02 near-duplicate payments
    dup_amount_tolerance: float = 0.005  # relative difference allowed between the two amounts
    dup_date_window_days: int = 15  # invoice dates at most this far apart
    dup_min_similarity: float = 0.70  # normalised invoice numbers, when their digit runs agree
    # AP-03 three-way match
    price_tolerance: float = 0.02  # invoice price may exceed PO price by this fraction
    qty_tolerance: float = 0.0  # units billed beyond units received
    # P2P-01 split purchase orders
    split_window_days: int = 7  # largest gap between consecutive POs in one cluster
    split_min_ratio: float = 0.5  # each PO at least this share of the limit it sits under
    # SOD-02 / VM-01
    vendor_change_window_days: int = 30  # a payment this soon after the same user changed the vendor
    bank_change_window_days: int = 14  # payment this soon after a bank-account change
    bank_revert_days: int = 90  # a change undone within this many days counts as reverted
    # VM-02 ghost vendors
    ghost_score_threshold: float = 2.0
    unregistered_spend_limit: float = 2_000_000.0  # spend without a GSTIN above this adds to the score
    new_vendor_fast_payment_days: int = 14
    # GL-01 round sums
    round_min_amount: float = 100_000.0
    round_unit: float = 10_000.0
    recurring_min_months: int = 3
    # GL-02 posting time
    business_start_hour: int = 7
    business_end_hour: int = 21
    weekend_days: tuple[int, ...] = (6,)  # Monday=0. The company works Monday to Saturday.
    close_days_before_month_end: int = 2
    close_days_after_month_start: int = 4
    # GL-03 Benford
    benford_min_n: int = 150
    benford_excess_mad: float = 0.006
    benford_max_p: float = 0.001

    @classmethod
    def load(cls, path: str | Path | None) -> Thresholds:
        if path is None:
            return cls()
        raw = json.loads(Path(path).read_text())
        known = {f.name for f in fields(cls)}
        unknown = set(raw) - known
        if unknown:
            raise ValueError(f"unknown threshold(s): {', '.join(sorted(unknown))}")
        if "weekend_days" in raw:
            raw["weekend_days"] = tuple(raw["weekend_days"])
        return cls(**raw)

    def as_dict(self) -> dict[str, object]:
        return asdict(self)
