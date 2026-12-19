# SOD-02-f808bb3a: U003 approved own PO 4500003239

| | |
|---|---|
| Control | SOD-02 Conflicting duties exercised (Access management) |
| Severity | high |
| Risk score | 5.67 (anomaly percentile 0.00) |
| Amount at risk | ₹67,741.08 |
| Assertion | Authorisation, occurrence |
| Records | purchase_orders: 4500003239 |

## Control objective

The same person does not perform two conflicting steps on the same transaction.

## What could go wrong

A conflict that is not just assigned but used: someone approved their own PO, paid an invoice they posted, or paid a vendor whose master data they had just changed.

## Test performed

Join the user on each step of a document chain: PO creator and approver, PO creator and goods-receipt poster, goods-receipt and invoice poster, invoice poster and payment releaser, vendor creator or recent vendor changer and payment releaser, journal poster and approver. Steps inside a mitigation window are excluded.

## Condition found

- Rule SOD-R03.
- PO 4500003239 was created by U003 on 27 Jan 2026 13:57 and approved by the same user on 27 Jan 2026 14:19.

## Supporting records

### purchase_orders (source SHA-256 `70e7fca049f4fec2…`)

| po_id | vendor_id | plant | material_group | created_by | created_at | approved_by | approved_at | total_amount |
|---|---|---|---|---|---|---|---|---|
| 4500003239 | V10184 | P200 | SVC | U003 | 2026-01-27 13:57 | U003 | 2026-01-27 14:19 | 67,741.08 |

## Suggested follow-up

Review the transaction's substance with the business owner; confirm the goods, services or adjustment were genuine; remove the conflicting access.

## Reproducibility

- Dataset fingerprint: `b91955e366d6cf66db13333a1db0830d403b0d8a81e69f4ed70a42a9cef308c4`
- Tool: continuous-controls 0.1.0; thresholds are listed in the JSON file.
- Evidence content SHA-256: `5fcca950487bd32485e5074069c694626341d0c51f672c0312ded339bccd0f36`

## Review

Prepared by: continuous-controls (automated test). The result is a lead for an auditor, not a conclusion.

Reviewed by: ____________________  Date: __________  Conclusion: ☐ exception confirmed ☐ explained (attach support)
