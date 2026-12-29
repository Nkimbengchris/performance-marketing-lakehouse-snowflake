"""Tests for src/generate_data.py — small scale, fast, no Snowflake needed."""

import csv

from src.generate_data import generate


def test_small_scale_counts(tmp_path):
    counts = generate(
        "small", seed=42, start=__import__("datetime").date(2026, 11, 16), out=tmp_path
    )
    assert counts["google_ads_daily.csv"] == 14 * 3 * 3 * 5
    assert counts["liveramp_identity.csv"] == 100
    # no negative spend, no clicks > impressions
    with open(tmp_path / "google_ads_daily.csv") as f:
        for row in csv.DictReader(f):
            assert float(row["spend_usd"]) >= 0
            assert int(row["clicks"]) <= int(row["impressions"])


def test_no_raw_email_in_identity(tmp_path):
    generate("small", seed=1, start=__import__("datetime").date(2026, 11, 16), out=tmp_path)
    text = (tmp_path / "liveramp_identity.csv").read_text()
    assert "@example.com" not in text
    assert "email_sha256" in text
