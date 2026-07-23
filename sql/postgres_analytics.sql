-- ==========================================================
-- MMM POSTGRESQL DATA WAREHOUSE SCHEMA & ANALYTICS
-- Target: PostgreSQL 13+
-- Author: MMM Platform Engine
-- ==========================================================

----------------------------------------------------------
-- 1. SCHEMA DEFINITION (DDL)
----------------------------------------------------------

CREATE TABLE IF NOT EXISTS fct_weekly_marketing (
    date DATE PRIMARY KEY,
    gmv NUMERIC(18, 2),
    units_sold INTEGER,
    tv_spend NUMERIC(18, 2),
    digital_all NUMERIC(18, 2),
    other_media NUMERIC(18, 2),
    is_special_sale INTEGER,
    nps NUMERIC(5, 2),
    avg_price NUMERIC(18, 4),
    search_interest NUMERIC(10, 4),
    month_val INTEGER,
    week_of_year INTEGER,
    trend_val INTEGER
);

----------------------------------------------------------
-- 2. ANALYTICS QUERIES (DML)
----------------------------------------------------------

-- A. EXECUTIVE SUMMARY: MONTHLY PERFORMANCE
-- Uses PostgreSQL DATE_TRUNC for robust time-series aggregation
SELECT 
    DATE_TRUNC('month', date) as report_month,
    SUM(gmv) as total_revenue,
    SUM(tv_spend + digital_all + other_media) as total_marketing_investment,
    ROUND(SUM(gmv) / NULLIF(SUM(tv_spend + digital_all + other_media), 0), 2) as total_roas,
    AVG(nps) as avg_brand_health_nps
FROM fct_weekly_marketing
GROUP BY 1
ORDER BY 1;


-- B. DIMINISHING RETURNS: SPEND QUARTILES
-- Uses NTILE and Window Functions to find saturation trends
WITH spend_stats AS (
    SELECT 
        gmv,
        (tv_spend + digital_all + other_media) as total_spend,
        NTILE(4) OVER (ORDER BY (tv_spend + digital_all + other_media)) as spend_quartile
    FROM fct_weekly_marketing
)
SELECT 
    spend_quartile,
    ROUND(AVG(total_spend), 2) as avg_spend_in_quartile,
    ROUND(AVG(gmv), 2) as avg_revenue,
    ROUND(AVG(gmv / NULLIF(total_spend, 0)), 2) as avg_efficiency_ratio
FROM spend_stats
GROUP BY 1
ORDER BY 1;


-- C. PRICE ELASTICITY & REVENUE LIFT
-- Segments weeks by price to measure volume sensitivity
SELECT 
    CASE 
        WHEN avg_price < AVG(avg_price) OVER () THEN 'Below Avg Price'
        ELSE 'Above Avg Price'
    END as price_tier,
    ROUND(AVG(gmv), 2) as avg_weekly_revenue,
    ROUND(AVG(units_sold), 0) as avg_units_sold,
    COUNT(*) as week_count
FROM fct_weekly_marketing
GROUP BY price_tier;


-- D. ANOMALY DETECTION: OUTLIER SPEND (2-SIGMA)
-- Uses PostgreSQL Statistical functions to flag anomalous weeks
WITH spend_distribution AS (
    SELECT 
        date,
        (tv_spend + digital_all + other_media) as weekly_spend,
        AVG(tv_spend + digital_all + other_media) OVER () as avg_spend,
        STDDEV(tv_spend + digital_all + other_media) OVER () as stddev_spend
    FROM fct_weekly_marketing
)
SELECT 
    date,
    weekly_spend,
    avg_spend,
    stddev_spend
FROM spend_distribution
WHERE weekly_spend > (avg_spend + 2 * stddev_spend);


-- E. QUARTERLY SEASONALITY & SEARCH INTEREST
-- Uses PostgreSQL TO_CHAR for quarter formatting
SELECT 
    TO_CHAR(date, '"Q"Q-YYYY') as quarter,
    SUM(gmv) as qtr_revenue,
    ROUND(AVG(search_interest), 2) as qtr_organic_interest
FROM fct_weekly_marketing
GROUP BY 1
ORDER BY 1;


-- F. CHANNEL EFFICIENCY INDEX (CEI)
-- Normalizes channel performance to find the "Efficiency Leader"
SELECT 
    date,
    gmv,
    ROUND(digital_all / NULLIF(gmv, 0), 4) as digital_intensity,
    ROUND(tv_spend / NULLIF(gmv, 0), 4) as tv_intensity
FROM fct_weekly_marketing
ORDER BY digital_intensity DESC
LIMIT 10;
