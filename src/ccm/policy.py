"""Default control policy: segregation-of-duties rules.

Each rule names two permissions that one person should not hold together. A real client would
replace this list with its own rule set (for SAP, usually derived from its GRC ruleset).
"""

from __future__ import annotations

SOD_RULES: list[dict[str, str]] = [
    {
        "rule_id": "SOD-R01",
        "perm_a": "VENDOR_CHANGE",
        "perm_b": "PAYMENT_RELEASE",
        "risk": "high",
        "description": "Can redirect a vendor's bank account and release the payment",
    },
    {"rule_id": "SOD-R02", "perm_a": "VENDOR_CREATE", "perm_b": "PAYMENT_RELEASE", "risk": "high", "description": "Can create a vendor and pay it"},
    {"rule_id": "SOD-R03", "perm_a": "PO_CREATE", "perm_b": "PO_APPROVE", "risk": "high", "description": "Can raise and approve the same purchase order"},
    {"rule_id": "SOD-R04", "perm_a": "PO_CREATE", "perm_b": "GRN_POST", "risk": "medium", "description": "Can order goods and confirm their receipt"},
    {
        "rule_id": "SOD-R05",
        "perm_a": "INVOICE_POST",
        "perm_b": "PAYMENT_RELEASE",
        "risk": "high",
        "description": "Can post a vendor invoice and release its payment",
    },
    {"rule_id": "SOD-R06", "perm_a": "JE_POST", "perm_b": "JE_APPROVE", "risk": "high", "description": "Can post and approve the same journal entry"},
    {"rule_id": "SOD-R07", "perm_a": "USER_ADMIN", "perm_b": "PAYMENT_RELEASE", "risk": "high", "description": "Can grant access and release payments"},
    {
        "rule_id": "SOD-R08",
        "perm_a": "VENDOR_CHANGE",
        "perm_b": "INVOICE_POST",
        "risk": "medium",
        "description": "Can change vendor master data and post that vendor's invoices",
    },
    {
        "rule_id": "SOD-R09",
        "perm_a": "GRN_POST",
        "perm_b": "INVOICE_POST",
        "risk": "medium",
        "description": "Can confirm receipt and post the matching invoice",
    },
]


def conflicting_rules(perms: set[str]) -> list[dict[str, str]]:
    return [r for r in SOD_RULES if r["perm_a"] in perms and r["perm_b"] in perms]
