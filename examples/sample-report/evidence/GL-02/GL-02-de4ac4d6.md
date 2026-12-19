# GL-02-de4ac4d6: Journal JE0002381 posted Thu 17 Jul 21:44

| | |
|---|---|
| Control | GL-02 Manual journals at unusual times (Record to report) |
| Severity | high |
| Risk score | 6.29 (anomaly percentile 0.99) |
| Amount at risk | ₹48,415.26 |
| Assertion | Occurrence |
| Records | journal_entries: JE0002381 |

## Control objective

Manual journals are posted during normal working time or, at month-end close, with independent approval.

## What could go wrong

Entries made at night, on Sundays or holidays, when no one else is watching, are a common sign of override or concealment.

## Test performed

Manual journals posted on a weekend day, a company holiday, or outside business hours. Weekend or holiday entries inside the month-end close window, within business hours and approved by a different user, are expected close activity and are excluded.

## Condition found

- Manual journal JE0002381 for ₹48,415.26 was posted by U040 at 21:44 on Thursday 17 Jul 2025, outside business hours (07:00-21:00).
- It has no independent approval.
- It is outside the month-end close window.

## Supporting records

### journal_entries (source SHA-256 `21eb8fca41c72662…`)

| je_id | line_no | account | debit | credit | source | description | posted_by | posted_at | approved_by | approved_at |
|---|---|---|---|---|---|---|---|---|---|---|
| JE0002381 | 1 | 5900 | 48,415.26 | 0.00 | MANUAL | Reclass to suspense pending details | U040 | 2025-07-17 21:44 |  |  |
| JE0002381 | 2 | 2900 | 0.00 | 48,415.26 | MANUAL | Reclass to suspense pending details | U040 | 2025-07-17 21:44 |  |  |

### access_log (source SHA-256 `f86ce69139c0aef9…`)

| event_id | user_id | ts | event | detail |
|---|---|---|---|---|
| EV0012285 | U040 | 2025-07-17 21:18 | LOGIN | SAPGUI |
| EV0012286 | U040 | 2025-07-17 21:44 | TCODE | FB50 post journal JE0002381 |
| EV0012287 | U040 | 2025-07-17 22:16 | LOGOUT | SAPGUI |

## Suggested follow-up

Ask the poster why the entry was made then; check the access log for the session; review the entry's support and whether it was reversed.

## Reproducibility

- Dataset fingerprint: `b91955e366d6cf66db13333a1db0830d403b0d8a81e69f4ed70a42a9cef308c4`
- Tool: continuous-controls 0.1.0; thresholds are listed in the JSON file.
- Evidence content SHA-256: `549f8b8fba1a9b2ab05ed043c64a0741aba27b4dc7a3d98fd568f149e25fa127`

## Review

Prepared by: continuous-controls (automated test). The result is a lead for an auditor, not a conclusion.

Reviewed by: ____________________  Date: __________  Conclusion: ☐ exception confirmed ☐ explained (attach support)
