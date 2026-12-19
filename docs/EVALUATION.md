# How the evaluation works, and how far to trust it

## Method

`ccm generate --seed N` writes one financial year (April 2025 to March 2026) for an invented
manufacturer, Vindhya Components Ltd, with plants in Madhya Pradesh, Maharashtra and Gujarat:
about 75,000 rows across 19 tables. About 70 staff in procurement, stores, finance and IT; about 330
vendors with valid GSTINs (or none, for small unregistered suppliers); 3,200 purchase orders
with deliveries, partial deliveries and invoices; recurring rent and service bills without POs; weekly
payment runs; 2,300 manual journals plus month-end standard entries and interface postings; and an
access log of every log-in and transaction. The company works Monday to Saturday and follows a holiday
calendar, so Sunday and holiday postings mean something.

On top of ordinary activity it seeds **89 control failures** per year at four difficulty levels, and
**legitimate look-alikes** (decoys). Every seeded failure and decoy is written to `ground_truth.json`
with the record ids involved.

| Difficulty | Meaning |
|---|---|
| easy | the textbook pattern |
| medium | the pattern with ordinary noise: a typo, a few days apart, a composite role |
| hard | needs a join across tables or a looser threshold |
| evasive | deliberately built to slip under the documented thresholds; the rules are expected to miss these |

A finding detects a seeded failure when they share at least one record id. Recall counts failures found
by the control they were seeded for. Strict precision counts findings that hit a failure seeded for
the same control; lenient precision also accepts a hit on a failure seeded for another control (a
buyer who approves their own PO is both a segregation-of-duties failure and a PO approved without
authority).

## Development seed and test seeds

Thresholds were chosen looking only at seed 1. The tests were then run on generated years that had not
been looked at while building.

1. **First test set, seeds 11 to 15.** This run exposed two bugs: the invoice-number normaliser folded
   financial-year tokens before mapping look-alike characters, so `2O25-26` (letter O) was not folded,
   and four near-duplicates were missed; and a revised copy numbered `24-A` against `24` scored below
   the similarity threshold. A generator bug also showed up (a seeded PO was raised by a buyer after
   their leaving date, which AC-03 correctly flagged). All three were fixed. Because the fixes were
   prompted by these seeds, their results are kept separately in
   [`results/first-test-set/`](../results/first-test-set/BENCHMARK.md) and are not the headline.
2. **Fresh test set, seeds 21 to 25.** Run after those fixes. These are the numbers in the README and in
   [`results/BENCHMARK.md`](../results/BENCHMARK.md).
3. One later change: on the development seed, a ghost vendor that shared a bank account with a
   vendor that had since changed its account was missed, because VM-02 compared only current master
   data. VM-02 now uses every account a vendor has held (from the change log). The same miss had also
   appeared once on seed 23; the results shown are after the change.

Rerun everything with `ccm benchmark --dev-seed 1 --test-seeds 21,22,23,24,25`.

## What the numbers do and do not show

- **The same author wrote the generator and the rules.** On easy, medium and hard failures recall is
  close to 100% largely because the tests look for the patterns the generator plants. That says the
  tests are implemented correctly and consistently, not that they would catch real fraud at that rate.
  Real ERP data has messier keys, legitimate exceptions this generator does not imagine, and
  fraudsters who adapt.
- **The evasive cases are the honest part.** 0 of 50 were caught. Each shows a specific blind spot of
  a rules-based test, listed in the results under "What it misses". They are the cases a reviewer
  should think about when setting thresholds for a real client.
- **Precision depends on the decoys and ordinary noise the generator includes.** Split-PO testing
  (P2P-01) runs at about 22% precision because buyers do legitimately place several mid-sized orders
  with one vendor in a week; that matches how this test behaves in practice. GL-01 flags approved
  one-off round-sum advances, which are legitimate. A year with nothing seeded still produces about 30
  findings, almost all from those two tests.
- **The anomaly score's high AUC for some failure types is partly by construction:** its features
  include a recent-bank-change flag, posting hour and roundness, which are the same signals some rules
  use. Where no feature encodes the pattern (duplicates, quantity breaks, leaver postings) it is much
  weaker, 0.58 to 0.84. In the ranking it adds nothing measurable over severity and amount (the
  top-k precision is the same with and without it), and the results say so.
- **Benford's test (GL-03)** is tested on only two seeded populations per year. Its threshold uses
  excess MAD and a chi-square test so that small honest populations are not flagged; the clean year
  shows no false positives, but ten seeded populations over five years is a small sample.

## Limits of the design

- Rules see one company-year. Patterns spread over years, or split across two colluding users (as the
  evasive split-PO case shows), need explicit tests for them.
- Thresholds are global. A real deployment would tune them per entity and risk appetite, and would
  record those choices in the working papers.
- A finding is a lead, not a conclusion. The evidence packs carry a review block for that reason.
