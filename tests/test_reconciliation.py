"""Run the relational parts of the Snowflake models on generated CSV inputs."""

from datetime import date
from decimal import Decimal
from pathlib import Path

import duckdb
import pytest

from src.generate_data import generate

SQL = Path(__file__).resolve().parents[1] / "sql"
FEEDS = ["google_ads_daily", "meta_ads_daily", "dv360_daily", "trade_desk_daily", "yahoo_dsp_daily"]


@pytest.fixture
def con(tmp_path):
    generate("small", seed=42, start=date(2026, 11, 16), out=tmp_path)
    with duckdb.connect() as db:
        db.execute("create schema bronze; create schema silver")
        for table in FEEDS:
            name = "the_trade_desk_daily" if table == "trade_desk_daily" else table
            db.execute(
                f"""create table bronze.{table} as select * replace
            (cast(spend_usd as decimal(12,2)) as spend_usd) from read_csv_auto(?)""",
                [str(tmp_path / (name + ".csv"))],
            )
        for file in ("03_silver.sql", "05_quality_checks.sql"):
            sql = (SQL / file).read_text()
            db.execute(sql[sql.index("CREATE OR REPLACE VIEW") :])
        yield db


def report(db):
    query = (SQL / "04_gold.sql").read_text().split("COPY GRANTS AS", 1)[1].split(";", 1)[0]
    db.execute("create or replace temp table report as " + query)


def test_gold_reconciles_by_day_and_platform(con):
    assert con.execute("select * from silver.quality_failures").fetchall() == []
    report(con)
    assert con.execute("select count(*) from report").fetchone() == (630,)
    assert con.execute("select count(*) from silver.campaign_daily").fetchone() == (3150,)

    def totals(table):
        return con.execute(f"""select date, platform, sum(spend_usd), sum(clicks), sum(impressions),
               sum(conversions) from {table} group by 1,2 order by 1,2""").fetchall()

    assert totals("report") == totals("silver.campaign_daily")


@pytest.mark.parametrize("feed", FEEDS)
def test_replay_is_visible_on_every_platform(con, feed):
    con.execute(f"insert into bronze.{feed} select * from bronze.{feed} limit 1")
    assert con.execute("select * from silver.quality_failures").fetchall() == [("repeated_ad", 1)]


@pytest.mark.parametrize(
    ("fault", "expected"),
    [
        ("delete from bronze.meta_ads_daily where date = '2026-11-16'", "incomplete_day"),
        ("update bronze.dv360_daily set clicks=impressions+1", "invalid_metric"),
        ("update bronze.trade_desk_daily set spend_usd=null", "invalid_metric"),
        ("update bronze.yahoo_dsp_daily set ad_id=' '", "missing_key"),
        (
            "update bronze.google_ads_daily set campaign_name='x' where ad_id like '%AD00'",
            "inconsistent_name",
        ),
    ],
)
def test_reject_bad_inputs(con, fault, expected):
    con.execute(fault)
    assert expected in {
        r[0] for r in con.execute("select * from silver.quality_failures").fetchall()
    }


def test_ratio_of_totals_and_zero_denominators(con):
    con.execute("""update bronze.google_ads_daily set spend_usd=10, conversions=case
        when ad_id like '%AD00' then 1 else 0 end, clicks=0, impressions=0""")
    con.execute("update bronze.meta_ads_daily set conversions=0")
    report(con)
    assert con.execute(
        "select distinct cpa_usd, ctr, cpc_usd from report where platform='Google Ads'"
    ).fetchall() == [(Decimal(50), None, None)]
    assert con.execute("select count(cpa_usd) from report where platform='Meta'").fetchone() == (0,)
