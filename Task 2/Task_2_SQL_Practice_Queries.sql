/*
================================================================================
BLUESTOCK INTERNSHIP - DATA ANALYTICS PROGRAM: WEEK 1
SQL PRACTICE QUERIES & RELATIONAL DATABASE SCRIPT
Dataset: Retail Sales Data (Transactions, Customers, Categories)
Database Engine: SQLite / ANSI SQL-Compliant
================================================================================

TOPICS COVERED:
- Module 1: Data Retrieval & Filtering (SELECT, WHERE, IN, BETWEEN, ORDER BY, LIMIT)
- Module 2: Aggregations & Grouping (SUM, AVG, COUNT, MIN, MAX, GROUP BY, HAVING)
- Module 3: Relational Analysis & JOINs (INNER JOIN, LEFT JOIN, Multi-table joins)
- Module 4: Subqueries & Common Table Expressions (CTEs, Scalar subqueries, IN/EXISTS)
- Module 5: Advanced Window Functions (ROW_NUMBER, DENSE_RANK, SUM OVER, AVG OVER, NTILE, PERCENT_RANK)
- Module 6: Business KPI Queries (AOV, CLV, Cohort Analysis, Pareto 80/20 Rule)

================================================================================
PART 0: SCHEMA DEFINITIONS (DDL) & VIEWS
================================================================================
*/

-- 1. Create Customers Dimension Table
CREATE TABLE IF NOT EXISTS customers (
    customer_id INTEGER PRIMARY KEY,
    state TEXT NOT NULL,
    resolved_gender TEXT NOT NULL,
    resolved_age INTEGER NOT NULL,
    age_group TEXT NOT NULL
);

-- 2. Create Categories Dimension Table with Benchmark Margins
CREATE TABLE IF NOT EXISTS categories (
    category_id INTEGER PRIMARY KEY AUTOINCREMENT,
    category_name TEXT UNIQUE NOT NULL,
    target_margin_pct REAL NOT NULL
);

-- 3. Create Transactions Fact Table
CREATE TABLE IF NOT EXISTS transactions (
    transaction_id INTEGER PRIMARY KEY,
    customer_id INTEGER NOT NULL,
    category_name TEXT NOT NULL,
    sales_amount REAL NOT NULL,
    items_in_basket INTEGER NOT NULL,
    price_per_item REAL NOT NULL,
    transaction_age INTEGER NOT NULL,
    transaction_gender TEXT NOT NULL,
    FOREIGN KEY (customer_id) REFERENCES customers(customer_id)
);

-- 4. Create Reporting Flat View (Simulating One-Stop Data Mart)
CREATE VIEW IF NOT EXISTS vw_retail_sales AS
SELECT 
    t.transaction_id,
    t.customer_id,
    c.state,
    t.transaction_age AS age,
    t.category_name AS shop_category,
    t.sales_amount AS sales,
    t.transaction_gender AS gender,
    t.items_in_basket,
    t.price_per_item,
    c.age_group
FROM transactions t
JOIN customers c ON t.customer_id = c.customer_id;



-- ==============================================================================
-- 1. BASIC RETRIEVAL & FILTERING
-- ==============================================================================

-- [Q1] SELECT, WHERE, ORDER BY, LIMIT
-- Task: Retrieve the top 10 highest-value transactions in the Electronics and Clothes categories.
SELECT transaction_id, customer_id, category_name, sales_amount, items_in_basket
FROM transactions
WHERE category_name IN ('Electronics', 'Clothes')
ORDER BY sales_amount DESC
LIMIT 10;;

-- [Q2] WHERE with Range, Logical AND / OR
-- Task: Find transactions where items purchased were at least 5 and sales exceeded $200.
SELECT transaction_id, customer_id, category_name, sales_amount, items_in_basket, price_per_item
FROM transactions
WHERE items_in_basket >= 5 AND sales_amount > 200
ORDER BY items_in_basket DESC, sales_amount DESC
LIMIT 10;;


-- ==============================================================================
-- 2. AGGREGATIONS & GROUPING
-- ==============================================================================

-- [Q3] SUM, AVG, COUNT, GROUP BY, ORDER BY
-- Task: Calculate total revenue, total orders, average order value (AOV), and total units sold per shop category.
SELECT 
    category_name,
    COUNT(transaction_id) AS total_orders,
    SUM(items_in_basket) AS total_units_sold,
    ROUND(SUM(sales_amount), 2) AS total_revenue,
    ROUND(AVG(sales_amount), 2) AS avg_order_value,
    ROUND(AVG(price_per_item), 2) AS avg_item_price
FROM transactions
GROUP BY category_name
ORDER BY total_revenue DESC;;

-- [Q4] GROUP BY with HAVING Filter
-- Task: Identify shop categories with an Average Order Value (AOV) greater than $210.
SELECT 
    category_name,
    COUNT(transaction_id) AS total_orders,
    ROUND(AVG(sales_amount), 2) AS avg_order_value,
    ROUND(SUM(sales_amount), 2) AS total_revenue
FROM transactions
GROUP BY category_name
HAVING AVG(sales_amount) > 210
ORDER BY avg_order_value DESC;;


-- ==============================================================================
-- 3. RELATIONAL ANALYSIS & JOINS
-- ==============================================================================

-- [Q5] INNER JOIN across Fact & Dimension Tables
-- Task: Join transactions with customer and category tables to calculate estimated gross profit by state.
SELECT 
    c.state,
    COUNT(t.transaction_id) AS order_count,
    ROUND(SUM(t.sales_amount), 2) AS total_revenue,
    ROUND(SUM(t.sales_amount * cat.target_margin_pct), 2) AS estimated_gross_profit,
    ROUND(AVG(t.sales_amount), 2) AS avg_order_value
FROM transactions t
INNER JOIN customers c ON t.customer_id = c.customer_id
INNER JOIN categories cat ON t.category_name = cat.category_name
GROUP BY c.state
ORDER BY total_revenue DESC;;

-- [Q6] LEFT JOIN & Customer Order Frequency
-- Task: Identify customer purchase volume and highlight multi-order repeat customers.
SELECT 
    c.customer_id,
    c.state,
    c.resolved_gender AS gender,
    COUNT(t.transaction_id) AS order_count,
    ROUND(SUM(t.sales_amount), 2) AS customer_ltv,
    ROUND(AVG(t.sales_amount), 2) AS avg_order_value
FROM customers c
LEFT JOIN transactions t ON c.customer_id = t.customer_id
GROUP BY c.customer_id, c.state, c.resolved_gender
HAVING COUNT(t.transaction_id) >= 3
ORDER BY customer_ltv DESC
LIMIT 10;;


-- ==============================================================================
-- 4. SUBQUERIES & CTES
-- ==============================================================================

-- [Q7] Scalar Subquery in WHERE Clause
-- Task: Find all transactions where the sale amount is higher than the overall average sale amount.
SELECT 
    transaction_id,
    customer_id,
    category_name,
    sales_amount,
    ROUND((SELECT AVG(sales_amount) FROM transactions), 2) AS overall_avg_sales,
    ROUND(sales_amount - (SELECT AVG(sales_amount) FROM transactions), 2) AS variance_from_avg
FROM transactions
WHERE sales_amount > (SELECT AVG(sales_amount) FROM transactions)
ORDER BY sales_amount DESC
LIMIT 10;;

-- [Q8] Common Table Expression (CTE) for Customer Segmentation
-- Task: Segment customers into High, Medium, and Low value tiers based on total spend using CTE.
WITH customer_spend AS (
    SELECT 
        customer_id,
        COUNT(transaction_id) AS total_transactions,
        SUM(sales_amount) AS total_spend
    FROM transactions
    GROUP BY customer_id
)
SELECT 
    CASE 
        WHEN total_spend >= 1000 THEN 'VIP Tier ($1000+)'
        WHEN total_spend >= 500 THEN 'Mid Tier ($500-$999)'
        ELSE 'Standard Tier (<$500)'
    END AS customer_tier,
    COUNT(customer_id) AS customer_count,
    ROUND(SUM(total_spend), 2) AS tier_revenue,
    ROUND(AVG(total_spend), 2) AS avg_spend_per_customer
FROM customer_spend
GROUP BY 1
ORDER BY tier_revenue DESC;;


-- ==============================================================================
-- 5. WINDOW FUNCTIONS
-- ==============================================================================

-- [Q9] ROW_NUMBER() & DENSE_RANK() by Category
-- Task: Rank transactions within each shop category by sales amount using DENSE_RANK().
SELECT 
    category_name,
    transaction_id,
    customer_id,
    sales_amount,
    DENSE_RANK() OVER (PARTITION BY category_name ORDER BY sales_amount DESC) AS rank_in_category
FROM transactions
ORDER BY category_name, rank_in_category
LIMIT 15;;

-- [Q10] Running Total with SUM() OVER()
-- Task: Calculate running cumulative revenue and moving percentage of total sales.
WITH order_stream AS (
    SELECT 
        transaction_id,
        sales_amount
    FROM transactions
    ORDER BY transaction_id
    LIMIT 10
)
SELECT 
    transaction_id,
    sales_amount,
    ROUND(SUM(sales_amount) OVER (ORDER BY transaction_id), 2) AS cumulative_revenue,
    ROUND(AVG(sales_amount) OVER (ORDER BY transaction_id ROWS BETWEEN 2 PRECEDING AND CURRENT ROW), 2) AS moving_avg_3_period
FROM order_stream;;

-- [Q11] NTILE(4) Quartile Segmentation
-- Task: Distribute transactions into 4 revenue quartiles to assess spending distribution.
SELECT 
    transaction_id,
    customer_id,
    category_name,
    sales_amount,
    NTILE(4) OVER (ORDER BY sales_amount) AS revenue_quartile
FROM transactions
ORDER BY sales_amount DESC
LIMIT 12;;


-- ==============================================================================
-- 6. BUSINESS INTELLIGENCE & KPI REPORTING
-- ==============================================================================

-- [Q12] Demographic Cohort Analysis (Age Group x Gender)
-- Task: Compare purchasing behavior, AOV, and basket size across demographic cohorts.
SELECT 
    c.age_group,
    c.resolved_gender AS gender,
    COUNT(t.transaction_id) AS total_orders,
    ROUND(SUM(t.sales_amount), 2) AS total_revenue,
    ROUND(AVG(t.sales_amount), 2) AS avg_order_value,
    ROUND(AVG(t.items_in_basket), 2) AS avg_basket_size
FROM transactions t
JOIN customers c ON t.customer_id = c.customer_id
GROUP BY c.age_group, c.resolved_gender
ORDER BY total_revenue DESC;;

-- [Q13] Pareto 80/20 Customer Analysis
-- Task: Determine what percentage of total revenue is generated by the top 20% of customers.
WITH customer_revenue AS (
    SELECT 
        customer_id,
        SUM(sales_amount) AS revenue,
        PERCENT_RANK() OVER (ORDER BY SUM(sales_amount) DESC) AS revenue_percentile
    FROM transactions
    GROUP BY customer_id
)
SELECT 
    CASE 
        WHEN revenue_percentile <= 0.20 THEN 'Top 20% Customers'
        ELSE 'Bottom 80% Customers'
    END AS customer_group,
    COUNT(customer_id) AS customer_count,
    ROUND(SUM(revenue), 2) AS total_revenue,
    ROUND(SUM(revenue) * 100.0 / (SELECT SUM(sales_amount) FROM transactions), 2) AS revenue_share_pct
FROM customer_revenue
GROUP BY 1;;
