-- 01. Confirm company count.
SELECT COUNT(*) AS company_count FROM companies;

-- 02. Check every foreign key.
PRAGMA foreign_key_check;

-- 03. Reconcile the ten database tables.
SELECT 'companies' AS table_name, COUNT(*) AS rows_loaded FROM companies
UNION ALL SELECT 'profitandloss', COUNT(*) FROM profitandloss
UNION ALL SELECT 'balancesheet', COUNT(*) FROM balancesheet
UNION ALL SELECT 'cashflow', COUNT(*) FROM cashflow
UNION ALL SELECT 'analysis', COUNT(*) FROM analysis
UNION ALL SELECT 'documents', COUNT(*) FROM documents
UNION ALL SELECT 'prosandcons', COUNT(*) FROM prosandcons
UNION ALL SELECT 'sectors', COUNT(*) FROM sectors
UNION ALL SELECT 'stock_prices', COUNT(*) FROM stock_prices
UNION ALL SELECT 'peer_groups', COUNT(*) FROM peer_groups;

-- 04. Companies with fewer than five P&L calendar years.
SELECT c.id, c.company_name, COUNT(DISTINCT SUBSTR(p.year, 1, 4)) AS covered_years
FROM companies AS c LEFT JOIN profitandloss AS p ON p.company_id = c.id
GROUP BY c.id, c.company_name HAVING covered_years < 5 ORDER BY covered_years, c.id;

-- 05. Latest annual revenue and reported net profit.
WITH ranked AS (
    SELECT *, ROW_NUMBER() OVER (PARTITION BY company_id ORDER BY year DESC) AS rank
    FROM profitandloss
)
    
SELECT company_id, year, sales, net_profit FROM ranked
WHERE rank = 1 ORDER BY sales DESC LIMIT 15;

-- 06. Balance sheets outside the 1% tolerance.
SELECT company_id, year, total_assets, total_liabilities
FROM balancesheet
WHERE total_assets = 0
   OR ABS(total_assets - total_liabilities) / NULLIF(ABS(total_assets), 0) >= 0.01
ORDER BY company_id, year;

-- 07. Cash-flow rows with missing components.
SELECT company_id, year FROM cashflow
WHERE operating_activity IS NULL OR investing_activity IS NULL OR financing_activity IS NULL;

-- 08. Monthly price coverage by company (simulated data).
SELECT company_id, COUNT(*) AS months, MIN(date) AS first_month, MAX(date) AS last_month
FROM stock_prices GROUP BY company_id ORDER BY months, company_id;

-- 09. Broad-sector coverage.
SELECT broad_sector, COUNT(*) AS companies, SUM(index_weight_pct) AS total_index_weight_pct
FROM sectors GROUP BY broad_sector ORDER BY companies DESC, broad_sector;

-- 10. Peer-group membership and benchmarks.
SELECT peer_group_name, COUNT(*) AS members, SUM(is_benchmark) AS benchmarks
FROM peer_groups GROUP BY peer_group_name ORDER BY peer_group_name;

