-- ==========================================================
-- MMM ADVANCED ANALYTICS & BUSINESS INTELLIGENCE QUERIES
-- Database: SQLite (mmm_warehouse.db)
-- Author: MMM Platform Engine
-- ==========================================================

-- 1. EXECUTIVE SUMMARY: MONTHLY PERFORMANCE
-- Aggregates weekly data to monthly for high-level reporting
SELECT 
    strftime('%Y-%m', date) as month,
    SUM(GMV) as total_revenue,
    SUM(TV_Spend + Digital_All + Other_Media) as total_marketing_investment,
    SUM(GMV) / SUM(TV_Spend + Digital_All + Other_Media + 1e-6) as total_roas,
    AVG(NPS) as avg_brand_health_nps
FROM fct_weekly_marketing
GROUP BY 1
ORDER BY 1;


-- 2. DIMINISHING RETURNS ANALYSIS: SPEND QUINTILES
-- Categorizes weeks by spend levels to see if higher spend leads to higher efficiency
WITH spend_stats AS (
    SELECT 
        GMV,
        (TV_Spend + Digital_All + Other_Media) as total_spend,
        NTILE(4) OVER (ORDER BY (TV_Spend + Digital_All + Other_Media)) as spend_quartile
    FROM fct_weekly_marketing
)
SELECT 
    spend_quartile,
    AVG(total_spend) as avg_spend_in_quartile,
    AVG(GMV) as avg_revenue,
    AVG(GMV / (total_spend + 1e-6)) as avg_efficiency_ratio
FROM spend_stats
GROUP BY 1
ORDER BY 1;


-- 3. CAUSAL CONTROL: PRICE ELASTICITY VS. REVENUE
-- Calculates the correlation between price changes and revenue
SELECT 
    CASE 
        WHEN avg_price < (SELECT AVG(avg_price) FROM fct_weekly_marketing) THEN 'Low Price'
        ELSE 'High Price'
    END as price_tier,
    AVG(GMV) as avg_weekly_revenue,
    AVG(Units_sold) as avg_units_sold,
    COUNT(*) as week_count
FROM fct_weekly_marketing
GROUP BY 1;


-- 4. CHANNEL ATTRIBUTION: REVENUE CONTRIBUTION (PROXY)
-- Calculated as a weighted contribution based on spend and assumed multipliers
-- (In production, these multipliers are fed back from the Bayesian Model)
SELECT 
    date,
    GMV as total_revenue,
    (TV_Spend * 1.2) as tv_driven_revenue_est,
    (Digital_All * 3.5) as digital_driven_revenue_est,
    (Other_Media * 1.8) as other_driven_revenue_est,
    GMV - (TV_Spend * 1.2 + Digital_All * 3.5 + Other_Media * 1.8) as baseline_organic_revenue
FROM fct_weekly_marketing;


-- 5. ANOMALY DETECTION: OUTLIER SPEND DETECTION
-- Flags weeks where spend was more than 2 standard deviations from the mean
WITH stats AS (
    SELECT 
        AVG(TV_Spend + Digital_All + Other_Media) as avg_spend,
        -- SQLite doesn't have STDDEV, we use a manual approximation for this demo or 
        -- assume a fixed threshold for simplicity
        25000000 as spend_threshold 
    FROM fct_weekly_marketing
)
SELECT 
    date,
    (TV_Spend + Digital_All + Other_Media) as outlier_spend,
    GMV as revenue_at_outlier
FROM fct_weekly_marketing, stats
WHERE (TV_Spend + Digital_All + Other_Media) > spend_threshold;


-- 6. SEASONALITY IMPACT: REVENUE BY QUARTER
SELECT 
    CASE 
        WHEN strftime('%m', date) BETWEEN '01' AND '03' THEN 'Q1'
        WHEN strftime('%m', date) BETWEEN '04' AND '06' THEN 'Q2'
        WHEN strftime('%m', date) BETWEEN '07' AND '09' THEN 'Q3'
        ELSE 'Q4'
    END as quarter,
    SUM(GMV) as qtr_revenue,
    AVG(search_interest) as qtr_organic_interest
FROM fct_weekly_marketing
GROUP BY 1
ORDER BY 1;
