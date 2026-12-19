# P2P-02-edcfadb3: PO 4500003236 (₹5,21,496) approved by U013

| | |
|---|---|
| Control | P2P-02 PO approved beyond delegated authority (Procure to pay) |
| Severity | high |
| Risk score | 4.49 (anomaly percentile 0.00) |
| Amount at risk | ₹21,495.57 |
| Assertion | Authorisation |
| Records | purchase_orders: 4500003236 |

## Control objective

Every PO is approved by someone whose delegated limit covers its value.

## What could go wrong

A PO is approved by a user without the authority, through a workflow misconfiguration or a manual override.

## Test performed

Join each PO's approver to the delegation-of-authority table and their roles on the approval date. A PO whose value exceeds the approver's limit, or whose approver held no PO approval permission, is an exception.

## Condition found

- PO 4500003236 created by U002, approved by U013 on 18 Jun 2025 03:19.
- PO value ₹5,21,495.57 exceeds approver U013's limit of ₹5,00,000.

## Supporting records

### purchase_orders (source SHA-256 `70e7fca049f4fec2…`)

| po_id | vendor_id | plant | material_group | created_by | created_at | approved_by | approved_at | total_amount |
|---|---|---|---|---|---|---|---|---|
| 4500003236 | V10290 | P100 | MRO | U002 | 2025-06-17 14:56 | U013 | 2025-06-18 03:19 | 5,21,495.57 |

### approval_limits (source SHA-256 `9bf2ce2e5aa32541…`)

| user_id | doc_type | limit_inr |
|---|---|---|
| U013 | PO | 5,00,000.00 |

### user_roles (source SHA-256 `af968456b0c97e37…`)

| user_id | role_id | valid_from | valid_to |
|---|---|---|---|
| U013 | Z_PROC_MGR | 2016-07-16 | 9999-12-31 |

## Suggested follow-up

Have the PO ratified by an authorised approver; check the workflow rule that routed it.

## Reproducibility

- Dataset fingerprint: `b91955e366d6cf66db13333a1db0830d403b0d8a81e69f4ed70a42a9cef308c4`
- Tool: continuous-controls 0.1.0; thresholds are listed in the JSON file.
- Evidence content SHA-256: `5f7b22b4d3a3dd487ae88a2d642bd8fc8d856276f54a5c158a8ccd7c93942386`

## Review

Prepared by: continuous-controls (automated test). The result is a lead for an auditor, not a conclusion.

Reviewed by: ____________________  Date: __________  Conclusion: ☐ exception confirmed ☐ explained (attach support)
