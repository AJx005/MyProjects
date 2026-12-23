# Bike Sharing Demand Analysis

A portfolio case study of two years of Capital Bikeshare (Washington, DC) rentals, done in both **Python** and **SQL**.

**Question:** how should a bike-sharing operator read growth, customer mix, day type and weather when planning operations?

## Key findings

| Measure | Result |
| --- | --- |
| Total rentals, 2011–2012 | 3,292,679 |
| Year-on-year growth | +64.9% |
| Share from registered riders | 81.2% |
| Casual rentals per day | 1,371 on non-working days vs 607 on working days |
| Average daily rentals by weather | 4,877 clear, 4,036 mist, 1,803 light rain or snow |

These are descriptive results. Weather varies with season, so the differences are not causal estimates.

## Files

- [`bike_sharing_analysis.ipynb`](./bike_sharing_analysis.ipynb): data checks, KPIs, charts and recommendations, with outputs included
- [`bike_sharing_queries.sql`](./bike_sharing_queries.sql): the core analysis in SQLite, using CTEs and window functions

## Run it

```bash
pip install -r requirements.txt jupyter
jupyter notebook bike_sharing_analysis.ipynb
```

The notebook downloads `day.csv` from a public mirror, or uses a local copy if there is one. For the SQL, import `day.csv` as a table named `bike_day`.

**Data:** Fanaee-T, H. & Gama, J. (2013), [UCI Bike Sharing Dataset](https://archive.ics.uci.edu/dataset/275/bike+sharing+dataset).
