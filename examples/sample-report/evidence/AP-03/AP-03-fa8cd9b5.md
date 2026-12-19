# AP-03-fa8cd9b5: Invoice 5100003595: 1 match break(s)

| | |
|---|---|
| Control | AP-03 Three-way match breaks that were paid (Procure to pay) |
| Severity | medium |
| Risk score | 3.21 (anomaly percentile 0.95) |
| Amount at risk | ₹3,463.47 |
| Assertion | Occurrence, accuracy |
| Records | invoices: 5100003595; payments: 2000003176 |

## Control objective

Vendors are paid only for goods received, at the price agreed on the purchase order.

## What could go wrong

Paying for goods never delivered, for more units than were received, or at a price above the PO.

## Test performed

For every paid invoice line that references a PO line: compare the cumulative quantity billed with the quantity received on goods receipts posted before the payment, and the invoice unit price with the PO price plus the price tolerance. A line with no receipt at all, excess quantity or excess price is an exception.

## Condition found

- Invoice 5100003595 (vendor V10305, PO 4500003208) was paid by 2000003176 on 31 Mar 2026.
- Line 2: invoice price ₹15.16 is 2.6% above the PO price ₹14.77 (tolerance 2%).

## Supporting records

### invoices (source SHA-256 `bf27eb7230429561…`)

| invoice_id | vendor_id | vendor_invoice_no | invoice_date | po_id | net_amount | gst_amount | gross_amount | posted_by | posted_at | due_date |
|---|---|---|---|---|---|---|---|---|---|---|
| 5100003595 | V10305 | AEP/2025-26/0140 | 2026-03-18 | 4500003208 | 3,36,387.36 | 60,549.72 | 3,96,937.08 | U026 | 2026-03-19 17:34 | 2026-05-02 |

### invoice_lines (source SHA-256 `eb0e65ef048e7ce8…`)

| invoice_id | line_no | po_line_no | grn_id | description | qty | unit_price | amount |
|---|---|---|---|---|---|---|---|
| 5100003595 | 1 | 1 | 5000005924 | Contactor 32A | 3,830.00 | 29.02 | 1,11,146.60 |
| 5100003595 | 2 | 2 | 5000005925 | Bearing 6204 | 7,526.00 | 15.16 | 1,14,094.16 |
| 5100003595 | 3 | 3 | 5000005926 | Contactor 32A | 3,830.00 | 29.02 | 1,11,146.60 |

### po_lines (source SHA-256 `2725bc6852f60373…`)

| po_id | line_no | material | qty | unit_price | amount |
|---|---|---|---|---|---|
| 4500003208 | 1 | Contactor 32A | 3,830.00 | 29.02 | 1,11,146.60 |
| 4500003208 | 2 | Bearing 6204 | 7,526.00 | 14.77 | 1,11,159.02 |
| 4500003208 | 3 | Contactor 32A | 3,830.00 | 29.02 | 1,11,146.60 |

### goods_receipts (source SHA-256 `b3e7b7af83a4c39e…`)

| grn_id | po_id | line_no | qty_received | posted_by | posted_at |
|---|---|---|---|---|---|
| 5000005924 | 4500003208 | 1 | 3,830.00 | U021 | 2026-03-13 10:28 |
| 5000005925 | 4500003208 | 2 | 7,526.00 | U021 | 2026-03-13 13:51 |
| 5000005926 | 4500003208 | 3 | 3,830.00 | U021 | 2026-03-13 10:46 |

### payments (source SHA-256 `338db1061c6ea0c4…`)

| payment_id | invoice_id | vendor_id | amount | bank_account | ifsc | paid_at | released_by |
|---|---|---|---|---|---|---|---|
| 2000003176 | 5100003595 | V10305 | 3,96,937.08 | 53987096528865 | SBIN0135363 | 2026-03-31 15:00 | U031 |

## Suggested follow-up

Get the delivery challan and gate entry for the missing quantity; get the rate approval for the higher price; recover the excess from the vendor's next payment.

## Reproducibility

- Dataset fingerprint: `b91955e366d6cf66db13333a1db0830d403b0d8a81e69f4ed70a42a9cef308c4`
- Tool: continuous-controls 0.1.0; thresholds are listed in the JSON file.
- Evidence content SHA-256: `855d1048f9292b1602d8449960ea3a0216e55b5a13df5df29471a1a526015b24`

## Review

Prepared by: continuous-controls (automated test). The result is a lead for an auditor, not a conclusion.

Reviewed by: ____________________  Date: __________  Conclusion: ☐ exception confirmed ☐ explained (attach support)
