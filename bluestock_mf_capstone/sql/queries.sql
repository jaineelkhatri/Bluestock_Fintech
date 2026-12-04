
-- ==========================================
-- BLUESTOCK MUTUAL FUND CAPSTONE
-- ANALYTICAL SQL QUERIES
-- ==========================================


-- QUERY 01: Top 10 Mutual Funds by 3-Year Returns

SELECT
    amfi_code,
    scheme_name,
    fund_house,
    category,
    return_3yr_pct,
    benchmark_3yr_pct,
    alpha,
    sharpe_ratio
FROM scheme_performance
WHERE return_3yr_pct IS NOT NULL
ORDER BY return_3yr_pct DESC
LIMIT 10;


-- QUERY 02: Top 10 Mutual Fund Houses by Latest AUM

SELECT
    fund_house,
    date,
    aum_crore,
    num_schemes
FROM aum_by_fund_house
WHERE date = (
    SELECT MAX(date)
    FROM aum_by_fund_house
)
ORDER BY aum_crore DESC
LIMIT 10;



-- QUERY 03: Monthly SIP Investment Trends

SELECT
    month,
    sip_inflow_crore,
    active_sip_accounts_crore,
    new_sip_accounts_lakh,
    sip_aum_lakh_crore,
    yoy_growth_pct
FROM monthly_sip_inflows
ORDER BY month ASC;



-- =====================================================
-- QUERY 04: INVESTOR TRANSACTION ANALYSIS
-- =====================================================


-- 4.1 Transaction Analysis by Transaction Type

SELECT
    transaction_type,
    COUNT(*) AS total_transactions,
    SUM(amount_inr) AS total_amount_inr,
    ROUND(AVG(amount_inr), 2) AS average_amount_inr
FROM investor_transactions
GROUP BY transaction_type
ORDER BY total_transactions DESC;


-- 4.2 Transaction Analysis by City Tier

SELECT
    city_tier,
    COUNT(*) AS total_transactions,
    COUNT(DISTINCT investor_id) AS unique_investors,
    SUM(amount_inr) AS total_amount_inr,
    ROUND(AVG(amount_inr), 2) AS average_amount_inr
FROM investor_transactions
GROUP BY city_tier
ORDER BY total_amount_inr DESC;


-- 4.3 Transaction Analysis by Age Group

SELECT
    age_group,
    COUNT(*) AS total_transactions,
    COUNT(DISTINCT investor_id) AS unique_investors,
    SUM(amount_inr) AS total_amount_inr,
    ROUND(AVG(amount_inr), 2) AS average_amount_inr
FROM investor_transactions
GROUP BY age_group
ORDER BY total_amount_inr DESC;


-- 4.4 Top 10 Cities by Transaction Value

SELECT
    city,
    state,
    city_tier,
    COUNT(*) AS total_transactions,
    COUNT(DISTINCT investor_id) AS unique_investors,
    SUM(amount_inr) AS total_amount_inr
FROM investor_transactions
GROUP BY city, state, city_tier
ORDER BY total_amount_inr DESC
LIMIT 10;


-- 4.5 Transaction Analysis by Gender

SELECT
    gender,
    COUNT(*) AS total_transactions,
    COUNT(DISTINCT investor_id) AS unique_investors,
    SUM(amount_inr) AS total_amount_inr,
    ROUND(AVG(amount_inr), 2) AS average_amount_inr
FROM investor_transactions
GROUP BY gender
ORDER BY total_amount_inr DESC;



-- =====================================================
-- QUERY 05: PAYMENT MODE AND KYC ANALYSIS
-- =====================================================

-- 5.1 Payment Mode Analysis

SELECT
    payment_mode,
    COUNT(*) AS total_transactions,
    COUNT(DISTINCT investor_id) AS unique_investors,
    SUM(amount_inr) AS total_amount_inr,
    ROUND(AVG(amount_inr), 2) AS average_amount_inr
FROM investor_transactions
GROUP BY payment_mode
ORDER BY total_transactions DESC;


-- 5.2 KYC Status Analysis

SELECT
    kyc_status,
    COUNT(*) AS total_transactions,
    COUNT(DISTINCT investor_id) AS unique_investors,
    SUM(amount_inr) AS total_amount_inr
FROM investor_transactions
GROUP BY kyc_status
ORDER BY total_transactions DESC;



-- =====================================================
-- QUERY 06: MUTUAL FUND NAV TREND ANALYSIS
-- =====================================================


-- 6.1 Latest NAV of Every Mutual Fund Scheme

SELECT
    n.amfi_code,
    n.date AS latest_nav_date,
    n.nav AS latest_nav
FROM nav_history n
INNER JOIN (
    SELECT
        amfi_code,
        MAX(date) AS latest_date
    FROM nav_history
    GROUP BY amfi_code
) latest
ON n.amfi_code = latest.amfi_code
AND n.date = latest.latest_date
ORDER BY n.nav DESC;


-- 6.2 NAV Growth Between First and Latest Available Dates

WITH first_nav AS (
    SELECT
        amfi_code,
        nav AS initial_nav,
        date AS first_date
    FROM nav_history n
    WHERE date = (
        SELECT MIN(date)
        FROM nav_history
        WHERE amfi_code = n.amfi_code
    )
),
last_nav AS (
    SELECT
        amfi_code,
        nav AS latest_nav,
        date AS latest_date
    FROM nav_history n
    WHERE date = (
        SELECT MAX(date)
        FROM nav_history
        WHERE amfi_code = n.amfi_code
    )
)
SELECT
    f.amfi_code,
    f.first_date,
    l.latest_date,
    f.initial_nav,
    l.latest_nav,
    ROUND(l.latest_nav - f.initial_nav, 4) AS nav_change,
    ROUND(
        ((l.latest_nav - f.initial_nav) / f.initial_nav) * 100,
        2
    ) AS nav_growth_pct
FROM first_nav f
JOIN last_nav l
ON f.amfi_code = l.amfi_code
WHERE f.initial_nav > 0
ORDER BY nav_growth_pct DESC;


-- 6.3 Top 10 Schemes by NAV Growth Percentage

WITH first_nav AS (
    SELECT
        amfi_code,
        nav AS initial_nav
    FROM nav_history n
    WHERE date = (
        SELECT MIN(date)
        FROM nav_history
        WHERE amfi_code = n.amfi_code
    )
),
last_nav AS (
    SELECT
        amfi_code,
        nav AS latest_nav
    FROM nav_history n
    WHERE date = (
        SELECT MAX(date)
        FROM nav_history
        WHERE amfi_code = n.amfi_code
    )
)
SELECT
    f.amfi_code,
    f.initial_nav,
    l.latest_nav,
    ROUND(
        ((l.latest_nav - f.initial_nav) / f.initial_nav) * 100,
        2
    ) AS nav_growth_pct
FROM first_nav f
JOIN last_nav l
ON f.amfi_code = l.amfi_code
WHERE f.initial_nav > 0
ORDER BY nav_growth_pct DESC
LIMIT 10;


-- 6.4 Monthly NAV Trend for One Scheme
-- Change 100016 to another AMFI code when required.

SELECT
    amfi_code,
    strftime('%Y-%m', date) AS nav_month,
    ROUND(AVG(nav), 4) AS average_monthly_nav,
    ROUND(MIN(nav), 4) AS minimum_nav,
    ROUND(MAX(nav), 4) AS maximum_nav
FROM nav_history
WHERE amfi_code = 100016
GROUP BY amfi_code, strftime('%Y-%m', date)
ORDER BY nav_month;


-- 6.5 Yearly NAV Summary for Every Scheme

SELECT
    amfi_code,
    strftime('%Y', date) AS nav_year,
    ROUND(AVG(nav), 4) AS average_nav,
    ROUND(MIN(nav), 4) AS minimum_nav,
    ROUND(MAX(nav), 4) AS maximum_nav,
    COUNT(*) AS total_nav_records
FROM nav_history
GROUP BY amfi_code, strftime('%Y', date)
ORDER BY amfi_code, nav_year;


-- 6.6 Daily NAV History for One Scheme
-- Change 100016 to another AMFI code when required.

SELECT
    amfi_code,
    date,
    nav
FROM nav_history
WHERE amfi_code = 100016
ORDER BY date ASC;



-- ============================================================
-- QUERY 07: MUTUAL FUND RISK AND PERFORMANCE ANALYSIS
-- Table: scheme_performance
-- ============================================================

-- 7.1 Risk Grade Distribution
-- Understand how schemes are distributed across risk grades.

SELECT
    risk_grade,
    COUNT(*) AS total_schemes,
    ROUND(AVG(return_3yr_pct), 2) AS avg_3yr_return_pct,
    ROUND(AVG(sharpe_ratio), 3) AS avg_sharpe_ratio,
    ROUND(AVG(std_dev_ann_pct), 2) AS avg_annual_std_dev_pct,
    ROUND(AVG(max_drawdown_pct), 2) AS avg_max_drawdown_pct
FROM scheme_performance
GROUP BY risk_grade
ORDER BY total_schemes DESC;


-- 7.2 Top 10 Schemes by 3-Year Returns

SELECT
    amfi_code,
    scheme_name,
    fund_house,
    category,
    return_1yr_pct,
    return_3yr_pct,
    return_5yr_pct,
    risk_grade
FROM scheme_performance
WHERE return_3yr_pct IS NOT NULL
ORDER BY return_3yr_pct DESC
LIMIT 10;


-- 7.3 Top 10 Schemes by Sharpe Ratio
-- Higher Sharpe generally indicates better return per unit of total risk.

SELECT
    amfi_code,
    scheme_name,
    category,
    return_3yr_pct,
    sharpe_ratio,
    std_dev_ann_pct,
    risk_grade
FROM scheme_performance
WHERE sharpe_ratio IS NOT NULL
ORDER BY sharpe_ratio DESC
LIMIT 10;


-- 7.4 Top 10 Schemes by Sortino Ratio
-- Sortino focuses on downside risk rather than total volatility.

SELECT
    amfi_code,
    scheme_name,
    category,
    return_3yr_pct,
    sortino_ratio,
    max_drawdown_pct,
    risk_grade
FROM scheme_performance
WHERE sortino_ratio IS NOT NULL
ORDER BY sortino_ratio DESC
LIMIT 10;


-- 7.5 Alpha Analysis
-- Positive alpha indicates outperformance relative to the model benchmark.

SELECT
    amfi_code,
    scheme_name,
    fund_house,
    category,
    return_3yr_pct,
    benchmark_3yr_pct,
    alpha,
    beta,
    risk_grade
FROM scheme_performance
WHERE alpha IS NOT NULL
ORDER BY alpha DESC
LIMIT 10;


-- 7.6 Beta and Volatility Analysis
-- Compare market sensitivity and annualised standard deviation.

SELECT
    amfi_code,
    scheme_name,
    category,
    beta,
    std_dev_ann_pct,
    return_3yr_pct,
    risk_grade
FROM scheme_performance
WHERE beta IS NOT NULL
  AND std_dev_ann_pct IS NOT NULL
ORDER BY beta DESC
LIMIT 10;


-- 7.7 Maximum Drawdown Analysis
-- ABS() helps rank drawdown by magnitude whether values are
-- stored as positive percentages or negative percentages.

SELECT
    amfi_code,
    scheme_name,
    category,
    max_drawdown_pct,
    std_dev_ann_pct,
    return_3yr_pct,
    risk_grade
FROM scheme_performance
WHERE max_drawdown_pct IS NOT NULL
ORDER BY ABS(max_drawdown_pct) DESC
LIMIT 10;


-- 7.8 Returns Compared with Benchmark
-- Compare each scheme's 3-year return with its benchmark return.

SELECT
    amfi_code,
    scheme_name,
    category,
    return_3yr_pct,
    benchmark_3yr_pct,
    ROUND(return_3yr_pct - benchmark_3yr_pct, 2)
        AS return_difference_pct,
    alpha,
    risk_grade
FROM scheme_performance
WHERE return_3yr_pct IS NOT NULL
  AND benchmark_3yr_pct IS NOT NULL
ORDER BY return_difference_pct DESC
LIMIT 15;


-- 7.9 Average Returns by Mutual Fund Category

SELECT
    category,
    COUNT(*) AS total_schemes,
    ROUND(AVG(return_1yr_pct), 2) AS avg_1yr_return_pct,
    ROUND(AVG(return_3yr_pct), 2) AS avg_3yr_return_pct,
    ROUND(AVG(return_5yr_pct), 2) AS avg_5yr_return_pct,
    ROUND(AVG(sharpe_ratio), 3) AS avg_sharpe_ratio,
    ROUND(AVG(std_dev_ann_pct), 2) AS avg_std_dev_pct
FROM scheme_performance
GROUP BY category
ORDER BY avg_3yr_return_pct DESC;


-- 7.10 Overall Risk and Performance Summary

SELECT
    COUNT(*) AS total_schemes,
    ROUND(AVG(return_1yr_pct), 2) AS avg_1yr_return_pct,
    ROUND(AVG(return_3yr_pct), 2) AS avg_3yr_return_pct,
    ROUND(AVG(return_5yr_pct), 2) AS avg_5yr_return_pct,
    ROUND(AVG(alpha), 3) AS avg_alpha,
    ROUND(AVG(beta), 3) AS avg_beta,
    ROUND(AVG(sharpe_ratio), 3) AS avg_sharpe_ratio,
    ROUND(AVG(sortino_ratio), 3) AS avg_sortino_ratio,
    ROUND(AVG(std_dev_ann_pct), 2) AS avg_std_dev_pct,
    ROUND(AVG(max_drawdown_pct), 2) AS avg_max_drawdown_pct
FROM scheme_performance;


-- ============================================================
-- QUERY 08: FUND HOUSE AND AUM ANALYSIS
-- Table: aum_by_fund_house
-- ============================================================


-- 8.1 Top 10 Fund Houses by Latest AUM

SELECT
    fund_house,
    date,
    aum_crore,
    aum_lakh_crore,
    num_schemes
FROM aum_by_fund_house
WHERE date = (
    SELECT MAX(date)
    FROM aum_by_fund_house
)
ORDER BY aum_crore DESC
LIMIT 10;


-- 8.2 AUM Market Share by Fund House
-- Share is calculated within this dataset, not the entire Indian market.

SELECT
    fund_house,
    aum_crore,
    ROUND(
        aum_crore * 100.0 /
        SUM(aum_crore) OVER (),
        2
    ) AS aum_share_pct
FROM aum_by_fund_house
WHERE date = (
    SELECT MAX(date)
    FROM aum_by_fund_house
)
ORDER BY aum_crore DESC;


-- 8.3 Fund Houses with the Highest Number of Schemes

SELECT
    fund_house,
    date,
    num_schemes,
    aum_crore
FROM aum_by_fund_house
WHERE date = (
    SELECT MAX(date)
    FROM aum_by_fund_house
)
ORDER BY num_schemes DESC
LIMIT 10;


-- 8.4 Total AUM Across All Fund Houses by Date

SELECT
    date,
    COUNT(*) AS total_fund_houses,
    SUM(num_schemes) AS total_schemes,
    ROUND(SUM(aum_crore), 2) AS total_aum_crore,
    ROUND(SUM(aum_lakh_crore), 2) AS total_aum_lakh_crore
FROM aum_by_fund_house
GROUP BY date
ORDER BY date;


-- 8.5 AUM Growth: Earliest Date vs Latest Date
-- Compare each fund house across the available date range.

WITH date_limits AS (
    SELECT
        MIN(date) AS first_date,
        MAX(date) AS latest_date
    FROM aum_by_fund_house
),
first_snapshot AS (
    SELECT a.*
    FROM aum_by_fund_house a
    CROSS JOIN date_limits d
    WHERE a.date = d.first_date
),
latest_snapshot AS (
    SELECT a.*
    FROM aum_by_fund_house a
    CROSS JOIN date_limits d
    WHERE a.date = d.latest_date
)
SELECT
    l.fund_house,
    f.date AS first_date,
    l.date AS latest_date,
    f.aum_crore AS first_aum_crore,
    l.aum_crore AS latest_aum_crore,
    ROUND(
        l.aum_crore - f.aum_crore,
        2
    ) AS aum_change_crore,
    ROUND(
        (l.aum_crore - f.aum_crore) * 100.0 /
        NULLIF(f.aum_crore, 0),
        2
    ) AS aum_growth_pct
FROM latest_snapshot l
JOIN first_snapshot f
    ON l.fund_house = f.fund_house
ORDER BY aum_growth_pct DESC;


-- 8.6 Top 10 Fund Houses by Absolute AUM Increase

WITH date_limits AS (
    SELECT
        MIN(date) AS first_date,
        MAX(date) AS latest_date
    FROM aum_by_fund_house
),
first_snapshot AS (
    SELECT a.*
    FROM aum_by_fund_house a
    CROSS JOIN date_limits d
    WHERE a.date = d.first_date
),
latest_snapshot AS (
    SELECT a.*
    FROM aum_by_fund_house a
    CROSS JOIN date_limits d
    WHERE a.date = d.latest_date
)
SELECT
    l.fund_house,
    ROUND(f.aum_crore, 2) AS first_aum_crore,
    ROUND(l.aum_crore, 2) AS latest_aum_crore,
    ROUND(l.aum_crore - f.aum_crore, 2)
        AS aum_increase_crore
FROM latest_snapshot l
JOIN first_snapshot f
    ON l.fund_house = f.fund_house
ORDER BY aum_increase_crore DESC
LIMIT 10;


-- 8.7 AUM Trend of the Top 5 Latest Fund Houses

WITH latest_date AS (
    SELECT MAX(date) AS date
    FROM aum_by_fund_house
),
top_fund_houses AS (
    SELECT fund_house
    FROM aum_by_fund_house
    WHERE date = (SELECT date FROM latest_date)
    ORDER BY aum_crore DESC
    LIMIT 5
)
SELECT
    a.date,
    a.fund_house,
    a.aum_crore,
    a.aum_lakh_crore,
    a.num_schemes
FROM aum_by_fund_house a
JOIN top_fund_houses t
    ON a.fund_house = t.fund_house
ORDER BY a.fund_house, a.date;


-- 8.8 Average AUM and Scheme Count by Fund House

SELECT
    fund_house,
    COUNT(DISTINCT date) AS available_snapshots,
    ROUND(AVG(aum_crore), 2) AS average_aum_crore,
    ROUND(AVG(num_schemes), 2) AS average_num_schemes,
    ROUND(MAX(aum_crore), 2) AS highest_recorded_aum_crore
FROM aum_by_fund_house
GROUP BY fund_house
ORDER BY average_aum_crore DESC;


-- 8.9 Overall AUM Summary for Latest Available Date

SELECT
    date,
    COUNT(*) AS total_fund_houses,
    SUM(num_schemes) AS total_schemes,
    ROUND(SUM(aum_crore), 2) AS total_aum_crore,
    ROUND(SUM(aum_lakh_crore), 2) AS total_aum_lakh_crore,
    ROUND(AVG(aum_crore), 2) AS average_aum_per_fund_house
FROM aum_by_fund_house
WHERE date = (
    SELECT MAX(date)
    FROM aum_by_fund_house
)
GROUP BY date;



-- ============================================================
-- QUERY 09: MUTUAL FUND CATEGORY-WISE INFLOW ANALYSIS
-- Table: category_inflows
-- ============================================================

-- 9.1 Total net inflow by category
SELECT
    category,
    COUNT(*) AS months_recorded,
    ROUND(SUM(net_inflow_crore), 2) AS total_net_inflow_crore,
    ROUND(AVG(net_inflow_crore), 2) AS average_monthly_inflow_crore
FROM category_inflows
GROUP BY category
ORDER BY total_net_inflow_crore DESC;


-- 9.2 Top 10 categories by total net inflow
SELECT
    category,
    ROUND(SUM(net_inflow_crore), 2) AS total_net_inflow_crore
FROM category_inflows
GROUP BY category
ORDER BY total_net_inflow_crore DESC
LIMIT 10;


-- 9.3 Monthly inflow trend by category
SELECT
    month,
    category,
    net_inflow_crore
FROM category_inflows
ORDER BY month ASC, net_inflow_crore DESC;


-- 9.4 Total net inflow across all categories by month
SELECT
    month,
    COUNT(*) AS categories_recorded,
    ROUND(SUM(net_inflow_crore), 2) AS total_net_inflow_crore
FROM category_inflows
GROUP BY month
ORDER BY month ASC;


-- 9.5 Highest and lowest monthly inflow for each category
SELECT
    category,
    ROUND(MAX(net_inflow_crore), 2) AS highest_monthly_inflow_crore,
    ROUND(MIN(net_inflow_crore), 2) AS lowest_monthly_inflow_crore,
    ROUND(AVG(net_inflow_crore), 2) AS average_monthly_inflow_crore
FROM category_inflows
GROUP BY category
ORDER BY average_monthly_inflow_crore DESC;


-- 9.6 Positive and negative inflow months by category
SELECT
    category,
    COUNT(*) AS total_months,
    SUM(CASE WHEN net_inflow_crore > 0 THEN 1 ELSE 0 END)
        AS positive_inflow_months,
    SUM(CASE WHEN net_inflow_crore < 0 THEN 1 ELSE 0 END)
        AS negative_inflow_months,
    SUM(CASE WHEN net_inflow_crore = 0 THEN 1 ELSE 0 END)
        AS zero_inflow_months
FROM category_inflows
GROUP BY category
ORDER BY positive_inflow_months DESC;


-- 9.7 Category contribution to overall net inflows
SELECT
    category,
    ROUND(SUM(net_inflow_crore), 2) AS category_net_inflow_crore,
    ROUND(
        100.0 * SUM(net_inflow_crore) /
        NULLIF((SELECT SUM(net_inflow_crore) FROM category_inflows), 0),
        2
    ) AS contribution_pct
FROM category_inflows
GROUP BY category
ORDER BY category_net_inflow_crore DESC;


-- 9.8 Latest month's category-wise inflows
SELECT
    month,
    category,
    net_inflow_crore
FROM category_inflows
WHERE month = (SELECT MAX(month) FROM category_inflows)
ORDER BY net_inflow_crore DESC;


-- 9.9 Overall category inflow summary
SELECT
    COUNT(*) AS total_records,
    COUNT(DISTINCT category) AS total_categories,
    COUNT(DISTINCT month) AS total_months,
    ROUND(SUM(net_inflow_crore), 2) AS overall_net_inflow_crore,
    ROUND(AVG(net_inflow_crore), 2) AS average_category_monthly_inflow_crore,
    ROUND(MAX(net_inflow_crore), 2) AS highest_recorded_inflow_crore,
    ROUND(MIN(net_inflow_crore), 2) AS lowest_recorded_inflow_crore
FROM category_inflows;


-- ============================================================
-- QUERY 10: INVESTOR SEGMENTATION AND BEHAVIOUR ANALYSIS
-- Table: investor_transactions
-- ============================================================

-- 10.1 Investor segmentation by annual income
SELECT
    CASE
        WHEN annual_income_lakh IS NULL THEN 'Unknown'
        WHEN annual_income_lakh <= 3 THEN 'Up to 3 Lakh'
        WHEN annual_income_lakh <= 6 THEN '3-6 Lakh'
        WHEN annual_income_lakh <= 10 THEN '6-10 Lakh'
        WHEN annual_income_lakh <= 15 THEN '10-15 Lakh'
        ELSE 'Above 15 Lakh'
    END AS income_group,
    COUNT(*) AS total_transactions,
    COUNT(DISTINCT investor_id) AS unique_investors,
    ROUND(SUM(amount_inr), 2) AS total_transaction_amount_inr,
    ROUND(AVG(amount_inr), 2) AS average_transaction_amount_inr
FROM investor_transactions
GROUP BY income_group
ORDER BY total_transaction_amount_inr DESC;


-- 10.2 Investor activity segmentation by transaction frequency
WITH investor_activity AS (
    SELECT
        investor_id,
        COUNT(*) AS transaction_count,
        SUM(amount_inr) AS total_transaction_amount
    FROM investor_transactions
    GROUP BY investor_id
)
SELECT
    CASE
        WHEN transaction_count = 1 THEN 'One Transaction'
        WHEN transaction_count BETWEEN 2 AND 5 THEN '2-5 Transactions'
        WHEN transaction_count BETWEEN 6 AND 10 THEN '6-10 Transactions'
        ELSE 'More Than 10 Transactions'
    END AS activity_group,
    COUNT(*) AS total_investors,
    ROUND(AVG(transaction_count), 2) AS average_transactions_per_investor,
    ROUND(AVG(total_transaction_amount), 2) AS average_transaction_amount_per_investor,
    ROUND(SUM(total_transaction_amount), 2) AS total_transaction_amount_inr
FROM investor_activity
GROUP BY activity_group
ORDER BY total_investors DESC;


-- 10.3 Average transaction amount by age group and gender
SELECT
    age_group,
    gender,
    COUNT(*) AS total_transactions,
    COUNT(DISTINCT investor_id) AS unique_investors,
    ROUND(AVG(amount_inr), 2) AS average_transaction_amount_inr,
    ROUND(SUM(amount_inr), 2) AS total_transaction_amount_inr
FROM investor_transactions
GROUP BY age_group, gender
ORDER BY age_group, gender;


-- 10.4 State-wise investor activity
SELECT
    state,
    COUNT(*) AS total_transactions,
    COUNT(DISTINCT investor_id) AS unique_investors,
    ROUND(SUM(amount_inr), 2) AS total_transaction_amount_inr,
    ROUND(AVG(amount_inr), 2) AS average_transaction_amount_inr
FROM investor_transactions
GROUP BY state
ORDER BY total_transaction_amount_inr DESC;


-- 10.5 Transaction type by age group
SELECT
    age_group,
    transaction_type,
    COUNT(*) AS total_transactions,
    ROUND(SUM(amount_inr), 2) AS total_transaction_amount_inr,
    ROUND(AVG(amount_inr), 2) AS average_transaction_amount_inr
FROM investor_transactions
GROUP BY age_group, transaction_type
ORDER BY age_group, total_transactions DESC;


-- 10.6 Payment mode preference by age group
SELECT
    age_group,
    payment_mode,
    COUNT(*) AS total_transactions,
    COUNT(DISTINCT investor_id) AS unique_investors,
    ROUND(SUM(amount_inr), 2) AS total_transaction_amount_inr
FROM investor_transactions
GROUP BY age_group, payment_mode
ORDER BY age_group, total_transactions DESC;


-- 10.7 KYC status by income group
SELECT
    CASE
        WHEN annual_income_lakh IS NULL THEN 'Unknown'
        WHEN annual_income_lakh <= 3 THEN 'Up to 3 Lakh'
        WHEN annual_income_lakh <= 6 THEN '3-6 Lakh'
        WHEN annual_income_lakh <= 10 THEN '6-10 Lakh'
        WHEN annual_income_lakh <= 15 THEN '10-15 Lakh'
        ELSE 'Above 15 Lakh'
    END AS income_group,
    kyc_status,
    COUNT(*) AS total_transactions,
    COUNT(DISTINCT investor_id) AS unique_investors
FROM investor_transactions
GROUP BY income_group, kyc_status
ORDER BY income_group, total_transactions DESC;


-- 10.8 Top 10 investors by total transaction amount
SELECT
    investor_id,
    COUNT(*) AS total_transactions,
    COUNT(DISTINCT transaction_type) AS transaction_types_used,
    ROUND(SUM(amount_inr), 2) AS total_transaction_amount_inr,
    ROUND(AVG(amount_inr), 2) AS average_transaction_amount_inr
FROM investor_transactions
GROUP BY investor_id
ORDER BY total_transaction_amount_inr DESC
LIMIT 10;


-- 10.9 Monthly investor activity
SELECT
    SUBSTR(transaction_date, 1, 7) AS transaction_month,
    COUNT(*) AS total_transactions,
    COUNT(DISTINCT investor_id) AS active_investors,
    ROUND(SUM(amount_inr), 2) AS total_transaction_amount_inr,
    ROUND(AVG(amount_inr), 2) AS average_transaction_amount_inr
FROM investor_transactions
GROUP BY SUBSTR(transaction_date, 1, 7)
ORDER BY transaction_month;


-- 10.10 Overall investor behaviour summary
SELECT
    COUNT(*) AS total_transactions,
    COUNT(DISTINCT investor_id) AS total_unique_investors,
    COUNT(DISTINCT state) AS states_covered,
    COUNT(DISTINCT age_group) AS age_groups_covered,
    ROUND(SUM(amount_inr), 2) AS total_transaction_amount_inr,
    ROUND(AVG(amount_inr), 2) AS average_transaction_amount_inr,
    ROUND(
        COUNT(*) * 1.0 / COUNT(DISTINCT investor_id), 2
    ) AS average_transactions_per_investor
FROM investor_transactions;



-- ============================================================
-- QUERY 11: MUTUAL FUND SCHEME AND INVESTOR TRANSACTION ANALYSIS
-- Tables: investor_transactions, fund_master
-- Join: amfi_code
-- ============================================================

-- 11.1 Top 10 schemes by total transaction value
SELECT
    f.amfi_code,
    f.scheme_name,
    f.fund_house,
    f.category,
    COUNT(t.transaction_id) AS total_transactions,
    COUNT(DISTINCT t.investor_id) AS unique_investors,
    ROUND(SUM(t.amount_inr), 2) AS total_transaction_amount_inr,
    ROUND(AVG(t.amount_inr), 2) AS average_transaction_amount_inr
FROM investor_transactions t
INNER JOIN fund_master f
    ON t.amfi_code = f.amfi_code
GROUP BY f.amfi_code, f.scheme_name, f.fund_house, f.category
ORDER BY total_transaction_amount_inr DESC
LIMIT 10;


-- 11.2 Top 10 schemes by unique investor participation
SELECT
    f.amfi_code,
    f.scheme_name,
    f.fund_house,
    f.category,
    COUNT(DISTINCT t.investor_id) AS unique_investors,
    COUNT(t.transaction_id) AS total_transactions,
    ROUND(SUM(t.amount_inr), 2) AS total_transaction_amount_inr
FROM investor_transactions t
INNER JOIN fund_master f
    ON t.amfi_code = f.amfi_code
GROUP BY f.amfi_code, f.scheme_name, f.fund_house, f.category
ORDER BY unique_investors DESC
LIMIT 10;


-- 11.3 Fund-house-wise transaction analysis
SELECT
    f.fund_house,
    COUNT(t.transaction_id) AS total_transactions,
    COUNT(DISTINCT t.investor_id) AS unique_investors,
    COUNT(DISTINCT f.amfi_code) AS schemes_involved,
    ROUND(SUM(t.amount_inr), 2) AS total_transaction_amount_inr,
    ROUND(AVG(t.amount_inr), 2) AS average_transaction_amount_inr
FROM investor_transactions t
INNER JOIN fund_master f
    ON t.amfi_code = f.amfi_code
GROUP BY f.fund_house
ORDER BY total_transaction_amount_inr DESC;


-- 11.4 Scheme-wise transaction type analysis
SELECT
    f.scheme_name,
    f.fund_house,
    t.transaction_type,
    COUNT(t.transaction_id) AS total_transactions,
    ROUND(SUM(t.amount_inr), 2) AS total_transaction_amount_inr,
    ROUND(AVG(t.amount_inr), 2) AS average_transaction_amount_inr
FROM investor_transactions t
INNER JOIN fund_master f
    ON t.amfi_code = f.amfi_code
GROUP BY f.amfi_code, f.scheme_name, f.fund_house, t.transaction_type
ORDER BY f.scheme_name, total_transactions DESC;


-- 11.5 Category-wise scheme transaction analysis
SELECT
    f.category,
    f.sub_category,
    COUNT(t.transaction_id) AS total_transactions,
    COUNT(DISTINCT t.investor_id) AS unique_investors,
    COUNT(DISTINCT f.amfi_code) AS schemes_involved,
    ROUND(SUM(t.amount_inr), 2) AS total_transaction_amount_inr,
    ROUND(AVG(t.amount_inr), 2) AS average_transaction_amount_inr
FROM investor_transactions t
INNER JOIN fund_master f
    ON t.amfi_code = f.amfi_code
GROUP BY f.category, f.sub_category
ORDER BY total_transaction_amount_inr DESC;


-- 11.6 Top 10 schemes by transaction frequency
SELECT
    f.scheme_name,
    f.fund_house,
    COUNT(t.transaction_id) AS total_transactions,
    COUNT(DISTINCT t.investor_id) AS unique_investors,
    ROUND(
        1.0 * COUNT(t.transaction_id) /
        NULLIF(COUNT(DISTINCT t.investor_id), 0), 2
    ) AS transactions_per_investor
FROM investor_transactions t
INNER JOIN fund_master f
    ON t.amfi_code = f.amfi_code
GROUP BY f.amfi_code, f.scheme_name, f.fund_house
ORDER BY total_transactions DESC
LIMIT 10;


-- 11.7 Regular vs Direct plan transaction analysis
SELECT
    f.plan,
    COUNT(t.transaction_id) AS total_transactions,
    COUNT(DISTINCT t.investor_id) AS unique_investors,
    ROUND(SUM(t.amount_inr), 2) AS total_transaction_amount_inr,
    ROUND(AVG(t.amount_inr), 2) AS average_transaction_amount_inr
FROM investor_transactions t
INNER JOIN fund_master f
    ON t.amfi_code = f.amfi_code
GROUP BY f.plan
ORDER BY total_transaction_amount_inr DESC;


-- 11.8 Monthly transaction value by fund house
SELECT
    SUBSTR(t.transaction_date, 1, 7) AS transaction_month,
    f.fund_house,
    COUNT(t.transaction_id) AS total_transactions,
    ROUND(SUM(t.amount_inr), 2) AS total_transaction_amount_inr
FROM investor_transactions t
INNER JOIN fund_master f
    ON t.amfi_code = f.amfi_code
GROUP BY SUBSTR(t.transaction_date, 1, 7), f.fund_house
ORDER BY transaction_month, total_transaction_amount_inr DESC;


-- 11.9 Top schemes by average transaction amount
SELECT
    f.scheme_name,
    f.fund_house,
    f.category,
    COUNT(t.transaction_id) AS total_transactions,
    ROUND(AVG(t.amount_inr), 2) AS average_transaction_amount_inr,
    ROUND(SUM(t.amount_inr), 2) AS total_transaction_amount_inr
FROM investor_transactions t
INNER JOIN fund_master f
    ON t.amfi_code = f.amfi_code
GROUP BY f.amfi_code, f.scheme_name, f.fund_house, f.category
ORDER BY average_transaction_amount_inr DESC
LIMIT 10;


-- 11.10 Overall scheme transaction summary
SELECT
    COUNT(t.transaction_id) AS total_transactions,
    COUNT(DISTINCT t.investor_id) AS total_unique_investors,
    COUNT(DISTINCT f.amfi_code) AS schemes_with_transactions,
    COUNT(DISTINCT f.fund_house) AS fund_houses_involved,
    COUNT(DISTINCT f.category) AS categories_involved,
    ROUND(SUM(t.amount_inr), 2) AS total_transaction_amount_inr,
    ROUND(AVG(t.amount_inr), 2) AS average_transaction_amount_inr
FROM investor_transactions t
INNER JOIN fund_master f
    ON t.amfi_code = f.amfi_code;


-- ============================================================
-- QUERY 12: MUTUAL FUND PERFORMANCE VS INVESTOR BEHAVIOUR
-- Tables: scheme_performance, investor_transactions, fund_master
-- Join key: amfi_code
-- ============================================================

-- 12.1 Scheme-level performance and investor activity
SELECT
    f.amfi_code,
    f.scheme_name,
    f.fund_house,
    f.category,
    f.sub_category,
    p.return_1yr_pct,
    p.return_3yr_pct,
    p.return_5yr_pct,
    p.sharpe_ratio,
    p.beta,
    p.std_dev_ann_pct,
    p.max_drawdown_pct,
    p.risk_grade,
    COUNT(t.transaction_id) AS total_transactions,
    COUNT(DISTINCT t.investor_id) AS unique_investors,
    ROUND(SUM(t.amount_inr), 2) AS total_transaction_amount_inr,
    ROUND(AVG(t.amount_inr), 2) AS average_transaction_amount_inr,
    SUM(CASE WHEN LOWER(t.transaction_type) = 'sip'
        THEN 1 ELSE 0 END) AS sip_transactions,
    SUM(CASE WHEN LOWER(t.transaction_type) = 'lumpsum'
        THEN 1 ELSE 0 END) AS lumpsum_transactions,
    SUM(CASE WHEN LOWER(t.transaction_type) = 'redemption'
        THEN 1 ELSE 0 END) AS redemption_transactions
FROM scheme_performance p
INNER JOIN fund_master f
    ON p.amfi_code = f.amfi_code
LEFT JOIN investor_transactions t
    ON f.amfi_code = t.amfi_code
GROUP BY
    f.amfi_code, f.scheme_name, f.fund_house,
    f.category, f.sub_category,
    p.return_1yr_pct, p.return_3yr_pct, p.return_5yr_pct,
    p.sharpe_ratio, p.beta, p.std_dev_ann_pct,
    p.max_drawdown_pct, p.risk_grade
ORDER BY total_transaction_amount_inr DESC;


-- 12.2 Top 10 schemes by 3-year return with investor activity
SELECT
    f.scheme_name,
    f.fund_house,
    f.sub_category,
    p.return_3yr_pct,
    p.risk_grade,
    COUNT(t.transaction_id) AS total_transactions,
    COUNT(DISTINCT t.investor_id) AS unique_investors,
    ROUND(SUM(t.amount_inr), 2) AS total_transaction_amount_inr
FROM scheme_performance p
INNER JOIN fund_master f
    ON p.amfi_code = f.amfi_code
LEFT JOIN investor_transactions t
    ON f.amfi_code = t.amfi_code
GROUP BY
    f.amfi_code, f.scheme_name, f.fund_house,
    f.sub_category, p.return_3yr_pct, p.risk_grade
ORDER BY p.return_3yr_pct DESC
LIMIT 10;


-- 12.3 Investor activity grouped by risk grade
SELECT
    p.risk_grade,
    COUNT(DISTINCT f.amfi_code) AS schemes_count,
    COUNT(t.transaction_id) AS total_transactions,
    COUNT(DISTINCT t.investor_id) AS unique_investors,
    ROUND(SUM(t.amount_inr), 2) AS total_transaction_amount_inr,
    ROUND(AVG(t.amount_inr), 2) AS average_transaction_amount_inr,
    ROUND(AVG(p.return_3yr_pct), 2) AS average_3yr_return_pct,
    ROUND(AVG(p.sharpe_ratio), 2) AS average_sharpe_ratio,
    ROUND(AVG(p.std_dev_ann_pct), 2) AS average_volatility_pct
FROM scheme_performance p
INNER JOIN fund_master f
    ON p.amfi_code = f.amfi_code
LEFT JOIN investor_transactions t
    ON f.amfi_code = t.amfi_code
GROUP BY p.risk_grade
ORDER BY total_transaction_amount_inr DESC;


-- 12.4 Category-wise performance and investor activity
SELECT
    f.category,
    f.sub_category,
    COUNT(DISTINCT f.amfi_code) AS schemes_count,
    COUNT(t.transaction_id) AS total_transactions,
    COUNT(DISTINCT t.investor_id) AS unique_investors,
    ROUND(SUM(t.amount_inr), 2) AS total_transaction_amount_inr,
    ROUND(AVG(p.return_3yr_pct), 2) AS average_3yr_return_pct,
    ROUND(AVG(p.sharpe_ratio), 2) AS average_sharpe_ratio,
    ROUND(AVG(p.std_dev_ann_pct), 2) AS average_volatility_pct
FROM scheme_performance p
INNER JOIN fund_master f
    ON p.amfi_code = f.amfi_code
LEFT JOIN investor_transactions t
    ON f.amfi_code = t.amfi_code
GROUP BY f.category, f.sub_category
ORDER BY total_transaction_amount_inr DESC;


-- 12.5 Scheme-level data for correlation analysis
SELECT
    f.amfi_code,
    f.scheme_name,
    p.return_3yr_pct,
    p.return_5yr_pct,
    p.sharpe_ratio,
    p.std_dev_ann_pct,
    COUNT(t.transaction_id) AS total_transactions,
    COUNT(DISTINCT t.investor_id) AS unique_investors,
    ROUND(SUM(t.amount_inr), 2) AS total_transaction_amount_inr
FROM scheme_performance p
INNER JOIN fund_master f
    ON p.amfi_code = f.amfi_code
LEFT JOIN investor_transactions t
    ON f.amfi_code = t.amfi_code
GROUP BY
    f.amfi_code, f.scheme_name,
    p.return_3yr_pct, p.return_5yr_pct,
    p.sharpe_ratio, p.std_dev_ann_pct
ORDER BY p.return_3yr_pct DESC;


-- 12.6 Schemes with high returns but comparatively low activity
SELECT
    f.scheme_name,
    f.fund_house,
    f.sub_category,
    p.return_3yr_pct,
    p.risk_grade,
    COUNT(t.transaction_id) AS total_transactions,
    COUNT(DISTINCT t.investor_id) AS unique_investors,
    ROUND(SUM(t.amount_inr), 2) AS total_transaction_amount_inr
FROM scheme_performance p
INNER JOIN fund_master f
    ON p.amfi_code = f.amfi_code
LEFT JOIN investor_transactions t
    ON f.amfi_code = t.amfi_code
GROUP BY
    f.amfi_code, f.scheme_name, f.fund_house,
    f.sub_category, p.return_3yr_pct, p.risk_grade
ORDER BY p.return_3yr_pct DESC, total_transactions ASC
LIMIT 10;


-- 12.7 Overall performance and investor activity summary
SELECT
    COUNT(DISTINCT f.amfi_code) AS total_schemes,
    COUNT(DISTINCT t.transaction_id) AS total_transactions,
    COUNT(DISTINCT t.investor_id) AS unique_investors,
    ROUND(AVG(p.return_3yr_pct), 2) AS average_3yr_return_pct,
    ROUND(AVG(p.return_5yr_pct), 2) AS average_5yr_return_pct,
    ROUND(AVG(p.sharpe_ratio), 2) AS average_sharpe_ratio,
    ROUND(AVG(p.std_dev_ann_pct), 2) AS average_volatility_pct,
    ROUND(SUM(t.amount_inr), 2) AS total_transaction_amount_inr
FROM scheme_performance p
INNER JOIN fund_master f
    ON p.amfi_code = f.amfi_code
LEFT JOIN investor_transactions t
    ON f.amfi_code = t.amfi_code;


-- ============================================================
-- QUERY 13: PORTFOLIO HOLDINGS AND SECTOR ALLOCATION ANALYSIS
-- ============================================================

-- 13.1 Portfolio holdings overview
SELECT
    portfolio_date,
    COUNT(*) AS total_holding_records,
    COUNT(DISTINCT amfi_code) AS total_schemes,
    COUNT(DISTINCT stock_symbol) AS unique_stocks,
    COUNT(DISTINCT sector) AS total_sectors,
    ROUND(AVG(weight_pct), 2) AS average_holding_weight_pct,
    ROUND(SUM(market_value_cr), 2) AS total_recorded_market_value_cr
FROM portfolio_holdings
GROUP BY portfolio_date
ORDER BY portfolio_date DESC;


-- 13.2 Sector-wise portfolio allocation
SELECT
    sector,
    COUNT(*) AS total_holding_records,
    COUNT(DISTINCT amfi_code) AS schemes_holding_sector,
    ROUND(AVG(weight_pct), 2) AS average_weight_pct,
    ROUND(AVG(market_value_cr), 2) AS average_holding_market_value_cr,
    ROUND(SUM(market_value_cr), 2) AS total_recorded_market_value_cr
FROM portfolio_holdings
GROUP BY sector
ORDER BY average_weight_pct DESC;


-- 13.3 Top 10 stock holdings by average portfolio weight
SELECT
    stock_symbol,
    stock_name,
    sector,
    COUNT(DISTINCT amfi_code) AS schemes_holding_stock,
    ROUND(AVG(weight_pct), 2) AS average_weight_pct,
    ROUND(AVG(market_value_cr), 2) AS average_market_value_cr
FROM portfolio_holdings
GROUP BY stock_symbol, stock_name, sector
ORDER BY average_weight_pct DESC
LIMIT 10;


-- 13.4 Most commonly held stocks across schemes
SELECT
    stock_symbol,
    stock_name,
    sector,
    COUNT(DISTINCT amfi_code) AS number_of_schemes,
    ROUND(AVG(weight_pct), 2) AS average_weight_pct
FROM portfolio_holdings
GROUP BY stock_symbol, stock_name, sector
ORDER BY number_of_schemes DESC, average_weight_pct DESC
LIMIT 10;


-- 13.5 Top 10 holdings by recorded market value
SELECT
    stock_symbol,
    stock_name,
    sector,
    COUNT(DISTINCT amfi_code) AS number_of_schemes,
    ROUND(SUM(market_value_cr), 2) AS total_recorded_market_value_cr,
    ROUND(AVG(market_value_cr), 2) AS average_market_value_cr
FROM portfolio_holdings
GROUP BY stock_symbol, stock_name, sector
ORDER BY total_recorded_market_value_cr DESC
LIMIT 10;


-- 13.6 Scheme-wise portfolio diversification and concentration
SELECT
    p.amfi_code,
    f.scheme_name,
    f.fund_house,
    COUNT(*) AS number_of_stock_holdings,
    COUNT(DISTINCT p.sector) AS number_of_sectors,
    ROUND(MAX(p.weight_pct), 2) AS highest_single_stock_weight_pct,
    ROUND(SUM(p.weight_pct), 2) AS total_recorded_weight_pct,
    ROUND(SUM(p.market_value_cr), 2) AS total_recorded_market_value_cr
FROM portfolio_holdings p
LEFT JOIN fund_master f
    ON p.amfi_code = f.amfi_code
GROUP BY p.amfi_code, f.scheme_name, f.fund_house
ORDER BY highest_single_stock_weight_pct DESC;


-- 13.7 Sector allocation within each mutual fund scheme
SELECT
    p.amfi_code,
    f.scheme_name,
    p.sector,
    COUNT(*) AS stock_count,
    ROUND(SUM(p.weight_pct), 2) AS sector_weight_pct,
    ROUND(SUM(p.market_value_cr), 2) AS sector_market_value_cr
FROM portfolio_holdings p
LEFT JOIN fund_master f
    ON p.amfi_code = f.amfi_code
GROUP BY p.amfi_code, f.scheme_name, p.sector
ORDER BY p.amfi_code, sector_weight_pct DESC;


-- 13.8 Stocks with the highest number of portfolio appearances
SELECT
    stock_symbol,
    stock_name,
    COUNT(*) AS holding_records,
    COUNT(DISTINCT amfi_code) AS schemes_holding_stock,
    COUNT(DISTINCT sector) AS sector_count,
    ROUND(AVG(weight_pct), 2) AS average_weight_pct
FROM portfolio_holdings
GROUP BY stock_symbol, stock_name
ORDER BY schemes_holding_stock DESC, holding_records DESC
LIMIT 15;


-- 13.9 Overall portfolio holdings summary
SELECT
    COUNT(*) AS total_holding_records,
    COUNT(DISTINCT amfi_code) AS total_schemes,
    COUNT(DISTINCT stock_symbol) AS unique_stocks,
    COUNT(DISTINCT sector) AS unique_sectors,
    COUNT(DISTINCT portfolio_date) AS portfolio_dates,
    MIN(portfolio_date) AS earliest_portfolio_date,
    MAX(portfolio_date) AS latest_portfolio_date,
    ROUND(AVG(weight_pct), 2) AS average_holding_weight_pct,
    ROUND(AVG(market_value_cr), 2) AS average_holding_market_value_cr
FROM portfolio_holdings;



-- ============================================================
-- QUERY 14: EXPENSE RATIO AND COST EFFICIENCY ANALYSIS
-- ============================================================

-- 14.1 Overall expense ratio summary
SELECT
    COUNT(*) AS total_schemes,
    ROUND(AVG(expense_ratio_pct), 3) AS average_expense_ratio_pct,
    ROUND(MIN(expense_ratio_pct), 3) AS minimum_expense_ratio_pct,
    ROUND(MAX(expense_ratio_pct), 3) AS maximum_expense_ratio_pct
FROM fund_master;


-- 14.2 Expense ratio comparison: Direct vs Regular
SELECT
    plan,
    COUNT(*) AS total_schemes,
    ROUND(AVG(expense_ratio_pct), 3) AS average_expense_ratio_pct,
    ROUND(MIN(expense_ratio_pct), 3) AS minimum_expense_ratio_pct,
    ROUND(MAX(expense_ratio_pct), 3) AS maximum_expense_ratio_pct
FROM fund_master
GROUP BY plan
ORDER BY average_expense_ratio_pct;


-- 14.3 Schemes with the lowest expense ratios
SELECT
    amfi_code,
    scheme_name,
    fund_house,
    category,
    sub_category,
    plan,
    expense_ratio_pct
FROM fund_master
WHERE expense_ratio_pct IS NOT NULL
ORDER BY expense_ratio_pct ASC
LIMIT 10;


-- 14.4 Schemes with the highest expense ratios
SELECT
    amfi_code,
    scheme_name,
    fund_house,
    category,
    sub_category,
    plan,
    expense_ratio_pct
FROM fund_master
WHERE expense_ratio_pct IS NOT NULL
ORDER BY expense_ratio_pct DESC
LIMIT 10;


-- 14.5 Expense ratio compared with scheme returns
SELECT
    f.amfi_code,
    f.scheme_name,
    f.fund_house,
    f.category,
    f.plan,
    f.expense_ratio_pct,
    p.return_1yr_pct,
    p.return_3yr_pct,
    p.return_5yr_pct,
    p.sharpe_ratio,
    p.risk_grade
FROM fund_master f
LEFT JOIN scheme_performance p
    ON f.amfi_code = p.amfi_code
ORDER BY f.expense_ratio_pct ASC;


-- 14.6 Category-wise expense ratio comparison
SELECT
    category,
    COUNT(*) AS total_schemes,
    ROUND(AVG(expense_ratio_pct), 3) AS average_expense_ratio_pct,
    ROUND(MIN(expense_ratio_pct), 3) AS minimum_expense_ratio_pct,
    ROUND(MAX(expense_ratio_pct), 3) AS maximum_expense_ratio_pct
FROM fund_master
GROUP BY category
ORDER BY average_expense_ratio_pct ASC;


-- 14.7 Expense ratio and investor transaction activity
WITH transaction_summary AS (
    SELECT
        amfi_code,
        COUNT(*) AS total_transactions,
        COUNT(DISTINCT investor_id) AS unique_investors,
        SUM(amount_inr) AS total_transaction_value_inr
    FROM investor_transactions
    GROUP BY amfi_code
)
SELECT
    f.amfi_code,
    f.scheme_name,
    f.fund_house,
    f.category,
    f.plan,
    f.expense_ratio_pct,
    COALESCE(t.total_transactions, 0) AS total_transactions,
    COALESCE(t.unique_investors, 0) AS unique_investors,
    ROUND(COALESCE(t.total_transaction_value_inr, 0), 2)
        AS total_transaction_value_inr
FROM fund_master f
LEFT JOIN transaction_summary t
    ON f.amfi_code = t.amfi_code
ORDER BY f.expense_ratio_pct ASC;


-- 14.8 Fund-house-wise expense ratio analysis
SELECT
    fund_house,
    COUNT(*) AS total_schemes,
    ROUND(AVG(expense_ratio_pct), 3) AS average_expense_ratio_pct,
    ROUND(MIN(expense_ratio_pct), 3) AS minimum_expense_ratio_pct,
    ROUND(MAX(expense_ratio_pct), 3) AS maximum_expense_ratio_pct
FROM fund_master
GROUP BY fund_house
ORDER BY average_expense_ratio_pct ASC;


-- ============================================================
-- END OF QUERY 14
-- ============================================================

-- ============================================================
-- QUERY 15: INTEGRATED MUTUAL FUND PERFORMANCE AND INVESTMENT
-- ANALYTICS
-- ============================================================

-- 15.1 Complete scheme-level analytical scorecard
WITH transaction_summary AS (
    SELECT
        amfi_code,
        COUNT(*) AS total_transactions,
        COUNT(DISTINCT investor_id) AS unique_investors,
        SUM(amount_inr) AS total_transaction_value_inr
    FROM investor_transactions
    GROUP BY amfi_code
),
holdings_summary AS (
    SELECT
        amfi_code,
        COUNT(*) AS stock_holdings,
        COUNT(DISTINCT sector) AS sectors_covered,
        MAX(weight_pct) AS highest_stock_weight_pct,
        SUM(market_value_cr) AS portfolio_market_value_cr
    FROM portfolio_holdings
    GROUP BY amfi_code
)
SELECT
    f.amfi_code,
    f.scheme_name,
    f.fund_house,
    f.category,
    f.sub_category,
    f.plan,
    f.expense_ratio_pct,
    p.return_1yr_pct,
    p.return_3yr_pct,
    p.return_5yr_pct,
    p.alpha,
    p.beta,
    p.sharpe_ratio,
    p.sortino_ratio,
    p.std_dev_ann_pct,
    p.max_drawdown_pct,
    p.risk_grade,
    COALESCE(t.total_transactions, 0) AS total_transactions,
    COALESCE(t.unique_investors, 0) AS unique_investors,
    ROUND(COALESCE(t.total_transaction_value_inr, 0), 2)
        AS total_transaction_value_inr,
    COALESCE(h.stock_holdings, 0) AS stock_holdings,
    COALESCE(h.sectors_covered, 0) AS sectors_covered,
    h.highest_stock_weight_pct,
    ROUND(COALESCE(h.portfolio_market_value_cr, 0), 2)
        AS portfolio_market_value_cr
FROM fund_master f
LEFT JOIN scheme_performance p
    ON f.amfi_code = p.amfi_code
LEFT JOIN transaction_summary t
    ON f.amfi_code = t.amfi_code
LEFT JOIN holdings_summary h
    ON f.amfi_code = h.amfi_code
ORDER BY p.return_3yr_pct DESC;


-- 15.2 Top 10 schemes by 3-year performance
SELECT
    f.scheme_name,
    f.fund_house,
    f.category,
    f.plan,
    p.return_3yr_pct,
    p.return_5yr_pct,
    p.risk_grade,
    p.sharpe_ratio,
    f.expense_ratio_pct
FROM fund_master f
INNER JOIN scheme_performance p
    ON f.amfi_code = p.amfi_code
ORDER BY p.return_3yr_pct DESC
LIMIT 10;


-- 15.3 Top schemes by risk-adjusted performance
SELECT
    f.scheme_name,
    f.fund_house,
    f.category,
    p.return_3yr_pct,
    p.sharpe_ratio,
    p.sortino_ratio,
    p.std_dev_ann_pct,
    p.max_drawdown_pct,
    p.risk_grade
FROM fund_master f
INNER JOIN scheme_performance p
    ON f.amfi_code = p.amfi_code
WHERE p.sharpe_ratio IS NOT NULL
ORDER BY p.sharpe_ratio DESC
LIMIT 10;


-- 15.4 Cost and performance comparison
SELECT
    f.scheme_name,
    f.fund_house,
    f.category,
    f.plan,
    f.expense_ratio_pct,
    p.return_3yr_pct,
    p.return_5yr_pct,
    p.sharpe_ratio,
    p.risk_grade
FROM fund_master f
INNER JOIN scheme_performance p
    ON f.amfi_code = p.amfi_code
ORDER BY f.expense_ratio_pct ASC, p.return_3yr_pct DESC
LIMIT 15;


-- 15.5 Investor activity by scheme category
WITH scheme_activity AS (
    SELECT
        f.amfi_code,
        f.category,
        COUNT(t.transaction_id) AS total_transactions,
        COUNT(DISTINCT t.investor_id) AS unique_investors,
        SUM(t.amount_inr) AS transaction_value_inr
    FROM fund_master f
    LEFT JOIN investor_transactions t
        ON f.amfi_code = t.amfi_code
    GROUP BY f.amfi_code, f.category
)
SELECT
    category,
    COUNT(*) AS total_schemes,
    SUM(total_transactions) AS total_transactions,
    SUM(transaction_value_inr) AS total_transaction_value_inr,
    ROUND(AVG(total_transactions), 2) AS average_transactions_per_scheme,
    ROUND(AVG(unique_investors), 2) AS average_unique_investors_per_scheme
FROM scheme_activity
GROUP BY category
ORDER BY total_transaction_value_inr DESC;


-- 15.6 Portfolio diversification and concentration summary
SELECT
    f.scheme_name,
    f.fund_house,
    f.category,
    COUNT(h.stock_symbol) AS stock_holdings,
    COUNT(DISTINCT h.sector) AS sectors_covered,
    ROUND(MAX(h.weight_pct), 2) AS highest_stock_weight_pct,
    ROUND(SUM(h.weight_pct), 2) AS total_portfolio_weight_pct
FROM fund_master f
INNER JOIN portfolio_holdings h
    ON f.amfi_code = h.amfi_code
GROUP BY f.amfi_code, f.scheme_name, f.fund_house, f.category
ORDER BY highest_stock_weight_pct DESC;


-- 15.7 Fund-house-level performance and investor activity
WITH scheme_activity AS (
    SELECT
        amfi_code,
        COUNT(*) AS total_transactions,
        COUNT(DISTINCT investor_id) AS unique_investors,
        SUM(amount_inr) AS transaction_value_inr
    FROM investor_transactions
    GROUP BY amfi_code
)
SELECT
    f.fund_house,
    COUNT(DISTINCT f.amfi_code) AS total_schemes,
    ROUND(AVG(p.return_3yr_pct), 2) AS average_3yr_return_pct,
    ROUND(AVG(p.sharpe_ratio), 3) AS average_sharpe_ratio,
    ROUND(AVG(f.expense_ratio_pct), 3) AS average_expense_ratio_pct,
    SUM(COALESCE(a.total_transactions, 0)) AS total_transactions,
    SUM(COALESCE(a.transaction_value_inr, 0))
        AS total_transaction_value_inr
FROM fund_master f
LEFT JOIN scheme_performance p
    ON f.amfi_code = p.amfi_code
LEFT JOIN scheme_activity a
    ON f.amfi_code = a.amfi_code
GROUP BY f.fund_house
ORDER BY average_3yr_return_pct DESC;


-- 15.8 Final project coverage and summary
SELECT
    (SELECT COUNT(*) FROM fund_master) AS total_master_schemes,
    (SELECT COUNT(*) FROM scheme_performance) AS schemes_with_performance,
    (SELECT COUNT(DISTINCT amfi_code)
     FROM investor_transactions) AS schemes_with_transactions,
    (SELECT COUNT(DISTINCT amfi_code)
     FROM portfolio_holdings) AS schemes_with_portfolio_holdings,
    (SELECT COUNT(*) FROM investor_transactions)
        AS total_investor_transactions,
    (SELECT COUNT(DISTINCT investor_id)
     FROM investor_transactions) AS total_unique_investors,
    (SELECT COUNT(DISTINCT stock_symbol)
     FROM portfolio_holdings) AS total_unique_portfolio_stocks,
    (SELECT COUNT(DISTINCT sector)
     FROM portfolio_holdings) AS total_portfolio_sectors;


-- ============================================================
-- END OF QUERY 15
-- ============================================================
