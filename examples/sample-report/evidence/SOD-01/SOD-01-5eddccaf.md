# SOD-01-5eddccaf: MMEHTA holds 1 conflicting permission pair(s)

| | |
|---|---|
| Control | SOD-01 Conflicting access assigned (Access management) |
| Severity | high |
| Risk score | 3.00 (anomaly percentile 0.00) |
| Amount at risk | ₹0.00 |
| Assertion | Authorisation |
| Records | users: U027 |

## Control objective

No user holds two permissions that together let them complete a sensitive process alone, unless a documented mitigating control covers the period.

## What could go wrong

One person can create and pay a vendor, raise and approve a PO, or post and approve a journal.

## Test performed

Expand each user's role assignments to permissions with their validity dates. For every rule in the SoD rule set, find the days in the audit period when the user held both permissions. Days covered by a mitigation for that user and rule are removed. Any remaining overlap is an exception.

## Condition found

- User U027 (MMEHTA) held conflicting permissions during the audit period:
- SOD-R05 INVOICE_POST + PAYMENT_RELEASE (Can post a vendor invoice and release its payment) from 03 Jun 2025 to 31 Mar 2026 (302 days) via role(s) Z_AP_CLERK, Z_TREASURY.

## Supporting records

### user_roles (source SHA-256 `af968456b0c97e37…`)

| user_id | role_id | valid_from | valid_to |
|---|---|---|---|
| U027 | Z_AP_CLERK | 2018-07-22 | 9999-12-31 |
| U027 | Z_TREASURY | 2025-06-03 | 9999-12-31 |

### role_permissions (source SHA-256 `ff63192199d7e1e3…`)

| role_id | permission |
|---|---|
| Z_AP_CLERK | INVOICE_POST |
| Z_TREASURY | PAYMENT_RELEASE |

## Suggested follow-up

Remove one side of the conflict, or document a mitigating control with an owner and a review of the user's activity during the overlap.

## Reproducibility

- Dataset fingerprint: `b91955e366d6cf66db13333a1db0830d403b0d8a81e69f4ed70a42a9cef308c4`
- Tool: continuous-controls 0.1.0; thresholds are listed in the JSON file.
- Evidence content SHA-256: `81f7cc677b0a316de2cd0c097ca1695466bb63c06c4438e571dcb4662bd8a68f`

## Review

Prepared by: continuous-controls (automated test). The result is a lead for an auditor, not a conclusion.

Reviewed by: ____________________  Date: __________  Conclusion: ☐ exception confirmed ☐ explained (attach support)
