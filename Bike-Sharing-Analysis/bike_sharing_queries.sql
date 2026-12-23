-- CAPITAL BIKESHARE / DAILY DEMAND ANALYSIS (SQLite)
-- Source: UCI Bike Sharing dataset, day.csv (731 days, 2011-2012)
-- Import day.csv as a table named bike_day (using your preferred SQL client).
-- Every row is a day. `cnt` is rental events, NOT distinct customers.

-- 1. Data quality: totals should reconcile
SELECT COUNT(*) AS days, COUNT(DISTINCT dteday) AS distinct_dates,
       SUM(cnt) AS total_rides, SUM(casual + registered) AS segment_rides,
       SUM(CASE WHEN cnt <> casual + registered THEN 1 ELSE 0 END) AS mismatches
FROM bike_day;

-- 2. Year-on-year demand
WITH annual AS (
 SELECT CAST(strftime('%Y',dteday) AS INTEGER) AS yr,
        COUNT(*) AS days, SUM(cnt) AS rides, ROUND(AVG(cnt),1) AS avg_rides_per_day
 FROM bike_day GROUP BY 1
)
SELECT yr, days, rides, avg_rides_per_day,
       ROUND(100.0 * (rides * 1.0 / LAG(rides) OVER (ORDER BY yr) - 1),1) AS yoy_pct
FROM annual ORDER BY yr;

-- 3. Monthly performance and customer mix
SELECT strftime('%Y-%m',dteday) AS month,
       COUNT(*) AS days, SUM(cnt) AS rides,
       SUM(casual) AS casual_rides, SUM(registered) AS registered_rides,
       ROUND(100.0*SUM(registered)/SUM(cnt),1) AS registered_share_pct
FROM bike_day GROUP BY 1 ORDER BY 1;

-- 4. Average demand by working/non-working days
SELECT CASE WHEN workingday=1 THEN 'Working day' ELSE 'Non-working day' END AS day_type,
       COUNT(*) AS days, ROUND(AVG(cnt),0) AS avg_total,
       ROUND(AVG(casual),0) AS avg_casual, ROUND(AVG(registered),0) AS avg_registered
FROM bike_day GROUP BY workingday;

-- 5. Weather comparison: ASSOCIATION only (not a causal effect)
SELECT weathersit AS weather_code, COUNT(*) AS observed_days,
       ROUND(AVG(cnt),0) AS average_daily_rentals
FROM bike_day GROUP BY weathersit ORDER BY weathersit;
