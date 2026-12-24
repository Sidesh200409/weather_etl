# Sample output

A real run against the Open-Meteo API on 24 December 2026 (second run of the day).

## python pipeline.py

```
2026-12-24 12:27:04,075 INFO Extracting 5 cities from source=api
2026-12-24 12:27:09,647 INFO Bronze: appended 5 rows (run 7eabc8fa-67ce-4abf-a81c-adf1c43a98db)
2026-12-24 12:27:09,827 INFO Silver: {'inserted': 0, 'updated': 0, 'rejected': 0}
2026-12-24 12:27:09,954 INFO Gold: {'daily_rows': 40, 'summary_rows': 5}
```

## python query.py

```
bronze               10 rows
silver               960 rows
silver_rejected      0 rows
gold_daily_weather   40 rows
gold_city_summary    5 rows

Gold: city summary
┌───────────┬───────────────┬────────────┬────────────┬────────────┬────────────────┬───────────────┬───────────┐
│   city    │ complete_days │ from_date  │  to_date   │ avg_temp_c │ highest_temp_c │ total_rain_mm │ heat_rank │
│  varchar  │     int64     │    date    │    date    │   double   │     double     │    double     │   int64   │
├───────────┼───────────────┼────────────┼────────────┼────────────┼────────────────┼───────────────┼───────────┤
│ Chennai   │             6 │ 2026-12-18 │ 2026-12-23 │       26.6 │           30.0 │           3.9 │         1 │
│ Mumbai    │             6 │ 2026-12-18 │ 2026-12-23 │       26.0 │           33.8 │           0.0 │         2 │
│ Bengaluru │             6 │ 2026-12-18 │ 2026-12-23 │       22.1 │           29.2 │           0.0 │         3 │
│ Kolkata   │             6 │ 2026-12-18 │ 2026-12-23 │       18.2 │           24.3 │           0.0 │         4 │
│ Delhi     │             6 │ 2026-12-18 │ 2026-12-23 │       15.3 │           23.2 │           0.0 │         5 │
└───────────┴───────────────┴────────────┴────────────┴────────────┴────────────────┴───────────────┴───────────┘

Rejected rows by reason
┌───────────────┬───────┐
│ reject_reason │   n   │
│    varchar    │ int64 │
└───────────────┴───────┘
         0 rows

Delta history of the Silver table
  version 0: WRITE
Time travel: Silver version 0 had 960 rows
```

Weather data: [Open-Meteo](https://open-meteo.com/), CC BY 4.0.
