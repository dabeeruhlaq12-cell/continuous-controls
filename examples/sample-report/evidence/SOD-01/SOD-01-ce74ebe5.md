# SOD-01-ce74ebe5: RDESHMUKH holds 1 conflicting permission pair(s)

| | |
|---|---|
| Control | SOD-01 Conflicting access assigned (Access management) |
| Severity | medium |
| Risk score | 2.00 (anomaly percentile 0.00) |
| Amount at risk | ₹0.00 |
| Assertion | Authorisation |
| Records | users: U028 |

## Control objective

No user holds two permissions that together let them complete a sensitive process alone, unless a documented mitigating control covers the period.

## What could go wrong

One person can create and pay a vendor, raise and approve a PO, or post and approve a journal.

## Test performed

Expand each user's role assignments to permissions with their validity dates. For every rule in the SoD rule set, find the days in the audit period when the user held both permissions. Days covered by a mitigation for that user and rule are removed. Any remaining overlap is an exception.

## Condition found

- User U028 (RDESHMUKH) held conflicting permissions during the audit period:
- SOD-R08 VENDOR_CHANGE + INVOICE_POST (Can change vendor master data and post that vendor's invoices) from 10 Apr 2025 to 31 Mar 2026 (356 days) via role(s) Z_AP_CLERK, Z_X_AP_PLUS.

## Supporting records

### user_roles (source SHA-256 `af968456b0c97e37…`)

| user_id | role_id | valid_from | valid_to |
|---|---|---|---|
| U028 | Z_AP_CLERK | 2015-07-11 | 9999-12-31 |
| U028 | Z_X_AP_PLUS | 2025-04-10 | 9999-12-31 |

### role_permissions (source SHA-256 `ff63192199d7e1e3…`)

| role_id | permission |
|---|---|
| Z_AP_CLERK | INVOICE_POST |
| Z_X_AP_PLUS | INVOICE_POST |
| Z_X_AP_PLUS | VENDOR_CHANGE |
| Z_X_AP_PLUS | DISPLAY |

## Suggested follow-up

Remove one side of the conflict, or document a mitigating control with an owner and a review of the user's activity during the overlap.

## Reproducibility

- Dataset fingerprint: `b91955e366d6cf66db13333a1db0830d403b0d8a81e69f4ed70a42a9cef308c4`
- Tool: continuous-controls 0.1.0; thresholds are listed in the JSON file.
- Evidence content SHA-256: `d3cf925add06a69249c59ed8589c30427ebdf1624e88dae6fab0d8ee3771e3dd`

## Review

Prepared by: continuous-controls (automated test). The result is a lead for an auditor, not a conclusion.

Reviewed by: ____________________  Date: __________  Conclusion: ☐ exception confirmed ☐ explained (attach support)
