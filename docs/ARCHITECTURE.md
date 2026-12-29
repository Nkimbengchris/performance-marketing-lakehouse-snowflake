# Architecture

## Diagram

```mermaid
flowchart LR
    A[Google Ads<br/>Meta<br/>DV360 / TTD / Yahoo] --> B[Bronze<br/>raw_*, no transforms]
    C[Innovid<br/>creative] --> B
    D[LiveRamp<br/>RampID] --> B
    E[DMP<br/>audience] --> B
    B --> F[Silver<br/>stg_* + CAMPAIGN_DAILY]
    F --> G[Gold<br/>CAMPAIGN_PERFORMANCE<br/>fct_* / dim_*]
    G --> H[Buyer questions<br/>CPA, creative, audience]
```

## Medallion, the senior version

**Bronze — raw landing zone.** Source data lands untouched. No transforms, not even column renames. Append-only. Every table gets `_loaded_at`. If Bronze is wrong, you can always reload — that is the point. Schemas are `BRONZE.<SOURCE>_DAILY`, one table per source file.

**Silver — staging (`stg_*`).** One staging model per source table. Job is narrow: rename columns, cast types, light cleaning. Nothing else. Naming is non-negotiable: `stg_<source>__<table>`, double underscore separates source from table. In this build, Silver is a single `CAMPAIGN_DAILY` view that UNION ALLs the five buying platforms into one common shape — that normalisation *is* the job. Next iteration, Silver becomes real `stg_*` tables with tests.

**Intermediate (`int_*`, Project 2+).** Reusable business logic that does not belong in staging (too much logic) or in marts (too granular). Example: `int_campaign__daily_enriched` joining Innovid completion rate to campaign spend.

**Gold — marts.** What analysts, dashboards, and downstream apps consume. Kimball-style: fact tables (`fct_*`) for events/measures, dimensions (`dim_*`) for descriptive attributes. Organised by business domain (marketing), not by source system. Grain is stated in a comment at the top of every model. CTR/CPC/CPA are defined once, in Gold.

## Naming conventions

| Layer | Pattern | Example |
|---|---|---|
| Bronze | `BRONZE.<SOURCE>_DAILY` | `BRONZE.GOOGLE_ADS_DAILY` |
| Silver staging | `stg_<source>__<table>` | `stg_google_ads__daily` |
| Silver intermediate | `int_<entity>_<verb>` | `int_campaign__enriched` |
| Gold fact | `fct_*` | `fct_campaign_performance` |
| Gold dimension | `dim_*` | `dim_campaign` |
| Python | lowercase snake_case | `generate_data.py` |
| Snowflake SQL | UPPER_SNAKE | `CAMPAIGN_PERFORMANCE` |

## Grain

- Bronze: one row per source row.
- Silver `CAMPAIGN_DAILY`: one row per campaign / platform / channel / day.
- Gold `CAMPAIGN_PERFORMANCE`: one row per campaign / platform / channel / day, aggregated from Silver.
- If the grain changes, it is a new model, not an edit.

## Cost & safety

- Warehouse `PM_WH`, XSMALL, `AUTO_SUSPEND = 60`, `AUTO_RESUME = TRUE`.
- No raw PII. Hashed email + RampID only.
- Time Travel and zero-copy clone are for dev/prod separation, not for fixing bad loads — fix Bronze instead.
