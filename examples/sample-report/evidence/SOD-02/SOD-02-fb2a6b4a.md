# SOD-02-fb2a6b4a: U025 paid invoice they posted (5100003631)

| | |
|---|---|
| Control | SOD-02 Conflicting duties exercised (Access management) |
| Severity | high |
| Risk score | 6.89 (anomaly percentile 0.99) |
| Amount at risk | ₹82,622.04 |
| Assertion | Authorisation, occurrence |
| Records | payments: 2000003208 |

## Control objective

The same person does not perform two conflicting steps on the same transaction.

## What could go wrong

A conflict that is not just assigned but used: someone approved their own PO, paid an invoice they posted, or paid a vendor whose master data they had just changed.

## Test performed

Join the user on each step of a document chain: PO creator and approver, PO creator and goods-receipt poster, goods-receipt and invoice poster, invoice poster and payment releaser, vendor creator or recent vendor changer and payment releaser, journal poster and approver. Steps inside a mitigation window are excluded.

## Condition found

- Rule SOD-R05.
- Invoice 5100003631 was posted by U025 on 01 May 2025 and payment 2000003208 of ₹82,622.04 was released by the same user on 02 May 2025.

## Supporting records

### invoices (source SHA-256 `bf27eb7230429561…`)

| invoice_id | vendor_id | vendor_invoice_no | invoice_date | po_id | net_amount | gst_amount | gross_amount | posted_by | posted_at | due_date |
|---|---|---|---|---|---|---|---|---|---|---|
| 5100003631 | V10160 | GST/00031 | 2025-04-29 |  | 70,018.68 | 12,603.36 | 82,622.04 | U025 | 2025-05-01 17:18 | 2025-05-04 |

### payments (source SHA-256 `338db1061c6ea0c4…`)

| payment_id | invoice_id | vendor_id | amount | bank_account | ifsc | paid_at | released_by |
|---|---|---|---|---|---|---|---|
| 2000003208 | 5100003631 | V10160 | 82,622.04 | 50815445047091 | SBIN0559930 | 2025-05-02 15:11 | U025 |

## Suggested follow-up

Review the transaction's substance with the business owner; confirm the goods, services or adjustment were genuine; remove the conflicting access.

## Reproducibility

- Dataset fingerprint: `b91955e366d6cf66db13333a1db0830d403b0d8a81e69f4ed70a42a9cef308c4`
- Tool: continuous-controls 0.1.0; thresholds are listed in the JSON file.
- Evidence content SHA-256: `3c0319b0205bde2ad20bd0f5f00151f26345d35101fde9697884bfe7ac9c4789`

## Review

Prepared by: continuous-controls (automated test). The result is a lead for an auditor, not a conclusion.

Reviewed by: ____________________  Date: __________  Conclusion: ☐ exception confirmed ☐ explained (attach support)
