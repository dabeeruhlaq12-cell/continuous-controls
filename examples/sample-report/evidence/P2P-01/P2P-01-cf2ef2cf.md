# P2P-01-cf2ef2cf: 2 POs to V10147 totalling ₹1,45,312 (limit ₹1,00,000)

| | |
|---|---|
| Control | P2P-01 Split purchase orders (Procure to pay) |
| Severity | medium |
| Risk score | 3.49 (anomaly percentile 0.00) |
| Amount at risk | ₹45,312.44 |
| Assertion | Authorisation |
| Records | purchase_orders: 4500000150,4500001635 |

## Control objective

Purchases are approved at the level their full value requires.

## What could go wrong

A buyer splits one purchase into several POs that each stay under an approval limit, so a junior approver signs off spend that needed a senior one.

## Test performed

For each buyer and vendor, cluster POs whose consecutive creation dates are within the window. For every approval limit, a cluster of two or more POs that are each below the limit and at least the minimum share of it, but add up to more than the limit, is an exception.

## Condition found

- Buyer U007 (ASONI) raised 2 POs to vendor V10147 within 2 day(s), each below the ₹1,00,000 approval limit, totalling ₹1,45,312.44.
- PO 4500000150 on 11 Aug 2025 13:54 for ₹69,690.66, approved by U010.
- PO 4500001635 on 13 Aug 2025 16:50 for ₹75,621.78, approved by U011.
- As one order, ₹1,45,312.44 would have needed an approver with a limit above ₹1,00,000.

## Supporting records

### purchase_orders (source SHA-256 `70e7fca049f4fec2…`)

| po_id | vendor_id | plant | material_group | created_by | created_at | approved_by | approved_at | total_amount |
|---|---|---|---|---|---|---|---|---|
| 4500000150 | V10147 | P300 | RAW | U007 | 2025-08-11 13:54 | U010 | 2025-08-13 10:17 | 69,690.66 |
| 4500001635 | V10147 | P200 | RAW | U007 | 2025-08-13 16:50 | U011 | 2025-08-13 19:51 | 75,621.78 |

### po_lines (source SHA-256 `2725bc6852f60373…`)

| po_id | line_no | material | qty | unit_price | amount |
|---|---|---|---|---|---|
| 4500000150 | 1 | Copper wire | 47.00 | 1,482.78 | 69,690.66 |
| 4500001635 | 1 | Copper wire | 51.00 | 1,482.78 | 75,621.78 |

## Suggested follow-up

Ask the buyer why the requirement was split; check whether the items were one requisition; re-approve at the right level and coach or discipline as needed.

## Reproducibility

- Dataset fingerprint: `b91955e366d6cf66db13333a1db0830d403b0d8a81e69f4ed70a42a9cef308c4`
- Tool: continuous-controls 0.1.0; thresholds are listed in the JSON file.
- Evidence content SHA-256: `e7d01e528bf022c9dd7bc59cb1b062bcd1c2045ce11cac768f5d624ee7a1dc32`

## Review

Prepared by: continuous-controls (automated test). The result is a lead for an auditor, not a conclusion.

Reviewed by: ____________________  Date: __________  Conclusion: ☐ exception confirmed ☐ explained (attach support)
