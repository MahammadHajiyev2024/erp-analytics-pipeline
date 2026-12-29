"""The gold facts' post-hooks must delete rows whose source row has left silver.

CI builds dbt with --full-refresh, so no orphan ever exists there and a hook that deletes nothing
goes unnoticed. These tests run each model's real hook text in an in-memory SQLite database.
"""

import re
import sqlite3
from pathlib import Path

import pytest

GOLD = Path(__file__).resolve().parents[1] / "dbt" / "models" / "gold"


def read_post_hook(model: str) -> str:
    """Return the model's post-hook as plain SQL, with this and ref() replaced by table names."""
    sql = (GOLD / f"{model}.sql").read_text(encoding="utf-8")
    match = re.search(r'post_hook="(.*?)"', sql, flags=re.DOTALL)
    assert match, f"{model} has no post_hook"
    hook = re.sub(r"\{\{\s*this\s*\}\}", model, match.group(1))
    return re.sub(r"\{\{\s*ref\('(\w+)'\)\s*\}\}", r"\1", hook)


@pytest.mark.parametrize(
    ("model", "silver", "gold_key", "silver_key"),
    [
        ("fact_sales", "stg_sales_invoice", "invoice_id", "sales_invoice_id"),
        ("fact_purchases", "stg_purchase_invoice", "invoice_id", "purchase_invoice_id"),
    ],
)
def test_invoice_fact_hook_deletes_missing_invoices_and_lines(
    model: str, silver: str, gold_key: str, silver_key: str
) -> None:
    db = sqlite3.connect(":memory:")
    db.execute(f"create table {model} ({gold_key} text, line_idx integer)")
    db.execute(f"create table {silver} ({silver_key} text, line_idx integer)")
    db.executemany(
        f"insert into {model} values (?, ?)", [("KEPT", 0), ("KEPT", 1), ("CANCELLED", 0)]
    )
    db.execute(f"insert into {silver} values ('KEPT', 0)")

    db.execute(read_post_hook(model))

    assert db.execute(f"select * from {model}").fetchall() == [("KEPT", 0)]


def test_stock_movements_hook_deletes_missing_entries() -> None:
    db = sqlite3.connect(":memory:")
    db.execute("create table fact_stock_movements (entry_id text)")
    db.execute("create table stg_stock_ledger_entry (entry_id text)")
    db.executemany("insert into fact_stock_movements values (?)", [("KEPT",), ("CANCELLED",)])
    db.execute("insert into stg_stock_ledger_entry values ('KEPT')")

    db.execute(read_post_hook("fact_stock_movements"))

    assert db.execute("select * from fact_stock_movements").fetchall() == [("KEPT",)]
