"""Generate one financial year of ERP activity for the invented company, then seed failures."""

from __future__ import annotations

import json
from dataclasses import asdict, dataclass, field
from datetime import date, datetime, timedelta
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

from ccm.data import Dataset, from_frames
from ccm.synth import world as W
from ccm.synth.builder import Builder


@dataclass
class SynthConfig:
    seed: int = 1
    n_vendors: int = 320
    n_pos: int = 3200
    n_manual_je: int = 2300
    inject: bool = True


@dataclass
class GroundTruth:
    seed: int
    failures: list[dict[str, Any]] = field(default_factory=list)
    decoys: list[dict[str, Any]] = field(default_factory=list)

    def add_failure(self, control: str, difficulty: str, keys: dict[str, list[str]], description: str, amount: float = 0.0) -> None:
        self.failures.append(
            {
                "failure_id": f"F{len(self.failures) + 1:03d}",
                "control_id": control,
                "difficulty": difficulty,
                "keys": keys,
                "description": description,
                "amount": round(float(amount), 2),
            }
        )

    def add_decoy(self, resembles: str, keys: dict[str, list[str]], description: str) -> None:
        self.decoys.append(
            {
                "decoy_id": f"D{len(self.decoys) + 1:03d}",
                "resembles": resembles,
                "keys": keys,
                "description": description,
            }
        )

    def save(self, path: str | Path) -> None:
        Path(path).write_text(json.dumps(asdict(self), indent=2, default=str) + "\n")

    @classmethod
    def load(cls, path: str | Path) -> GroundTruth:
        raw = json.loads(Path(path).read_text())
        return cls(seed=raw["seed"], failures=raw["failures"], decoys=raw["decoys"])


# ------------------------------------------------------------------------------------ people
def _people(b: Builder, plan_terminations: list[str]) -> dict[str, list[str]]:
    rng = b.rng
    names: set[str] = set()
    by_role: dict[str, list[str]] = {}
    for dept, role, count in W.STAFF:
        for _ in range(count):
            while True:
                name = f"{rng.choice(W.FIRST)} {rng.choice(W.LAST)}"
                if name not in names:
                    names.add(name)
                    break
            join = date(int(rng.integers(2012, 2025)), int(rng.integers(1, 13)), int(rng.integers(1, 28)))
            emp = b.add_employee(name, dept, join)
            first, last = name.split()
            user = b.add_user(emp, (first[0] + last).upper()[:12], datetime(join.year, join.month, join.day, 10))
            b.grant(user, role, max(join, date(2015, 1, 1)), date(9999, 12, 31))
            by_role.setdefault(role, []).append(user)
    # Batch user for interfaces.
    batch = b.add_user(None, "SYSBATCH", datetime(2015, 1, 1, 0, 0))
    b.grant(batch, "Z_GL_ACCT", date(2015, 1, 1), date(9999, 12, 31), track=False)
    by_role["BATCH"] = [batch]
    # Ordinary leavers: account disabled within a day, nothing posted afterwards.
    for role in ("Z_BUYER", "Z_STORES", "Z_DISPLAY"):
        user = by_role[role][-1]
        term = date(2025, int(rng.integers(6, 12)), int(rng.integers(1, 28)))
        _terminate(b, user, term, disabled=True)
    # Leavers chosen by the injector: employment ends, but the account is never disabled.
    for user in plan_terminations:
        term = date(2025, int(rng.integers(8, 12)), int(rng.integers(1, 28)))
        _terminate(b, user, term, disabled=False)
    for role, limit in W.PO_LIMITS.items():
        for user in by_role[role]:
            b.rows["approval_limits"].append({"user_id": user, "doc_type": "PO", "limit_inr": limit})
    return by_role


def _terminate(b: Builder, user: str, term: date, disabled: bool) -> None:
    emp = b.user_emp[user]
    assert emp is not None
    b.emp_term[emp] = term
    b.employee_row(emp)["term_date"] = term
    urow = next(r for r in b.rows["users"] if r["user_id"] == user)
    if disabled:
        urow["disabled_at"] = W.at(term + timedelta(days=int(b.rng.integers(0, 2))), 18.0)
    for r in b.rows["user_roles"]:
        if r["user_id"] == user and disabled:
            r["valid_to"] = term + timedelta(days=1)


# ----------------------------------------------------------------------------------- vendors
def _vendors(b: Builder, cfg: SynthConfig) -> dict[str, Any]:
    rng = b.rng
    cats = list(W.CATEGORIES)
    weights = np.array([0.3, 0.12, 0.25, 0.1, 0.1, 0.13])
    names: set[str] = set()
    vendor_ids, vendor_weight, materials = [], [], {}
    for i in range(cfg.n_vendors):
        cat = str(rng.choice(cats, p=weights))
        words, mats, mu = W.CATEGORIES[cat]
        while True:
            name = f"{rng.choice(W.V_PREFIX)} {rng.choice(words)} {rng.choice(W.V_SUFFIX)}"
            if name not in names:
                names.add(name)
                break
        state = str(rng.choice(list(W.STATE_WEIGHTS), p=list(W.STATE_WEIGHTS.values())))
        in_year = rng.random() < 0.08
        if in_year:
            d = W.next_workday(W.FY_START + timedelta(days=int(rng.integers(0, 270))))
        else:
            d = W.next_workday(date(int(rng.integers(2016, 2025)), int(rng.integers(1, 13)), int(rng.integers(1, 28))))
        admin = str(rng.choice(b.role_users["Z_VENDOR_ADMIN"]))
        registered = rng.random() > 0.05
        vid = b.add_vendor(
            name,
            state,
            admin,
            W.office_time(rng, d),
            terms=int(rng.choice([30, 45, 45, 60])),
            gst_registered=registered,
            category=cat,
        )
        vendor_ids.append(vid)
        vendor_weight.append(1.0 / (i + 1) ** 0.7)
        k = int(rng.integers(1, min(3, len(mats)) + 1))
        chosen = rng.choice(mats, size=k, replace=False)
        materials[vid] = [(str(m), float(round(np.exp(rng.normal(mu - 2.5, 0.8)), 2))) for m in chosen]
    w = np.array(vendor_weight)
    rng.shuffle(w)
    return {"ids": vendor_ids, "weights": w / w.sum(), "materials": materials}


def _recurring_vendors(b: Builder) -> list[dict[str, Any]]:
    """Landlords and monthly service contracts billed without a purchase order."""
    rng = b.rng
    admin = b.role_users["Z_VENDOR_ADMIN"][0]
    specs = [
        ("Rent", "P", False, 150_000.0, "RENT/{m}", 0.0),
        ("Rent", "P", True, 95_000.0, "R-{m}", 0.18),
        ("Rent", "C", True, 240_000.0, "LIC/{m}/WH", 0.18),
        ("Security", "C", True, 182_400.0, "SEC/{y}/{n:02d}", 0.18),
        ("Housekeeping", "C", True, 76_500.0, "HK-{n:03d}", 0.18),
        ("AMC", "C", True, 41_300.0, "AMC/{m}", 0.18),
        ("Canteen", "C", True, 133_000.0, "CNT{n:04d}", 0.05),
        ("Audit", "F", True, 225_000.0, "FEE/{y}/{n}", 0.18),
    ]
    out = []
    for kind, holder, reg, amount, fmt, rate in specs:
        surname = str(rng.choice(W.LAST))
        name = {
            "Rent": f"{rng.choice(W.FIRST)} {surname}" if holder == "P" else f"{surname} Estates Pvt Ltd",
            "Security": f"{rng.choice(W.V_PREFIX)} Security Services Pvt Ltd",
            "Housekeeping": f"{rng.choice(W.V_PREFIX)} Facility Services",
            "AMC": f"{rng.choice(W.V_PREFIX)} Elevators Pvt Ltd",
            "Canteen": f"{rng.choice(W.V_PREFIX)} Caterers",
            "Audit": f"{surname} & Associates",
        }[kind]
        vid = b.add_vendor(
            name,
            "23",
            admin,
            W.at(date(2021, 4, 5), 11.0),
            terms=15,
            holder=holder,
            gst_registered=reg,
            inv_fmt=fmt,
            category="SVC",
        )
        out.append({"vid": vid, "kind": kind, "amount": amount, "fmt": fmt, "rate": rate})
    return out


# ------------------------------------------------------------------------------ procurement
def _procure(b: Builder, cfg: SynthConfig, vend: dict[str, Any]) -> None:
    rng = b.rng
    days = W.workdays(W.FY_START, W.FY_END - timedelta(days=15))
    gst_by_cat = {"RAW": 0.18, "PACK": 0.12, "MRO": 0.18, "CHEM": 0.18, "LOG": 0.12, "SVC": 0.18}
    for _ in range(cfg.n_pos):
        d = days[int(rng.integers(0, len(days)))]
        created = W.office_time(rng, d, 10.0, 18.0)
        for _attempt in range(20):
            vid = str(rng.choice(vend["ids"], p=vend["weights"]))
            if b.vendor[vid]["created_at"] < created:
                break
        buyer = b.pick("Z_BUYER", d)
        mats = vend["materials"][vid]
        k = int(rng.choice([1, 1, 1, 2, 2, 3]))
        lines = []
        for m in range(k):
            material, price = mats[m % len(mats)]
            target = float(np.exp(rng.normal(np.log(42_000), 1.05)))
            qty = float(max(1, round(target / price)))
            lines.append((material, qty, price))
        po = b.add_po(vid, buyer, created, lines)
        _deliver_and_bill(b, po, gst_by_cat[b.vendor[vid]["category"]])


def _deliver_and_bill(b: Builder, po: str, rate: float) -> None:
    rng = b.rng
    head = b.po[po]
    vid = head["vendor_id"]
    po_lines = [v for (p, _), v in b.po_line.items() if p == po]
    first = W.next_workday(head["approved_at"].date() + timedelta(days=int(rng.integers(3, 25))))
    batches: list[tuple[date, list[tuple[int, float]]]]
    if rng.random() < 0.12:
        second = W.next_workday(first + timedelta(days=int(rng.integers(5, 16))))
        batches = [
            (first, [(ln["line_no"], float(np.floor(ln["qty"] * 0.6)) or 1.0) for ln in po_lines]),
            (second, [(ln["line_no"], ln["qty"] - (float(np.floor(ln["qty"] * 0.6)) or 1.0)) for ln in po_lines]),
        ]
    else:
        batches = [(first, [(ln["line_no"], ln["qty"]) for ln in po_lines])]
    for d, items in batches:
        if d > W.FY_END:
            return
        items = [(line, q) for line, q in items if q > 0]
        if not items:
            continue
        stores = b.pick("Z_STORES", d)
        ts = W.office_time(rng, d)
        inv_lines = []
        for line, qty in items:
            grn = b.add_grn(po, line, qty, stores, ts)
            pl = b.po_line[(po, line)]
            inv_lines.append({"po_line_no": line, "grn_id": grn, "qty": qty, "unit_price": pl["unit_price"], "description": pl["material"]})
        inv_date = d + timedelta(days=int(rng.integers(0, 8)))
        post_day = W.next_workday(inv_date + timedelta(days=int(rng.integers(1, 7))))
        if post_day > W.FY_END:
            return
        clerk = b.pick("Z_AP_CLERK", post_day)
        inv = b.add_invoice(vid, b.next_invoice_no(vid), inv_date, inv_lines, clerk, W.office_time(rng, post_day), po=po, gst_rate=rate)
        b.pay_normally(inv)


def _recurring_bills(b: Builder, recurring: list[dict[str, Any]]) -> None:
    rng = b.rng
    months = pd.date_range(W.FY_START, W.FY_END, freq="MS")
    for spec in recurring:
        quarterly = spec["kind"] == "Audit"
        for n, m in enumerate(months, 1):
            if quarterly and m.month not in (6, 9, 12, 3):
                continue
            inv_date = date(m.year, m.month, int(rng.integers(1, 5)))
            number = spec["fmt"].format(m=m.strftime("%b-%y").upper(), y="2025-26", n=n)
            post_day = W.next_workday(inv_date + timedelta(days=int(rng.integers(1, 5))))
            clerk = b.pick("Z_AP_CLERK", post_day)
            line = {"qty": 1.0, "unit_price": spec["amount"], "description": f"{spec['kind']} - {m.strftime('%B %Y')}"}
            inv = b.add_invoice(spec["vid"], number, inv_date, [line], clerk, W.office_time(rng, post_day), gst_rate=spec["rate"])
            b.pay_normally(inv)


def _bank_changes(b: Builder, vend: dict[str, Any], gt: GroundTruth) -> None:
    """Ordinary bank-detail changes: most with a change request, a few without (sloppy, not fraud)."""
    rng = b.rng
    candidates = [v for v in vend["ids"] if b.vendor[v]["created_at"].date() < W.FY_START]
    picks = rng.choice(candidates, size=17, replace=False)
    for i, vid in enumerate(picks):
        d = W.next_workday(W.FY_START + timedelta(days=int(rng.integers(20, 330))))
        ts = W.office_time(rng, d)
        ref = None if i >= 14 else f"VCR-2025-{int(rng.integers(100, 999))}"
        cid = b.change_vendor(str(vid), "bank_account", W.make_bank(rng, b.used_bank), b.pick("Z_VENDOR_ADMIN", d), ts, ref)
        if ref is None:
            gt.add_decoy("VM-01", {"vendor_changes": [cid]}, "Genuine bank change made without a change-request reference")
    # Address and terms changes, all with references.
    for vid in rng.choice(candidates, size=25, replace=False):
        d = W.next_workday(W.FY_START + timedelta(days=int(rng.integers(5, 340))))
        field = str(rng.choice(["address", "payment_terms"]))
        new: Any = W.make_address(rng, b.vendor[str(vid)]["state_code"]) if field == "address" else int(rng.choice([30, 60]))
        b.change_vendor(str(vid), field, new, b.pick("Z_VENDOR_ADMIN", d), W.office_time(rng, d), f"VCR-2025-{int(rng.integers(100, 999))}")


# -------------------------------------------------------------------------------------- GL
JE_PATTERNS = [
    ("5300", "2400", "Accrual - repairs and maintenance", 40_000, 1.2),
    ("5200", "2400", "Accrual - power and fuel", 150_000, 0.9),
    ("5600", "2400", "Accrual - professional fees", 60_000, 1.0),
    ("5800", "1100", "Travel reimbursement", 15_000, 1.0),
    ("5900", "1200", "Bank charges", 3_000, 1.2),
    ("1500", "1200", "Prepaid insurance", 180_000, 1.0),
    ("5100", "1400", "Raw material consumption adjustment", 300_000, 1.4),
    ("1410", "5100", "Finished goods inventory adjustment", 250_000, 1.4),
    ("5400", "2400", "Freight accrual", 50_000, 1.0),
    ("2400", "5300", "Reversal of repairs accrual", 35_000, 1.2),
    ("6000", "1810", "Depreciation adjustment", 80_000, 1.0),
    ("4100", "1300", "Sales credit note", 90_000, 1.2),
    ("5700", "2600", "Wages accrual", 400_000, 0.8),
    ("1600", "2200", "GST set-off reclass", 120_000, 1.3),
]


def _in_close_window(d: date) -> bool:
    nxt = d + timedelta(days=2)
    return nxt.month != d.month or d.day <= 4


def _journals(b: Builder, cfg: SynthConfig, gt: GroundTruth) -> None:
    rng = b.rng
    accountants = b.role_users["Z_GL_ACCT"]
    controllers = b.role_users["Z_FIN_CTRL"]
    habits = {u: rng.choice(len(JE_PATTERNS), size=int(rng.integers(5, 8)), replace=False) for u in accountants}
    all_days = pd.date_range(W.FY_START, W.FY_END).date
    close_days = [d for d in all_days if _in_close_window(d)]
    work = W.workdays(W.FY_START, W.FY_END)
    for _ in range(cfg.n_manual_je):
        in_close = rng.random() < 0.25
        d = close_days[int(rng.integers(0, len(close_days)))] if in_close else work[int(rng.integers(0, len(work)))]
        if not W.is_workday(d) and not (in_close and rng.random() < 0.6):
            d = W.next_workday(d)
        late = in_close and rng.random() < 0.3
        ts = W.office_time(rng, d, 10.0, 20.75 if late else 18.75)
        poster = b.pick("Z_GL_ACCT", d)
        dr, cr, desc, mu, sigma = JE_PATTERNS[int(rng.choice(habits[poster]))]
        amount = round(float(np.exp(rng.normal(np.log(mu), sigma))), 2)
        approver = approved_at = None
        if amount >= 100_000 or not W.is_workday(d):
            approved_at = W.office_time(rng, W.next_workday(d + timedelta(days=int(rng.integers(0, 2)))))
            if approved_at <= ts:
                approved_at = ts + timedelta(minutes=int(rng.integers(15, 120)))
            approver = str(rng.choice(controllers))
        if rng.random() < 0.15 and amount > 20_000:
            part = round(amount * float(rng.uniform(0.3, 0.7)), 2)
            lines = [(dr, part, 0.0), (dr, round(amount - part, 2), 0.0), (cr, 0.0, amount)]
        else:
            lines = [(dr, amount, 0.0), (cr, 0.0, amount)]
        je = b.add_je(lines, poster, ts, desc, approver=approver, approved_at=approved_at)
        if not W.is_workday(d):
            gt.add_decoy("GL-02", {"journal_entries": [je]}, "Close-window entry on a Sunday or holiday, approved by a controller")
    # Standard recurring entries with round amounts, posted every month-end.
    standard = [
        ("5700", "2500", "Provision for bonus", 500_000.0),
        ("5600", "2400", "Provision for audit fee", 150_000.0),
        ("5500", "2400", "Rent provision - warehouse", 300_000.0),
    ]
    for m in pd.date_range(W.FY_START, W.FY_END, freq="ME").date:
        d = m
        while not W.is_workday(d):
            d -= timedelta(days=1)
        for dr, cr, desc, amount in standard:
            poster = b.pick("Z_GL_ACCT", d)
            ts = W.office_time(rng, d, 11.0, 18.0)
            je = b.add_je([(dr, amount, 0.0), (cr, 0.0, amount)], poster, ts, desc, approver=str(rng.choice(controllers)), approved_at=ts + timedelta(hours=2))
            gt.add_decoy("GL-01", {"journal_entries": [je]}, "Recurring standard entry with a round amount")
    # One-off round amounts that are legitimate (advances, settlements), approved.
    for _ in range(8):
        d = work[int(rng.integers(0, len(work)))]
        amount = float(rng.choice([100_000, 150_000, 200_000, 250_000, 300_000, 500_000]))
        poster = b.pick("Z_GL_ACCT", d)
        ts = W.office_time(rng, d)
        je = b.add_je(
            [("1700", amount, 0.0), ("1200", 0.0, amount)],
            poster,
            ts,
            "Advance to contractor against work order",
            approver=str(rng.choice(controllers)),
            approved_at=ts + timedelta(hours=3),
        )
        gt.add_decoy("GL-01", {"journal_entries": [je]}, "Approved one-off advance with a round amount")
    # Interface postings (payroll, depreciation) by the batch user.
    batch = next(r["user_id"] for r in b.rows["users"] if r["username"] == "SYSBATCH")
    for m in pd.date_range(W.FY_START, W.FY_END, freq="ME").date:
        ts = W.at(m, 2.25)
        dep = round(float(rng.uniform(1.8e6, 2.1e6)), 2)
        b.add_je([("6000", dep, 0.0), ("1810", 0.0, dep)], batch, ts, "Depreciation run", source="AUTO")
        pay = round(float(rng.uniform(9.5e6, 1.05e7)), 2)
        b.add_je([("5700", pay, 0.0), ("2600", 0.0, pay)], batch, ts + timedelta(minutes=20), "Payroll interface", source="AUTO")


# ------------------------------------------------------------------------------- top level
def _static_tables(b: Builder) -> None:
    for role, (desc, perms) in W.ROLES.items():
        b.rows["roles"].append({"role_id": role, "description": desc})
        for p in perms:
            b.rows["role_permissions"].append({"role_id": role, "permission": p})
    for d, name in sorted(W.HOLIDAYS.items()):
        b.rows["holidays"].append({"date": d, "name": name})
    for acct, name, kind, suspense in W.ACCOUNTS:
        b.rows["gl_accounts"].append({"account": acct, "name": name, "type": kind, "is_suspense": suspense})


def _current_master(b: Builder) -> None:
    """The vendor table is an extract taken at year-end, so it shows each vendor's latest details."""
    latest_address = {c["vendor_id"]: c["new_value"] for c in sorted(b.rows["vendor_changes"], key=lambda c: c["changed_at"]) if c["field"] == "address"}
    for row in b.rows["vendors"]:
        vid = row["vendor_id"]
        _, row["bank_account"], row["ifsc"] = b.vendor_bank[vid][-1]
        row["payment_terms"] = b.vendor_terms[vid][-1][1]
        row["address"] = latest_address.get(vid, row["address"])


def generate(cfg: SynthConfig | None = None) -> tuple[Dataset, GroundTruth]:
    from ccm.synth import inject

    cfg = cfg or SynthConfig()
    rng = np.random.default_rng(cfg.seed)
    b = Builder(rng)
    gt = GroundTruth(seed=cfg.seed)
    _static_tables(b)
    plan = inject.Plan(rng)
    by_role = _people(b, [])
    if cfg.inject:
        plan.choose_leavers(by_role)
        for user in plan.leavers:
            term = date(2025, int(rng.integers(8, 12)), int(rng.integers(1, 28)))
            _terminate(b, user, term, disabled=False)
    vend = _vendors(b, cfg)
    recurring = _recurring_vendors(b)
    _bank_changes(b, vend, gt)
    _procure(b, cfg, vend)
    _recurring_bills(b, recurring)
    _journals(b, cfg, gt)
    if cfg.inject:
        inject.inject_all(b, gt, plan, vend)
    b.build_access_log()
    _current_master(b)
    frames = {name: pd.DataFrame(rows) for name, rows in b.rows.items()}
    if "mitigations" not in frames:
        frames["mitigations"] = pd.DataFrame(columns=["mitigation_id", "user_id", "rule_id", "valid_from", "valid_to", "owner", "description"])
    return from_frames(frames), gt
