"""The ERP data model: table schemas, loading, validation and fingerprints.

Every table is a CSV file in one directory. ``docs/DATA_MODEL.md`` maps each table to the SAP
tables it stands in for, so a real extract can be reshaped into this layout.
"""

from __future__ import annotations

import hashlib
import io
from dataclasses import dataclass, field
from pathlib import Path

import pandas as pd

# column -> type. Types: str, float, int, datetime, date, bool.
SCHEMAS: dict[str, dict[str, str]] = {
    "employees": {
        "emp_id": "str",
        "name": "str",
        "department": "str",
        "pan": "str",
        "bank_account": "str",
        "ifsc": "str",
        "address": "str",
        "join_date": "date",
        "term_date": "date",
    },
    "users": {
        "user_id": "str",
        "emp_id": "str",
        "username": "str",
        "created_at": "datetime",
        "disabled_at": "datetime",
    },
    "roles": {"role_id": "str", "description": "str"},
    "role_permissions": {"role_id": "str", "permission": "str"},
    "user_roles": {"user_id": "str", "role_id": "str", "valid_from": "date", "valid_to": "date"},
    "mitigations": {
        "mitigation_id": "str",
        "user_id": "str",
        "rule_id": "str",
        "valid_from": "date",
        "valid_to": "date",
        "owner": "str",
        "description": "str",
    },
    "approval_limits": {"user_id": "str", "doc_type": "str", "limit_inr": "float"},
    "holidays": {"date": "date", "name": "str"},
    "gl_accounts": {"account": "str", "name": "str", "type": "str", "is_suspense": "bool"},
    "vendors": {
        "vendor_id": "str",
        "name": "str",
        "gstin": "str",
        "pan": "str",
        "state_code": "str",
        "address": "str",
        "bank_account": "str",
        "ifsc": "str",
        "payment_terms": "int",
        "created_by": "str",
        "created_at": "datetime",
    },
    "vendor_changes": {
        "change_id": "str",
        "vendor_id": "str",
        "field": "str",
        "old_value": "str",
        "new_value": "str",
        "changed_by": "str",
        "changed_at": "datetime",
        "request_ref": "str",
    },
    "purchase_orders": {
        "po_id": "str",
        "vendor_id": "str",
        "plant": "str",
        "material_group": "str",
        "created_by": "str",
        "created_at": "datetime",
        "approved_by": "str",
        "approved_at": "datetime",
        "total_amount": "float",
    },
    "po_lines": {
        "po_id": "str",
        "line_no": "int",
        "material": "str",
        "qty": "float",
        "unit_price": "float",
        "amount": "float",
    },
    "goods_receipts": {
        "grn_id": "str",
        "po_id": "str",
        "line_no": "int",
        "qty_received": "float",
        "posted_by": "str",
        "posted_at": "datetime",
    },
    "invoices": {
        "invoice_id": "str",
        "vendor_id": "str",
        "vendor_invoice_no": "str",
        "invoice_date": "date",
        "po_id": "str",
        "net_amount": "float",
        "gst_amount": "float",
        "gross_amount": "float",
        "posted_by": "str",
        "posted_at": "datetime",
        "due_date": "date",
    },
    "invoice_lines": {
        "invoice_id": "str",
        "line_no": "int",
        "po_line_no": "int",
        "grn_id": "str",
        "description": "str",
        "qty": "float",
        "unit_price": "float",
        "amount": "float",
    },
    "payments": {
        "payment_id": "str",
        "invoice_id": "str",
        "vendor_id": "str",
        "amount": "float",
        "bank_account": "str",
        "ifsc": "str",
        "paid_at": "datetime",
        "released_by": "str",
    },
    "journal_entries": {
        "je_id": "str",
        "line_no": "int",
        "account": "str",
        "debit": "float",
        "credit": "float",
        "source": "str",
        "description": "str",
        "posted_by": "str",
        "posted_at": "datetime",
        "approved_by": "str",
        "approved_at": "datetime",
    },
    "access_log": {"event_id": "str", "user_id": "str", "ts": "datetime", "event": "str", "detail": "str"},
}

KEY_COLUMNS: dict[str, str] = {
    "employees": "emp_id",
    "users": "user_id",
    "vendors": "vendor_id",
    "vendor_changes": "change_id",
    "purchase_orders": "po_id",
    "goods_receipts": "grn_id",
    "invoices": "invoice_id",
    "payments": "payment_id",
    "journal_entries": "je_id",
    "access_log": "event_id",
}


class SchemaError(ValueError):
    """Raised when an input table is missing or does not have the expected columns."""


@dataclass
class Dataset:
    tables: dict[str, pd.DataFrame]
    fingerprints: dict[str, str] = field(default_factory=dict)

    def __getitem__(self, name: str) -> pd.DataFrame:
        return self.tables[name]

    @property
    def fingerprint(self) -> str:
        joined = "".join(f"{k}:{v}" for k, v in sorted(self.fingerprints.items()))
        return hashlib.sha256(joined.encode()).hexdigest()


def _coerce(df: pd.DataFrame, schema: dict[str, str], name: str) -> pd.DataFrame:
    missing = [c for c in schema if c not in df.columns]
    if missing:
        raise SchemaError(f"table {name!r} is missing columns: {', '.join(missing)}")
    out = df[list(schema)].copy()
    for col, kind in schema.items():
        s = out[col]
        if kind == "str":
            out[col] = s.astype("object").where(s.notna() & (s.astype(str) != ""), None)
        elif kind == "float":
            out[col] = pd.to_numeric(s, errors="raise").astype(float)
        elif kind == "int":
            out[col] = pd.to_numeric(s, errors="raise").astype("Int64")
        elif kind == "datetime":
            out[col] = pd.to_datetime(s, errors="raise")
        elif kind == "date":
            out[col] = pd.to_datetime(s, errors="raise").dt.normalize()
        elif kind == "bool":
            out[col] = s.astype(str).str.lower().isin(["true", "1", "yes"])
    return out


def to_csv_bytes(df: pd.DataFrame, schema: dict[str, str]) -> bytes:
    out = df[list(schema)].copy()
    for col, kind in schema.items():
        if kind == "datetime":
            out[col] = pd.to_datetime(out[col]).dt.strftime("%Y-%m-%d %H:%M:%S")
        elif kind == "date":
            out[col] = pd.to_datetime(out[col]).dt.strftime("%Y-%m-%d")
        elif kind == "float":
            out[col] = out[col].map(lambda v: "" if pd.isna(v) else f"{v:.2f}")
    buf = io.StringIO()
    out.to_csv(buf, index=False, lineterminator="\n")
    return buf.getvalue().encode()


def from_frames(frames: dict[str, pd.DataFrame]) -> Dataset:
    """Validate in-memory tables through the same CSV round trip used for files."""
    tables, prints = {}, {}
    for name, schema in SCHEMAS.items():
        if name not in frames:
            raise SchemaError(f"table {name!r} is missing")
        missing = [c for c in schema if c not in frames[name].columns]
        if missing:
            raise SchemaError(f"table {name!r} is missing columns: {', '.join(missing)}")
        raw = to_csv_bytes(frames[name], schema)
        df = pd.read_csv(io.BytesIO(raw), dtype=str, keep_default_na=False)
        tables[name] = _coerce(df, schema, name)
        prints[name] = content_hash(tables[name], schema)
    return Dataset(tables, prints)


def content_hash(df: pd.DataFrame, schema: dict[str, str]) -> str:
    """SHA-256 of the table in canonical CSV form, so the same data gives the same hash however the file was formatted."""
    return hashlib.sha256(to_csv_bytes(df, schema)).hexdigest()


def load_dataset(path: str | Path) -> Dataset:
    path = Path(path)
    tables, prints = {}, {}
    for name, schema in SCHEMAS.items():
        file = path / f"{name}.csv"
        if not file.exists():
            raise SchemaError(f"missing table file {file}")
        df = pd.read_csv(file, dtype=str, keep_default_na=False)
        tables[name] = _coerce(df, schema, name)
        prints[name] = content_hash(tables[name], schema)
    return Dataset(tables, prints)


def save_dataset(ds: Dataset, path: str | Path) -> None:
    path = Path(path)
    path.mkdir(parents=True, exist_ok=True)
    for name, schema in SCHEMAS.items():
        (path / f"{name}.csv").write_bytes(to_csv_bytes(ds.tables[name], schema))
