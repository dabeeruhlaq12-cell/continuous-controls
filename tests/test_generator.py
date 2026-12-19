from collections import defaultdict

import pandas as pd
import pytest

from ccm.data import SchemaError, from_frames, load_dataset, save_dataset
from ccm.synth import GroundTruth, SynthConfig, generate


def test_same_seed_same_data(seeded):
    ds, _ = seeded
    again, _ = generate(SynthConfig(seed=1))
    assert ds.fingerprint == again.fingerprint
    other, _ = generate(SynthConfig(seed=2))
    assert other.fingerprint != ds.fingerprint


def test_round_trip_through_csv(seeded, tmp_path):
    ds, gt = seeded
    save_dataset(ds, tmp_path)
    gt.save(tmp_path / "ground_truth.json")
    loaded = load_dataset(tmp_path)
    assert loaded.fingerprint == ds.fingerprint
    assert GroundTruth.load(tmp_path / "ground_truth.json").failures == gt.failures


def test_missing_column_is_rejected(seeded):
    ds, _ = seeded
    frames = dict(ds.tables)
    frames["payments"] = frames["payments"].drop(columns=["bank_account"])
    with pytest.raises(SchemaError, match="bank_account"):
        from_frames(frames)


def test_ground_truth_keys_exist(seeded):
    ds, gt = seeded
    id_col = {
        "payments": "payment_id",
        "invoices": "invoice_id",
        "purchase_orders": "po_id",
        "users": "user_id",
        "vendors": "vendor_id",
        "journal_entries": "je_id",
        "vendor_changes": "change_id",
    }
    for f in gt.failures + gt.decoys:
        for table, ids in f["keys"].items():
            if table == "populations":
                continue
            assert set(ids) <= set(ds[table][id_col[table]]), (f, table)


def test_journals_balance_and_invoices_add_up(seeded):
    ds, _ = seeded
    je = ds["journal_entries"].groupby("je_id")[["debit", "credit"]].sum()
    assert (je["debit"] - je["credit"]).abs().max() < 0.011
    inv = ds["invoices"]
    assert ((inv["net_amount"] + inv["gst_amount"] - inv["gross_amount"]).abs() < 0.011).all()


def test_payments_go_to_vendor_account_on_record(seeded):
    """Every payment uses the bank account the vendor master held at that moment, frauds included."""
    ds, _ = seeded
    hist = defaultdict(list)
    for v in ds["vendors"].itertuples():
        hist[v.vendor_id].append((v.created_at, None))
    changes = ds["vendor_changes"]
    first_old = changes[changes["field"] == "bank_account"].sort_values("changed_at").groupby("vendor_id").first()
    for v in ds["vendors"].itertuples():
        start = first_old.loc[v.vendor_id, "old_value"] if v.vendor_id in first_old.index else v.bank_account
        hist[v.vendor_id] = [(pd.Timestamp.min, start)]
    for c in changes[changes["field"] == "bank_account"].sort_values("changed_at").itertuples():
        hist[c.vendor_id].append((c.changed_at, c.new_value))
    for p in ds["payments"].itertuples():
        acct = [a for t, a in hist[p.vendor_id] if t <= p.paid_at][-1]
        assert acct == p.bank_account, p


def test_clean_year_has_no_leaver_activity(clean_year):
    users = clean_year["users"].merge(clean_year["employees"], on="emp_id")
    log = clean_year["access_log"].merge(users[["user_id", "term_date"]], on="user_id")
    assert not (log["ts"].dt.normalize() > log["term_date"]).any()
