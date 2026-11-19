# SQL Practice Queries & Execution Results
**Bluestock Internship - Data Analytics Program: Week 1**  
**Dataset:** `Retail_Sales_Data.csv` (Loaded into SQLite relational database `retail_sales.db`)  
**Database Schema:** 3 Normalized Tables (`transactions`, `customers`, `categories`) + 1 Unified Reporting View (`vw_retail_sales`)

---

## Table of Contents
1. [Basic Data Retrieval & Filtering](#1-basic-data-retrieval--filtering)
2. [Aggregations & Grouping](#2-aggregations--grouping)
3. [Relational Analysis & JOINs](#3-relational-analysis--joins)
4. [Subqueries & CTEs](#4-subqueries--ctes)
5. [Window Functions](#5-window-functions)
6. [Business Intelligence & KPI Reporting](#6-business-intelligence--kpi-reporting)

---

## 1. Basic Retrieval & Filtering

### Query Q1: SELECT, WHERE, ORDER BY, LIMIT
**Objective:** Retrieve the top 10 highest-value transactions in the Electronics and Clothes categories.

```sql
SELECT transaction_id, customer_id, category_name, sales_amount, items_in_basket
FROM transactions
WHERE category_name IN ('Electronics', 'Clothes')
ORDER BY sales_amount DESC
LIMIT 10;;
```

**Execution Output (Sample Rows):**

| transaction_id | customer_id | category_name | sales_amount | items_in_basket |
| --- | --- | --- | --- | --- |
| 92 | 8702 | Electronics | 709.0 | 3 |
| 91 | 8690 | Electronics | 689.0 | 4 |
| 90 | 8678 | Clothes | 669.0 | 4 |
| 85 | 9988 | Electronics | 569.0 | 4 |
| 84 | 9986 | Electronics | 549.0 | 5 |
| 83 | 9984 | Electronics | 529.0 | 6 |
| 82 | 9982 | Electronics | 509.0 | 10 |
| 81 | 9980 | Electronics | 489.0 | 5 |
| 112 | 8951 | Clothes | 480.0 | 6 |
| 80 | 9978 | Electronics | 469.0 | 4 |

*Total records returned: 10*

---

### Query Q2: WHERE with Range, Logical AND / OR
**Objective:** Find transactions where items purchased were at least 5 and sales exceeded $200.

```sql
SELECT transaction_id, customer_id, category_name, sales_amount, items_in_basket, price_per_item
FROM transactions
WHERE items_in_basket >= 5 AND sales_amount > 200
ORDER BY items_in_basket DESC, sales_amount DESC
LIMIT 10;;
```

**Execution Output (Sample Rows):**

| transaction_id | customer_id | category_name | sales_amount | items_in_basket | price_per_item |
| --- | --- | --- | --- | --- | --- |
| 205 | 8882 | Electronics | 334.0 | 12 | 27.83 |
| 199 | 8810 | Meat | 214.0 | 12 | 17.83 |
| 293 | 9936 | Meat | 310.0 | 11 | 28.18 |
| 264 | 9890 | Meat | 287.0 | 11 | 26.09 |
| 304 | 9958 | Grocery | 269.0 | 11 | 24.45 |
| 278 | 9918 | Clothes | 252.0 | 11 | 22.91 |
| 82 | 9982 | Electronics | 509.0 | 10 | 50.9 |
| 111 | 8936 | Clothes | 460.0 | 10 | 46.0 |
| 53 | 9924 | Grocery | 365.0 | 10 | 36.5 |
| 169 | 9960 | Grocery | 289.0 | 10 | 28.9 |

*Total records returned: 10*

---

## 2. Aggregations & Grouping

### Query Q3: SUM, AVG, COUNT, GROUP BY, ORDER BY
**Objective:** Calculate total revenue, total orders, average order value (AOV), and total units sold per shop category.

```sql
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
```

**Execution Output (Sample Rows):**

| category_name | total_orders | total_units_sold | total_revenue | avg_order_value | avg_item_price |
| --- | --- | --- | --- | --- | --- |
| Clothes | 75 | 307 | 16796.0 | 223.95 | 61.26 |
| Electronics | 71 | 316 | 15488.0 | 218.14 | 56.3 |
| Meat | 53 | 237 | 10816.0 | 204.08 | 55.28 |
| Dairy | 44 | 171 | 8744.0 | 198.73 | 60.2 |
| Deli | 40 | 182 | 7858.0 | 196.45 | 55.86 |
| Grocery | 29 | 140 | 6744.0 | 232.55 | 61.04 |

*Total records returned: 6*

---

### Query Q4: GROUP BY with HAVING Filter
**Objective:** Identify shop categories with an Average Order Value (AOV) greater than $210.

```sql
SELECT 
    category_name,
    COUNT(transaction_id) AS total_orders,
    ROUND(AVG(sales_amount), 2) AS avg_order_value,
    ROUND(SUM(sales_amount), 2) AS total_revenue
FROM transactions
GROUP BY category_name
HAVING AVG(sales_amount) > 210
ORDER BY avg_order_value DESC;;
```

**Execution Output (Sample Rows):**

| category_name | total_orders | avg_order_value | total_revenue |
| --- | --- | --- | --- |
| Grocery | 29 | 232.55 | 6744.0 |
| Clothes | 75 | 223.95 | 16796.0 |
| Electronics | 71 | 218.14 | 15488.0 |

*Total records returned: 3*

---

## 3. Relational Analysis & JOINs

### Query Q5: INNER JOIN across Fact & Dimension Tables
**Objective:** Join transactions with customer and category tables to calculate estimated gross profit by state.

```sql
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
```

**Execution Output (Sample Rows):**

| state | order_count | total_revenue | estimated_gross_profit | avg_order_value |
| --- | --- | --- | --- | --- |
| DP | 97 | 23346.0 | 7116.63 | 240.68 |
| AP | 56 | 12176.0 | 3627.64 | 217.43 |
| RP | 51 | 11049.0 | 3234.06 | 216.65 |
| KP | 52 | 10887.0 | 3726.42 | 209.37 |
| MP | 28 | 4916.0 | 1489.85 | 175.57 |
| UP | 28 | 4072.0 | 1193.42 | 145.43 |

*Total records returned: 6*

---

### Query Q6: LEFT JOIN & Customer Order Frequency
**Objective:** Identify customer purchase volume and highlight multi-order repeat customers.

```sql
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
```

**Execution Output (Sample Rows):**

| customer_id | state | gender | order_count | customer_ltv | avg_order_value |
| --- | --- | --- | --- | --- | --- |
| 9938 | DP | F | 3 | 1340.0 | 446.67 |
| 9936 | RP | F | 3 | 1280.0 | 426.67 |
| 9892 | MP | F | 3 | 1211.0 | 403.67 |
| 9932 | DP | F | 3 | 1160.0 | 386.67 |
| 9922 | RP | F | 4 | 1152.0 | 288.0 |
| 9890 | KP | M | 3 | 1151.0 | 383.67 |
| 9888 | DP | M | 3 | 1091.0 | 363.67 |
| 9966 | RP | M | 3 | 1047.0 | 349.0 |
| 9928 | DP | M | 3 | 1040.0 | 346.67 |
| 9886 | RP | M | 3 | 1031.0 | 343.67 |

*Total records returned: 10*

---

## 4. Subqueries & CTEs

### Query Q7: Scalar Subquery in WHERE Clause
**Objective:** Find all transactions where the sale amount is higher than the overall average sale amount.

```sql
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
```

**Execution Output (Sample Rows):**

| transaction_id | customer_id | category_name | sales_amount | overall_avg_sales | variance_from_avg |
| --- | --- | --- | --- | --- | --- |
| 92 | 8702 | Electronics | 709.0 | 212.97 | 496.03 |
| 91 | 8690 | Electronics | 689.0 | 212.97 | 476.03 |
| 90 | 8678 | Clothes | 669.0 | 212.97 | 456.03 |
| 89 | 8666 | Meat | 649.0 | 212.97 | 436.03 |
| 86 | 9990 | Grocery | 589.0 | 212.97 | 376.03 |
| 85 | 9988 | Electronics | 569.0 | 212.97 | 356.03 |
| 84 | 9986 | Electronics | 549.0 | 212.97 | 336.03 |
| 83 | 9984 | Electronics | 529.0 | 212.97 | 316.03 |
| 82 | 9982 | Electronics | 509.0 | 212.97 | 296.03 |
| 60 | 9938 | Dairy | 505.0 | 212.97 | 292.03 |

*Total records returned: 10*

---

### Query Q8: Common Table Expression (CTE) for Customer Segmentation
**Objective:** Segment customers into High, Medium, and Low value tiers based on total spend using CTE.

```sql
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
```

**Execution Output (Sample Rows):**

| customer_tier | customer_count | tier_revenue | avg_spend_per_customer |
| --- | --- | --- | --- |
| Mid Tier ($500-$999) | 57 | 41328.0 | 725.05 |
| Standard Tier (<$500) | 46 | 13615.0 | 295.98 |
| VIP Tier ($1000+) | 10 | 11503.0 | 1150.3 |

*Total records returned: 3*

---

## 5. Window Functions

### Query Q9: ROW_NUMBER() & DENSE_RANK() by Category
**Objective:** Rank transactions within each shop category by sales amount using DENSE_RANK().

```sql
SELECT 
    category_name,
    transaction_id,
    customer_id,
    sales_amount,
    DENSE_RANK() OVER (PARTITION BY category_name ORDER BY sales_amount DESC) AS rank_in_category
FROM transactions
ORDER BY category_name, rank_in_category
LIMIT 15;;
```

**Execution Output (Sample Rows):**

| category_name | transaction_id | customer_id | sales_amount | rank_in_category |
| --- | --- | --- | --- | --- |
| Clothes | 90 | 8678 | 669.0 | 1 |
| Clothes | 112 | 8951 | 480.0 | 2 |
| Clothes | 111 | 8936 | 460.0 | 3 |
| Clothes | 109 | 8906 | 420.0 | 4 |
| Clothes | 55 | 9928 | 405.0 | 5 |
| Clothes | 153 | 9928 | 405.0 | 5 |
| Clothes | 108 | 8894 | 400.0 | 6 |
| Clothes | 252 | 2343 | 392.0 | 7 |
| Clothes | 76 | 9970 | 389.0 | 8 |
| Clothes | 310 | 9970 | 389.0 | 8 |
| Clothes | 54 | 9926 | 385.0 | 9 |
| Clothes | 152 | 9926 | 385.0 | 9 |
| Clothes | 75 | 9968 | 369.0 | 10 |
| Clothes | 206 | 8894 | 354.0 | 11 |
| Clothes | 130 | 9882 | 352.0 | 12 |

*Total records returned: 15*

---

### Query Q10: Running Total with SUM() OVER()
**Objective:** Calculate running cumulative revenue and moving percentage of total sales.

```sql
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
```

**Execution Output (Sample Rows):**

| transaction_id | sales_amount | cumulative_revenue | moving_avg_3_period |
| --- | --- | --- | --- |
| 1.0 | 10.0 | 10.0 | 10.0 |
| 2.0 | 30.0 | 40.0 | 20.0 |
| 3.0 | 23.0 | 63.0 | 21.0 |
| 4.0 | 21.0 | 84.0 | 24.67 |
| 5.0 | 90.0 | 174.0 | 44.67 |
| 6.0 | 34.0 | 208.0 | 48.33 |
| 7.0 | 130.0 | 338.0 | 84.67 |
| 8.0 | 150.0 | 488.0 | 104.67 |
| 9.0 | 170.0 | 658.0 | 150.0 |
| 10.0 | 190.0 | 848.0 | 170.0 |

*Total records returned: 10*

---

### Query Q11: NTILE(4) Quartile Segmentation
**Objective:** Distribute transactions into 4 revenue quartiles to assess spending distribution.

```sql
SELECT 
    transaction_id,
    customer_id,
    category_name,
    sales_amount,
    NTILE(4) OVER (ORDER BY sales_amount) AS revenue_quartile
FROM transactions
ORDER BY sales_amount DESC
LIMIT 12;;
```

**Execution Output (Sample Rows):**

| transaction_id | customer_id | category_name | sales_amount | revenue_quartile |
| --- | --- | --- | --- | --- |
| 92 | 8702 | Electronics | 709.0 | 4 |
| 91 | 8690 | Electronics | 689.0 | 4 |
| 90 | 8678 | Clothes | 669.0 | 4 |
| 89 | 8666 | Meat | 649.0 | 4 |
| 86 | 9990 | Grocery | 589.0 | 4 |
| 85 | 9988 | Electronics | 569.0 | 4 |
| 84 | 9986 | Electronics | 549.0 | 4 |
| 83 | 9984 | Electronics | 529.0 | 4 |
| 82 | 9982 | Electronics | 509.0 | 4 |
| 60 | 9938 | Dairy | 505.0 | 4 |
| 158 | 9938 | Dairy | 505.0 | 4 |
| 81 | 9980 | Electronics | 489.0 | 4 |

*Total records returned: 12*

---

## 6. Business Intelligence & KPI Reporting

### Query Q12: Demographic Cohort Analysis (Age Group x Gender)
**Objective:** Compare purchasing behavior, AOV, and basket size across demographic cohorts.

```sql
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
```

**Execution Output (Sample Rows):**

| age_group | gender | total_orders | total_revenue | avg_order_value | avg_basket_size |
| --- | --- | --- | --- | --- | --- |
| Young Adult (25-40) | F | 88 | 18061.0 | 205.24 | 4.57 |
| Middle Age (41-60) | F | 64 | 16437.0 | 256.83 | 4.38 |
| Senior (61+) | F | 61 | 12239.0 | 200.64 | 4.16 |
| Young Adult (25-40) | M | 30 | 7201.0 | 240.03 | 4.63 |
| Youth (<25) | F | 43 | 6723.0 | 156.35 | 4.12 |
| Middle Age (41-60) | M | 13 | 4390.0 | 337.69 | 3.54 |
| Youth (<25) | M | 13 | 1395.0 | 107.31 | 4.23 |

*Total records returned: 7*

---

### Query Q13: Pareto 80/20 Customer Analysis
**Objective:** Determine what percentage of total revenue is generated by the top 20% of customers.

```sql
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
```

**Execution Output (Sample Rows):**

| customer_group | customer_count | total_revenue | revenue_share_pct |
| --- | --- | --- | --- |
| Bottom 80% Customers | 90 | 42708.0 | 64.27 |
| Top 20% Customers | 23 | 23738.0 | 35.73 |

*Total records returned: 2*

---
