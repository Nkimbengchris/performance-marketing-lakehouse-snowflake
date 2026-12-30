"""
Large synthetic Performance Marketing dataset generator.

a performance marketing data platform on Snowflake.
100% synthetic, fictional entertainment and travel campaigns. No real ad account,
no credentials, no real PII. Emails are fake `customerNNN@example.com`
and only their SHA-256 + RampID are written out.

Scales (ad-level grain — one row per ad per channel per day):
  small  : 14 days,  3 campaigns,  5 ads/group  -> 3,390 rows across eight files
  medium : 30 days,  6 campaigns, 10 ads/group  -> ~28k rows,  ~4 MB
  large  : 90 days, 12 campaigns, 20 ads/group  -> 336,520 rows, 48 MB

Usage:
  python3 src/generate_data.py --scale large
  python3 src/generate_data.py --scale small --seed 7 --start 2026-11-16
  python3 src/generate_data.py --scale large --out data

On the job this generator stands in for the real daily exports:
Google Ads / Meta / DV360 / Trade Desk / Yahoo drop a file (or API
pull) every morning, Innovid reports creative delivery, LiveRamp
resolves identity, the DMP reports audience size. Each source keeps
its own schema — normalising that is the Data Engineer's job.
See docs/AD_PLATFORMS.md and docs/DATA_DICTIONARY.md.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import random
from datetime import date, timedelta
from pathlib import Path

CAMPAIGNS = [
    ("FILM_TRAILER", "Film Trailer Launch", "Video Views", 12000),
    ("CRUISE_OFFER", "Cruise Vacation Offer", "Bookings", 18000),
    ("FOOD_WINE_FEST", "Food and Wine Festival", "Ticket Sales", 8000),
    ("TOURING_SHOW", "Family Touring Show", "Ticket Sales", 10000),
    ("STREAMING_SERIES", "Streaming Series Premiere", "Subscriptions", 20000),
    ("ANIMATED_SHORTS", "Animated Shorts - Family", "Video Views", 6000),
    ("LIVE_SPORTS", "Live Sports Broadcast", "Subscriptions", 15000),
    ("STREAMING_ANNUAL", "Streaming Annual Plan", "Subscriptions", 22000),
    ("PARK_NIGHT_SHOW", "Theme Park Night Show", "Ticket Sales", 9000),
    ("SCIFI_PREMIERE", "Sci-Fi Film Premiere", "Video Views", 16000),
    ("MUSICAL_TOUR", "Musical Live Tour", "Ticket Sales", 7000),
    ("NATURE_DOC", "Nature Documentary - Streaming", "Subscriptions", 5000),
]

CHANNELS = {
    "google_ads": ["Search", "YouTube", "Display"],
    "meta": ["Facebook Feed", "Instagram Reels", "Instagram Stories"],
    "dv360": ["Display", "Video", "Audio"],
    "trade_desk": ["Display", "CTV", "Video"],
    "yahoo": ["Display", "Native", "Video"],
}

SEGMENTS = ["Frequent Travellers", "Movie Fans", "Theme Park Families", "Food Festival Goers"]

SCALES = {
    "small": {"days": 14, "campaigns": 3, "ads_per_group": 5, "customers": 100},
    "medium": {"days": 30, "campaigns": 6, "ads_per_group": 10, "customers": 1000},
    "large": {"days": 90, "campaigns": 12, "ads_per_group": 20, "customers": 10000},
}


def ramp_id(email: str) -> str:
    return "RampID_" + hashlib.sha256(email.encode()).hexdigest()[:12]


def write_csv(path: Path, fieldnames: list[str], rows: list[dict]) -> int:
    with open(path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames)
        w.writeheader()
        w.writerows(rows)
    return len(rows)


def generate(scale: str, seed: int, start: date, out: Path) -> dict[str, int]:
    cfg = SCALES[scale]
    rng = random.Random(seed)
    out.mkdir(parents=True, exist_ok=True)
    campaigns = CAMPAIGNS[: cfg["campaigns"]]
    counts: dict[str, int] = {}

    # --- Buying platforms: ad-level grain ---
    for platform, channels in CHANNELS.items():
        rows: list[dict] = []
        for i in range(cfg["days"]):
            day = start + timedelta(days=i)
            for cid, cname, _obj, budget in campaigns:
                for channel in channels:
                    for ad_n in range(cfg["ads_per_group"]):
                        base_imp = rng.randint(2000, 45000)
                        ctr = rng.uniform(0.008, 0.035)
                        clicks = int(base_imp * ctr)
                        cpc = rng.uniform(0.45, 2.80)
                        spend = round(
                            min(
                                clicks * cpc,
                                budget
                                / len(channels)
                                / cfg["ads_per_group"]
                                * rng.uniform(0.6, 1.4),
                            ),
                            2,
                        )
                        conversions = int(clicks * rng.uniform(0.01, 0.06))
                        row = {
                            "date": day.isoformat(),
                            "campaign_id": cid,
                            "campaign_name": cname,
                            "channel": channel,
                            "ad_id": f"{cid}_{platform[:3].upper()}_{channel.replace(' ', '')}_AD{ad_n:02d}",
                            "impressions": base_imp,
                            "clicks": clicks,
                            "spend_usd": spend,
                            "conversions": conversions,
                        }
                        if platform == "google_ads":
                            row.update(
                                {
                                    "ad_group": f"{cid}_AG_{channel.replace(' ', '')}",
                                    "keyword_match_type": rng.choice(["Exact", "Phrase", "Broad"]),
                                    "quality_score": rng.randint(5, 10),
                                    "avg_cpc_usd": round(cpc, 2),
                                }
                            )
                        elif platform == "meta":
                            row.update(
                                {
                                    "ad_set": f"{cid}_AS_{channel.replace(' ', '')}",
                                    "placement": channel,
                                    "video_views": int(base_imp * rng.uniform(0.25, 0.55)),
                                    "cpm_usd": round(spend / base_imp * 1000, 2) if base_imp else 0,
                                }
                            )
                        else:
                            row.update(
                                {
                                    "line_item": f"{cid}_LI_{channel}",
                                    "win_rate_pct": round(rng.uniform(18, 62), 1),
                                    "frequency": round(rng.uniform(1.2, 4.8), 1),
                                    "viewable_impressions": int(base_imp * rng.uniform(0.55, 0.78)),
                                }
                            )
                        rows.append(row)
        fn = {
            "google_ads": (
                "google_ads_daily.csv",
                [
                    "date",
                    "campaign_id",
                    "campaign_name",
                    "channel",
                    "ad_id",
                    "ad_group",
                    "keyword_match_type",
                    "quality_score",
                    "impressions",
                    "clicks",
                    "avg_cpc_usd",
                    "spend_usd",
                    "conversions",
                ],
            ),
            "meta": (
                "meta_ads_daily.csv",
                [
                    "date",
                    "campaign_id",
                    "campaign_name",
                    "channel",
                    "ad_id",
                    "ad_set",
                    "placement",
                    "impressions",
                    "clicks",
                    "video_views",
                    "cpm_usd",
                    "spend_usd",
                    "conversions",
                ],
            ),
            "dv360": (
                "dv360_daily.csv",
                [
                    "date",
                    "campaign_id",
                    "campaign_name",
                    "channel",
                    "ad_id",
                    "line_item",
                    "impressions",
                    "clicks",
                    "win_rate_pct",
                    "frequency",
                    "viewable_impressions",
                    "spend_usd",
                    "conversions",
                ],
            ),
            "trade_desk": (
                "the_trade_desk_daily.csv",
                [
                    "date",
                    "campaign_id",
                    "campaign_name",
                    "channel",
                    "ad_id",
                    "line_item",
                    "impressions",
                    "clicks",
                    "win_rate_pct",
                    "frequency",
                    "viewable_impressions",
                    "spend_usd",
                    "conversions",
                ],
            ),
            "yahoo": (
                "yahoo_dsp_daily.csv",
                [
                    "date",
                    "campaign_id",
                    "campaign_name",
                    "channel",
                    "ad_id",
                    "line_item",
                    "impressions",
                    "clicks",
                    "win_rate_pct",
                    "frequency",
                    "viewable_impressions",
                    "spend_usd",
                    "conversions",
                ],
            ),
        }[platform]
        counts[fn[0]] = write_csv(out / fn[0], fn[1], rows)

    # --- Innovid: creative delivery ---
    rows = []
    for i in range(cfg["days"]):
        day = start + timedelta(days=i)
        for cid, cname, _o, _b in campaigns:
            for creative, length in [(f"{cid}_CREATIVE_15s", 15), (f"{cid}_CREATIVE_30s", 30)]:
                imp = rng.randint(20000, 90000)
                rows.append(
                    {
                        "date": day.isoformat(),
                        "campaign_id": cid,
                        "campaign_name": cname,
                        "creative_id": creative,
                        "creative_format": "Interactive Video" if length == 15 else "Video",
                        "impressions_served": imp,
                        "video_completions": int(imp * rng.uniform(0.45, 0.72)),
                        "viewability_pct": round(rng.uniform(62, 88), 1),
                        "creative_length_sec": length,
                    }
                )
    counts["innovid_daily.csv"] = write_csv(
        out / "innovid_daily.csv",
        [
            "date",
            "campaign_id",
            "campaign_name",
            "creative_id",
            "creative_format",
            "impressions_served",
            "video_completions",
            "viewability_pct",
            "creative_length_sec",
        ],
        rows,
    )

    # --- LiveRamp identity (hashed only, never raw email) ---
    rows = []
    for n in range(1, cfg["customers"] + 1):
        email = f"customer{n:05d}@example.com"
        rows.append(
            {
                "customer_key": f"CUST_{n:05d}",
                "email_sha256": hashlib.sha256(email.encode()).hexdigest(),
                "ramp_id": ramp_id(email),
                "dmp_segment": rng.choice(SEGMENTS),
                "dmp_segment_source": rng.choice(
                    ["1st-party CRM", "3rd-party DMP", "LiveRamp Clean Room"]
                ),
            }
        )
    counts["liveramp_identity.csv"] = write_csv(
        out / "liveramp_identity.csv",
        ["customer_key", "email_sha256", "ramp_id", "dmp_segment", "dmp_segment_source"],
        rows,
    )

    # --- DMP audience ---
    rows = []
    for i in range(cfg["days"]):
        day = start + timedelta(days=i)
        for seg in SEGMENTS:
            rows.append(
                {
                    "date": day.isoformat(),
                    "dmp_segment": seg,
                    "audience_size": rng.randint(80000, 1200000),
                    "targeted_campaign_id": rng.choice([c[0] for c in campaigns]),
                }
            )
    counts["dmp_audience_daily.csv"] = write_csv(
        out / "dmp_audience_daily.csv",
        ["date", "dmp_segment", "audience_size", "targeted_campaign_id"],
        rows,
    )

    return counts


def main() -> None:
    p = argparse.ArgumentParser(description="Generate large synthetic Performance Marketing data")
    p.add_argument("--scale", choices=SCALES, default="large")
    p.add_argument("--seed", type=int, default=42)
    p.add_argument("--start", type=str, default="2026-11-16", help="YYYY-MM-DD")
    p.add_argument("--out", type=str, default="data")
    args = p.parse_args()
    start = date.fromisoformat(args.start)
    counts = generate(args.scale, args.seed, start, Path(args.out))
    total = sum(counts.values())
    for name, n in counts.items():
        print(f"{name}: {n} rows")
    print(f"\nTotal: {total} rows in {args.out}/ — synthetic, fictional campaigns.")


if __name__ == "__main__":
    main()
