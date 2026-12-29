-- Run first in any Snowflake session: what is left on the trial?
SELECT CURRENT_ACCOUNT() AS account, CURRENT_USER() AS user;
-- In Snowsight: Admin > Billing > Credits — note credits used / remaining, edition, trial end date.
-- Expected load cost: well under 1 credit on XS with AUTO_SUSPEND = 60.
SHOW WAREHOUSES LIKE 'PM_WH';
