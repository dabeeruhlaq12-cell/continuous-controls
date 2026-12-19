# VM-01-db9dfdcf: Kshipra Chemicals & Co: paid to a new bank account 1 day(s) after it was changed

| | |
|---|---|
| Control | VM-01 Vendor bank account changed shortly before payment (Vendor master) |
| Severity | high |
| Risk score | 9.87 (anomaly percentile 1.00) |
| Amount at risk | ₹8,93,693.14 |
| Assertion | Occurrence, authorisation |
| Records | payments: 2000003216; vendor_changes: CH000066,CH000068 |

## Control objective

Changes to vendor bank details are genuine, authorised and independently verified before money goes out.

## What could go wrong

A fraudster (inside or outside, often by a spoofed email from the 'vendor') switches the bank account, a payment run pays the new account, and the account is switched back to hide the trail.

## Test performed

For each bank-account change, find payments to that vendor within the window that went to the new account. High severity when the change was reversed within the revert window; medium when the change carries no change-request reference. Changes that return a vendor to an account it used before are not counted as new changes.

## Condition found

- Vendor V10270 (Kshipra Chemicals & Co): bank account changed from 55715815246814 to 65811653186595 by U033 on 02 Jun 2025 10:06, with no change-request reference.
- Payment 2000003216 of ₹8,93,693.14 went to the new account 1.2 day(s) later, released by U031.
- The account was switched back to 55715815246814 by U033 on 05 Jun 2025, 3 days after the first change.

## Supporting records

### vendor_changes (source SHA-256 `4dbb6c67f296ec6b…`)

| change_id | vendor_id | field | old_value | new_value | changed_by | changed_at | request_ref |
|---|---|---|---|---|---|---|---|
| CH000066 | V10270 | bank_account | 55715815246814 | 65811653186595 | U033 | 2025-06-02 10:06 |  |
| CH000067 | V10270 | ifsc | SBIN0801682 | KKBK0185415 | U033 | 2025-06-02 10:06 |  |
| CH000068 | V10270 | bank_account | 65811653186595 | 55715815246814 | U033 | 2025-06-05 10:13 |  |
| CH000069 | V10270 | ifsc | KKBK0185415 | SBIN0801682 | U033 | 2025-06-05 10:13 |  |

### payments (source SHA-256 `338db1061c6ea0c4…`)

| payment_id | invoice_id | vendor_id | amount | bank_account | ifsc | paid_at | released_by |
|---|---|---|---|---|---|---|---|
| 2000003216 | 5100003639 | V10270 | 8,93,693.14 | 65811653186595 | KKBK0185415 | 2025-06-03 15:34 | U031 |

## Suggested follow-up

Call the vendor on a number from the original onboarding file (not the change request) to confirm the account; trace the money with the bank; review who made and approved the change.

## Reproducibility

- Dataset fingerprint: `b91955e366d6cf66db13333a1db0830d403b0d8a81e69f4ed70a42a9cef308c4`
- Tool: continuous-controls 0.1.0; thresholds are listed in the JSON file.
- Evidence content SHA-256: `d5e210fcecfb137441109a25a7bbf9191a0053345cb2a76ad8530e1244465623`

## Review

Prepared by: continuous-controls (automated test). The result is a lead for an auditor, not a conclusion.

Reviewed by: ____________________  Date: __________  Conclusion: ☐ exception confirmed ☐ explained (attach support)
