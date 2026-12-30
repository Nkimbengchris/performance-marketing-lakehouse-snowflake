# Data Dictionary

All data is synthetic, fictional entertainment and travel campaigns. Dates: 2026-11-16 + N days (default large = 90 days).

## Bronze

### `BRONZE.GOOGLE_ADS_DAILY` — grain: one ad per channel per day
| Column | Type | Notes |
|---|---|---|
| DATE | DATE | Reporting date |
| CAMPAIGN_ID / CAMPAIGN_NAME | STRING | e.g. `FILM_TRAILER` |
| CHANNEL | STRING | Search / YouTube / Display |
| AD_ID | STRING | Unique per ad |
| AD_GROUP, KEYWORD_MATCH_TYPE, QUALITY_SCORE | STRING / STRING / INT | Google-specific, stays in Bronze |
| IMPRESSIONS, CLICKS, AVG_CPC_USD, SPEND_USD, CONVERSIONS | INT / INT / NUMBER / NUMBER / INT | Common metrics |
| _LOADED_AT | TIMESTAMP | Ingestion time |

### `BRONZE.META_ADS_DAILY` — grain: one ad per channel per day
Same common columns, plus `AD_SET`, `PLACEMENT`, `VIDEO_VIEWS`, `CPM_USD`. Meta-specific.

### `BRONZE.DV360_DAILY` / `TRADE_DESK_DAILY` / `YAHOO_DSP_DAILY` — grain: one ad per channel per day
Same common columns, plus `LINE_ITEM`, `WIN_RATE_PCT`, `FREQUENCY`, `VIEWABLE_IMPRESSIONS`. DSP-specific.

### `BRONZE.INNOVID_DAILY` — grain: one creative per campaign per day
`CREATIVE_ID`, `CREATIVE_FORMAT`, `IMPRESSIONS_SERVED`, `VIDEO_COMPLETIONS`, `VIEWABILITY_PCT`, `CREATIVE_LENGTH_SEC` (15 / 30).

### `BRONZE.LIVERAMP_IDENTITY` — grain: one customer
`CUSTOMER_KEY`, `EMAIL_SHA256` (SHA-256 only, never raw email), `RAMP_ID`, `DMP_SEGMENT`, `DMP_SEGMENT_SOURCE`.

### `BRONZE.DMP_AUDIENCE_DAILY` — grain: one segment per day
`DMP_SEGMENT`, `AUDIENCE_SIZE`, `TARGETED_CAMPAIGN_ID`.

## Silver

### `SILVER.CAMPAIGN_DAILY` (view) — grain: ad / campaign / platform / channel / day
Common columns only: `DATE, AD_ID, CAMPAIGN_ID, CAMPAIGN_NAME, CHANNEL, PLATFORM, IMPRESSIONS, CLICKS, SPEND_USD, CONVERSIONS`. Platform-specific columns are dropped here on purpose — they stay in Bronze.

## Gold

### `GOLD.CAMPAIGN_PERFORMANCE` — grain: campaign / platform / channel / day
| Column | Definition |
|---|---|
| IMPRESSIONS / CLICKS / SPEND_USD / CONVERSIONS | SUM from Silver |
| CTR | CLICKS / IMPRESSIONS |
| CPC_USD | SPEND / CLICKS |
| CPA_USD | SPEND / CONVERSIONS |

NULL-safe: all divisions use `NULLIF(denominator, 0)`.
