# AP-02-0bef7ab4: Possible duplicate: VFS/306/25-26 / VFS/306/25/26

| | |
|---|---|
| Control | AP-02 Near-duplicate payments (Procure to pay) |
| Severity | high |
| Risk score | 5.69 (anomaly percentile 0.99) |
| Amount at risk | ₹26,837.88 |
| Assertion | Occurrence |
| Records | invoices: 5100002797,5100003587; payments: 2000002450,2000003168 |

## Control objective

An invoice re-keyed with a slightly different number, date or vendor record is not paid again.

## What could go wrong

Duplicates slip past the ERP's exact-match check because the invoice number was typed differently, scanned with a character swapped, or billed to a second vendor record for the same supplier.

## Test performed

Compare paid invoices that go to the same vendor or the same bank account, with gross amounts within the tolerance and invoice dates within the window. Invoice numbers are normalised (financial-year tokens, 0/O and 1/I swaps, separators, leading zeros). A pair is an exception when the normalised numbers are equal, or similar with the same digit run, unless each invoice is backed by its own, different goods receipt.

## Condition found

- Invoice 5100002797 (Vindhya Facility Services Industries, no. VFS/306/25-26, ₹26,837.88, dated 21 Jul 2025) and invoice 5100003587 (Vindhya Facility Services Industries (Unit 2), no. VFS/306/25/26, ₹26,837.88, dated 21 Jul 2025) were both paid.
- Normalised invoice numbers: VF53062526 and VF53062526 (identical).
- Invoice dates are 0 day(s) apart; amounts are identical.
- The two vendor records V10006 and V10330 were paid to the same bank account 13738673102964.
- Only one of the two invoices references a goods receipt; the other has none.

## Supporting records

### invoices (source SHA-256 `bf27eb7230429561…`)

| invoice_id | vendor_id | vendor_invoice_no | invoice_date | po_id | net_amount | gst_amount | gross_amount | posted_by | posted_at | due_date |
|---|---|---|---|---|---|---|---|---|---|---|
| 5100002797 | V10006 | VFS/306/25-26 | 2025-07-21 | 4500002574 | 22,743.97 | 4,093.91 | 26,837.88 | U029 | 2025-07-26 15:41 | 2025-09-19 |
| 5100003587 | V10330 | VFS/306/25/26 | 2025-07-21 |  | 22,743.97 | 4,093.91 | 26,837.88 | U028 | 2025-08-02 17:50 | 2025-08-02 |

### payments (source SHA-256 `338db1061c6ea0c4…`)

| payment_id | invoice_id | vendor_id | amount | bank_account | ifsc | paid_at | released_by |
|---|---|---|---|---|---|---|---|
| 2000002450 | 5100002797 | V10006 | 26,837.88 | 13738673102964 | HDFC0462546 | 2025-09-16 15:37 | U031 |
| 2000003168 | 5100003587 | V10330 | 26,837.88 | 13738673102964 | HDFC0462546 | 2025-08-05 15:24 | U032 |

### vendors (source SHA-256 `49b54ca8f24a1103…`)

| vendor_id | name | gstin | pan | state_code | address | bank_account | ifsc | payment_terms | created_by | created_at |
|---|---|---|---|---|---|---|---|---|---|---|
| V10006 | Vindhya Facility Services Industries | 08VQZCJ3445V1ZO | VQZCJ3445V | 08 | 240, Nehru Road, Vijay Nagar, Kota - 308945 | 13738673102964 | HDFC0462546 | 60 | U034 | 2021-03-27 12:14 |
| V10330 | Vindhya Facility Services Industries (Unit 2) | 08VQZCJ3445V1ZO | VQZCJ3445V | 08 | 124, Nehru Road, Sector 3, Jaipur - 300073 | 13738673102964 | HDFC0462546 | 45 | U033 | 2025-07-29 16:36 |

## Suggested follow-up

Compare both invoice images and the goods received; check the vendor statement; if a second vendor record is involved, block it and merge history into the original.

## Reproducibility

- Dataset fingerprint: `b91955e366d6cf66db13333a1db0830d403b0d8a81e69f4ed70a42a9cef308c4`
- Tool: continuous-controls 0.1.0; thresholds are listed in the JSON file.
- Evidence content SHA-256: `00a3aad9a40dbb30b359bf5068b0d3c0f2dc9a294aee71f1becc3c4115a87e7e`

## Review

Prepared by: continuous-controls (automated test). The result is a lead for an auditor, not a conclusion.

Reviewed by: ____________________  Date: __________  Conclusion: ☐ exception confirmed ☐ explained (attach support)
