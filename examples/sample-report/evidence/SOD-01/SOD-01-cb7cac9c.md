# SOD-01-cb7cac9c: ASONI holds 1 conflicting permission pair(s)

| | |
|---|---|
| Control | SOD-01 Conflicting access assigned (Access management) |
| Severity | high |
| Risk score | 3.00 (anomaly percentile 0.00) |
| Amount at risk | ₹0.00 |
| Assertion | Authorisation |
| Records | users: U003 |

## Control objective

No user holds two permissions that together let them complete a sensitive process alone, unless a documented mitigating control covers the period.

## What could go wrong

One person can create and pay a vendor, raise and approve a PO, or post and approve a journal.

## Test performed

Expand each user's role assignments to permissions with their validity dates. For every rule in the SoD rule set, find the days in the audit period when the user held both permissions. Days covered by a mitigation for that user and rule are removed. Any remaining overlap is an exception.

## Condition found

- User U003 (ASONI) held conflicting permissions during the audit period:
- SOD-R03 PO_CREATE + PO_APPROVE (Can raise and approve the same purchase order) from 17 Apr 2025 to 31 Mar 2026 (349 days) via role(s) Z_BUYER, Z_PURCH_LEAD.

## Supporting records

### user_roles (source SHA-256 `af968456b0c97e37…`)

| user_id | role_id | valid_from | valid_to |
|---|---|---|---|
| U003 | Z_BUYER | 2021-12-03 | 9999-12-31 |
| U003 | Z_PURCH_LEAD | 2025-04-17 | 9999-12-31 |

### role_permissions (source SHA-256 `ff63192199d7e1e3…`)

| role_id | permission |
|---|---|
| Z_BUYER | PO_CREATE |
| Z_PURCH_LEAD | PO_APPROVE |

## Suggested follow-up

Remove one side of the conflict, or document a mitigating control with an owner and a review of the user's activity during the overlap.

## Reproducibility

- Dataset fingerprint: `b91955e366d6cf66db13333a1db0830d403b0d8a81e69f4ed70a42a9cef308c4`
- Tool: continuous-controls 0.1.0; thresholds are listed in the JSON file.
- Evidence content SHA-256: `44436996e7b741f7562655408eae7ec04c74ad9e1a20c2649f55b2e6a52904f5`

## Review

Prepared by: continuous-controls (automated test). The result is a lead for an auditor, not a conclusion.

Reviewed by: ____________________  Date: __________  Conclusion: ☐ exception confirmed ☐ explained (attach support)
