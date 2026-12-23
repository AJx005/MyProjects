# SQL Sales Analysis

A small MySQL database of online orders, with six queries that answer common business questions.

**Tables:** `orders`, `order_items` and `products`, linked by foreign keys.

| Question | Answer |
| --- | --- |
| How big is the business? | 1,741 orders, 406 customers, £1,447,653.68 |
| Which country brings in the most? | Netherlands, £272,161.32 from only 90 orders |
| What is the best-selling product? | Regency Cakestand 3 Tier, £30,057.60 |
| How many customers came back? | 253 of 406 |

## Run it

1. Open `1_create_database.sql` in MySQL Workbench and run it. It creates a database called `online_sales`.
2. Open `2_analysis.sql` and run the queries one at a time.

**Skills:** joins, grouping, subqueries, `CASE`, a CTE, `HAVING`, table design. Tested on MySQL 8.0. Built with AI assistance (Claude).

**Data:** international orders before returns, December 2010 to November 2011, from [Online Retail II](https://archive.ics.uci.edu/dataset/502/online+retail+ii) (UCI, CC BY 4.0).
