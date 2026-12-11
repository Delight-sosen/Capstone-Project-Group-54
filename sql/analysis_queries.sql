-- Business Analysis Queries for Online Retail Capstone Project
-- Generated: 2026-12-11

-- NOTE: Revenue calculations EXCLUDE cancelled and refunded orders since
-- these represent returns/refunds that should not count toward sales revenue.

-- ============================================================================
-- Query 1: Monthly Revenue Comparison
-- What is the monthly revenue, and how does it compare with the previous month?
-- Uses CTE + LAG to calculate month-over-month change
-- ============================================================================
WITH monthly_summary AS (
    SELECT
        dd.year,
        dd.month_name,
        dd.month,
        SUM(fi.line_total) as revenue,
        LAG(SUM(fi.line_total)) OVER (ORDER BY dd.year, dd.month) as prev_month_revenue
    FROM analytics.fact_order_items fi
    JOIN analytics.dim_date dd ON fi.date_key = dd.date_key
    JOIN staging.orders o ON fi.order_id = o.order_id
    WHERE o.status NOT IN ('cancelled', 'refunded')
    GROUP BY dd.year, dd.month_name, dd.month
)
SELECT
    year,
    month_name,
    ROUND(revenue, 2) as revenue,
    ROUND(prev_month_revenue, 2) as prev_month_revenue,
    ROUND(revenue - prev_month_revenue, 2) as revenue_diff,
    ROUND(((revenue - prev_month_revenue) / prev_month_revenue) * 100, 2) as revenue_pct_change
FROM monthly_summary
ORDER BY year, month;
-- Q1 interpretation: Revenue grows from about $3.1M in February to a peak of
-- $8.6M in October, with growth every month from June to August and dips in
-- March (-21.9%), May (-21.3%), September (-10.5%) and November (-28.9%).
-- January (data starts Jan 28) and December (data ends Dec 13) are partial
-- months, so February's +1,159.7% and December's -97.2% are artifacts of
-- incomplete months, not real trends.


-- ============================================================================
-- Query 2: Top 5 Products by Revenue within Each Category
-- Uses window function ranking (ROW_NUMBER)
-- ============================================================================
WITH ranked_products AS (
    SELECT
        dp.category_name,
        dp.product_name,
        SUM(fi.line_total) as total_revenue,
        ROW_NUMBER() OVER (PARTITION BY dp.category_name ORDER BY SUM(fi.line_total) DESC) as revenue_rank
    FROM analytics.fact_order_items fi
    JOIN analytics.dim_products dp ON fi.product_key = dp.product_key
    JOIN staging.orders o ON fi.order_id = o.order_id
    WHERE o.status NOT IN ('cancelled', 'refunded')
    GROUP BY dp.category_name, dp.product_name
)
SELECT
    category_name,
    product_name,
    ROUND(total_revenue, 2) as total_revenue,
    revenue_rank
FROM ranked_products
WHERE revenue_rank <= 5
ORDER BY category_name, revenue_rank;
-- Q2 interpretation: Smart Watch (Electronics, $3.71M) is the top product
-- overall, followed by Blender ($3.16M) and Dinner Set ($3.00M), both Home &
-- Kitchen. Category leaders range from $0.53M (Paperback Novel) to $3.71M. In
-- Fashion and Toys & Games the top two products are almost tied (about $8K apart).


-- ============================================================================
-- Query 3: Customer Lifetime Value and Tier
-- Uses NTILE(3) to assign tiers based on lifetime value distribution
-- Revenue excludes cancelled and refunded orders.
-- ============================================================================
WITH customer_lifetime_value AS (
    SELECT
        dc.customer_key,
        dc.full_name as name,
        SUM(fi.line_total) as lifetime_value
    FROM analytics.fact_order_items fi
    JOIN analytics.dim_customers dc ON fi.customer_key = dc.customer_key
    JOIN staging.orders o ON fi.order_id = o.order_id
    WHERE o.status NOT IN ('cancelled', 'refunded')
    GROUP BY dc.customer_key, dc.full_name
),
ranked_customers AS (
    SELECT
        name,
        lifetime_value,
        NTILE(3) OVER (ORDER BY lifetime_value DESC) as tier_num
    FROM customer_lifetime_value
)
SELECT
    name,
    ROUND(lifetime_value, 2) as lifetime_value,
    CASE
        WHEN tier_num = 1 THEN 'Gold'
        WHEN tier_num = 2 THEN 'Silver'
        ELSE 'Bronze'
    END as customer_tier
FROM ranked_customers
ORDER BY lifetime_value DESC;

-- Tier summary
SELECT
    customer_tier,
    COUNT(*) as customers,
    ROUND(SUM(lifetime_value), 2) as total_revenue,
    ROUND(AVG(lifetime_value), 2) as avg_lifetime_value
FROM (
    SELECT
        dc.customer_key,
        dc.full_name as name,
        SUM(fi.line_total) as lifetime_value,
        NTILE(3) OVER (ORDER BY SUM(fi.line_total) DESC) as tier_num,
        CASE
            WHEN NTILE(3) OVER (ORDER BY SUM(fi.line_total) DESC) = 1 THEN 'Gold'
            WHEN NTILE(3) OVER (ORDER BY SUM(fi.line_total) DESC) = 2 THEN 'Silver'
            ELSE 'Bronze'
        END as customer_tier
    FROM analytics.fact_order_items fi
    JOIN analytics.dim_customers dc ON fi.customer_key = dc.customer_key
    JOIN staging.orders o ON fi.order_id = o.order_id
    WHERE o.status NOT IN ('cancelled', 'refunded')
    GROUP BY dc.customer_key, dc.full_name
) tier_sub
GROUP BY customer_tier
ORDER BY ROUND(total_revenue, 2) DESC;
-- Q3 interpretation: 308 customers have qualifying orders (total $63.7M).
-- Splitting them into thirds by lifetime value, the Gold third (103 customers,
-- average $344K) generates about 56% of revenue, Silver about 31% and Bronze
-- (average $86K) about 14%, so value is concentrated but not extreme. Tiers are
-- relative (NTILE), not fixed dollar cut-offs.


-- ============================================================================
-- Query 4: Payment Success Rate by Payment Method
-- ============================================================================
SELECT
    payment_method,
    COUNT(*) as total_payments,
    SUM(CASE WHEN payment_status = 'successful' THEN 1 ELSE 0 END) as successful_payments,
    ROUND(SUM(CASE WHEN payment_status = 'successful' THEN 1 ELSE 0 END) * 100.0 / COUNT(*), 2) as success_rate_pct
FROM analytics.fact_payments
GROUP BY payment_method
ORDER BY success_rate_pct DESC;
-- Q4 interpretation: Success rates range from 75.3% (card) to 79.6% (pay on
-- delivery), 77.2% overall (1,222 of 1,583 payments). With roughly 290 to 350
-- payments per method, a gap of about 4 points is small and may be chance, so
-- no method is clearly better. Success means payment_status = 'successful';
-- the rest are failed, pending or refunded.


-- ============================================================================
-- Query 5: New vs Returning Customers by Month
-- Uses CASE to identify new vs returning customers based on their first order month
-- Ordered by month number for chronological order.
-- ============================================================================
WITH first_orders AS (
    SELECT
        dc.customer_key,
        MIN(dd.date) as first_order_date
    FROM analytics.fact_order_items fi
    JOIN analytics.dim_customers dc ON fi.customer_key = dc.customer_key
    JOIN analytics.dim_date dd ON fi.date_key = dd.date_key
    JOIN staging.orders o ON fi.order_id = o.order_id
    WHERE o.status NOT IN ('cancelled', 'refunded')
    GROUP BY dc.customer_key
),
monthly_customers AS (
    SELECT
        dd.year,
        dd.month,
        dd.month_name,
        dc.customer_key,
        CASE
            WHEN MIN(dd.date) = fo.first_order_date THEN 'New'
            ELSE 'Returning'
        END as customer_type
    FROM analytics.fact_order_items fi
    JOIN analytics.dim_customers dc ON fi.customer_key = dc.customer_key
    JOIN analytics.dim_date dd ON fi.date_key = dd.date_key
    JOIN staging.orders o ON fi.order_id = o.order_id
    JOIN first_orders fo ON dc.customer_key = fo.customer_key
    WHERE o.status NOT IN ('cancelled', 'refunded')
    GROUP BY dd.year, dd.month, dd.month_name, dc.customer_key, fo.first_order_date
)
SELECT
    year,
    month_name,
    customer_type,
    COUNT(*) as customer_count,
    ROUND(COUNT(*) * 100.0 / SUM(COUNT(*)) OVER (PARTITION BY year, month_name), 2) as pct_of_month
FROM monthly_customers
GROUP BY year, month, month_name, customer_type
ORDER BY year, month, customer_type;
-- Q5 interpretation: New customers peak at 52 in February and fall to 13 in
-- November, so the new-customer share drops from 94.6% to 13.5%. That's
-- expected with a small base of 308 customers: most active buyers have ordered
-- before. January and December are partial months, and December has no new customers.


-- Order date range
SELECT MIN(order_date) as min_order_date, MAX(order_date) as max_order_date FROM staging.orders;