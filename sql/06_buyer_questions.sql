-- 06_buyer_questions.sql — The 9am questions a media buyer asks, in-flight.
-- Grain: Gold (campaign / platform / channel / day).
USE WAREHOUSE PM_WH;
USE DATABASE PERFORMANCE_MARKETING;

-- 1. Which campaign is wasting spend? (worst CPA first)
SELECT CAMPAIGN_NAME, PLATFORM,
  SUM(SPEND_USD) AS spend, SUM(CONVERSIONS) AS conversions,
  ROUND(SUM(SPEND_USD) / NULLIF(SUM(CONVERSIONS), 0), 2) AS cpa
FROM GOLD.CAMPAIGN_PERFORMANCE
GROUP BY 1,2 ORDER BY cpa DESC NULLS LAST;

-- 2. Is the 30s creative actually better than the 15s? (Innovid)
SELECT CREATIVE_ID, CREATIVE_LENGTH_SEC,
  SUM(IMPRESSIONS_SERVED) AS impressions,
  ROUND(SUM(VIDEO_COMPLETIONS) / NULLIF(SUM(IMPRESSIONS_SERVED), 0), 3) AS completion_rate,
  AVG(VIEWABILITY_PCT) AS avg_viewability
FROM BRONZE.INNOVID_DAILY
GROUP BY 1,2;

-- 3. How big is the audience we are targeting? (DMP)
SELECT DMP_SEGMENT, AVG(AUDIENCE_SIZE) AS avg_audience
FROM BRONZE.DMP_AUDIENCE_DAILY GROUP BY 1 ORDER BY 2 DESC;

-- 4. Daily spend trend, by platform — the in-flight control chart
SELECT DATE, PLATFORM, SUM(SPEND_USD) AS spend
FROM GOLD.CAMPAIGN_PERFORMANCE
GROUP BY 1,2 ORDER BY 1,2;

-- Snowflake basics to try once:
-- Time Travel: SELECT * FROM GOLD.CAMPAIGN_PERFORMANCE AT (OFFSET => -60*60) LIMIT 5;
-- Zero-copy clone: CREATE DATABASE PERFORMANCE_MARKETING_DEV CLONE PERFORMANCE_MARKETING;

-- When done: ALTER WAREHOUSE PM_WH SUSPEND;
