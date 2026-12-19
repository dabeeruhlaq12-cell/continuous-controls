# Data model and mapping to an ERP extract

`continuous-controls` reads one directory of CSV files, one per table. `ccm run` validates every table
against the schema in `src/ccm/data.py` before any test runs: a missing table or column stops the run
with the table and column named. Dates are `YYYY-MM-DD`, timestamps `YYYY-MM-DD HH:MM:SS` in local
time, amounts in rupees with two decimals. Empty cells are nulls.

Every table is fingerprinted with SHA-256 over a canonical CSV form, and each evidence pack records the
fingerprints of the tables it cites, so a reviewer can confirm a finding came from a given extract.

## Tables

| Table | One row per | Key columns | Used by |
|---|---|---|---|
| `employees` | employee (HR master) | `emp_id`, `bank_account`, `address`, `term_date` | VM-02, AC-03 |
| `users` | ERP user account | `user_id`, `emp_id`, `disabled_at` | SOD-01, AC-03 |
| `roles`, `role_permissions` | role, and each business permission it grants | `role_id`, `permission` | SOD-01, P2P-02 |
| `user_roles` | role assignment with validity dates | `user_id`, `role_id`, `valid_from`, `valid_to` | SOD-01, P2P-02 |
| `mitigations` | approved mitigation of an SoD conflict for a period | `user_id`, `rule_id`, `valid_from`, `valid_to` | SOD-01, SOD-02 |
| `approval_limits` | delegation of authority | `user_id`, `doc_type`, `limit_inr` | P2P-01, P2P-02 |
| `holidays` | company holiday | `date` | GL-02 |
| `gl_accounts` | GL account | `account`, `is_suspense` | GL-01 |
| `vendors` | vendor, as at the extract date | `vendor_id`, `gstin`, `pan`, `bank_account`, `address`, `created_at` | VM-01, VM-02 |
| `vendor_changes` | changed field on a vendor | `vendor_id`, `field`, `old_value`, `new_value`, `changed_by`, `changed_at`, `request_ref` | VM-01, VM-02, SOD-02 |
| `purchase_orders`, `po_lines` | PO header and line | `po_id`, `created_by`, `approved_by`, `total_amount` | P2P-01, P2P-02, AP-03, SOD-02 |
| `goods_receipts` | goods receipt against a PO line | `po_id`, `line_no`, `qty_received`, `posted_at` | AP-03, SOD-02 |
| `invoices`, `invoice_lines` | vendor invoice and line (with PO line and goods receipt references when PO-based) | `vendor_invoice_no`, `gross_amount`, `po_line_no`, `grn_id` | AP-01, AP-02, AP-03 |
| `payments` | payment of an invoice | `invoice_id`, `bank_account`, `paid_at`, `released_by` | AP-01/02/03, VM-01, SOD-02 |
| `journal_entries` | journal line | `je_id`, `account`, `debit`, `credit`, `source`, `posted_by`, `posted_at`, `approved_by` | GL-01/02/03, SOD-02 |
| `access_log` | log-in, log-out or transaction event | `user_id`, `ts`, `event`, `detail` | AC-03, GL-02 evidence |

`source` on journals is `MANUAL` for hand-keyed entries and anything else (for example `AUTO`) for
interface and batch postings; the GL tests look only at manual entries.

Permissions are business-level names (`PO_CREATE`, `PAYMENT_RELEASE`, `VENDOR_CHANGE`, ...), not
transaction codes. Translating an ERP's authorisations into them is the same work as building an SoD
ruleset, and the rules themselves live in `src/ccm/policy.py`.

## Mapping from SAP ECC / S/4HANA

| Table here | SAP source (typical) | Notes |
|---|---|---|
| `employees` | PA0001, PA0002, PA0006 (address), PA0009 (bank details), PA0000 (actions, for leaving date) | Salary bank account is what VM-02 compares vendors against. |
| `users` | USR02 (lock flag, validity), PA0105 subtype 0001 (user to personnel number) | `disabled_at`: lock date or end of validity. |
| `roles`, `role_permissions` | AGR_DEFINE, AGR_1251 / AGR_TCODES, mapped to business permissions | The mapping is the client's SoD ruleset. |
| `user_roles` | AGR_USERS (FROM_DAT, TO_DAT) | |
| `mitigations` | SAP GRC Access Control mitigating-control assignments | |
| `approval_limits` | PO release strategy (T16FS, T16FC, T16FV) or the workflow's limit table | Often kept outside SAP; any source with user and limit works. |
| `holidays` | Factory/holiday calendar (TFACS, THOL) | |
| `gl_accounts` | SKA1, SKAT, SKB1 | Flag suspense and clearing accounts. |
| `vendors` | LFA1 (name, address, STCD3 for GSTIN, J_1IPANNO for PAN), LFB1 (ZTERM), LFBK (bank) | |
| `vendor_changes` | CDHDR / CDPOS with OBJECTCLAS `KRED` | `request_ref` is whatever links a change to its approved request, if anything does. |
| `purchase_orders`, `po_lines` | EKKO, EKPO; approver from release documents (CDHDR on EKKO-FRGZU) or workflow logs | |
| `goods_receipts` | MSEG / MATDOC (movement type 101, net of reversals) or EKBE (VGABE 1) | |
| `invoices`, `invoice_lines` | RBKP / RSEG for logistics invoices (MIRO), BKPF / BSEG for FI invoices (FB60) | `vendor_invoice_no` is BKPF-XBLNR. |
| `payments` | REGUH / REGUP (payment runs), BSAK clearing, PAYR; releaser from the payment document BKPF-USNAM or the release workflow | `bank_account` is the account actually paid. |
| `journal_entries` | BKPF / BSEG, or ACDOCA on S/4HANA | `posted_at` from CPUDT and CPUTM (entry date and time, not posting date). Approver from parked-document workflow (VBKPF) if used. |
| `access_log` | Security audit log (SM20, RSAU_BUF_DATA), STAD | |

The same layout can be filled from Tally, Oracle, Dynamics or Zoho Books exports. Tally, common in
Indian SMEs, has no PO approval or role history, so P2P-02, SOD-01 and SOD-02 would have little to test
there.
