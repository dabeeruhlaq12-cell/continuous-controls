# SOD-01-aecdf2bc: SAGRAWAL holds 2 conflicting permission pair(s)

| | |
|---|---|
| Control | SOD-01 Conflicting access assigned (Access management) |
| Severity | high |
| Risk score | 3.00 (anomaly percentile 0.00) |
| Amount at risk | ₹0.00 |
| Assertion | Authorisation |
| Records | users: U030 |

## Control objective

No user holds two permissions that together let them complete a sensitive process alone, unless a documented mitigating control covers the period.

## What could go wrong

One person can create and pay a vendor, raise and approve a PO, or post and approve a journal.

## Test performed

Expand each user's role assignments to permissions with their validity dates. For every rule in the SoD rule set, find the days in the audit period when the user held both permissions. Days covered by a mitigation for that user and rule are removed. Any remaining overlap is an exception.

## Condition found

- User U030 (SAGRAWAL) held conflicting permissions during the audit period:
- SOD-R01 VENDOR_CHANGE + PAYMENT_RELEASE (Can redirect a vendor's bank account and release the payment) from 13 May 2025 to 31 Mar 2026 (323 days) via role(s) Z_TREASURY, Z_VENDOR_ADMIN.
- SOD-R02 VENDOR_CREATE + PAYMENT_RELEASE (Can create a vendor and pay it) from 13 May 2025 to 31 Mar 2026 (323 days) via role(s) Z_TREASURY, Z_VENDOR_ADMIN.

## Supporting records

### user_roles (source SHA-256 `af968456b0c97e37…`)

| user_id | role_id | valid_from | valid_to |
|---|---|---|---|
| U030 | Z_TREASURY | 2021-11-04 | 9999-12-31 |
| U030 | Z_VENDOR_ADMIN | 2025-05-13 | 9999-12-31 |

### role_permissions (source SHA-256 `ff63192199d7e1e3…`)

| role_id | permission |
|---|---|
| Z_TREASURY | PAYMENT_RELEASE |
| Z_VENDOR_ADMIN | VENDOR_CREATE |
| Z_VENDOR_ADMIN | VENDOR_CHANGE |

## Suggested follow-up

Remove one side of the conflict, or document a mitigating control with an owner and a review of the user's activity during the overlap.

## Reproducibility

- Dataset fingerprint: `b91955e366d6cf66db13333a1db0830d403b0d8a81e69f4ed70a42a9cef308c4`
- Tool: continuous-controls 0.1.0; thresholds are listed in the JSON file.
- Evidence content SHA-256: `e0007164125b5c3f2b42f963868f8237d0581146d1c8ee1e6403329540b47028`

## Review

Prepared by: continuous-controls (automated test). The result is a lead for an auditor, not a conclusion.

Reviewed by: ____________________  Date: __________  Conclusion: ☐ exception confirmed ☐ explained (attach support)
