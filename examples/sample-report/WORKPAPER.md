# Continuous controls monitoring: working paper

Data period: 15 Apr 2025 to 31 Mar 2026. Dataset fingerprint `b91955e366d6cf66db13333a1db0830d403b0d8a81e69f4ed70a42a9cef308c4`. Tool continuous-controls 0.1.0.

Each exception below is a lead for follow-up, with its supporting rows in `evidence/`. Whether a control is effective is the auditor's conclusion after that follow-up, not this tool's.

## Summary

| Control | Test | Population tested | Exceptions | High | Amount at risk | Result |
|---|---|---|---|---|---|---|
| AP-01 | Exact duplicate payments | 3,244 paid vendor invoices | 6 | 6 | ₹11,68,439 | Exceptions noted |
| AP-02 | Near-duplicate payments | 3,244 paid vendor invoices | 6 | 6 | ₹5,10,670 | Exceptions noted |
| AP-03 | Three-way match breaks that were paid | 5,216 paid invoice lines that reference a PO | 9 | 4 | ₹12,69,711 | Exceptions noted |
| P2P-01 | Split purchase orders | 3,245 purchase orders | 32 | 2 | ₹48,19,337 | Exceptions noted |
| P2P-02 | PO approved beyond delegated authority | 3,245 purchase orders | 7 | 7 | ₹9,01,795 | Exceptions noted |
| VM-01 | Vendor bank account changed shortly before payment | 28 vendor bank-account changes | 8 | 4 | ₹39,99,615 | Exceptions noted |
| VM-02 | Ghost and duplicate vendor indicators | 334 vendors paid in the period | 8 | 8 | ₹19,22,838 | Exceptions noted |
| SOD-01 | Conflicting access assigned | 71 users with role assignments | 11 | 9 | ₹0 | Exceptions noted |
| SOD-02 | Conflicting duties exercised | 8,847 POs, payments and manual journals checked for same-user steps | 6 | 6 | ₹11,53,462 | Exceptions noted |
| AC-03 | Activity by leavers' accounts | 6 user accounts of employees who left | 3 | 3 | ₹0 | Exceptions noted |
| GL-01 | Round-sum manual journals | 2,358 manual journals | 13 | 5 | ₹66,70,000 | Exceptions noted |
| GL-02 | Manual journals at unusual times | 2,358 manual journals | 6 | 6 | ₹3,70,888 | Exceptions noted |
| GL-03 | Benford first-digit conformity | 11 populations (one per person) with enough entries to test | 2 | 0 | ₹0 | Exceptions noted |

## Highest-risk exceptions

| Rank | Finding | Control | Severity | Risk | Amount at risk |
|---|---|---|---|---|---|
| 1 | [Round-sum journal JE0002371 for ₹25,00,000](evidence/GL-01/GL-01-ae68c12b.md) | GL-01 | high | 11.20 | ₹25,00,000 |
| 2 | [Round-sum journal JE0002370 for ₹10,00,000](evidence/GL-01/GL-01-d3c677db.md) | GL-01 | high | 10.01 | ₹10,00,000 |
| 3 | [Kshipra Chemicals & Co: paid to a new bank account 1 day(s) after it was changed](evidence/VM-01/VM-01-db9dfdcf.md) | VM-01 | high | 9.87 | ₹8,93,693 |
| 4 | [Round-sum journal JE0002372 for ₹7,00,000](evidence/GL-01/GL-01-c3dea218.md) | GL-01 | high | 9.55 | ₹7,00,000 |
| 5 | [Jai Alloys LLP: paid to a new bank account 6 day(s) after it was changed](evidence/VM-01/VM-01-ea37e6b4.md) | VM-01 | high | 9.39 | ₹6,18,312 |
| 6 | [Vindhya Bearings Ltd: paid to a new bank account 2 day(s) after it was changed](evidence/VM-01/VM-01-f1ad0373.md) | VM-01 | high | 9.32 | ₹5,85,300 |
| 7 | [Narmada Polymers Ltd: paid to a new bank account 9 day(s) after it was changed](evidence/VM-01/VM-01-d0cc6566.md) | VM-01 | high | 9.16 | ₹5,15,818 |
| 8 | [U032 changed vendor V10115 then released its payment](evidence/SOD-02/SOD-02-0369cdf6.md) | SOD-02 | high | 8.77 | ₹3,80,247 |
| 9 | [Invoice 5100003590: 1 match break(s)](evidence/AP-03/AP-03-cf43d3e0.md) | AP-03 | high | 8.75 | ₹4,51,818 |
| 10 | [U030 changed vendor V10153 then released its payment](evidence/SOD-02/SOD-02-bbe48eb4.md) | SOD-02 | high | 8.72 | ₹3,68,145 |
| 11 | [Malwa Steel & Co: invoice TI000843 paid 2 times](evidence/AP-01/AP-01-45da6c32.md) | AP-01 | high | 8.71 | ₹3,64,889 |
| 12 | [Invoice 5100003589: 1 match break(s)](evidence/AP-03/AP-03-a7e717da.md) | AP-03 | high | 8.36 | ₹3,76,270 |
| 13 | [Round-sum journal JE0002373 for ₹2,50,000](evidence/GL-01/GL-01-7d749547.md) | GL-01 | high | 8.24 | ₹2,50,000 |
| 14 | [New Solutions: ghost or duplicate vendor indicators (score 5.00)](evidence/VM-02/VM-02-3051754b.md) | VM-02 | high | 8.15 | ₹5,12,011 |
| 15 | [Annapurna Transport & Co: invoice ATC-727 paid 2 times](evidence/AP-01/AP-01-fc003d05.md) | AP-01 | high | 8.12 | ₹2,26,904 |
| 16 | [Possible duplicate: SEC/2025-26/04 / SEC/2025/26/04](evidence/AP-02/AP-02-0a797b88.md) | AP-02 | high | 8.04 | ₹2,15,232 |
| 17 | [New Facility Services Industries: invoice GST/00571 paid 2 times](evidence/AP-01/AP-01-489afbc2.md) | AP-01 | high | 7.92 | ₹1,96,726 |
| 18 | [Round-sum journal JE0002374 for ₹1,70,000](evidence/GL-01/GL-01-7f3c3989.md) | GL-01 | high | 7.76 | ₹1,70,000 |
| 19 | [U027 paid invoice they posted (5100003632)](evidence/SOD-02/SOD-02-04b95b18.md) | SOD-02 | high | 7.69 | ₹1,60,695 |
| 20 | [Bharat Infra Services: ghost or duplicate vendor indicators (score 4.50)](evidence/VM-02/VM-02-41e18b6c.md) | VM-02 | high | 7.62 | ₹3,36,937 |
| 21 | [Anil Deshmukh: invoice RENT/OCT-25 paid 2 times](evidence/AP-01/AP-01-7a2f3605.md) | AP-01 | high | 7.60 | ₹1,50,000 |
| 22 | [Malwa Caterers: invoice CNT0005 paid 2 times](evidence/AP-01/AP-01-d54f97e5.md) | AP-01 | high | 7.48 | ₹1,39,650 |
| 23 | [Satpura Technical Services: ghost or duplicate vendor indicators (score 5.00)](evidence/VM-02/VM-02-661c2728.md) | VM-02 | high | 7.47 | ₹2,98,967 |
| 24 | [Possible duplicate: INV-0110 / INV-O110](evidence/AP-02/AP-02-055d3c6c.md) | AP-02 | high | 7.41 | ₹1,28,470 |
| 25 | [Unique Infra Services: ghost or duplicate vendor indicators (score 3.00)](evidence/VM-02/VM-02-f654d3e3.md) | VM-02 | high | 7.39 | ₹2,80,675 |
| 26 | [PO 4500003235 (₹3,78,717) approved by U011](evidence/P2P-02/P2P-02-eb9f8b53.md) | P2P-02 | high | 7.38 | ₹2,78,717 |
| 27 | [PO 4500003233 (₹3,78,033) approved by U010](evidence/P2P-02/P2P-02-2af6a321.md) | P2P-02 | high | 7.38 | ₹2,78,033 |
| 28 | [Invoice 5100003588: 1 match break(s)](evidence/AP-03/AP-03-6437cf62.md) | AP-03 | high | 7.34 | ₹1,30,542 |
| 29 | [Invoice 5100003592: 1 match break(s)](evidence/AP-03/AP-03-93fa7e2c.md) | AP-03 | high | 7.29 | ₹1,22,683 |
| 30 | [Rewa Infra Services: ghost or duplicate vendor indicators (score 3.00)](evidence/VM-02/VM-02-b722a915.md) | VM-02 | high | 7.28 | ₹2,56,523 |

## Vendors with the most risk

| vendor | risk | findings | amount_at_risk | controls |
|---|---|---|---|---|
| V10226 | 35.43 | 8 | 9,95,258.72 | AP-01, P2P-01 |
| V10154 | 16.77 | 4 | 2,88,181.98 | P2P-01 |
| V10270 | 13.53 | 2 | 9,51,590.10 | P2P-01, VM-01 |
| V10291 | 12.10 | 2 | 1,88,023.52 | P2P-02, SOD-02 |
| V10329 | 11.55 | 2 | 95,137.22 | AP-02, VM-02 |
| V10184 | 11.34 | 2 | 1,35,482.16 | P2P-02, SOD-02 |
| V10330 | 10.39 | 2 | 53,675.76 | AP-02, VM-02 |
| V10057 | 9.39 | 1 | 6,18,311.96 | VM-01 |
| V10170 | 9.32 | 1 | 5,85,299.56 | VM-01 |
| V10158 | 9.16 | 1 | 5,15,817.91 | VM-01 |
| V10115 | 8.77 | 1 | 3,80,246.82 | SOD-02 |
| V10003 | 8.75 | 1 | 4,51,818.22 | AP-03 |
| V10153 | 8.72 | 1 | 3,68,145.10 | SOD-02 |
| V10278 | 8.71 | 1 | 3,64,889.22 | AP-01 |
| V10114 | 8.36 | 1 | 3,76,269.86 | AP-03 |

## Users with the most risk

| user | risk | findings | amount_at_risk | controls |
|---|---|---|---|---|
| U034 | 70.80 | 10 | 32,97,847.12 | VM-01, VM-02 |
| U039 | 48.98 | 8 | 18,55,531.42 | GL-01, GL-02, SOD-01 |
| U033 | 42.97 | 6 | 26,24,605.29 | VM-01, VM-02 |
| U027 | 41.33 | 7 | 7,58,424.81 | AP-01, AP-03, SOD-01, SOD-02 |
| U026 | 35.08 | 6 | 10,06,326.30 | AP-01, AP-03, SOD-01 |
| U030 | 34.40 | 5 | 22,96,840.55 | SOD-01, SOD-02, VM-01 |
| U007 | 32.00 | 7 | 9,81,550.51 | P2P-01, P2P-02, SOD-01, SOD-02 |
| U028 | 31.99 | 5 | 5,76,646.08 | AP-01, SOD-01 |
| U025 | 28.98 | 5 | 5,80,339.83 | AP-01, AP-03, SOD-01, SOD-02 |
| U037 | 27.13 | 5 | 6,16,251.92 | GL-01, GL-02, GL-03 |
| U038 | 26.27 | 3 | 36,00,000.00 | GL-01 |
| U008 | 26.13 | 6 | 19,92,179.22 | P2P-01 |
| U032 | 25.71 | 4 | 9,66,482.03 | SOD-01, SOD-02, VM-01 |
| U003 | 24.84 | 6 | 2,85,556.33 | P2P-01, P2P-02, SOD-01, SOD-02 |
| U031 | 22.55 | 3 | 14,84,684.17 | VM-01 |

## AP-01 Exact duplicate payments

**Objective.** Each vendor invoice is paid once.

**Procedure.** Among paid invoices, group by vendor, invoice number (case and spaces ignored) and gross amount. Any group with more than one paid invoice is an exception.

- [AP-01-45da6c32](evidence/AP-01/AP-01-45da6c32.md) high, ₹3,64,889: Malwa Steel & Co: invoice TI000843 paid 2 times
- [AP-01-fc003d05](evidence/AP-01/AP-01-fc003d05.md) high, ₹2,26,904: Annapurna Transport & Co: invoice ATC-727 paid 2 times
- [AP-01-489afbc2](evidence/AP-01/AP-01-489afbc2.md) high, ₹1,96,726: New Facility Services Industries: invoice GST/00571 paid 2 times
- [AP-01-7a2f3605](evidence/AP-01/AP-01-7a2f3605.md) high, ₹1,50,000: Anil Deshmukh: invoice RENT/OCT-25 paid 2 times
- [AP-01-d54f97e5](evidence/AP-01/AP-01-d54f97e5.md) high, ₹1,39,650: Malwa Caterers: invoice CNT0005 paid 2 times
- [AP-01-183800d4](evidence/AP-01/AP-01-183800d4.md) high, ₹90,270: Avanti Facility Services: invoice HK-002 paid 2 times

## AP-02 Near-duplicate payments

**Objective.** An invoice re-keyed with a slightly different number, date or vendor record is not paid again.

**Procedure.** Compare paid invoices that go to the same vendor or the same bank account, with gross amounts within the tolerance and invoice dates within the window. Invoice numbers are normalised (financial-year tokens, 0/O and 1/I swaps, separators, leading zeros). A pair is an exception when the normalised numbers are equal, or similar with the same digit run, unless each invoice is backed by its own, different goods receipt.

- [AP-02-0a797b88](evidence/AP-02/AP-02-0a797b88.md) high, ₹2,15,232: Possible duplicate: SEC/2025-26/04 / SEC/2025/26/04
- [AP-02-055d3c6c](evidence/AP-02/AP-02-055d3c6c.md) high, ₹1,28,470: Possible duplicate: INV-0110 / INV-O110
- [AP-02-3e2e7cbf](evidence/AP-02/AP-02-3e2e7cbf.md) high, ₹48,734: Possible duplicate: AMC/AUG-25 / AMC/AUG/25
- [AP-02-cfc959c2](evidence/AP-02/AP-02-cfc959c2.md) high, ₹47,569: Possible duplicate: INV-0427 / INV/0427
- [AP-02-728169e7](evidence/AP-02/AP-02-728169e7.md) high, ₹43,828: Possible duplicate: SEL/156/25-26 / SEL/I56/25-26
- [AP-02-0bef7ab4](evidence/AP-02/AP-02-0bef7ab4.md) high, ₹26,838: Possible duplicate: VFS/306/25-26 / VFS/306/25/26

## AP-03 Three-way match breaks that were paid

**Objective.** Vendors are paid only for goods received, at the price agreed on the purchase order.

**Procedure.** For every paid invoice line that references a PO line: compare the cumulative quantity billed with the quantity received on goods receipts posted before the payment, and the invoice unit price with the PO price plus the price tolerance. A line with no receipt at all, excess quantity or excess price is an exception.

- [AP-03-cf43d3e0](evidence/AP-03/AP-03-cf43d3e0.md) high, ₹4,51,818: Invoice 5100003590: 1 match break(s)
- [AP-03-a7e717da](evidence/AP-03/AP-03-a7e717da.md) high, ₹3,76,270: Invoice 5100003589: 1 match break(s)
- [AP-03-6437cf62](evidence/AP-03/AP-03-6437cf62.md) high, ₹1,30,542: Invoice 5100003588: 1 match break(s)
- [AP-03-93fa7e2c](evidence/AP-03/AP-03-93fa7e2c.md) high, ₹1,22,683: Invoice 5100003592: 1 match break(s)
- [AP-03-ee6e9c78](evidence/AP-03/AP-03-ee6e9c78.md) medium, ₹95,110: Invoice 5100003593: 1 match break(s)
- [AP-03-43a4651a](evidence/AP-03/AP-03-43a4651a.md) medium, ₹84,505: Invoice 5100003591: 1 match break(s)
- [AP-03-fa8cd9b5](evidence/AP-03/AP-03-fa8cd9b5.md) medium, ₹3,463: Invoice 5100003595: 1 match break(s)
- [AP-03-6b0bea8d](evidence/AP-03/AP-03-6b0bea8d.md) medium, ₹2,286: Invoice 5100003596: 1 match break(s)
- [AP-03-5ca5c43d](evidence/AP-03/AP-03-5ca5c43d.md) medium, ₹3,032: Invoice 5100003594: 1 match break(s)

## P2P-01 Split purchase orders

**Objective.** Purchases are approved at the level their full value requires.

**Procedure.** For each buyer and vendor, cluster POs whose consecutive creation dates are within the window. For every approval limit, a cluster of two or more POs that are each below the limit and at least the minimum share of it, but add up to more than the limit, is an exception.

- [P2P-01-552dcc06](evidence/P2P-01/P2P-01-552dcc06.md) high, ₹1,94,138: 3 POs to V10253 totalling ₹2,94,138 (limit ₹1,00,000)
- [P2P-01-a5f980a8](evidence/P2P-01/P2P-01-a5f980a8.md) medium, ₹13,01,822: 4 POs to V10260 totalling ₹18,01,822 (limit ₹5,00,000)
- [P2P-01-fee81b82](evidence/P2P-01/P2P-01-fee81b82.md) high, ₹95,563: 2 POs to V10154 totalling ₹1,95,563 (limit ₹1,00,000)
- [P2P-01-387ceac1](evidence/P2P-01/P2P-01-387ceac1.md) medium, ₹5,76,865: 3 POs to V10320 totalling ₹10,76,865 (limit ₹5,00,000)
- [P2P-01-ff9e149d](evidence/P2P-01/P2P-01-ff9e149d.md) medium, ₹3,89,835: 3 POs to V10250 totalling ₹8,89,835 (limit ₹5,00,000)
- [P2P-01-94f17e31](evidence/P2P-01/P2P-01-94f17e31.md) medium, ₹3,32,881: 2 POs to V10226 totalling ₹8,32,881 (limit ₹5,00,000)
- [P2P-01-a20cc1c8](evidence/P2P-01/P2P-01-a20cc1c8.md) medium, ₹2,37,467: 2 POs to V10083 totalling ₹7,37,467 (limit ₹5,00,000)
- [P2P-01-748fcf00](evidence/P2P-01/P2P-01-748fcf00.md) medium, ₹2,33,666: 2 POs to V10318 totalling ₹7,33,666 (limit ₹5,00,000)
- [P2P-01-0bce5016](evidence/P2P-01/P2P-01-0bce5016.md) medium, ₹1,38,609: 3 POs to V10226 totalling ₹2,38,609 (limit ₹1,00,000)
- [P2P-01-1ffa0829](evidence/P2P-01/P2P-01-1ffa0829.md) medium, ₹1,29,036: 3 POs to V10196 totalling ₹2,29,036 (limit ₹1,00,000)
- [P2P-01-40830f05](evidence/P2P-01/P2P-01-40830f05.md) medium, ₹1,12,874: 2 POs to V10154 totalling ₹6,12,874 (limit ₹5,00,000)
- [P2P-01-f291a0cf](evidence/P2P-01/P2P-01-f291a0cf.md) medium, ₹1,07,420: 2 POs to V10042 totalling ₹6,07,420 (limit ₹5,00,000)
- [P2P-01-589767d9](evidence/P2P-01/P2P-01-589767d9.md) medium, ₹1,00,342: 3 POs to V10226 totalling ₹2,00,342 (limit ₹1,00,000)
- [P2P-01-500ef26b](evidence/P2P-01/P2P-01-500ef26b.md) medium, ₹80,176: 3 POs to V10286 totalling ₹1,80,176 (limit ₹1,00,000)
- [P2P-01-85eb7017](evidence/P2P-01/P2P-01-85eb7017.md) medium, ₹68,827: 2 POs to V10226 totalling ₹1,68,827 (limit ₹1,00,000)
- [P2P-01-ec41b596](evidence/P2P-01/P2P-01-ec41b596.md) medium, ₹65,504: 2 POs to V10154 totalling ₹1,65,504 (limit ₹1,00,000)
- [P2P-01-6d626191](evidence/P2P-01/P2P-01-6d626191.md) medium, ₹63,930: 2 POs to V10247 totalling ₹1,63,930 (limit ₹1,00,000)
- [P2P-01-396d1215](evidence/P2P-01/P2P-01-396d1215.md) medium, ₹62,074: 2 POs to V10226 totalling ₹1,62,074 (limit ₹1,00,000)
- [P2P-01-d34bf19f](evidence/P2P-01/P2P-01-d34bf19f.md) medium, ₹57,897: 2 POs to V10270 totalling ₹1,57,897 (limit ₹1,00,000)
- [P2P-01-ba1f332c](evidence/P2P-01/P2P-01-ba1f332c.md) medium, ₹53,675: 2 POs to V10042 totalling ₹1,53,675 (limit ₹1,00,000)
- [P2P-01-e844510c](evidence/P2P-01/P2P-01-e844510c.md) medium, ₹53,070: 2 POs to V10226 totalling ₹1,53,070 (limit ₹1,00,000)
- [P2P-01-866a2663](evidence/P2P-01/P2P-01-866a2663.md) medium, ₹49,269: 2 POs to V10062 totalling ₹1,49,269 (limit ₹1,00,000)
- [P2P-01-64206b7c](evidence/P2P-01/P2P-01-64206b7c.md) medium, ₹48,339: 2 POs to V10248 totalling ₹1,48,339 (limit ₹1,00,000)
- [P2P-01-cf2ef2cf](evidence/P2P-01/P2P-01-cf2ef2cf.md) medium, ₹45,312: 2 POs to V10147 totalling ₹1,45,312 (limit ₹1,00,000)
- [P2P-01-daa44b97](evidence/P2P-01/P2P-01-daa44b97.md) medium, ₹42,151: 2 POs to V10002 totalling ₹1,42,151 (limit ₹1,00,000)
- [P2P-01-46d00e35](evidence/P2P-01/P2P-01-46d00e35.md) medium, ₹40,372: 2 POs to V10004 totalling ₹1,40,372 (limit ₹1,00,000)
- [P2P-01-6c3f895d](evidence/P2P-01/P2P-01-6c3f895d.md) medium, ₹35,413: 2 POs to V10109 totalling ₹1,35,413 (limit ₹1,00,000)
- [P2P-01-fd74f1f7](evidence/P2P-01/P2P-01-fd74f1f7.md) medium, ₹30,336: 2 POs to V10218 totalling ₹1,30,336 (limit ₹1,00,000)
- [P2P-01-ac7dbf46](evidence/P2P-01/P2P-01-ac7dbf46.md) medium, ₹27,747: 2 POs to V10262 totalling ₹1,27,747 (limit ₹1,00,000)
- [P2P-01-43e8d6f6](evidence/P2P-01/P2P-01-43e8d6f6.md) medium, ₹17,934: 2 POs to V10214 totalling ₹1,17,934 (limit ₹1,00,000)
- [P2P-01-83062544](evidence/P2P-01/P2P-01-83062544.md) medium, ₹14,241: 2 POs to V10154 totalling ₹1,14,241 (limit ₹1,00,000)
- [P2P-01-90ce6199](evidence/P2P-01/P2P-01-90ce6199.md) medium, ₹12,552: 2 POs to V10226 totalling ₹1,12,552 (limit ₹1,00,000)

## P2P-02 PO approved beyond delegated authority

**Objective.** Every PO is approved by someone whose delegated limit covers its value.

**Procedure.** Join each PO's approver to the delegation-of-authority table and their roles on the approval date. A PO whose value exceeds the approver's limit, or whose approver held no PO approval permission, is an exception.

- [P2P-02-eb9f8b53](evidence/P2P-02/P2P-02-eb9f8b53.md) high, ₹2,78,717: PO 4500003235 (₹3,78,717) approved by U011
- [P2P-02-2af6a321](evidence/P2P-02/P2P-02-2af6a321.md) high, ₹2,78,033: PO 4500003233 (₹3,78,033) approved by U010
- [P2P-02-e61296b4](evidence/P2P-02/P2P-02-e61296b4.md) high, ₹1,47,323: PO 4500003234 (₹2,47,323) approved by U010
- [P2P-02-e1549094](evidence/P2P-02/P2P-02-e1549094.md) high, ₹94,012: PO 4500003238 (₹94,012) approved by U007
- [P2P-02-f808bb3a](evidence/P2P-02/P2P-02-f808bb3a.md) high, ₹67,741: PO 4500003239 (₹67,741) approved by U003
- [P2P-02-edcfadb3](evidence/P2P-02/P2P-02-edcfadb3.md) high, ₹21,496: PO 4500003236 (₹5,21,496) approved by U013
- [P2P-02-b5ed693e](evidence/P2P-02/P2P-02-b5ed693e.md) high, ₹14,474: PO 4500003237 (₹5,14,474) approved by U013

## VM-01 Vendor bank account changed shortly before payment

**Objective.** Changes to vendor bank details are genuine, authorised and independently verified before money goes out.

**Procedure.** For each bank-account change, find payments to that vendor within the window that went to the new account. High severity when the change was reversed within the revert window; medium when the change carries no change-request reference. Changes that return a vendor to an account it used before are not counted as new changes.

- [VM-01-db9dfdcf](evidence/VM-01/VM-01-db9dfdcf.md) high, ₹8,93,693: Kshipra Chemicals & Co: paid to a new bank account 1 day(s) after it was changed
- [VM-01-ea37e6b4](evidence/VM-01/VM-01-ea37e6b4.md) high, ₹6,18,312: Jai Alloys LLP: paid to a new bank account 6 day(s) after it was changed
- [VM-01-f1ad0373](evidence/VM-01/VM-01-f1ad0373.md) high, ₹5,85,300: Vindhya Bearings Ltd: paid to a new bank account 2 day(s) after it was changed
- [VM-01-d0cc6566](evidence/VM-01/VM-01-d0cc6566.md) high, ₹5,15,818: Narmada Polymers Ltd: paid to a new bank account 9 day(s) after it was changed
- [VM-01-88de9352](evidence/VM-01/VM-01-88de9352.md) medium, ₹7,13,118: Malwa Roadlines Ltd: paid to a new bank account 8 day(s) after it was changed
- [VM-01-0d94ea6b](evidence/VM-01/VM-01-0d94ea6b.md) medium, ₹5,97,265: Jai Coatings LLP: paid to a new bank account 4 day(s) after it was changed
- [VM-01-d6619a75](evidence/VM-01/VM-01-d6619a75.md) medium, ₹70,417: New Hardware Pvt Ltd: paid to a new bank account 7 day(s) after it was changed
- [VM-01-6b8a3c4d](evidence/VM-01/VM-01-6b8a3c4d.md) medium, ₹5,691: Om Tools Pvt Ltd: paid to a new bank account 4 day(s) after it was changed

## VM-02 Ghost and duplicate vendor indicators

**Objective.** Every vendor is a real, independent business, set up once.

**Procedure.** Score each paid vendor on indicators: bank account (current or any held earlier, from the change log) or address matching an employee, bank account or PAN shared with an older vendor record, GSTIN check-character, PAN or state mismatch, large spend with no GSTIN, first payment within days of creation, and spend mostly without POs. Vendors at or above the score threshold are exceptions; when two records share details only the newer one is scored for it.

- [VM-02-3051754b](evidence/VM-02/VM-02-3051754b.md) high, ₹5,12,011: New Solutions: ghost or duplicate vendor indicators (score 5.00)
- [VM-02-41e18b6c](evidence/VM-02/VM-02-41e18b6c.md) high, ₹3,36,937: Bharat Infra Services: ghost or duplicate vendor indicators (score 4.50)
- [VM-02-661c2728](evidence/VM-02/VM-02-661c2728.md) high, ₹2,98,967: Satpura Technical Services: ghost or duplicate vendor indicators (score 5.00)
- [VM-02-f654d3e3](evidence/VM-02/VM-02-f654d3e3.md) high, ₹2,80,675: Unique Infra Services: ghost or duplicate vendor indicators (score 3.00)
- [VM-02-b722a915](evidence/VM-02/VM-02-b722a915.md) high, ₹2,56,523: Rewa Infra Services: ghost or duplicate vendor indicators (score 3.00)
- [VM-02-ce341578](evidence/VM-02/VM-02-ce341578.md) high, ₹1,63,319: Sahyadri Solutions: ghost or duplicate vendor indicators (score 4.50)
- [VM-02-a6fa8cd2](evidence/VM-02/VM-02-a6fa8cd2.md) high, ₹47,569: National Steel LLP (Unit 2): ghost or duplicate vendor indicators (score 4.00)
- [VM-02-1b4ccb0b](evidence/VM-02/VM-02-1b4ccb0b.md) high, ₹26,838: Vindhya Facility Services Industries (Unit 2): ghost or duplicate vendor indicators (score 4.00)

## SOD-01 Conflicting access assigned

**Objective.** No user holds two permissions that together let them complete a sensitive process alone, unless a documented mitigating control covers the period.

**Procedure.** Expand each user's role assignments to permissions with their validity dates. For every rule in the SoD rule set, find the days in the audit period when the user held both permissions. Days covered by a mitigation for that user and rule are removed. Any remaining overlap is an exception.

- [SOD-01-0b749a8c](evidence/SOD-01/SOD-01-0b749a8c.md) high, ₹0: APATEL holds 1 conflicting permission pair(s)
- [SOD-01-1a8f9607](evidence/SOD-01/SOD-01-1a8f9607.md) high, ₹0: ASONI holds 1 conflicting permission pair(s)
- [SOD-01-2589f489](evidence/SOD-01/SOD-01-2589f489.md) high, ₹0: IAGRAWAL holds 1 conflicting permission pair(s)
- [SOD-01-5eddccaf](evidence/SOD-01/SOD-01-5eddccaf.md) high, ₹0: MMEHTA holds 1 conflicting permission pair(s)
- [SOD-01-8d9cd429](evidence/SOD-01/SOD-01-8d9cd429.md) high, ₹0: AAGRAWAL holds 1 conflicting permission pair(s)
- [SOD-01-90925a3a](evidence/SOD-01/SOD-01-90925a3a.md) high, ₹0: SBHATT holds 1 conflicting permission pair(s)
- [SOD-01-aecdf2bc](evidence/SOD-01/SOD-01-aecdf2bc.md) high, ₹0: SAGRAWAL holds 2 conflicting permission pair(s)
- [SOD-01-c6dae09d](evidence/SOD-01/SOD-01-c6dae09d.md) high, ₹0: NKHAN holds 2 conflicting permission pair(s)
- [SOD-01-cb7cac9c](evidence/SOD-01/SOD-01-cb7cac9c.md) high, ₹0: ASONI holds 1 conflicting permission pair(s)
- [SOD-01-581750a7](evidence/SOD-01/SOD-01-581750a7.md) medium, ₹0: LSONI holds 1 conflicting permission pair(s)
- [SOD-01-ce74ebe5](evidence/SOD-01/SOD-01-ce74ebe5.md) medium, ₹0: RDESHMUKH holds 1 conflicting permission pair(s)

## SOD-02 Conflicting duties exercised

**Objective.** The same person does not perform two conflicting steps on the same transaction.

**Procedure.** Join the user on each step of a document chain: PO creator and approver, PO creator and goods-receipt poster, goods-receipt and invoice poster, invoice poster and payment releaser, vendor creator or recent vendor changer and payment releaser, journal poster and approver. Steps inside a mitigation window are excluded.

- [SOD-02-0369cdf6](evidence/SOD-02/SOD-02-0369cdf6.md) high, ₹3,80,247: U032 changed vendor V10115 then released its payment
- [SOD-02-bbe48eb4](evidence/SOD-02/SOD-02-bbe48eb4.md) high, ₹3,68,145: U030 changed vendor V10153 then released its payment
- [SOD-02-04b95b18](evidence/SOD-02/SOD-02-04b95b18.md) high, ₹1,60,695: U027 paid invoice they posted (5100003632)
- [SOD-02-fb2a6b4a](evidence/SOD-02/SOD-02-fb2a6b4a.md) high, ₹82,622: U025 paid invoice they posted (5100003631)
- [SOD-02-e1549094](evidence/SOD-02/SOD-02-e1549094.md) high, ₹94,012: U007 approved own PO 4500003238
- [SOD-02-f808bb3a](evidence/SOD-02/SOD-02-f808bb3a.md) high, ₹67,741: U003 approved own PO 4500003239

## AC-03 Activity by leavers' accounts

**Objective.** Access is removed when an employee leaves, and no one uses a leaver's account.

**Procedure.** Join users to the HR master. Any access-log event (log-in or transaction) dated after the employee's termination date is an exception.

- [AC-03-48e97022](evidence/AC-03/AC-03-48e97022.md) high, ₹0: Leaver U024 active 11 day(s) after leaving
- [AC-03-4a719aaa](evidence/AC-03/AC-03-4a719aaa.md) high, ₹0: Leaver U035 active 34 day(s) after leaving
- [AC-03-80f16110](evidence/AC-03/AC-03-80f16110.md) high, ₹0: Leaver U001 active 1 day(s) after leaving

## GL-01 Round-sum manual journals

**Objective.** Manual journals reflect real, supported amounts.

**Procedure.** Manual journals at or above the minimum amount whose total is an exact multiple of the rounding unit. Entries recurring with the same accounts and amount in at least the minimum number of months are standard entries and are excluded. High severity for suspense or miscellaneous accounts, or the last three days of a quarter.

- [GL-01-ae68c12b](evidence/GL-01/GL-01-ae68c12b.md) high, ₹25,00,000: Round-sum journal JE0002371 for ₹25,00,000
- [GL-01-d3c677db](evidence/GL-01/GL-01-d3c677db.md) high, ₹10,00,000: Round-sum journal JE0002370 for ₹10,00,000
- [GL-01-c3dea218](evidence/GL-01/GL-01-c3dea218.md) high, ₹7,00,000: Round-sum journal JE0002372 for ₹7,00,000
- [GL-01-7d749547](evidence/GL-01/GL-01-7d749547.md) high, ₹2,50,000: Round-sum journal JE0002373 for ₹2,50,000
- [GL-01-7f3c3989](evidence/GL-01/GL-01-7f3c3989.md) high, ₹1,70,000: Round-sum journal JE0002374 for ₹1,70,000
- [GL-01-294ad8d0](evidence/GL-01/GL-01-294ad8d0.md) medium, ₹5,00,000: Round-sum journal JE0002337 for ₹5,00,000
- [GL-01-82fbd88b](evidence/GL-01/GL-01-82fbd88b.md) medium, ₹5,00,000: Round-sum journal JE0002343 for ₹5,00,000
- [GL-01-9b38930f](evidence/GL-01/GL-01-9b38930f.md) medium, ₹3,00,000: Round-sum journal JE0002344 for ₹3,00,000
- [GL-01-f26a54c0](evidence/GL-01/GL-01-f26a54c0.md) medium, ₹2,50,000: Round-sum journal JE0002338 for ₹2,50,000
- [GL-01-8c41cab1](evidence/GL-01/GL-01-8c41cab1.md) medium, ₹1,50,000: Round-sum journal JE0002342 for ₹1,50,000
- [GL-01-fb672d7d](evidence/GL-01/GL-01-fb672d7d.md) medium, ₹1,50,000: Round-sum journal JE0002339 for ₹1,50,000
- [GL-01-ae73275a](evidence/GL-01/GL-01-ae73275a.md) medium, ₹1,00,000: Round-sum journal JE0002340 for ₹1,00,000
- [GL-01-3baf19c8](evidence/GL-01/GL-01-3baf19c8.md) medium, ₹1,00,000: Round-sum journal JE0002341 for ₹1,00,000

## GL-02 Manual journals at unusual times

**Objective.** Manual journals are posted during normal working time or, at month-end close, with independent approval.

**Procedure.** Manual journals posted on a weekend day, a company holiday, or outside business hours. Weekend or holiday entries inside the month-end close window, within business hours and approved by a different user, are expected close activity and are excluded.

- [GL-02-3c5be751](evidence/GL-02/GL-02-3c5be751.md) high, ₹94,170: Journal JE0002380 posted Wed 17 Sep 23:03
- [GL-02-be17c502](evidence/GL-02/GL-02-be17c502.md) high, ₹74,941: Journal JE0002376 posted Sun 13 Jul 01:30
- [GL-02-64f936c1](evidence/GL-02/GL-02-64f936c1.md) high, ₹72,082: Journal JE0002378 posted Wed 05 Nov 14:41
- [GL-02-de4ac4d6](evidence/GL-02/GL-02-de4ac4d6.md) high, ₹48,415: Journal JE0002381 posted Thu 17 Jul 21:44
- [GL-02-84f72611](evidence/GL-02/GL-02-84f72611.md) high, ₹45,748: Journal JE0002379 posted Mon 20 Oct 14:48
- [GL-02-25ee44b2](evidence/GL-02/GL-02-25ee44b2.md) high, ₹35,531: Journal JE0002377 posted Sun 08 Jun 02:33

## GL-03 Benford first-digit conformity

**Objective.** Amounts entered by each person follow the distribution of naturally occurring financial data.

**Procedure.** For each person's manual journals and each AP clerk's posted invoices, with at least the minimum count: first-digit distribution against Benford, excess MAD (MAD minus the MAD expected from sample size) and a chi-square test. A population above the excess-MAD threshold with a p-value below the cut-off is an exception.

- [GL-03-3f409c65](evidence/GL-03/GL-03-3f409c65.md) medium, ₹0: Amounts manual journals posted by U040 deviate from Benford's law
- [GL-03-6d5bc652](evidence/GL-03/GL-03-6d5bc652.md) medium, ₹0: Amounts manual journals posted by U037 deviate from Benford's law

## Thresholds used

```json
{
  "dup_amount_tolerance": 0.005,
  "dup_date_window_days": 15,
  "dup_min_similarity": 0.7,
  "price_tolerance": 0.02,
  "qty_tolerance": 0.0,
  "split_window_days": 7,
  "split_min_ratio": 0.5,
  "vendor_change_window_days": 30,
  "bank_change_window_days": 14,
  "bank_revert_days": 90,
  "ghost_score_threshold": 2.0,
  "unregistered_spend_limit": 2000000.0,
  "new_vendor_fast_payment_days": 14,
  "round_min_amount": 100000.0,
  "round_unit": 10000.0,
  "recurring_min_months": 3,
  "business_start_hour": 7,
  "business_end_hour": 21,
  "weekend_days": [
    6
  ],
  "close_days_before_month_end": 2,
  "close_days_after_month_start": 4,
  "benford_min_n": 150,
  "benford_excess_mad": 0.006,
  "benford_max_p": 0.001
}
```
