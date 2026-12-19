# P2P-01-ac7dbf46: 2 POs to V10262 totalling ₹1,27,747 (limit ₹1,00,000)

| | |
|---|---|
| Control | P2P-01 Split purchase orders (Procure to pay) |
| Severity | medium |
| Risk score | 3.15 (anomaly percentile 0.00) |
| Amount at risk | ₹27,747.42 |
| Assertion | Authorisation |
| Records | purchase_orders: 4500002189,4500001149 |

## Control objective

Purchases are approved at the level their full value requires.

## What could go wrong

A buyer splits one purchase into several POs that each stay under an approval limit, so a junior approver signs off spend that needed a senior one.

## Test performed

For each buyer and vendor, cluster POs whose consecutive creation dates are within the window. For every approval limit, a cluster of two or more POs that are each below the limit and at least the minimum share of it, but add up to more than the limit, is an exception.

## Condition found

- Buyer U003 (ASONI) raised 2 POs to vendor V10262 within 1 day(s), each below the ₹1,00,000 approval limit, totalling ₹1,27,747.42.
- PO 4500002189 on 19 Nov 2025 11:20 for ₹58,638.16, approved by U011.
- PO 4500001149 on 20 Nov 2025 15:26 for ₹69,109.26, approved by U010.
- As one order, ₹1,27,747.42 would have needed an approver with a limit above ₹1,00,000.

## Supporting records

### purchase_orders (source SHA-256 `70e7fca049f4fec2…`)

| po_id | vendor_id | plant | material_group | created_by | created_at | approved_by | approved_at | total_amount |
|---|---|---|---|---|---|---|---|---|
| 4500002189 | V10262 | P300 | RAW | U003 | 2025-11-19 11:20 | U011 | 2025-11-19 15:28 | 58,638.16 |
| 4500001149 | V10262 | P100 | RAW | U003 | 2025-11-20 15:26 | U010 | 2025-11-20 16:56 | 69,109.26 |

### po_lines (source SHA-256 `2725bc6852f60373…`)

| po_id | line_no | material | qty | unit_price | amount |
|---|---|---|---|---|---|
| 4500001149 | 1 | HR coil | 17.00 | 2,094.22 | 35,601.74 |
| 4500001149 | 2 | HR coil | 16.00 | 2,094.22 | 33,507.52 |
| 4500002189 | 1 | HR coil | 16.00 | 2,094.22 | 33,507.52 |
| 4500002189 | 2 | HR coil | 12.00 | 2,094.22 | 25,130.64 |

## Suggested follow-up

Ask the buyer why the requirement was split; check whether the items were one requisition; re-approve at the right level and coach or discipline as needed.

## Reproducibility

- Dataset fingerprint: `b91955e366d6cf66db13333a1db0830d403b0d8a81e69f4ed70a42a9cef308c4`
- Tool: continuous-controls 0.1.0; thresholds are listed in the JSON file.
- Evidence content SHA-256: `bd6d7a51c0127bfd0b893071da0250820f328c002076e1d89d53653c02bf93fe`

## Review

Prepared by: continuous-controls (automated test). The result is a lead for an auditor, not a conclusion.

Reviewed by: ____________________  Date: __________  Conclusion: ☐ exception confirmed ☐ explained (attach support)
