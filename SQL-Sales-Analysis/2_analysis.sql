-- Online sales analysis (MySQL 8.0). Run 1_create_database.sql first.
USE online_sales;

-- 1. How big is the business?
SELECT COUNT(DISTINCT o.order_id)                   AS orders,
       COUNT(DISTINCT o.customer_id)                AS customers,
       ROUND(SUM(i.quantity * i.unit_price), 2)     AS revenue
FROM orders o
JOIN order_items i ON i.order_id = o.order_id;

-- 2. How do sales change each month?
SELECT DATE_FORMAT(o.order_date, '%Y-%m')           AS month,
       COUNT(DISTINCT o.order_id)                   AS orders,
       ROUND(SUM(i.quantity * i.unit_price), 2)     AS revenue
FROM orders o
JOIN order_items i ON i.order_id = o.order_id
GROUP BY month
ORDER BY month;

-- 3. Which countries bring in the most revenue?
SELECT o.country,
       COUNT(DISTINCT o.order_id)                   AS orders,
       ROUND(SUM(i.quantity * i.unit_price), 2)     AS revenue
FROM orders o
JOIN order_items i ON i.order_id = o.order_id
GROUP BY o.country
ORDER BY revenue DESC
LIMIT 5;

-- 4. What are the best-selling products?
SELECT p.product_name,
       SUM(i.quantity)                              AS units_sold,
       ROUND(SUM(i.quantity * i.unit_price), 2)     AS revenue
FROM order_items i
JOIN products p ON p.product_code = i.product_code
GROUP BY p.product_code, p.product_name
ORDER BY revenue DESC
LIMIT 5;

-- 5. How many customers ordered more than once?
SELECT CASE WHEN orders = 1 THEN 'One order' ELSE 'Repeat customer' END AS customer_type,
       COUNT(*) AS customers
FROM (SELECT customer_id, COUNT(*) AS orders
      FROM orders
      GROUP BY customer_id) AS per_customer
GROUP BY customer_type;

-- 6. Which countries spend more per order than average (with at least 10 orders)?
WITH order_totals AS (
    SELECT o.order_id, o.country, SUM(i.quantity * i.unit_price) AS total
    FROM orders o
    JOIN order_items i ON i.order_id = o.order_id
    GROUP BY o.order_id, o.country
)
SELECT country, COUNT(*) AS orders, ROUND(AVG(total), 2) AS average_order
FROM order_totals
GROUP BY country
HAVING COUNT(*) >= 10
   AND AVG(total) > (SELECT AVG(total) FROM order_totals)
ORDER BY average_order DESC;
