# Performance Marketing Lakehouse — Snowflake

A performance marketing team spends across Google Ads, Meta, DV360, The Trade Desk, and Yahoo while money is still in flight. If the numbers are wrong, a bad optimisation gets applied to a live campaign. This repo builds the data layer that makes those numbers trustworthy: ingest every platform's daily export, validate it, normalise it into one model, and serve one gold table a media buyer can act on at 9am.

**Stack:** Snowflake · Python 3.11 · SQL · GitHub Actions CI
**Pattern:** Medallion — Bronze (raw) → Silver (normalised) → Gold (marts)
**Data:** 100% synthetic, fictional entertainment and travel campaigns. No real ad account, no credentials, no PII — raw email is never stored, only SHA-256 + RampID.

```mermaid
flowchart LR
    A[Google Ads · Meta<br/>DV360 · Trade Desk · Yahoo] --> B[(Bronze<br/>raw, append-only)]
    C[Innovid creative] --> B
    D[LiveRamp identity] --> B
    E[DMP audience] --> B
    B -->|quality checks| F[Silver<br/>one common shape]
    F --> G[(Gold<br/>CAMPAIGN_PERFORMANCE)]
    G --> H[Buyer questions<br/>CPA · creative · audience]
```

## What this demonstrates

- **Multi-source ingestion design** — eight source feeds (five buying platforms, creative measurement, identity, audience) landed raw in bronze with `_loaded_at` audit columns and a stage + file-format load pattern.
- **Normalisation as the silver job** — five platforms with five schemas conformed into one `CAMPAIGN_DAILY` shape: one row per campaign / platform / channel / day, common metrics only, no business logic smuggled into staging.
- **Gold as a contract** — CTR, CPC, and CPA are defined exactly once in `GOLD.CAMPAIGN_PERFORMANCE`, with `NULLIF` guards so zero-conversion campaigns report NULL CPA instead of dividing by zero or lying.
- **Quality gates before gold** — row-count and spend reconciliation by source, duplicate detection, impossible-value checks (negative spend, clicks > impressions), and freshness checks. If a check returns rows, gold does not build.
- **Cost as a feature** — XS warehouse, 60-second auto-suspend, and a credit-check script. The full load is designed to cost well under one credit.
- **Privacy by design** — identity data carries hashed email + RampID only; a test asserts no raw email can appear in the generated identity file.
- **Tested generator, CI on every push** — the synthetic data generator (336,520 rows at large scale: 90 days, 12 campaigns, ad level) is unit-tested, linted with ruff, and exercised in GitHub Actions.

## Repository structure

```
├── src/generate_data.py   # Synthetic dataset generator (CLI, --scale small|medium|large)
├── sql/
│   ├── 01_setup.sql       # Warehouse, database, schemas, stage, file format
│   ├── 02_bronze.sql      # Bronze tables + COPY INTO loads
│   ├── 03_silver.sql      # Normalised CAMPAIGN_DAILY view
│   ├── 04_gold.sql        # CAMPAIGN_PERFORMANCE mart (CTR/CPC/CPA defined once)
│   ├── 05_quality_checks.sql
│   └── 06_buyer_questions.sql
├── tests/                 # pytest: generator behaviour + SQL hygiene
├── docs/                  # Architecture, data dictionary, ad-platform notes
└── scripts/check_credits.sql
```

## Quickstart

```bash
git clone https://github.com/Nkimbengchris/performance-marketing-lakehouse-snowflake.git
cd performance-marketing-lakehouse-snowflake
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

# Generate data (large = 90 days, 12 campaigns, ad level, 336,520 rows)
python3 src/generate_data.py --scale large
# small = 14 days / 3 campaigns for a first smoke test

# Verify locally
pytest -q
```

Then in Snowflake (Snowsight worksheet, XS warehouse only):

1. Run `sql/01_setup.sql`.
2. Upload `data/*.csv` to `@BRONZE.PM_STAGE`.
3. Run `sql/02_bronze.sql` through `sql/06_buyer_questions.sql` in order.
4. Finish with `ALTER WAREHOUSE PM_WH SUSPEND;`

## Design rules

1. **Bronze is raw.** No cleaning, no renames, append-only, `_loaded_at` on every table. If bronze is wrong, reload it — that is the point.
2. **Silver normalises, nothing more.** Rename, cast, conform. Business logic lives in gold.
3. **Gold is the contract.** One grain, one definition of CTR/CPC/CPA. If two dashboards disagree, gold is wrong — fix gold.
4. **No invented numbers.** Synthetic data is labelled synthetic. Production claims need a real result.
5. **No secrets in git, no raw PII.** Hashed identity only.
6. **Cost is a feature.** XS warehouse, auto-suspend, suspend after demos.

## Status

The generator, medallion SQL, quality checks, and tests are built and verified locally (5 tests passing, generator exercised at small scale in CI). Loading into a live Snowflake account is the next step, so no production Snowflake results are claimed here. Roadmap: materialised `stg_*` tables with formal tests, incremental loads with streams/tasks and observability, then RBAC + masking and zero-copy-clone dev/prod separation.

## License

MIT — see `LICENSE`. Synthetic data only.
