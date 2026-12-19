# VM-02-1b4ccb0b: Vindhya Facility Services Industries (Unit 2): ghost or duplicate vendor indicators (score 4.00)

| | |
|---|---|
| Control | VM-02 Ghost and duplicate vendor indicators (Vendor master) |
| Severity | high |
| Risk score | 4.70 (anomaly percentile 0.00) |
| Amount at risk | ₹26,837.88 |
| Assertion | Existence, occurrence |
| Records | vendors: V10330 |

## Control objective

Every vendor is a real, independent business, set up once.

## What could go wrong

A fictitious vendor that pays an employee, or a second record for an existing supplier used to bill twice.

## Test performed

Score each paid vendor on indicators: bank account (current or any held earlier, from the change log) or address matching an employee, bank account or PAN shared with an older vendor record, GSTIN check-character, PAN or state mismatch, large spend with no GSTIN, first payment within days of creation, and spend mostly without POs. Vendors at or above the score threshold are exceptions; when two records share details only the newer one is scored for it.

## Condition found

- Vendor V10330 (Vindhya Facility Services Industries (Unit 2)) scored 4.00 against a threshold of 2.00; paid ₹26,837.88.
- [+1.50] Bank account 13738673102964 is also held, now or earlier, by older vendor V10006.
- [+1.00] PAN VQZCJ3445V is already used by older vendor V10006.
- [+0.75] Created 29 Jul 2025 and first paid 6 day(s) later.
- [+0.75] 100% of payments were for invoices with no purchase order.

## Supporting records

### vendors (source SHA-256 `49b54ca8f24a1103…`)

| vendor_id | name | gstin | pan | state_code | address | bank_account | ifsc | payment_terms | created_by | created_at |
|---|---|---|---|---|---|---|---|---|---|---|
| V10330 | Vindhya Facility Services Industries (Unit 2) | 08VQZCJ3445V1ZO | VQZCJ3445V | 08 | 124, Nehru Road, Sector 3, Jaipur - 300073 | 13738673102964 | HDFC0462546 | 45 | U033 | 2025-07-29 16:36 |

### payments (source SHA-256 `338db1061c6ea0c4…`)

| payment_id | invoice_id | vendor_id | amount | bank_account | ifsc | paid_at | released_by |
|---|---|---|---|---|---|---|---|
| 2000003168 | 5100003587 | V10330 | 26,837.88 | 13738673102964 | HDFC0462546 | 2025-08-05 15:24 | U032 |

### employees (source SHA-256 `7a86b0f2b6e4abea…`)

_No rows._

## Suggested follow-up

Verify the vendor's existence (GST portal lookup, site visit, MCA record); compare its bank account and address with HR records; block the record until cleared.

## Reproducibility

- Dataset fingerprint: `b91955e366d6cf66db13333a1db0830d403b0d8a81e69f4ed70a42a9cef308c4`
- Tool: continuous-controls 0.1.0; thresholds are listed in the JSON file.
- Evidence content SHA-256: `dd7b508c0715bf59cfd45fc2030b8354e74090b46fbc78aec1f595a2ac78012b`

## Review

Prepared by: continuous-controls (automated test). The result is a lead for an auditor, not a conclusion.

Reviewed by: ____________________  Date: __________  Conclusion: ☐ exception confirmed ☐ explained (attach support)
