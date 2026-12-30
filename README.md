# Campaign performance on Snowflake

[![Run checks](https://github.com/Nkimbengchris/performance-marketing-lakehouse-snowflake/actions/workflows/ci.yml/badge.svg)](https://github.com/Nkimbengchris/performance-marketing-lakehouse-snowflake/actions/workflows/ci.yml)

**Can a media buyer trust the cost per conversion after a platform resends a file?** Five buying platforms report spend. A duplicate ad can inflate the total while leaving a ratio looking plausible. This project checks the ad records before replacing the reporting table.

| Synthetic sample | Ad rows | Campaign rows | Spend | Conversions | Blended cost |
|---|---:|---:|---:|---:|---:|
| 14 days, seed 42 | 3,150 | 630 | $1,689,636.22 | 54,890 | $30.78 |

[Quality rules](sql/05_quality_checks.sql) · [Publication SQL](sql/04_gold.sql) · [Failure tests](tests/test_reconciliation.py) · [Buyer queries](sql/06_buyer_questions.sql)

```mermaid
flowchart TD
  A["Stage CSVs from five ad platforms"] --> B["COPY INTO Bronze ad tables"]
  B --> C["Silver UNION ALL preserves ad keys"]
  C --> D{"Any rows in SILVER.QUALITY_FAILURES?"}
  D -->|No| E["Replace Gold by day, platform, campaign and channel"]
  D -->|Yes| F["Raise error and leave Gold unchanged"]
```

The reporting path uses five of the eight staged files. Creative, audience and identity data stay outside the spend calculation because they have different keys. [Gold SQL](sql/04_gold.sql) checks the failure view before replacing the table. Its output has one row per day, platform, campaign and channel.

## Run without a Snowflake account

Use Python 3.12 in a fresh environment. All data is fictional.

```bash
python -m pip install -r requirements.txt
python src/generate_data.py --scale small
make check
```

The tests run the Silver view, quality view and Gold aggregation in DuckDB. They check totals by day and platform and inject duplicates in each feed. This local test excludes Snowflake file loading, privileges and procedural SQL.

## Run in a Snowflake sandbox

1. Run [setup](sql/01_setup.sql) in a dedicated sandbox. Upload the eight small CSV files to `@BRONZE.PM_STAGE` using the exact filenames. Warehouse usage can incur charges.
2. Run [Bronze](sql/02_bronze.sql) and [Silver](sql/03_silver.sql). Each Bronze table keeps the source fields and adds a load timestamp. Use one writer and finish all loads before evaluating the batch.
3. Install [the quality view](sql/05_quality_checks.sql). An empty result means the checks passed. Inspect failures before proceeding.
4. Run [the whole Gold block](sql/04_gold.sql). It checks the view again and raises an exception on any failure. Run the [buyer queries](sql/06_buyer_questions.sql) and suspend the warehouse when finished.

## Decisions and limits

Cost per conversion is total spend divided by total reported conversions. An ad with spend and no conversions still contributes cost. When the denominator is zero, the metric is NULL. Cross-platform attribution can overlap, so this cannot count distinct customers.

Silver retains ad IDs to detect duplicate deliveries. Gold has one row per day, campaign ID, platform and channel. A name conflict at that grain fails validation. Creative, audience and identity records use different keys and could multiply spend if joined directly.

The coverage check expects five platforms on each observed day. A day missing from every feed needs an external calendar. The sample assumes a single writer and a stable source during publication. Production ingestion would also need a batch manifest, immutable file versions and a correction policy.

[Architecture](docs/ARCHITECTURE.md) · [Data dictionary](docs/DATA_DICTIONARY.md) · [Platform notes](docs/AD_PLATFORMS.md)
