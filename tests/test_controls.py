"""Each control on a clean generated year, then with one planted problem."""

from datetime import timedelta

import pandas as pd

from ccm.config import Thresholds
from ccm.controls import run_all

TH = Thresholds()


def findings(ds, cid, th=TH):
    return run_all(ds, th, only={cid})[0].findings


def append(ds, table, row):
    ds.tables[table] = pd.concat([ds.tables[table], pd.DataFrame([row])], ignore_index=True)


def test_clean_year_is_quiet_on_the_precise_controls(clean):
    quiet = ["AP-01", "AP-02", "AP-03", "P2P-02", "VM-02", "SOD-01", "SOD-02", "AC-03", "GL-02", "GL-03"]
    for r in run_all(clean, TH, only=set(quiet)):
        assert r.findings == [], (r.spec.control_id, [f.title for f in r.findings])


def _paid_invoice(ds, with_po=True):
    inv = ds["invoices"]
    inv = inv[inv["po_id"].notna() if with_po else inv["po_id"].isna()]
    pay = ds["payments"].merge(inv, on=["invoice_id", "vendor_id"])
    return pay.iloc[len(pay) // 2]


def _copy_invoice(ds, p, number, shift_days=10):
    inv = ds["invoices"].set_index("invoice_id").loc[p["invoice_id"]].to_dict()
    new_inv = "5199999999"
    append(
        ds, "invoices", {**inv, "invoice_id": new_inv, "vendor_invoice_no": number, "po_id": None, "posted_at": inv["posted_at"] + timedelta(days=shift_days)}
    )
    append(
        ds,
        "invoice_lines",
        {
            "invoice_id": new_inv,
            "line_no": 1,
            "po_line_no": None,
            "grn_id": None,
            "description": "copy",
            "qty": 1.0,
            "unit_price": inv["net_amount"],
            "amount": inv["net_amount"],
        },
    )
    pay = ds["payments"].set_index("payment_id").loc[p["payment_id"]].to_dict()
    append(ds, "payments", {**pay, "payment_id": "2099999999", "invoice_id": new_inv, "paid_at": pay["paid_at"] + timedelta(days=shift_days)})


def test_exact_duplicate(clean):
    p = _paid_invoice(clean)
    _copy_invoice(clean, p, p["vendor_invoice_no"])
    (f,) = findings(clean, "AP-01")
    assert set(f.keys["payments"]) == {p["payment_id"], "2099999999"}
    assert findings(clean, "AP-02") == []


def test_near_duplicate_with_reformatted_number(clean):
    p = _paid_invoice(clean)
    number = str(p["vendor_invoice_no"])
    _copy_invoice(clean, p, number.replace("0", "O") if "0" in number else number + "A")
    (f,) = findings(clean, "AP-02")
    assert "2099999999" in f.keys["payments"]
    assert any("goods receipt" in line for line in f.reasoning)


def test_short_paid_quantity_and_price(clean):
    p = _paid_invoice(clean)
    lines = clean["invoice_lines"]
    idx = lines.index[lines["invoice_id"] == p["invoice_id"]][0]
    grn_id = lines.at[idx, "grn_id"]
    g = clean.tables["goods_receipts"]
    g.loc[g["grn_id"] == grn_id, "qty_received"] = (g.loc[g["grn_id"] == grn_id, "qty_received"] * 0.5).round()
    (f,) = findings(clean, "AP-03")
    assert f.keys["invoices"] == [p["invoice_id"]] and any("received" in line for line in f.reasoning)


def test_price_tolerance(clean):
    p = _paid_invoice(clean)
    lines = clean.tables["invoice_lines"]
    idx = lines.index[lines["invoice_id"] == p["invoice_id"]][0]
    base = lines.at[idx, "unit_price"]
    lines.at[idx, "unit_price"] = round(base * 1.015, 2)
    assert findings(clean, "AP-03") == []
    lines.at[idx, "unit_price"] = round(base * 1.03, 2)
    (f,) = findings(clean, "AP-03")
    assert any("above the PO price" in line for line in f.reasoning)


def test_split_orders_cluster(clean):
    po = clean["purchase_orders"].iloc[100].to_dict()
    base = len(findings(clean, "P2P-01"))
    for k in range(3):
        append(clean, "purchase_orders", {**po, "po_id": f"459999999{k}", "total_amount": 96_000.0 + k, "created_at": po["created_at"] + timedelta(hours=k)})
    found = findings(clean, "P2P-01")
    assert len(found) == base + 1
    assert any({"4599999990", "4599999991", "4599999992"} <= set(f.keys["purchase_orders"]) for f in found)


def test_approval_beyond_limit(clean):
    po = clean.tables["purchase_orders"]
    lim = clean["approval_limits"]
    lead = lim.loc[lim["limit_inr"] == 100_000, "user_id"].iloc[0]
    i = po.index[po["total_amount"] > 200_000][0]
    po.at[i, "approved_by"] = lead
    (f,) = findings(clean, "P2P-02")
    assert f.keys["purchase_orders"] == [po.at[i, "po_id"]]


def test_sod_assigned_and_mitigated(clean):
    ur = clean["user_roles"]
    clerk = ur.loc[ur["role_id"] == "Z_AP_CLERK", "user_id"].iloc[0]
    start, end = pd.Timestamp("2025-06-01"), pd.Timestamp("2025-06-03")
    append(clean, "user_roles", {"user_id": clerk, "role_id": "Z_TREASURY", "valid_from": start, "valid_to": end})
    (f,) = findings(clean, "SOD-01")
    assert f.keys["users"] == [clerk] and "SOD-R05" in f.attributes["rules"]
    append(
        clean,
        "mitigations",
        {
            "mitigation_id": "M1",
            "user_id": clerk,
            "rule_id": "SOD-R05",
            "valid_from": start,
            "valid_to": end,
            "owner": "CFO",
            "description": "leave cover, reviewed",
        },
    )
    assert findings(clean, "SOD-01") == []


def test_self_approved_journal(clean):
    je = clean.tables["journal_entries"]
    jid = je.loc[je["approved_by"].notna() & (je["source"] == "MANUAL"), "je_id"].iloc[0]
    je.loc[je["je_id"] == jid, "approved_by"] = je.loc[je["je_id"] == jid, "posted_by"]
    (f,) = findings(clean, "SOD-02")
    assert f.keys["journal_entries"] == [jid]


def test_bank_change_before_payment(clean):
    base = {f.finding_id for f in findings(clean, "VM-01")}  # genuine changes made without a request reference
    p = clean["payments"].iloc[400]
    new_acct = "99990000111122"
    change = {
        "change_id": "CHX1",
        "vendor_id": p["vendor_id"],
        "field": "bank_account",
        "old_value": p["bank_account"],
        "new_value": new_acct,
        "changed_by": "U040",
        "changed_at": p["paid_at"] - timedelta(days=2),
        "request_ref": None,
    }
    append(clean, "vendor_changes", change)
    pays = clean.tables["payments"]
    pays.loc[pays["payment_id"] == p["payment_id"], "bank_account"] = new_acct
    (f,) = [f for f in findings(clean, "VM-01") if f.finding_id not in base]
    assert f.keys["payments"] == [p["payment_id"]] and f.severity == "medium"
    vc = clean.tables["vendor_changes"]
    vc.loc[vc["change_id"] == "CHX1", "request_ref"] = "VCR-1"
    assert {f.finding_id for f in findings(clean, "VM-01")} == base


def test_vendor_paid_to_employee_account(clean):
    emp = clean["employees"].iloc[5]
    vend = clean.tables["vendors"]
    vid = clean["payments"]["vendor_id"].iloc[0]
    vend.loc[vend["vendor_id"] == vid, "bank_account"] = emp["bank_account"]
    (f,) = findings(clean, "VM-02")
    assert f.keys["vendors"] == [vid] and "employee_bank" in f.attributes["signals"]


def test_leaver_activity(clean):
    users = clean["users"].merge(clean["employees"], on="emp_id")
    leaver = users[users["term_date"].notna()].iloc[0]
    append(
        clean,
        "access_log",
        {"event_id": "EVX", "user_id": leaver["user_id"], "ts": leaver["term_date"] + timedelta(days=5, hours=11), "event": "LOGIN", "detail": "SAPGUI"},
    )
    (f,) = findings(clean, "AC-03")
    assert f.keys["users"] == [leaver["user_id"]] and f.severity == "medium"


def test_round_sum_and_odd_hours(clean):
    je = clean.tables["journal_entries"]
    heads = je[(je["source"] == "MANUAL") & (je["line_no"] == 1)]
    jid = heads[heads["posted_at"].dt.day == 15]["je_id"].iloc[0]
    rows = je["je_id"] == jid
    je.loc[rows & (je["debit"] > 0), "debit"] = 0.0
    je.loc[rows & (je["line_no"] == 1), "debit"] = 300_000.0
    je.loc[rows & (je["credit"] > 0), "credit"] = 300_000.0
    assert any(f.keys["journal_entries"] == [jid] for f in findings(clean, "GL-01"))
    assert not any(f.keys["journal_entries"] == [jid] for f in findings(clean, "GL-02"))
    sunday = je.loc[rows, "posted_at"].iloc[0].normalize()
    sunday += timedelta(days=(6 - sunday.weekday()) % 7, hours=2)
    je.loc[rows, "posted_at"] = sunday
    (f,) = findings(clean, "GL-02")
    assert f.keys["journal_entries"] == [jid] and f.severity == "high"
