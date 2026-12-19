# continuous-controls

[![CI](https://github.com/dabeeruhlaq12-cell/continuous-controls/actions/workflows/ci.yml/badge.svg)](https://github.com/dabeeruhlaq12-cell/continuous-controls/actions/workflows/ci.yml)
![Python 3.11+](https://img.shields.io/badge/python-3.11%2B-blue)
![License: MIT](https://img.shields.io/badge/license-MIT-green)

Continuous controls monitoring for ERP data: the analytics an internal audit or SOX team runs over a
company's purchasing, payments, vendor master, user access and general ledger to find where controls
failed. It tests every transaction rather than a sample of 25, ranks what it finds by risk, and writes
an evidence pack for each exception that an auditor can follow row by row.

It ships with a generator for a year of realistic synthetic ERP data (an invented Indian manufacturer,
with GSTINs, PANs, a Monday-to-Saturday week and a holiday calendar) in which control failures are
seeded at known places, so every detection number below can be reproduced and checked.

```
pip install -e .
ccm demo                      # generate a year, run all 13 controls, score against the seeded failures
```

## What it tests

| ID | Process | Control test | What an exception means |
|---|---|---|---|
| AP-01 | Procure to pay | Exact duplicate payments | Same vendor, invoice number and amount paid twice |
| AP-02 | Procure to pay | Near-duplicate payments | Re-keyed number (`INV-0042` / `INV/42` / `INV-OO42`), shifted date or a second vendor record for the same supplier, paid twice |
| AP-03 | Procure to pay | Three-way match breaks that were paid | Paid with no goods receipt, for more than was received, or above the PO price |
| P2P-01 | Procure to pay | Split purchase orders | Several POs, each just under an approval limit, that together needed a senior approver |
| P2P-02 | Procure to pay | PO approved beyond delegated authority | Approver's limit was below the PO value, or they had no approval permission |
| VM-01 | Vendor master | Bank account changed before payment | Payment went to a new account days after a change, especially one later switched back |
| VM-02 | Vendor master | Ghost and duplicate vendors | Scored indicators: bank account or address of an employee, shared bank or PAN, invalid GSTIN check character, paid within days of creation, no POs |
| SOD-01 | Access management | Conflicting access assigned | User held two conflicting permissions, outside any approved mitigation |
| SOD-02 | Access management | Conflicting duties exercised | Same person did both steps: approved their own PO, paid an invoice they posted, paid a vendor they had just changed |
| AC-03 | Access management | Leavers' accounts used | Log-ins or postings after the employee's leaving date |
| GL-01 | Record to report | Round-sum manual journals | One-off round amounts, excluding recurring standard entries |
| GL-02 | Record to report | Journals at unusual times | Sundays, holidays, night-time; close-window weekend work with a second approver is excluded |
| GL-03 | Record to report | Benford's law by person | One person's amounts deviate from Benford beyond what their sample size explains |

The full objective, risk, procedure and follow-up for each control are in
[docs/CONTROLS.md](docs/CONTROLS.md), with the segregation-of-duties rule set.

On top of the rules, an isolation forest (written in NumPy, no labels needed) scores every payment and
manual journal for unusualness, and a risk score combines severity, amount at risk and that anomaly
score to rank findings, vendors and users.

## Results

Measured on five generated years the thresholds were never tuned on (seeds 21 to 25), with 445 seeded
failures and 41 legitimate look-alikes. Full results, including the misses: [results/BENCHMARK.md](results/BENCHMARK.md).

| Control | Seeded | Detected | Recall | Findings | Precision |
|---|---|---|---|---|---|
| AP-01 Exact duplicates | 30 | 30 | 100% | 30 | 100% |
| AP-02 Near-duplicates | 40 | 30 | 75% | 30 | 100% |
| AP-03 Three-way match | 55 | 45 | 82% | 45 | 100% |
| P2P-01 Split POs | 40 | 30 | 75% | 139 | 22% |
| P2P-02 Beyond authority | 25 | 25 | 100% | 35 | 71% (100% counting overlap with SOD failures) |
| VM-01 Bank change before payment | 35 | 30 | 86% | 37 | 81% |
| VM-02 Ghost and duplicate vendors | 45 | 40 | 89% | 40 | 100% |
| SOD-01 Conflicting access | 55 | 55 | 100% | 55 | 100% |
| SOD-02 Conflicts exercised | 30 | 30 | 100% | 33 | 100% |
| AC-03 Leavers' accounts | 15 | 15 | 100% | 15 | 100% |
| GL-01 Round sums | 30 | 25 | 83% | 59 | 42% |
| GL-02 Unusual times | 35 | 30 | 86% | 30 | 100% |
| GL-03 Benford | 10 | 10 | 100% | 10 | 100% |
| **All** | **445** | **395** | **89%** | **558** | **71%** |

By difficulty: easy 190 of 190, medium 120 of 120, hard 85 of 85, **evasive 0 of 50**.

How to read this honestly:

- **The same code base wrote the failures and the tests.** Near-perfect recall on easy, medium and hard
  cases shows the tests are implemented correctly and consistently. It does not mean they would catch
  real fraud at that rate.
- **The evasive cases are the useful part.** They were built to sit just outside each rule, and all 50
  were missed: a re-bill with a new number and a 1-3% higher amount, prices 1.1-1.8% above PO inside the
  2% tolerance, a split across two colluding buyers, a bank change with a forged request reference, a
  ghost vendor with clean master data ordered through normal POs, ₹4,99,750 instead of ₹5,00,000, a
  Sunday journal inside the close window with a second approver. Each is a known blind spot of a
  rules-based test.
- **Precision is low where it is low in practice.** Buyers legitimately place several mid-sized orders
  with one vendor in a week, so split-PO testing is noisy (22%). Approved one-off round advances are
  legitimate but still flagged by GL-01. A year with nothing seeded produces 29 findings, all from those
  two tests and three genuine bank changes made without a request reference.
- **The risk ranking works; the anomaly score adds little to it.** 100% of the top 10 and 96% of the top
  50 ranked findings are real seeded failures, against 94% and 81% when ranked by amount alone. The
  isolation forest separates some failure types well (AUC 0.98 to 1.00 for bank changes, odd-hour and
  round-sum journals), but partly because its features include the same signals the rules use; for
  duplicates, match breaks and leaver postings it reaches only 0.58 to 0.84, and removing it from the
  ranking changes nothing measurable.
- **Tuning history is disclosed.** The first test set (seeds 11 to 15) exposed two bugs in invoice-number
  matching and one in the generator; they were fixed, and the headline numbers come from a fresh set run
  afterwards. Details in [docs/EVALUATION.md](docs/EVALUATION.md).

A full year (about 75,000 rows in 19 tables) generates in about 2.5 seconds; all 13 controls, the
anomaly model and the ranking run in about 14 seconds in one Python process.

## What an exception looks like

Every exception is written as Markdown for a reviewer and JSON for tools, under `evidence/<control>/`.
An extract from a real run ([full pack](examples/sample-report/evidence/AP-02/AP-02-055d3c6c.md)):

```text
# AP-02-055d3c6c: Possible duplicate: INV-0110 / INV-O110

Condition found
- Invoice 5100002041 (Kshipra Castings Pvt Ltd, no. INV-0110, ₹1,28,469.72, dated 02 May 2025) and
  invoice 5100003583 (Kshipra Castings Pvt Ltd, no. INV-O110, ₹1,28,469.72, dated 03 May 2025) were both paid.
- Normalised invoice numbers: 1NV110 and 1NV110 (identical).
- Invoice dates are 1 day(s) apart; amounts are identical.
- Only one of the two invoices references a goods receipt; the other has none.

Supporting records
  invoices  (source SHA-256 bf27eb72...)   both invoice rows
  payments  (source SHA-256 338db106...)   both payments, to the same account 57702406511735
```

Each pack also carries the control objective, the test performed, the thresholds used, suggested
follow-up, the dataset fingerprint, a SHA-256 of its own content, and a reviewer sign-off block. The
run also writes `WORKPAPER.md` (population, exceptions and amount at risk per control, top-ranked
exceptions, riskiest vendors and users), `exceptions.csv`, `vendor_risk.csv` and `user_risk.csv`.
See the [sample working paper](examples/sample-report/WORKPAPER.md) from seed 1.

## Usage

```bash
pip install -e ".[dev]"

ccm generate --seed 7 --out data/          # 19 CSV tables + ground_truth.json
ccm run --data data/ --out report/         # all controls, evidence packs, working paper
ccm evaluate --data data/                  # recall and precision against ground_truth.json
ccm benchmark --dev-seed 1 --test-seeds 21,22,23,24,25 --out results/
ccm controls --markdown                    # the control library
```

Thresholds (tolerances, windows, limits, the weekend days, the month-end close window) are in
[`src/ccm/config.py`](src/ccm/config.py). Override any of them with a JSON file:

```bash
echo '{"price_tolerance": 0.01, "split_window_days": 10, "weekend_days": [5, 6]}' > strict.json
ccm run --data data/ --out report/ --config strict.json
```

## Using it on real ERP data

The input is a directory of CSV tables with the columns in [docs/DATA_MODEL.md](docs/DATA_MODEL.md),
which also maps each table to its SAP ECC / S/4HANA sources (LFA1/LFBK, CDHDR/CDPOS, EKKO/EKPO, MSEG,
RBKP/RSEG, REGUH, BKPF/BSEG or ACDOCA, AGR_USERS, the security audit log). Inputs are validated before
any test runs. The segregation-of-duties rules are business-level permission pairs in
[`src/ccm/policy.py`](src/ccm/policy.py); mapping an ERP's roles onto them is the client-specific part.

Only invented data is used in this repository.

## How it differs from finance-ops-ai

[finance-ops-ai](https://github.com/dabeeruhlaq12-cell/finance-ops-ai) runs accounts payable: it reads
an incoming invoice, validates its GST fields, matches it before approval, routes the approval and holds
payment for human authorisation. It is a **preventive** control inside one process, invoice by invoice.

continuous-controls is the **detective** layer an auditor runs afterwards, across the whole ledger. It
assumes the preventive controls exist and asks whether they worked: which duplicates got paid anyway,
who approved their own POs, which vendor was paid to an employee's account, whose access was never
removed, which journals were keyed at 2 am. It covers vendor master, access and the general ledger as
well as payables, and its output is evidence for an audit file rather than a payment.

## How it works

```
CSV extract ──► schema validation + SHA-256 per table
                     │
                     ▼
     13 control tests (pandas, rule-based, every row)        isolation forest over payments
                     │                                        and manual journals (NumPy)
                     ▼                                                 │
              findings with keys, reasoning, supporting rows ◄────────┘ anomaly percentile
                     │
                     ▼
     risk score = severity × (1 + log10(1 + amount/10,000)) + anomaly bonus
                     │
                     ▼
     evidence/<control>/<id>.md + .json, WORKPAPER.md, exceptions.csv, vendor and user risk
```

```
src/ccm/
  data.py            table schemas, loading, validation, fingerprints
  config.py          every threshold, overridable from JSON
  policy.py          segregation-of-duties rule set
  controls/          payables.py, procurement.py, vendors.py, access.py, journals.py
  benford.py         first-digit test with sample-size-aware excess MAD and chi-square
  anomaly.py         isolation forest and transaction features
  risk.py            finding risk score, vendor and user ranking
  evidence.py        evidence packs and working paper
  evaluate.py        matching findings to seeded failures
  benchmark.py       multi-year measurement
  synth/             world.py (the invented company), builder.py, generate.py, inject.py (seeded failures)
```

## Limitations

- Rules see one company-year at a time; patterns across years, or split between colluding users, need
  their own tests.
- Thresholds are global. A real engagement would set them per entity and risk appetite and record why.
- The synthetic company is plausible but simpler than a real one: one currency, one company code, no
  credit notes, reversals or partial payments.
- A finding is a lead for follow-up, not an audit conclusion.

## Licence

MIT. See [LICENSE](LICENSE).
