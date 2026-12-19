"""Seeded control failures, each recorded in the ground truth with a difficulty level.

Difficulty describes how hard the failure is to see, not how serious it is:

* ``easy``     - the textbook pattern.
* ``medium``   - the pattern with ordinary noise (typos, a few days apart, a composite role).
* ``hard``     - needs data joined across tables or a looser threshold.
* ``evasive``  - built to slip under the documented thresholds. The rules are expected to miss
  these, and the evaluation reports them so the blind spots are visible.

Decoys are legitimate activity that looks like a failure (a firefighter ID used under an approved
mitigation, a group company sharing a bank account). They measure false positives.
"""

from __future__ import annotations

from datetime import date, datetime, timedelta
from typing import Any

import numpy as np

from ccm.policy import conflicting_rules
from ccm.synth import world as W
from ccm.synth.builder import Builder
from ccm.synth.generate import GroundTruth, _deliver_and_bill


class Plan:
    """Choices that must be made before ordinary activity is generated."""

    def __init__(self, rng: np.random.Generator) -> None:
        self.rng = rng
        self.leavers: list[str] = []

    def choose_leavers(self, by_role: dict[str, list[str]]) -> None:
        self.leavers = [by_role["Z_GL_ACCT"][0], by_role["Z_AP_CLERK"][0], by_role["Z_BUYER"][0]]


class Injector:
    def __init__(self, b: Builder, gt: GroundTruth, plan: Plan, vend: dict[str, Any]) -> None:
        self.b, self.gt, self.plan, self.vend = b, gt, plan, vend
        self.rng = b.rng
        self.used_users: set[str] = set(plan.leavers)
        self.used_vendors: set[str] = set()
        self.extra_roles: set[str] = set()
        self.pay_times: dict[str, list[datetime]] = {}
        for p in b.rows["payments"]:
            self.pay_times.setdefault(p["vendor_id"], []).append(p["paid_at"])

    # ------------------------------------------------------------ helpers
    def day(self, start: date = W.FY_START + timedelta(days=20), end: date = W.FY_END - timedelta(days=25)) -> date:
        span = (end - start).days
        return W.next_workday(start + timedelta(days=int(self.rng.integers(0, span))))

    def fresh_user(self, role: str) -> str:
        pool = [u for u in self.b.role_users[role] if u not in self.used_users and self.b.active(u, W.FY_END)]
        user = str(self.rng.choice(pool))
        self.used_users.add(user)
        return user

    def po_vendor(self) -> str:
        pool = [v for v in self.vend["ids"] if v not in self.used_vendors and self.b.vendor[v]["created_at"].date() < W.FY_START]
        vid = str(self.rng.choice(pool))
        self.used_vendors.add(vid)
        return vid

    def lines_for(self, vid: str, target: float, n: int = 1) -> list[tuple[str, float, float]]:
        mats = self.vend["materials"][vid]
        out = []
        for i in range(n):
            material, price = mats[i % len(mats)]
            share = target / n
            qty = float(np.floor(share / price))
            if qty < 1:
                qty, price = 1.0, round(share * 0.97, 2)
            out.append((material, qty, price))
        return out

    def grant_role(self, user: str, role: str, start: date, end: date) -> None:
        if role.startswith("Z_X_") and role not in self.extra_roles:
            self.extra_roles.add(role)
        self.b.grant(user, role, start, end, track=False)

    def custom_role(self, role: str, desc: str, perms: list[str]) -> None:
        if role in self.extra_roles:
            return
        self.extra_roles.add(role)
        self.b.rows["roles"].append({"role_id": role, "description": desc})
        for p in perms:
            self.b.rows["role_permissions"].append({"role_id": role, "permission": p})

    def no_payments_between(self, vid: str, start: datetime, end: datetime) -> bool:
        return not any(start <= t <= end for t in self.pay_times.get(vid, []))

    def non_po_invoice(
        self,
        vid: str,
        number: str,
        inv_date: date,
        amount_net: float,
        clerk: str,
        posted: datetime,
        rate: float = 0.18,
        desc: str = "Services as per agreement",
        due: date | None = None,
    ) -> str:
        line = {"qty": 1.0, "unit_price": round(amount_net, 2), "description": desc}
        return self.b.add_invoice(vid, number, inv_date, [line], clerk, posted, gst_rate=rate, due=due)

    def paid_invoice(self, non_po: bool) -> tuple[str, str]:
        """An ordinary paid invoice from the base data (invoice id, payment id)."""
        b = self.b
        pays = {p["invoice_id"]: p for p in b.rows["payments"]}
        pool = [
            r["invoice_id"]
            for r in b.rows["invoices"]
            if (r["po_id"] is None) == non_po
            and r["invoice_id"] in pays
            and r["vendor_id"] not in self.used_vendors
            and W.FY_START + timedelta(days=30) < r["invoice_date"] < W.FY_END - timedelta(days=70)
        ]
        inv = str(self.rng.choice(pool))
        self.used_vendors.add(b.invoice[inv]["vendor_id"])
        return inv, pays[inv]["payment_id"]

    def pay(self, inv: str, earliest: date, by: str | None = None) -> str:
        paid_at = self.b.payment_run_time(earliest)
        return self.b.add_payment(inv, paid_at, by or self.b.pick("Z_TREASURY", paid_at.date()))

    # ---------------------------------------------------------- AP-01 / AP-02
    def duplicates(self) -> None:
        b, rng = self.b, self.rng
        for i in range(6):
            inv, pay = self.paid_invoice(non_po=i % 2 == 0)
            row = b.invoice[inv]
            d = W.next_workday(row["posted_at"].date() + timedelta(days=int(rng.integers(5, 40))))
            clerk = b.pick("Z_AP_CLERK", d)
            dup = self.non_po_invoice(
                row["vendor_id"],
                row["vendor_invoice_no"],
                row["invoice_date"],
                row["net_amount"],
                clerk,
                W.office_time(rng, d),
                rate=row["gst_amount"] / row["net_amount"],
                due=d,
            )
            dpay = self.pay(dup, d + timedelta(days=1))
            self.gt.add_failure(
                "AP-01",
                "easy",
                {"payments": [pay, dpay], "invoices": [inv, dup]},
                "Same vendor invoice number and amount posted and paid twice",
                row["gross_amount"],
            )
        variants = ["easy", "easy", "medium", "medium", "evasive", "evasive"]
        for diff in variants:
            inv, pay = self.paid_invoice(non_po=diff == "easy")
            row = b.invoice[inv]
            number = str(row["vendor_invoice_no"])
            amount = row["net_amount"]
            inv_date = row["invoice_date"]
            if diff == "easy":
                new = number.replace("-", "/") if "-" in number else number.replace("/", "-") if "/" in number else "0" + number
                if new == number:
                    new = number + "/"
            elif diff == "medium":
                new = number.replace("0", "O", 1) if "0" in number else number.replace("1", "I", 1) if "1" in number else number + "-A"
                inv_date = inv_date + timedelta(days=int(rng.integers(1, 4)))
            else:
                new = b.next_invoice_no(row["vendor_id"])
                amount = round(amount * float(rng.uniform(1.012, 1.03)), 2)
                inv_date = inv_date + timedelta(days=int(rng.integers(5, 11)))
            d = W.next_workday(row["posted_at"].date() + timedelta(days=int(rng.integers(4, 30))))
            dup = self.non_po_invoice(
                row["vendor_id"], new, inv_date, amount, b.pick("Z_AP_CLERK", d), W.office_time(rng, d), rate=row["gst_amount"] / row["net_amount"], due=d
            )
            dpay = self.pay(dup, d + timedelta(days=1))
            desc = {
                "easy": "Invoice number re-keyed with different separators or leading zeros, paid twice",
                "medium": "Invoice number with a character swapped (0/O or 1/I) and a shifted date, paid twice",
                "evasive": "Re-billed with a new invoice number and an amount 1-3% higher, paid twice",
            }[diff]
            self.gt.add_failure("AP-02", diff, {"payments": [pay, dpay], "invoices": [inv, dup]}, desc, row["gross_amount"])
        # Hard: a second vendor record for the same supplier, sharing its bank account.
        for _ in range(2):
            inv, pay = self.paid_invoice(non_po=False)
            row = b.invoice[inv]
            orig = b.vendor[row["vendor_id"]]
            created = W.office_time(rng, W.next_workday(row["posted_at"].date() + timedelta(days=int(rng.integers(3, 10)))))
            name = orig["name"].replace(" Pvt Ltd", " Pvt. Ltd.").replace(" Ltd", " Limited")
            name = name if name != orig["name"] else orig["name"] + " (Unit 2)"
            twin = b.add_vendor(
                name,
                orig["state_code"],
                b.pick("Z_VENDOR_ADMIN", created.date()),
                created,
                pan=orig["pan"],
                gstin=orig["gstin"],
                bank=b.bank_at(orig["vendor_id"], created),
                category=orig["category"],
            )
            number = str(row["vendor_invoice_no"])
            new = number.replace("-", "/") if "-" in number else ("0" + number)
            d = W.next_workday(created.date() + timedelta(days=int(rng.integers(1, 5))))
            dup = self.non_po_invoice(
                twin,
                new,
                row["invoice_date"],
                row["net_amount"],
                b.pick("Z_AP_CLERK", d),
                W.office_time(rng, d),
                rate=row["gst_amount"] / row["net_amount"],
                due=d,
            )
            dpay = self.pay(dup, d + timedelta(days=1))
            self.gt.add_failure(
                "AP-02",
                "hard",
                {"payments": [pay, dpay], "invoices": [inv, dup]},
                "Duplicate vendor record (same PAN and bank) used to bill the same invoice again",
                row["gross_amount"],
            )
            self.gt.add_failure(
                "VM-02",
                "medium",
                {"vendors": [twin]},
                "Duplicate vendor master record sharing PAN and bank account with an existing vendor",
                row["gross_amount"],
            )

    # ----------------------------------------------------------------- AP-03
    def three_way(self) -> None:
        b, rng = self.b, self.rng
        plan = ["easy"] * 3 + ["medium"] * 3 + ["hard"] * 3 + ["evasive"] * 2
        for diff in plan:
            vid = self.po_vendor()
            d = self.day()
            n = 3 if diff == "hard" else 1
            po = b.add_po(vid, b.pick("Z_BUYER", d), W.office_time(rng, d), self.lines_for(vid, float(rng.uniform(60_000, 400_000)), n))
            grn_day = W.next_workday(d + timedelta(days=int(rng.integers(5, 15))))
            stores = b.pick("Z_STORES", grn_day)
            inv_lines, risk = [], 0.0
            for line in range(1, n + 1):
                pl = b.po_line[(po, line)]
                qty, price, grn = pl["qty"], pl["unit_price"], None
                if diff == "easy":
                    pass  # billed and paid with no goods receipt at all
                elif diff == "medium":
                    received = float(max(1, np.floor(qty * rng.uniform(0.55, 0.8))))
                    grn = b.add_grn(po, line, received, stores, W.office_time(rng, grn_day))
                    risk += (qty - received) * price
                else:
                    grn = b.add_grn(po, line, qty, stores, W.office_time(rng, grn_day))
                    if diff == "evasive" or line == 2:
                        bump = rng.uniform(1.025, 1.045) if diff == "hard" else rng.uniform(1.011, 1.018)
                        new_price = round(price * float(bump), 2)
                        risk += (new_price - price) * qty
                        price = new_price
                if diff == "easy":
                    risk += qty * price
                inv_lines.append({"po_line_no": line, "grn_id": grn, "qty": qty, "unit_price": price, "description": pl["material"]})
            post_day = W.next_workday(grn_day + timedelta(days=int(rng.integers(2, 8))))
            inv = b.add_invoice(
                vid, b.next_invoice_no(vid), post_day - timedelta(days=1), inv_lines, b.pick("Z_AP_CLERK", post_day), W.office_time(rng, post_day), po=po
            )
            pay = self.pay(inv, post_day + timedelta(days=int(rng.integers(10, 30))))
            desc = {
                "easy": "PO invoice paid with no goods receipt",
                "medium": "Invoice billed more quantity than was received, and was paid",
                "hard": "One line of a multi-line invoice priced 2.5-4.5% above the PO, and paid",
                "evasive": "Every invoice line priced 1.1-1.8% above the PO, inside the 2% tolerance",
            }[diff]
            self.gt.add_failure("AP-03", diff, {"invoices": [inv], "payments": [pay]}, desc, risk * 1.18)

    # ------------------------------------------------------------- P2P-01/02
    def split_pos(self) -> None:
        b, rng = self.b, self.rng
        for diff in ["easy", "easy", "medium", "medium", "hard", "hard", "evasive", "evasive"]:
            vid = self.po_vendor()
            limit = float(rng.choice([100_000.0, 500_000.0]))
            d0 = self.day()
            buyer = b.pick("Z_BUYER", d0 + timedelta(days=14))  # still employed for the whole cluster
            if diff == "easy":
                parts, gaps, lo, hi = 3, [0, 0, 0], 0.9, 0.99
            elif diff == "medium":
                parts, gaps, lo, hi = int(rng.integers(2, 4)), [0, 1, 2], 0.6, 0.9
            elif diff == "hard":
                parts, gaps, lo, hi = 3, [0, 5, 11], 0.5, 0.72
            else:
                parts, gaps, lo, hi = 2, [0, 0], 0.88, 0.97
            pos = []
            for k in range(parts):
                d = W.next_workday(d0 + timedelta(days=gaps[k]))
                creator = buyer if diff != "evasive" or k == 0 else b.pick("Z_BUYER", d, exclude=(buyer,))
                target = limit * float(rng.uniform(lo, hi))
                po = b.add_po(vid, creator, W.office_time(rng, d), self.lines_for(vid, target))
                _deliver_and_bill(b, po, 0.18)
                pos.append(po)
            total = sum(b.po[p]["total_amount"] for p in pos)
            if total <= limit:
                continue
            desc = {
                "easy": "Three same-day POs to one vendor, each just under an approval limit",
                "medium": "POs over two or three days, each 60-90% of the approval limit",
                "hard": "Three POs spread over 11 days, each 50-72% of the limit",
                "evasive": "Two buyers each raise one PO just under the limit, same vendor, same day",
            }[diff]
            self.gt.add_failure("P2P-01", diff, {"purchase_orders": pos}, f"{desc} (limit {limit:,.0f})", total)

    def doa(self) -> None:
        b, rng = self.b, self.rng
        for diff in ["easy", "easy", "easy", "medium", "medium"]:
            vid = self.po_vendor()
            d = self.day()
            if diff == "easy":
                target, role = float(rng.uniform(200_000, 420_000)), "Z_PURCH_LEAD"
            else:
                target, role = float(rng.uniform(510_000, 545_000)), "Z_PROC_MGR"
            buyer = b.pick("Z_BUYER", d)
            approver = b.pick(role, d)
            created = W.office_time(rng, d)
            po = b.add_po(
                vid, buyer, created, self.lines_for(vid, target, 2), approver=approver, approved_at=created + timedelta(hours=float(rng.uniform(1, 30)))
            )
            _deliver_and_bill(b, po, 0.18)
            self.gt.add_failure(
                "P2P-02",
                diff,
                {"purchase_orders": [po]},
                f"PO of {b.po[po]['total_amount']:,.0f} approved by a user whose limit is {W.PO_LIMITS[role]:,.0f}",
                b.po[po]["total_amount"],
            )

    # -------------------------------------------------------------- SOD-01/02
    def sod_assigned(self) -> None:
        rng = self.rng
        start = self.day(W.FY_START, W.FY_START + timedelta(days=120))
        for base_role, extra in [("Z_AP_CLERK", "Z_TREASURY"), ("Z_GL_ACCT", "Z_FIN_CTRL")]:
            user = self.fresh_user(base_role)
            self.grant_role(user, extra, start, date(9999, 12, 31))
            self.gt.add_failure("SOD-01", "easy", {"users": [user]}, f"{base_role} user also holds {extra}")
        self.custom_role("Z_X_STORES_PLUS", "Stores with emergency purchasing", ["GRN_POST", "PO_CREATE"])
        self.custom_role("Z_X_AP_PLUS", "AP clerk with vendor master edit", ["INVOICE_POST", "VENDOR_CHANGE", "DISPLAY"])
        for base_role, extra in [("Z_STORES", "Z_X_STORES_PLUS"), ("Z_AP_CLERK", "Z_X_AP_PLUS")]:
            user = self.fresh_user(base_role)
            self.grant_role(user, extra, start + timedelta(days=int(rng.integers(0, 60))), date(9999, 12, 31))
            self.gt.add_failure("SOD-01", "medium", {"users": [user]}, f"Single custom role {extra} contains a conflicting pair")
        user = self.fresh_user("Z_AP_CLERK")
        cover = self.day()
        self.grant_role(user, "Z_TREASURY", cover, cover + timedelta(days=4))
        self.gt.add_failure("SOD-01", "hard", {"users": [user]}, "Treasury role granted for five days of leave cover, no mitigation")

    def sod_exercised(self) -> None:
        b, rng = self.b, self.rng
        for _ in range(2):
            buyer = self.fresh_user("Z_BUYER")
            start = self.day(W.FY_START, W.FY_START + timedelta(days=90))
            self.grant_role(buyer, "Z_PURCH_LEAD", start, date(9999, 12, 31))
            vid = self.po_vendor()
            d = self.day(start + timedelta(days=10))
            created = W.office_time(rng, d, 10, 15)
            po = b.add_po(
                vid,
                buyer,
                created,
                self.lines_for(vid, float(rng.uniform(55_000, 98_000))),
                approver=buyer,
                approved_at=created + timedelta(minutes=int(rng.integers(5, 90))),
            )
            _deliver_and_bill(b, po, 0.18)
            self.gt.add_failure("SOD-02", "easy", {"purchase_orders": [po]}, "Buyer approved their own purchase order", b.po[po]["total_amount"])
            self.gt.add_failure("SOD-01", "easy", {"users": [buyer]}, "Buyer also holds a PO approval role")
        for _ in range(2):
            clerk = self.fresh_user("Z_AP_CLERK")
            start = self.day(W.FY_START, W.FY_START + timedelta(days=90))
            self.grant_role(clerk, "Z_TREASURY", start, date(9999, 12, 31))
            vid = self.po_vendor()
            d = self.day(start + timedelta(days=10))
            inv = self.non_po_invoice(
                vid,
                b.next_invoice_no(vid),
                d - timedelta(days=2),
                float(rng.uniform(40_000, 300_000)),
                clerk,
                W.office_time(rng, d),
                desc="Repairs - plant 2",
                due=d + timedelta(days=3),
            )
            pay = self.pay(inv, d + timedelta(days=1), by=clerk)
            self.gt.add_failure("SOD-02", "medium", {"payments": [pay]}, "Clerk posted an invoice and released its payment", b.invoice[inv]["gross_amount"])
            self.gt.add_failure("SOD-01", "easy", {"users": [clerk]}, "AP clerk also holds the treasury role")
        for _ in range(2):
            treas = self.fresh_user("Z_TREASURY")
            start = self.day(W.FY_START, W.FY_START + timedelta(days=90))
            self.grant_role(treas, "Z_VENDOR_ADMIN", start, date(9999, 12, 31))
            vid = self.po_vendor()
            d = self.day(start + timedelta(days=10))
            cid = b.change_vendor(vid, "payment_terms", 0, treas, W.office_time(rng, d, 10, 12), None)
            post = W.next_workday(d + timedelta(days=1))
            inv = self.non_po_invoice(
                vid,
                b.next_invoice_no(vid),
                post - timedelta(days=1),
                float(rng.uniform(80_000, 450_000)),
                b.pick("Z_AP_CLERK", post),
                W.office_time(rng, post),
                desc="Material supply",
                due=post,
            )
            pay = self.pay(inv, post + timedelta(days=1), by=treas)
            self.gt.add_failure(
                "SOD-02",
                "hard",
                {"payments": [pay], "vendor_changes": [cid]},
                "Treasury user cut a vendor's payment terms to zero, then released that vendor's payment",
                b.invoice[inv]["gross_amount"],
            )
            self.gt.add_failure("SOD-01", "easy", {"users": [treas]}, "Treasury user also holds vendor master maintenance")

    def terminated(self) -> None:
        b, rng = self.b, self.rng
        gl, clerk, buyer = self.plan.leavers
        for user, diff in [(gl, "easy"), (clerk, "easy"), (buyer, "medium")]:
            emp = b.user_emp[user]
            assert emp is not None
            term = b.emp_term[emp]
            assert term is not None
            d = W.next_workday(term + timedelta(days=1 if diff == "medium" else int(rng.integers(10, 40))))
            ts = W.office_time(rng, d)
            if user == gl:
                amt = round(float(np.exp(rng.normal(np.log(45_000), 0.6))), 2)
                doc = b.add_je([("5300", amt, 0.0), ("2400", 0.0, amt)], user, ts, "Accrual - repairs and maintenance")
                keys = {"users": [user], "journal_entries": [doc]}
            elif user == clerk:
                vid = self.po_vendor()
                doc = self.non_po_invoice(vid, b.next_invoice_no(vid), d - timedelta(days=3), float(rng.uniform(30_000, 120_000)), user, ts)
                self.pay(doc, d + timedelta(days=7))
                keys = {"users": [user], "invoices": [doc]}
            else:
                vid = self.po_vendor()
                doc = b.add_po(vid, user, ts, self.lines_for(vid, float(rng.uniform(40_000, 90_000))))
                _deliver_and_bill(b, doc, 0.18)
                keys = {"users": [user], "purchase_orders": [doc]}
            self.gt.add_failure("AC-03", diff, keys, f"Account of an employee who left on {term} was used {(d - term).days} day(s) later")

    # ---------------------------------------------------------------- VM-01
    def bank_redirects(self) -> None:
        b, rng = self.b, self.rng
        plan = [("easy", 2, 3), ("easy", 1, 2), ("medium", 6, 25), ("medium", 9, 35), ("hard", 4, None), ("hard", 8, None), ("evasive", 3, None)]
        for diff, lead, revert in plan:
            for _attempt in range(200):
                vid = self.po_vendor()
                run = b.payment_run_time(self.day(W.FY_START + timedelta(days=60), W.FY_END - timedelta(days=50)))
                change_at = W.office_time(rng, W.next_workday(run.date() - timedelta(days=lead)), 10, 13)
                end = run + timedelta(days=revert + 5) if revert else datetime(2026, 4, 1)
                if change_at < run and self.no_payments_between(vid, change_at - timedelta(days=30), end):
                    break
            else:
                raise RuntimeError("no vendor free for a bank redirect")
            post = W.next_workday(change_at.date() - timedelta(days=int(rng.integers(3, 8))))
            inv = self.non_po_invoice(
                vid,
                b.next_invoice_no(vid),
                post - timedelta(days=2),
                float(rng.uniform(150_000, 900_000)),
                b.pick("Z_AP_CLERK", post),
                W.office_time(rng, post),
                desc="Material supply",
                due=run.date(),
            )
            ref = f"VCR-2025-{int(rng.integers(100, 999))}" if diff == "evasive" else None
            fraud = W.make_bank(rng, b.used_bank)
            original = b.bank_at(vid, change_at)
            cids = [b.change_vendor(vid, "bank_account", fraud, b.pick("Z_VENDOR_ADMIN", change_at.date()), change_at, ref)]
            pay = b.add_payment(inv, run, b.pick("Z_TREASURY", run.date()))
            if revert:
                back = W.office_time(rng, W.next_workday(run.date() + timedelta(days=revert)), 10, 13)
                cids.append(b.change_vendor(vid, "bank_account", original, b.pick("Z_VENDOR_ADMIN", back.date()), back, None))
            desc = {
                "easy": f"Bank account changed {lead} day(s) before a payment run and switched back {revert} days later",
                "medium": f"Bank account changed {lead} days before payment, switched back after {revert} days",
                "hard": "Bank account changed without a change request just before a payment, never switched back",
                "evasive": "Bank account changed with a (forged) request reference just before payment, never switched back",
            }[diff]
            self.gt.add_failure("VM-01", diff, {"payments": [pay], "vendor_changes": cids}, desc, b.invoice[inv]["gross_amount"])

    # ---------------------------------------------------------------- VM-02
    def ghost_vendors(self) -> None:
        b, rng = self.b, self.rng
        finance = [e for e in b.rows["employees"] if e["department"] in ("Finance", "Procurement") and e["term_date"] is None]
        for diff in ["easy", "easy", "medium", "medium", "hard", "hard", "evasive"]:
            d = self.day(W.FY_START + timedelta(days=30), W.FY_END - timedelta(days=120))
            created = W.office_time(rng, d)
            admin = b.pick("Z_VENDOR_ADMIN", d)
            name = f"{rng.choice(W.V_PREFIX)} {rng.choice(['Consultants', 'Technical Services', 'Solutions', 'Infra Services'])}"
            state = "23"
            kwargs: dict[str, Any] = {}
            if diff == "easy":
                emp = finance[int(rng.integers(0, len(finance)))]
                kwargs["bank"] = (emp["bank_account"], emp["ifsc"])
                why = f"Bank account belongs to employee {emp['emp_id']}"
            elif diff == "medium":
                emp = finance[int(rng.integers(0, len(finance)))]
                addr = str(emp["address"]).replace(" Road,", " Rd.,").upper()
                pan = W.make_pan(rng, "C", b.used_pan)
                good = W.gstin_for(state, pan)
                bad = good[:14] + ("A" if good[14] != "A" else "B")
                kwargs.update(address=addr, pan=pan, gstin=bad)
                why = f"Address matches employee {emp['emp_id']} and the GSTIN check character is wrong"
            elif diff == "hard":
                other = b.vendor[self.po_vendor()]
                kwargs["bank"] = (other["bank_account"], other["ifsc"])
                why = f"Shares a bank account with vendor {other['vendor_id']}, paid within days of creation, no POs"
            else:
                why = "Clean master data; billed through ordinary POs raised by a colluding buyer"
            vid = b.add_vendor(name, state, admin, created, terms=15, category="SVC", **kwargs)
            invs = []
            if diff == "evasive":
                b.vendor_inv_fmt[vid] = ("INV-{n:04d}", 10)
                self.vend["materials"][vid] = [("Technical services", float(round(rng.uniform(800, 2500), 2)))]
                for k in range(3):
                    po_day = W.next_workday(d + timedelta(days=3 + 25 * k))
                    po = b.add_po(vid, b.pick("Z_BUYER", po_day), W.office_time(rng, po_day), self.lines_for(vid, float(rng.uniform(60_000, 95_000))))
                    _deliver_and_bill(b, po, 0.18)
            else:
                first = W.next_workday(d + timedelta(days=int(rng.integers(1, 5))))
                for k in range(int(rng.integers(2, 5))):
                    post = W.next_workday(first + timedelta(days=30 * k))
                    inv = self.non_po_invoice(
                        vid,
                        f"{k + 1:03d}/25-26",
                        post - timedelta(days=1),
                        float(rng.uniform(45_000, 180_000)),
                        b.pick("Z_AP_CLERK", post),
                        W.office_time(rng, post),
                        desc="Consultancy charges",
                        due=post,
                    )
                    self.pay(inv, post + timedelta(days=1))
                    invs.append(inv)
            spend = sum(b.invoice[i]["gross_amount"] for i in invs)
            self.gt.add_failure("VM-02", diff, {"vendors": [vid]}, f"Ghost vendor: {why}", spend)

    # ------------------------------------------------------------------- GL
    def benford(self) -> None:
        b, rng = self.b, self.rng
        patterns = {"Accrual", "Travel", "Bank", "Prepaid", "Raw", "Finished", "Freight", "Reversal", "Depreciation adj", "Sales", "Wages", "GST"}
        for diff, share, lo, hi in [("easy", 1.0, 40_000, 99_999), ("hard", 0.35, 50_000, 89_999)]:
            poster = self.fresh_user("Z_GL_ACCT")
            heads: dict[str, list[dict[str, Any]]] = {}
            for r in b.rows["journal_entries"]:
                if r["posted_by"] == poster and r["source"] == "MANUAL" and any(r["description"].startswith(p) for p in patterns):
                    heads.setdefault(r["je_id"], []).append(r)
            for lines in heads.values():
                if rng.random() > share:
                    continue
                total = sum(x["debit"] for x in lines)
                new = round(float(rng.uniform(lo, hi)), 2)
                factor = new / total
                debits = [x for x in lines if x["debit"] > 0]
                running = 0.0
                for x in debits[:-1]:
                    x["debit"] = round(x["debit"] * factor, 2)
                    running += x["debit"]
                debits[-1]["debit"] = round(new - running, 2)
                for x in lines:
                    if x["credit"] > 0:
                        x["credit"] = new
            self.gt.add_failure(
                "GL-03",
                diff,
                {"populations": [f"manual_je_poster:{poster}"]},
                f"{share:.0%} of this user's manual journal amounts invented (uniform {lo:,}-{hi:,})",
            )

    def round_sums(self) -> None:
        b, rng = self.b, self.rng
        quarter_ends = [date(2025, 6, 30), date(2025, 9, 30), date(2025, 12, 31), date(2026, 3, 31)]
        for diff, amount in [
            ("easy", 1_000_000.0),
            ("easy", 2_500_000.0),
            ("easy", 700_000.0),
            ("medium", 250_000.0),
            ("medium", 170_000.0),
            ("evasive", 499_750.0),
        ]:
            if diff == "easy":
                d = quarter_ends[int(rng.integers(0, 4))] - timedelta(days=int(rng.integers(0, 3)))
                while not W.is_workday(d):
                    d -= timedelta(days=1)
                dr = str(rng.choice(["2900", "5900"]))
            else:
                d = self.day()
                while W.at(d, 0).day < 8 or W.at(d, 0).day > 22:
                    d = self.day()
                dr = "5900"
            ts = W.office_time(rng, d, 10.5, 17.5)
            poster = b.pick("Z_GL_ACCT", d)
            approver = b.pick("Z_FIN_CTRL", d)
            je = b.add_je(
                [(dr, amount, 0.0), ("1200", 0.0, amount)], poster, ts, "Adjustment as discussed", approver=approver, approved_at=ts + timedelta(hours=1)
            )
            self.gt.add_failure("GL-01", diff, {"journal_entries": [je]}, f"One-off round-sum manual entry of {amount:,.0f} to account {dr}", amount)

    def odd_hours(self) -> None:
        b, rng = self.b, self.rng
        quiet_holidays = [
            date(2025, 8, 15),
            date(2025, 8, 27),
            date(2025, 10, 20),
            date(2025, 10, 21),
            date(2025, 11, 5),
            date(2025, 12, 25),
            date(2026, 1, 26),
        ]
        sundays_mid = [d for d in (W.FY_START + timedelta(days=i) for i in range(365)) if d.weekday() == 6 and 8 <= d.day <= 22]
        sundays_close = [
            d for d in (W.FY_START + timedelta(days=i) for i in range(365)) if d.weekday() == 6 and (d.day <= 3 or (d + timedelta(days=2)).month != d.month)
        ]
        plan = [("easy", 0), ("easy", 0), ("medium", 1), ("medium", 1), ("hard", 2), ("hard", 2), ("evasive", 3)]
        for diff, kind in plan:
            if kind == 0:
                d, hours = sundays_mid[int(rng.integers(0, len(sundays_mid)))], float(rng.uniform(1.0, 3.5))
            elif kind == 1:
                d, hours = quiet_holidays[int(rng.integers(0, len(quiet_holidays)))], float(rng.uniform(14.0, 17.0))
            elif kind == 2:
                d = self.day()
                while not 8 <= d.day <= 22:
                    d = self.day()
                hours = float(rng.uniform(21.6, 23.6))
            else:
                d, hours = sundays_close[int(rng.integers(0, len(sundays_close)))], float(rng.uniform(14.0, 17.0))
            ts = W.at(d, hours)
            amount = round(float(rng.uniform(35_000, 95_000)), 2)
            poster = b.pick("Z_GL_ACCT", d)
            approver = approved = None
            if kind == 3:
                approver = b.pick("Z_FIN_CTRL", d)
                approved = ts + timedelta(minutes=int(rng.integers(10, 50)))
            je = b.add_je(
                [("5900", amount, 0.0), ("2900", 0.0, amount)], poster, ts, "Reclass to suspense pending details", approver=approver, approved_at=approved
            )
            desc = {
                "easy": "Manual entry posted between 1 and 3:30 am on a Sunday mid-month",
                "medium": "Manual entry posted on a company holiday",
                "hard": "Manual entry posted after 9:30 pm on a working day",
                "evasive": "Sunday entry inside the month-end close window, approved by a second person",
            }[diff]
            self.gt.add_failure("GL-02", diff, {"journal_entries": [je]}, desc, amount)

    # ------------------------------------------------------------------ decoys
    def decoys(self) -> None:
        b, rng = self.b, self.rng
        # Firefighter ID used under an approved, time-boxed mitigation.
        it = b.role_users["Z_IT_ADMIN"][0]
        d = self.day()
        self.grant_role(it, "Z_FIREFIGHTER", d, d + timedelta(days=2))
        perms = {"USER_ADMIN", "PO_CREATE", "PO_APPROVE", "GRN_POST", "INVOICE_POST", "PAYMENT_RELEASE"}
        for rule in conflicting_rules(perms):
            b.rows["mitigations"].append(
                {
                    "mitigation_id": b.nid("mit"),
                    "user_id": it,
                    "rule_id": rule["rule_id"],
                    "valid_from": d,
                    "valid_to": d + timedelta(days=2),
                    "owner": "Financial controller",
                    "description": "Emergency access during payment-system outage, log reviewed by controller",
                }
            )
        vid = self.po_vendor()
        inv = self.non_po_invoice(vid, b.next_invoice_no(vid), d, float(rng.uniform(50_000, 150_000)), it, W.office_time(rng, d, 10, 12), due=d)
        pay = b.add_payment(inv, W.office_time(rng, d, 14, 17), it)
        self.gt.add_decoy("SOD-01/SOD-02", {"users": [it], "payments": [pay]}, "Firefighter access used inside an approved mitigation window")
        # Group company unit sharing the parent's bank account, set up years ago and ordered through POs.
        parent = b.vendor[self.po_vendor()]
        created = W.at(date(2023, 7, 12), 11.5)
        unit = b.add_vendor(
            parent["name"] + " - Pithampur Unit",
            parent["state_code"],
            b.role_users["Z_VENDOR_ADMIN"][0],
            created,
            bank=(parent["bank_account"], parent["ifsc"]),
            category=parent["category"],
        )
        self.vend["materials"][unit] = self.vend["materials"][parent["vendor_id"]]
        for _ in range(2):
            dd = self.day()
            po = b.add_po(unit, b.pick("Z_BUYER", dd), W.office_time(rng, dd), self.lines_for(unit, float(rng.uniform(50_000, 300_000))))
            _deliver_and_bill(b, po, 0.18)
        self.gt.add_decoy("VM-02", {"vendors": [unit, parent["vendor_id"]]}, "Group company unit legitimately shares the parent's bank account")
        # Genuine new vendor paid quickly for an emergency repair.
        for _ in range(2):
            dd = self.day()
            nv = b.add_vendor(
                f"{rng.choice(W.V_PREFIX)} Crane Services", "23", b.pick("Z_VENDOR_ADMIN", dd), W.office_time(rng, dd, 10, 12), terms=7, category="SVC"
            )
            post = W.next_workday(dd + timedelta(days=2))
            inv = self.non_po_invoice(
                nv,
                "CS/001",
                dd + timedelta(days=1),
                float(rng.uniform(60_000, 180_000)),
                b.pick("Z_AP_CLERK", post),
                W.office_time(rng, post),
                desc="Emergency crane hire - breakdown",
                due=post,
            )
            self.pay(inv, post + timedelta(days=1))
            self.gt.add_decoy("VM-02", {"vendors": [nv]}, "Genuine new vendor paid within days for an emergency job")


def inject_all(b: Builder, gt: GroundTruth, plan: Plan, vend: dict[str, Any]) -> None:
    inj = Injector(b, gt, plan, vend)
    inj.benford()  # first: it rewrites amounts of ordinary journals only
    inj.duplicates()
    inj.three_way()
    inj.split_pos()
    inj.doa()
    inj.sod_assigned()
    inj.sod_exercised()
    inj.terminated()
    inj.bank_redirects()
    inj.ghost_vendors()
    inj.round_sums()
    inj.odd_hours()
    inj.decoys()
