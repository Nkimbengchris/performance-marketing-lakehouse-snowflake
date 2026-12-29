-- 05_quality_checks.sql — Run AFTER Bronze load, BEFORE Gold builds.
-- Grain: n/a (checks, not a model).
-- If any query returns rows, STOP. Fix Bronze, do not build Gold.
-- Next iteration: formalise as dbt-style tests (unique / not_null /
-- relationships) running in CI.
USE WAREHOUSE PM_WH;
USE DATABASE PERFORMANCE_MARKETING;

-- Row counts + spend by source — expect ~equal across the 5 buying platforms
SELECT 'google_ads' AS source, COUNT(*) AS rows, SUM(SPEND_USD) AS spend
  FROM BRONZE.GOOGLE_ADS_DAILY
UNION ALL SELECT 'meta', COUNT(*), SUM(SPEND_USD) FROM BRONZE.META_ADS_DAILY
UNION ALL SELECT 'dv360', COUNT(*), SUM(SPEND_USD) FROM BRONZE.DV360_DAILY
UNION ALL SELECT 'trade_desk', COUNT(*), SUM(SPEND_USD) FROM BRONZE.TRADE_DESK_DAILY
UNION ALL SELECT 'yahoo', COUNT(*), SUM(SPEND_USD) FROM BRONZE.YAHOO_DSP_DAILY;

-- Duplicates: same ad, same day, more than once (expect 0)
SELECT 'google_ads_dupes' AS check_name, COUNT(*) AS bad_rows FROM (
  SELECT DATE, CAMPAIGN_ID, AD_ID, COUNT(*) c
  FROM BRONZE.GOOGLE_ADS_DAILY GROUP BY 1,2,3 HAVING COUNT(*) > 1
);

-- Impossible values: negative spend, clicks > impressions (expect 0 rows)
SELECT * FROM BRONZE.GOOGLE_ADS_DAILY
  WHERE SPEND_USD < 0 OR IMPRESSIONS < 0 OR CLICKS > IMPRESSIONS;
SELECT * FROM BRONZE.META_ADS_DAILY
  WHERE SPEND_USD < 0 OR IMPRESSIONS < 0 OR CLICKS > IMPRESSIONS;

-- Freshness: latest date loaded, by source
SELECT MAX(DATE) AS latest_date FROM BRONZE.GOOGLE_ADS_DAILY
UNION ALL SELECT MAX(DATE) FROM BRONZE.META_ADS_DAILY
UNION ALL SELECT MAX(DATE) FROM BRONZE.DV360_DAILY;
