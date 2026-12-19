# AP-03-6b0bea8d: Invoice 5100003596: 1 match break(s)

| | |
|---|---|
| Control | AP-03 Three-way match breaks that were paid (Procure to pay) |
| Severity | medium |
| Risk score | 3.04 (anomaly percentile 0.86) |
| Amount at risk | ₹2,286.27 |
| Assertion | Occurrence, accuracy |
| Records | invoices: 5100003596; payments: 2000003177 |

## Control objective

Vendors are paid only for goods received, at the price agreed on the purchase order.

## What could go wrong

Paying for goods never delivered, for more units than were received, or at a price above the PO.

## Test performed

For every paid invoice line that references a PO line: compare the cumulative quantity billed with the quantity received on goods receipts posted before the payment, and the invoice unit price with the PO price plus the price tolerance. A line with no receipt at all, excess quantity or excess price is an exception.

## Condition found

- Invoice 5100003596 (vendor V10121, PO 4500003209) was paid by 2000003177 on 02 Dec 2025.
- Line 2: invoice price ₹62.08 is 2.6% above the PO price ₹60.52 (tolerance 2%).

## Supporting records

### invoices (source SHA-256 `bf27eb7230429561…`)

| invoice_id | vendor_id | vendor_invoice_no | invoice_date | po_id | net_amount | gst_amount | gross_amount | posted_by | posted_at | due_date |
|---|---|---|---|---|---|---|---|---|---|---|
| 5100003596 | V10121 | AHE-926 | 2025-11-07 | 4500003209 | 2,27,428.36 | 40,937.10 | 2,68,365.46 | U025 | 2025-11-08 15:20 | 2025-12-22 |

### invoice_lines (source SHA-256 `eb0e65ef048e7ce8…`)

| invoice_id | line_no | po_line_no | grn_id | description | qty | unit_price | amount |
|---|---|---|---|---|---|---|---|
| 5100003596 | 1 | 1 | 5000005927 | V-belt | 2,244.00 | 33.50 | 75,174.00 |
| 5100003596 | 2 | 2 | 5000005928 | Contactor 32A | 1,242.00 | 62.08 | 77,103.36 |
| 5100003596 | 3 | 3 | 5000005929 | Hex bolt M12 | 674.00 | 111.50 | 75,151.00 |

### po_lines (source SHA-256 `2725bc6852f60373…`)

| po_id | line_no | material | qty | unit_price | amount |
|---|---|---|---|---|---|
| 4500003209 | 1 | V-belt | 2,244.00 | 33.50 | 75,174.00 |
| 4500003209 | 2 | Contactor 32A | 1,242.00 | 60.52 | 75,165.84 |
| 4500003209 | 3 | Hex bolt M12 | 674.00 | 111.50 | 75,151.00 |

### goods_receipts (source SHA-256 `b3e7b7af83a4c39e…`)

| grn_id | po_id | line_no | qty_received | posted_by | posted_at |
|---|---|---|---|---|---|
| 5000005927 | 4500003209 | 1 | 2,244.00 | U019 | 2025-11-04 15:20 |
| 5000005928 | 4500003209 | 2 | 1,242.00 | U019 | 2025-11-04 11:34 |
| 5000005929 | 4500003209 | 3 | 674.00 | U019 | 2025-11-04 09:54 |

### payments (source SHA-256 `338db1061c6ea0c4…`)

| payment_id | invoice_id | vendor_id | amount | bank_account | ifsc | paid_at | released_by |
|---|---|---|---|---|---|---|---|
| 2000003177 | 5100003596 | V10121 | 2,68,365.46 | 87878244986422 | ICIC0531780 | 2025-12-02 16:34 | U030 |

## Suggested follow-up

Get the delivery challan and gate entry for the missing quantity; get the rate approval for the higher price; recover the excess from the vendor's next payment.

## Reproducibility

- Dataset fingerprint: `b91955e366d6cf66db13333a1db0830d403b0d8a81e69f4ed70a42a9cef308c4`
- Tool: continuous-controls 0.1.0; thresholds are listed in the JSON file.
- Evidence content SHA-256: `03e2f832944a8e363ba12ae072a754a824716404a4c3b452916d247db5292bea`

## Review

Prepared by: continuous-controls (automated test). The result is a lead for an auditor, not a conclusion.

Reviewed by: ____________________  Date: __________  Conclusion: ☐ exception confirmed ☐ explained (attach support)
