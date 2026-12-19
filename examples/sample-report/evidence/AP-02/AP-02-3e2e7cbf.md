# AP-02-3e2e7cbf: Possible duplicate: AMC/AUG-25 / AMC/AUG/25

| | |
|---|---|
| Control | AP-02 Near-duplicate payments (Procure to pay) |
| Severity | high |
| Risk score | 6.28 (anomaly percentile 0.97) |
| Amount at risk | ₹48,734.00 |
| Assertion | Occurrence |
| Records | invoices: 5100003550,5100003581; payments: 2000003131,2000003162 |

## Control objective

An invoice re-keyed with a slightly different number, date or vendor record is not paid again.

## What could go wrong

Duplicates slip past the ERP's exact-match check because the invoice number was typed differently, scanned with a character swapped, or billed to a second vendor record for the same supplier.

## Test performed

Compare paid invoices that go to the same vendor or the same bank account, with gross amounts within the tolerance and invoice dates within the window. Invoice numbers are normalised (financial-year tokens, 0/O and 1/I swaps, separators, leading zeros). A pair is an exception when the normalised numbers are equal, or similar with the same digit run, unless each invoice is backed by its own, different goods receipt.

## Condition found

- Invoice 5100003550 (Unique Elevators Pvt Ltd, no. AMC/AUG-25, ₹48,734.00, dated 04 Aug 2025) and invoice 5100003581 (Unique Elevators Pvt Ltd, no. AMC/AUG/25, ₹48,734.00, dated 04 Aug 2025) were both paid.
- Normalised invoice numbers: AMCAUG25 and AMCAUG25 (identical).
- Invoice dates are 0 day(s) apart; amounts are identical.
- Neither invoice references a goods receipt.

## Supporting records

### invoices (source SHA-256 `bf27eb7230429561…`)

| invoice_id | vendor_id | vendor_invoice_no | invoice_date | po_id | net_amount | gst_amount | gross_amount | posted_by | posted_at | due_date |
|---|---|---|---|---|---|---|---|---|---|---|
| 5100003550 | V10326 | AMC/AUG-25 | 2025-08-04 |  | 41,300.00 | 7,434.00 | 48,734.00 | U028 | 2025-08-07 10:33 | 2025-08-19 |
| 5100003581 | V10326 | AMC/AUG/25 | 2025-08-04 |  | 41,300.00 | 7,434.00 | 48,734.00 | U027 | 2025-08-14 14:42 | 2025-08-14 |

### payments (source SHA-256 `338db1061c6ea0c4…`)

| payment_id | invoice_id | vendor_id | amount | bank_account | ifsc | paid_at | released_by |
|---|---|---|---|---|---|---|---|
| 2000003131 | 5100003550 | V10326 | 48,734.00 | 98926091944124 | CNRB0410842 | 2025-08-19 15:32 | U031 |
| 2000003162 | 5100003581 | V10326 | 48,734.00 | 98926091944124 | CNRB0410842 | 2025-08-19 16:33 | U032 |

### vendors (source SHA-256 `49b54ca8f24a1103…`)

| vendor_id | name | gstin | pan | state_code | address | bank_account | ifsc | payment_terms | created_by | created_at |
|---|---|---|---|---|---|---|---|---|---|---|
| V10326 | Unique Elevators Pvt Ltd | 23XTUCJ7475V1ZF | XTUCJ7475V | 23 | 54, Agra Bombay Road, Sanwer Road, Bhopal - 454949 | 98926091944124 | CNRB0410842 | 15 | U033 | 2021-04-05 11:00 |

## Suggested follow-up

Compare both invoice images and the goods received; check the vendor statement; if a second vendor record is involved, block it and merge history into the original.

## Reproducibility

- Dataset fingerprint: `b91955e366d6cf66db13333a1db0830d403b0d8a81e69f4ed70a42a9cef308c4`
- Tool: continuous-controls 0.1.0; thresholds are listed in the JSON file.
- Evidence content SHA-256: `6bef035f2c2261e62cd714400b5c2a555e6a8d07541a98f6130dd37a2e8e3763`

## Review

Prepared by: continuous-controls (automated test). The result is a lead for an auditor, not a conclusion.

Reviewed by: ____________________  Date: __________  Conclusion: ☐ exception confirmed ☐ explained (attach support)
