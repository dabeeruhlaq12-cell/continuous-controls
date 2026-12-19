# SOD-02-bbe48eb4: U030 changed vendor V10153 then released its payment

| | |
|---|---|
| Control | SOD-02 Conflicting duties exercised (Access management) |
| Severity | high |
| Risk score | 8.72 (anomaly percentile 0.99) |
| Amount at risk | ₹3,68,145.10 |
| Assertion | Authorisation, occurrence |
| Records | payments: 2000003211; vendor_changes: CH000061 |

## Control objective

The same person does not perform two conflicting steps on the same transaction.

## What could go wrong

A conflict that is not just assigned but used: someone approved their own PO, paid an invoice they posted, or paid a vendor whose master data they had just changed.

## Test performed

Join the user on each step of a document chain: PO creator and approver, PO creator and goods-receipt poster, goods-receipt and invoice poster, invoice poster and payment releaser, vendor creator or recent vendor changer and payment releaser, journal poster and approver. Steps inside a mitigation window are excluded.

## Condition found

- Rule SOD-R01.
- U030 changed vendor V10153 field(s) payment_terms on 12 Aug 2025 and released payment 2000003211 of ₹3,68,145.10 to that vendor on 19 Aug 2025.

## Supporting records

### vendor_changes (source SHA-256 `4dbb6c67f296ec6b…`)

| change_id | vendor_id | field | old_value | new_value | changed_by | changed_at | request_ref |
|---|---|---|---|---|---|---|---|
| CH000061 | V10153 | payment_terms | 60 | 0 | U030 | 2025-08-12 10:08 |  |

### payments (source SHA-256 `338db1061c6ea0c4…`)

| payment_id | invoice_id | vendor_id | amount | bank_account | ifsc | paid_at | released_by |
|---|---|---|---|---|---|---|---|
| 2000003211 | 5100003634 | V10153 | 3,68,145.10 | 12138825745754 | SBIN0604227 | 2025-08-19 17:23 | U030 |

## Suggested follow-up

Review the transaction's substance with the business owner; confirm the goods, services or adjustment were genuine; remove the conflicting access.

## Reproducibility

- Dataset fingerprint: `b91955e366d6cf66db13333a1db0830d403b0d8a81e69f4ed70a42a9cef308c4`
- Tool: continuous-controls 0.1.0; thresholds are listed in the JSON file.
- Evidence content SHA-256: `9f23968d797eb07632c7ececab4907ed0f25e21a598f0c7eb61e57e991f09795`

## Review

Prepared by: continuous-controls (automated test). The result is a lead for an auditor, not a conclusion.

Reviewed by: ____________________  Date: __________  Conclusion: ☐ exception confirmed ☐ explained (attach support)
