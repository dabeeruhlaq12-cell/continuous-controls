"""Row builders that keep the synthetic ERP tables consistent with each other.

Base data and seeded failures are both created through these helpers, so a seeded duplicate
payment, say, has a real invoice, the vendor's bank account at the time and an access-log trail,
exactly like an ordinary one.
"""

from __future__ import annotations

import bisect
from collections import defaultdict
from datetime import date, datetime, timedelta
from typing import Any

import numpy as np

from ccm.synth import world as W


class Builder:
    def __init__(self, rng: np.random.Generator) -> None:
        self.rng = rng
        self.rows: dict[str, list[dict[str, Any]]] = defaultdict(list)
        self.counters: dict[str, int] = defaultdict(int)
        self.used_pan: set[str] = set()
        self.used_bank: set[str] = set()
        self.role_users: dict[str, list[str]] = defaultdict(list)
        self.user_emp: dict[str, str | None] = {}
        self.emp_term: dict[str, date | None] = {}
        self.emp_join: dict[str, date] = {}
        self.vendor: dict[str, dict[str, Any]] = {}
        self.vendor_bank: dict[str, list[tuple[datetime, str, str]]] = defaultdict(list)
        self.vendor_terms: dict[str, list[tuple[datetime, int]]] = defaultdict(list)
        self.vendor_inv_fmt: dict[str, tuple[str, int]] = {}
        self.po: dict[str, dict[str, Any]] = {}
        self.po_line: dict[tuple[str, int], dict[str, Any]] = {}
        self.invoice: dict[str, dict[str, Any]] = {}
        self.actions: list[tuple[str, datetime, str]] = []  # user, ts, detail

    # ------------------------------------------------------------------ ids
    def nid(self, kind: str) -> str:
        self.counters[kind] += 1
        n = self.counters[kind]
        return {
            "emp": f"E{1000 + n}",
            "user": f"U{n:03d}",
            "vendor": f"V{10000 + n}",
            "chg": f"CH{n:06d}",
            "po": f"45{n:08d}",
            "grn": f"50{n:08d}",
            "inv": f"51{n:08d}",
            "pay": f"20{n:08d}",
            "je": f"JE{n:07d}",
            "evt": f"EV{n:07d}",
            "mit": f"MIT{n:03d}",
        }[kind]

    def log(self, user: str, ts: datetime, detail: str) -> None:
        self.actions.append((user, ts, detail))

    # ------------------------------------------------------------ people
    def add_employee(self, name: str, dept: str, join: date, term: date | None = None) -> str:
        emp = self.nid("emp")
        acct, ifsc = W.make_bank(self.rng, self.used_bank)
        self.rows["employees"].append(
            {
                "emp_id": emp,
                "name": name,
                "department": dept,
                "pan": W.make_pan(self.rng, "P", self.used_pan),
                "bank_account": acct,
                "ifsc": ifsc,
                "address": W.make_address(self.rng, "23"),
                "join_date": join,
                "term_date": term,
            }
        )
        self.emp_term[emp] = term
        self.emp_join[emp] = join
        return emp

    def employee_row(self, emp: str) -> dict[str, Any]:
        return next(r for r in self.rows["employees"] if r["emp_id"] == emp)

    def add_user(self, emp: str | None, username: str, created: datetime, disabled: datetime | None = None) -> str:
        user = self.nid("user")
        self.rows["users"].append(
            {
                "user_id": user,
                "emp_id": emp,
                "username": username,
                "created_at": created,
                "disabled_at": disabled,
            }
        )
        self.user_emp[user] = emp
        return user

    def grant(self, user: str, role: str, start: date, end: date, track: bool = True) -> None:
        self.rows["user_roles"].append({"user_id": user, "role_id": role, "valid_from": start, "valid_to": end})
        if track:
            self.role_users[role].append(user)

    def active(self, user: str, d: date) -> bool:
        emp = self.user_emp.get(user)
        if emp is None:
            return True
        term = self.emp_term.get(emp)
        return self.emp_join[emp] <= d and (term is None or d <= term)

    def pick(self, role: str, d: date, exclude: tuple[str, ...] = ()) -> str:
        pool = [u for u in self.role_users[role] if self.active(u, d) and u not in exclude]
        return str(self.rng.choice(pool))

    # ----------------------------------------------------------- vendors
    def add_vendor(
        self,
        name: str,
        state: str,
        created_by: str,
        created_at: datetime,
        *,
        terms: int = 45,
        holder: str = "C",
        gst_registered: bool = True,
        pan: str | None = None,
        gstin: str | None = None,
        address: str | None = None,
        bank: tuple[str, str] | None = None,
        inv_fmt: str | None = None,
        category: str = "MRO",
    ) -> str:
        vid = self.nid("vendor")
        pan = pan or W.make_pan(self.rng, holder, self.used_pan)
        if gstin is None and gst_registered:
            gstin = W.gstin_for(state, pan)
        acct, ifsc = bank or W.make_bank(self.rng, self.used_bank)
        row = {
            "vendor_id": vid,
            "name": name,
            "gstin": gstin,
            "pan": pan,
            "state_code": state,
            "address": address or W.make_address(self.rng, state),
            "bank_account": acct,
            "ifsc": ifsc,
            "payment_terms": terms,
            "created_by": created_by,
            "created_at": created_at,
        }
        self.rows["vendors"].append(row)
        self.vendor[vid] = {**row, "category": category}
        self.vendor_bank[vid].append((created_at, acct, ifsc))
        self.vendor_terms[vid].append((created_at, terms))
        initials = "".join(w[0] for w in name.split() if w[0].isalpha())[:3].upper() or "VN"
        fmt = inv_fmt or str(
            self.rng.choice(
                [
                    "INV-{n:04d}",
                    "{n}",
                    "{a}/2025-26/{n:04d}",
                    "GST/{n:05d}",
                    "{a}-{n}",
                    "TI{n:06d}",
                    "{a}/{n:03d}/25-26",
                ]
            )
        )
        self.vendor_inv_fmt[vid] = (fmt.replace("{a}", initials), int(self.rng.integers(1, 900)))
        if created_at.date() >= W.FY_START:
            self.log(created_by, created_at, f"XK01 create vendor {vid}")
        return vid

    def next_invoice_no(self, vid: str) -> str:
        fmt, n = self.vendor_inv_fmt[vid]
        n += int(self.rng.integers(1, 6))  # vendors bill other customers in between
        self.vendor_inv_fmt[vid] = (fmt, n)
        return fmt.format(n=n, m="X" + str(n), y="2025-26")

    def change_vendor(
        self,
        vid: str,
        field: str,
        new: Any,
        by: str,
        ts: datetime,
        ref: str | None,
    ) -> str:
        cid = self.nid("chg")
        if field == "bank_account":
            old = self.bank_at(vid, ts)
            acct, ifsc = new
            self.rows["vendor_changes"].append(
                {
                    "change_id": cid,
                    "vendor_id": vid,
                    "field": "bank_account",
                    "old_value": old[0],
                    "new_value": acct,
                    "changed_by": by,
                    "changed_at": ts,
                    "request_ref": ref,
                }
            )
            if ifsc != old[1]:
                self.rows["vendor_changes"].append(
                    {
                        "change_id": self.nid("chg"),
                        "vendor_id": vid,
                        "field": "ifsc",
                        "old_value": old[1],
                        "new_value": ifsc,
                        "changed_by": by,
                        "changed_at": ts,
                        "request_ref": ref,
                    }
                )
            self._insert(self.vendor_bank[vid], (ts, acct, ifsc))
        elif field == "payment_terms":
            old_terms = self.terms_at(vid, ts)
            self.rows["vendor_changes"].append(
                {
                    "change_id": cid,
                    "vendor_id": vid,
                    "field": field,
                    "old_value": str(old_terms),
                    "new_value": str(new),
                    "changed_by": by,
                    "changed_at": ts,
                    "request_ref": ref,
                }
            )
            self._insert(self.vendor_terms[vid], (ts, int(new)))
        else:
            self.rows["vendor_changes"].append(
                {
                    "change_id": cid,
                    "vendor_id": vid,
                    "field": field,
                    "old_value": self.vendor[vid].get(field),
                    "new_value": new,
                    "changed_by": by,
                    "changed_at": ts,
                    "request_ref": ref,
                }
            )
        self.log(by, ts, f"XK02 change vendor {vid} {field}")
        return cid

    @staticmethod
    def _insert(history: list[Any], item: tuple[Any, ...]) -> None:
        bisect.insort(history, item, key=lambda x: x[0])

    def bank_at(self, vid: str, ts: datetime) -> tuple[str, str]:
        hist = self.vendor_bank[vid]
        current = hist[0]
        for h in hist:
            if h[0] <= ts:
                current = h
        return current[1], current[2]

    def terms_at(self, vid: str, ts: datetime) -> int:
        hist = self.vendor_terms[vid]
        current = hist[0]
        for h in hist:
            if h[0] <= ts:
                current = h
        return current[1]

    # -------------------------------------------------------- purchasing
    @staticmethod
    def approver_role(amount: float) -> str:
        for role, limit in W.PO_LIMITS.items():
            if amount <= limit:
                return role
        return "Z_CFO"

    def add_po(
        self,
        vid: str,
        creator: str,
        created_at: datetime,
        lines: list[tuple[str, float, float]],
        *,
        approver: str | None = None,
        approved_at: datetime | None = None,
        plant: str | None = None,
    ) -> str:
        po = self.nid("po")
        total = 0.0
        for i, (material, qty, price) in enumerate(lines, 1):
            amount = round(qty * price, 2)
            total += amount
            row = {"po_id": po, "line_no": i, "material": material, "qty": qty, "unit_price": price, "amount": amount}
            self.rows["po_lines"].append(row)
            self.po_line[(po, i)] = row
        total = round(total, 2)
        d = created_at.date()
        if approved_at is None:
            approved_at = W.office_time(self.rng, W.next_workday(d + timedelta(days=int(self.rng.integers(0, 3)))))
            if approved_at <= created_at:
                approved_at = created_at + timedelta(minutes=int(self.rng.integers(20, 240)))
        if approver is None:
            approver = self.pick(self.approver_role(total), approved_at.date(), exclude=(creator,))
        row = {
            "po_id": po,
            "vendor_id": vid,
            "plant": plant or str(self.rng.choice(list(W.PLANTS))),
            "material_group": self.vendor[vid]["category"],
            "created_by": creator,
            "created_at": created_at,
            "approved_by": approver,
            "approved_at": approved_at,
            "total_amount": total,
        }
        self.rows["purchase_orders"].append(row)
        self.po[po] = row
        self.log(creator, created_at, f"ME21N create PO {po}")
        self.log(approver, approved_at, f"ME29N approve PO {po}")
        return po

    def add_grn(self, po: str, line: int, qty: float, by: str, ts: datetime) -> str:
        grn = self.nid("grn")
        self.rows["goods_receipts"].append(
            {
                "grn_id": grn,
                "po_id": po,
                "line_no": line,
                "qty_received": qty,
                "posted_by": by,
                "posted_at": ts,
            }
        )
        self.log(by, ts, f"MIGO goods receipt {grn} for PO {po}/{line}")
        return grn

    def add_invoice(
        self,
        vid: str,
        number: str,
        inv_date: date,
        lines: list[dict[str, Any]],
        by: str,
        posted_at: datetime,
        *,
        po: str | None = None,
        gst_rate: float = 0.18,
        due: date | None = None,
    ) -> str:
        inv = self.nid("inv")
        net = 0.0
        for i, ln in enumerate(lines, 1):
            amount = round(ln["qty"] * ln["unit_price"], 2)
            net += amount
            self.rows["invoice_lines"].append(
                {
                    "invoice_id": inv,
                    "line_no": i,
                    "po_line_no": ln.get("po_line_no"),
                    "grn_id": ln.get("grn_id"),
                    "description": ln.get("description", ""),
                    "qty": ln["qty"],
                    "unit_price": ln["unit_price"],
                    "amount": amount,
                }
            )
        net = round(net, 2)
        gst = round(net * gst_rate, 2)
        if due is None:
            due = inv_date + timedelta(days=self.terms_at(vid, posted_at))
        row = {
            "invoice_id": inv,
            "vendor_id": vid,
            "vendor_invoice_no": number,
            "invoice_date": inv_date,
            "po_id": po,
            "net_amount": net,
            "gst_amount": gst,
            "gross_amount": round(net + gst, 2),
            "posted_by": by,
            "posted_at": posted_at,
            "due_date": due,
        }
        self.rows["invoices"].append(row)
        self.invoice[inv] = row
        self.log(by, posted_at, f"MIRO post invoice {inv}")
        return inv

    def payment_run_time(self, earliest: date) -> datetime:
        d = earliest
        while d.weekday() not in (1, 4) or not W.is_workday(d):
            d += timedelta(days=1)
        return W.at(d, float(self.rng.uniform(15.0, 17.5)))

    def add_payment(
        self,
        inv: str,
        paid_at: datetime,
        by: str,
        *,
        bank: tuple[str, str] | None = None,
        amount: float | None = None,
    ) -> str:
        pay = self.nid("pay")
        row = self.invoice[inv]
        vid = row["vendor_id"]
        acct, ifsc = bank or self.bank_at(vid, paid_at)
        self.rows["payments"].append(
            {
                "payment_id": pay,
                "invoice_id": inv,
                "vendor_id": vid,
                "amount": row["gross_amount"] if amount is None else amount,
                "bank_account": acct,
                "ifsc": ifsc,
                "paid_at": paid_at,
                "released_by": by,
            }
        )
        self.log(by, paid_at, f"F110 release payment {pay} for invoice {inv}")
        return pay

    def pay_normally(self, inv: str) -> str | None:
        row = self.invoice[inv]
        earliest = max(row["due_date"] - timedelta(days=int(self.rng.integers(0, 4))), row["posted_at"].date() + timedelta(days=1))
        paid_at = self.payment_run_time(earliest)
        if paid_at.date() > W.FY_END:
            return None
        return self.add_payment(inv, paid_at, self.pick("Z_TREASURY", paid_at.date()))

    # --------------------------------------------------------------- GL
    def add_je(
        self,
        lines: list[tuple[str, float, float]],
        by: str,
        ts: datetime,
        desc: str,
        *,
        source: str = "MANUAL",
        approver: str | None = None,
        approved_at: datetime | None = None,
    ) -> str:
        je = self.nid("je")
        for i, (acct, dr, cr) in enumerate(lines, 1):
            self.rows["journal_entries"].append(
                {
                    "je_id": je,
                    "line_no": i,
                    "account": acct,
                    "debit": round(dr, 2),
                    "credit": round(cr, 2),
                    "source": source,
                    "description": desc,
                    "posted_by": by,
                    "posted_at": ts,
                    "approved_by": approver,
                    "approved_at": approved_at,
                }
            )
        if source == "MANUAL":
            self.log(by, ts, f"FB50 post journal {je}")
            if approver and approved_at:
                self.log(approver, approved_at, f"FBV0 approve journal {je}")
        return je

    # ---------------------------------------------------------- finish
    def build_access_log(self, idle_login_rate: float = 0.12) -> None:
        by_day: dict[tuple[str, date], list[datetime]] = defaultdict(list)
        for user, ts, _ in self.actions:
            by_day[(user, ts.date())].append(ts)
        events: list[tuple[datetime, str, str, str]] = []
        for (user, _day), stamps in by_day.items():
            first, last = min(stamps), max(stamps)
            events.append((first - timedelta(minutes=int(self.rng.integers(3, 50))), user, "LOGIN", "SAPGUI"))
            events.append((last + timedelta(minutes=int(self.rng.integers(3, 50))), user, "LOGOUT", "SAPGUI"))
        for user, ts, detail in self.actions:
            events.append((ts, user, "TCODE", detail))
        # Display users and others log in on ordinary days without posting anything.
        days = W.workdays(W.FY_START, W.FY_END)
        for row in self.rows["users"]:
            user = row["user_id"]
            if row["emp_id"] is None:
                continue
            for d in days:
                if (user, d) in by_day or not self.active(user, d) or self.rng.random() > idle_login_rate:
                    continue
                login = W.office_time(self.rng, d, 9.0, 11.0)
                events.append((login, user, "LOGIN", "SAPGUI"))
                events.append((login + timedelta(hours=float(self.rng.uniform(1, 8))), user, "LOGOUT", "SAPGUI"))
        events.sort(key=lambda e: (e[0], e[1], e[2]))
        for ts, user, event, detail in events:
            self.rows["access_log"].append(
                {
                    "event_id": self.nid("evt"),
                    "user_id": user,
                    "ts": ts,
                    "event": event,
                    "detail": detail,
                }
            )
