# Ad Platforms — as done on the job

You are not the media buyer. You build the pipe the buyer optimises from.

## DMP (Data Management Platform)
- **What:** audience segments — "Theme Park Families", "Movie Fans" — from 1st-party CRM + 3rd-party data.
- **Buyer:** picks a segment to target.
- **You:** ingest audience size by day, join segment → campaign. DMPs are fading into CDPs / clean rooms — say that in an interview.
- **File:** `dmp_audience_daily.csv`

## Google Ads
- **What:** Search, YouTube, Display. Campaign > Ad Group > Keyword.
- **Metrics:** impressions, clicks, CPC, Quality Score, conversions.
- **You:** daily export / API, keep ad_group / match type / Quality Score in Bronze, normalise common metrics in Silver.
- **File:** `google_ads_daily.csv`

## Facebook / Instagram — Meta Ads
- **What:** Campaign > Ad Set > Ad. Placements: Facebook Feed, Instagram Reels, Instagram Stories.
- **Metrics:** impressions, clicks, video views, CPM.
- **You:** same pattern, different columns — ad_set, placement, video_views.
- **File:** `meta_ads_daily.csv`

## Innovid
- **What:** NOT a buying platform. A creative ad server — it serves the video / interactive ad and reports if it played, completed, was viewable.
- **You:** join by campaign_id + creative_id to answer "is the 30s better than the 15s?"
- **File:** `innovid_daily.csv`

## LiveRamp
- **What:** identity resolution. Hashed email → RampID, so the same person is recognised across platforms without storing raw email.
- **You:** ingest RampID, join on it, never put raw email in Snowflake. Privacy / SOC 2 story — same as Emeka.
- **File:** `liveramp_identity.csv`

## DSPs — DV360, The Trade Desk, Yahoo DSP
- **What:** programmatic buying. The DSP bids in a real-time auction for each impression, across Display, Video, CTV, Audio.
- **Metrics:** impressions, win rate, frequency, viewable impressions.
- **You:** ingest all three, normalise in Silver — same shape, different values. Buyer cares about win rate/frequency; you care that they reconcile to spend.
- **Files:** `dv360_daily.csv`, `the_trade_desk_daily.csv`, `yahoo_dsp_daily.csv`

## What you do NOT do
Set bids, pick audiences, write ad copy, or optimise in Ads Manager. The buyer does that. You build the pipe they optimise from. Say that clearly — it is the difference between a data engineer and a media buyer.

## Honest note
You do not have a live Google Ads / Trade Desk account, and most applicants don't. On the job you would get API credentials or an S3 drop from media ops. Synthetic data matching the real schemas is the right way to learn this. Do NOT claim production experience with these platforms on your resume. Claim the pipeline, Snowflake, and marketing data work.
