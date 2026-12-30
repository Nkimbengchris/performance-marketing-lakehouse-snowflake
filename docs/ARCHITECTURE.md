# How the report handles a replay

The daily files from Google Ads, Meta, DV360, The Trade Desk and Yahoo share a core set of measures. Silver uses UNION ALL and retains the platform and ad ID, so a repeated record is visible before aggregation.

| Stage | Key or grain | Decision |
|---|---|---|
| Bronze | One input row | Keep platform-specific fields and a load timestamp. |
| Silver | Platform, reporting date, campaign ID, ad ID | Retain the source identifier and validate it before rolling up. |
| Gold | Reporting date, campaign ID, platform, channel | Sum measures and recompute ratios from the totals. |

## Failure drill

In a disposable local test, duplicate one Yahoo ad and check the result using `python -m pytest -q tests/test_reconciliation.py -k replay`. The test repeats that fault for every buying platform. The quality view should identify one repeated key for each isolated test case.

In Snowflake, inspect the failed rule, then group Silver by platform, date, campaign ID and ad ID with a count above one. Reconcile the repeated records against the original export. Rebuild the affected source in an isolated schema and validate the correction before replacing it. Arbitrarily keeping the latest row could discard a legitimate correction.

Innovid and DMP answer separate questions about creative and audience performance. The sample identity table has no role in the campaign calculation. A production identity dataset would require separate access controls and retention rules.
