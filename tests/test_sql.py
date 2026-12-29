"""SQL hygiene: every file states its grain, Bronze files never clean, Gold defines metrics once."""

from pathlib import Path

SQL = Path(__file__).parent.parent / "sql"


def test_every_sql_file_states_grain():
    for p in sorted(SQL.glob("0*.sql")):
        text = p.read_text()
        assert "Grain" in text, f"{p.name} must state its grain in a comment"


def test_bronze_has_loaded_at():
    text = (SQL / "02_bronze.sql").read_text()
    assert "_LOADED_AT" in text


def test_gold_defines_cpa_once():
    text = (SQL / "04_gold.sql").read_text()
    assert "CPA_USD" in text
    assert "NULLIF" in text
