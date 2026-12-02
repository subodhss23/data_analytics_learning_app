"""Module 5 — Compare and Rank."""

MODULE = {
    "id": "m5",
    "slug": "compare-and-rank",
    "number": 5,
    "title": "Compare and Rank",
    "domain": "Marketing",
    "datasetId": "campaign_performance",
    "summary": "Comparison needs a fair frame. Ranking without a denominator is a story, not an analysis.",
    "outcomes": [
        "Rank within groups without collapsing the rest of the data.",
        "Compute lagged change, cumulative values, and share of total.",
        "Explain what a ranking hides about volume, margin, and time.",
    ],
    "lessons": [
        {
            "id": "m5-sql-window-1",
            "slug": "sql-window-rank-row-number",
            "moduleId": "m5",
            "route": "sql",
            "title": "Window functions I: rank and row_number",
            "estimatedMinutes": 14,
            "objectives": [
                "Use ROW_NUMBER and RANK with PARTITION BY.",
                "Pick one row per group without losing the group.",
            ],
            "contentMd": """## A window keeps the rows

`GROUP BY` collapses rows. A window function adds a calculation **without collapsing**.

```sql
SELECT
  channel,
  campaign_name,
  roas,
  ROW_NUMBER() OVER (
    PARTITION BY channel
    ORDER BY roas DESC
  ) AS rn
FROM campaign_roas;
```

### ROW_NUMBER vs RANK vs DENSE_RANK

| Function | Ties | Result |
|---|---|---|
| `ROW_NUMBER` | Arbitrary | 1, 2, 3, 4 |
| `RANK` | Shared, gaps | 1, 2, 2, 4 |
| `DENSE_RANK` | Shared, no gaps | 1, 2, 2, 3 |

If you need exactly one row per group, add a deterministic tie-breaker:

```sql
ROW_NUMBER() OVER (
  PARTITION BY channel
  ORDER BY roas DESC, campaign_name
) AS rn
```

### The top-N pattern

```sql
WITH ranked AS (
  SELECT *, ROW_NUMBER() OVER (...) AS rn FROM campaign_roas
)
SELECT * FROM ranked WHERE rn = 1;
```

You cannot filter on a window alias in the same `WHERE` clause. Wrap it in a CTE.

### Checkpoint

Why does `WHERE rn = 1` fail if `rn` is defined in the same SELECT?""",
            "codeExample": """WITH ranked AS (
  SELECT
    channel,
    campaign_name,
    roas,
    ROW_NUMBER() OVER (
      PARTITION BY channel
      ORDER BY roas DESC, campaign_name
    ) AS rn
  FROM campaign_roas
)
SELECT channel, campaign_name, roas
FROM ranked
WHERE rn = 1;""",
            "checkpoint": "The WHERE clause is evaluated before the SELECT list in logical order. Wrap the window in a CTE or subquery.",
            "relatedProblemSlug": "top-campaign-per-channel",
        },
        {
            "id": "m5-sql-window-2",
            "slug": "sql-window-lag-running-share",
            "moduleId": "m5",
            "route": "sql",
            "title": "Window functions II: lag, running totals, share",
            "estimatedMinutes": 14,
            "objectives": [
                "Compute week-over-week change with LAG.",
                "Compute running totals and share of total with windows.",
            ],
            "contentMd": """## LAG gives you the previous row

```sql
SELECT
  week_start,
  spend,
  LAG(spend) OVER (ORDER BY week_start) AS prev_week_spend,
  (spend - LAG(spend) OVER (ORDER BY week_start))
    / LAG(spend) OVER (ORDER BY week_start) AS wow_change
FROM weekly;
```

The first row has no previous row, so it is `NULL`. That is correct. Do not replace it with zero.

### Running total

```sql
SUM(spend) OVER (ORDER BY week_start ROWS UNBOUNDED PRECEDING)
```

### Share of total

```sql
revenue / SUM(revenue) OVER ()
```

The empty `OVER ()` means “across the whole result.” If you partition, the denominator changes. Say which one you mean.

### The frame matters

`ROWS BETWEEN 7 PRECEDING AND CURRENT ROW` is an eight-row window. `RANGE` behaves differently with ties. For weekly series, `ROWS` is usually what you want.

### Checkpoint

A campaign has a 200% week-over-week increase. What else do you need before calling it a success?""",
            "codeExample": """SELECT
  week_start,
  spend,
  LAG(spend) OVER (ORDER BY week_start) AS prev_week_spend,
  ROUND(
    (spend - LAG(spend) OVER (ORDER BY week_start))
    / LAG(spend) OVER (ORDER BY week_start) * 100,
    2
  ) AS wow_pct_change
FROM weekly
ORDER BY week_start;""",
            "checkpoint": "The base spend, the absolute change, the conversion or revenue outcome, and whether the week is comparable.",
            "relatedProblemSlug": "wow-spend-change",
        },
        {
            "id": "m5-pd-rank",
            "slug": "pandas-rank-shift-cumsum",
            "moduleId": "m5",
            "route": "pandas",
            "title": "Rank, shift, cumsum",
            "estimatedMinutes": 14,
            "objectives": [
                "Reproduce ROW_NUMBER, LAG, and running totals in pandas.",
                "Keep the group structure while computing within groups.",
            ],
            "contentMd": """## pandas equivalents

| SQL | pandas |
|---|---|
| `ROW_NUMBER() OVER (PARTITION BY g ORDER BY x)` | `df.groupby("g")["x"].rank(method="first")` |
| `LAG(x) OVER (ORDER BY t)` | `df["x"].shift(1)` |
| `SUM(x) OVER (ORDER BY t)` | `df["x"].cumsum()` |
| `x / SUM(x) OVER ()` | `df["x"] / df["x"].sum()` |

### Top row per group

```python
df = df.sort_values(["channel", "roas", "campaign_name"],
                    ascending=[True, False, True])
df["rn"] = df.groupby("channel").cumcount() + 1
top = df[df["rn"] == 1]
```

`cumcount()` is a row number within each group after sorting. It is explicit and easy to audit.

### Shift

```python
weekly["prev_week_spend"] = weekly["spend"].shift(1)
weekly["wow_pct_change"] = (
    (weekly["spend"] - weekly["prev_week_spend"])
    / weekly["prev_week_spend"] * 100
).round(2)
```

### Checkpoint

You sort by channel and ROAS, then call `cumcount()`. What does the first row of each channel represent?""",
            "codeExample": """campaign_roas = campaign_roas.sort_values(
    ["channel", "roas", "campaign_name"],
    ascending=[True, False, True],
)
campaign_roas["rn"] = campaign_roas.groupby("channel").cumcount() + 1
top = campaign_roas[campaign_roas["rn"] == 1]""",
            "checkpoint": "The campaign with the highest ROAS in that channel, with campaign_name as the tie-breaker.",
            "relatedProblemSlug": "best-day-per-channel",
        },
        {
            "id": "m5-pd-transform",
            "slug": "pandas-groupby-transform-rolling",
            "moduleId": "m5",
            "route": "pandas",
            "title": "Groupby transform and rolling",
            "estimatedMinutes": 14,
            "objectives": [
                "Use transform to keep row count while adding group-level metrics.",
                "Use rolling with an explicit window and minimum period.",
            ],
            "contentMd": """## transform keeps the shape

`groupby().agg()` reduces rows. `groupby().transform()` returns a value for every row.

```python
df["channel_spend"] = df.groupby("channel")["spend"].transform("sum")
df["share_of_channel"] = df["spend"] / df["channel_spend"]
```

This is useful when you need a group total next to each row for a share or index calculation.

### Rolling after aggregation

```python
weekly["rolling_4w"] = (
    weekly["conversion_rate"].rolling(4, min_periods=1).mean()
)
```

A rolling window on a weekly table is not the same as a rolling window on daily rows. Aggregate first, then roll.

### The denominator check

Before a share calculation, print the denominator:

```python
print(df["channel_spend"].isna().sum())
print(df["channel_spend"].head())
```

A share of zero or a null denominator is a data problem, not a chart problem.

### Checkpoint

You want each campaign’s share of its channel’s spend. Should you use `agg` or `transform`? Why?""",
            "codeExample": """channel_spend = (
    campaign_spend.groupby("channel")["spend"].transform("sum")
)
campaign_spend["share_of_channel"] = (
    campaign_spend["spend"] / channel_spend
).round(4)""",
            "checkpoint": "Use transform: you need a value on every campaign row, not one row per channel.",
            "relatedProblemSlug": "weekly-conversion-rate",
        },
    ],
    "problems": [
        {
            "id": "p5-01",
            "slug": "roas-by-channel",
            "moduleId": "m5",
            "number": 1,
            "title": "ROAS by channel",
            "datasetId": "campaign_performance",
            "difficulty": "foundation",
            "estimatedMinutes": 14,
            "briefMd": """The growth team wants to know which channels return more revenue per dollar of spend. ROAS is revenue divided by spend, not the average of campaign ROAS.

Use 2025 spend and conversion revenue.""",
            "questionMd": "What is return on ad spend (ROAS) by channel for 2025?",
            "deliverableMd": "One row per channel with `channel`, `spend` (two decimals), `revenue` (two decimals), and `roas` (two decimals), highest ROAS first.",
            "constraints": [
                "2025 dates only.",
                "Aggregate spend and revenue separately before dividing.",
                "Do not average campaign-level ROAS.",
            ],
            "tablesUsed": ["campaigns", "daily_spend", "conversions"],
            "starter": {
                "sql": """WITH spend AS (
  SELECT c.channel, SUM(ds.spend) AS spend
  FROM daily_spend ds
  JOIN campaigns c ON c.campaign_id = ds.campaign_id
  GROUP BY c.channel
)
SELECT channel, ROUND(spend, 2) AS spend
FROM spend
ORDER BY spend DESC;""",
                "pandas": """import pandas as pd

campaigns = pd.read_csv("/data/campaigns.csv", parse_dates=["start_date", "end_date"])
spend = pd.read_csv("/data/daily_spend.csv", parse_dates=["date"])
conversions = pd.read_csv("/data/conversions.csv", parse_dates=["date"])

s = spend.merge(campaigns[["campaign_id", "channel"]], on="campaign_id")
v = conversions.merge(campaigns[["campaign_id", "channel"]], on="campaign_id")
result = s.groupby("channel", as_index=False).agg(spend=("spend", "sum"))""",
            },
            "hints": [
                "Aggregate spend and revenue in separate steps to avoid fan-out.",
                "ROAS is total revenue divided by total spend, not an average of ratios.",
                "A channel with no revenue row still has spend; decide whether that is a zero or a missing dimension.",
            ],
            "sql": """WITH spend AS (
  SELECT c.channel, SUM(ds.spend) AS spend
  FROM daily_spend ds
  JOIN campaigns c ON c.campaign_id = ds.campaign_id
  WHERE ds.date >= DATE '2025-01-01'
    AND ds.date < DATE '2026-01-01'
  GROUP BY c.channel
),
revenue AS (
  SELECT c.channel, SUM(cv.revenue) AS revenue
  FROM conversions cv
  JOIN campaigns c ON c.campaign_id = cv.campaign_id
  WHERE cv.date >= DATE '2025-01-01'
    AND cv.date < DATE '2026-01-01'
  GROUP BY c.channel
)
SELECT
  s.channel,
  ROUND(s.spend, 2) AS spend,
  ROUND(r.revenue, 2) AS revenue,
  ROUND(r.revenue / s.spend, 2) AS roas
FROM spend s
JOIN revenue r ON r.channel = s.channel
ORDER BY roas DESC, s.channel;""",
            "pandas": """import pandas as pd

campaigns = pd.read_csv("/data/campaigns.csv", parse_dates=["start_date", "end_date"])
spend = pd.read_csv("/data/daily_spend.csv", parse_dates=["date"])
conversions = pd.read_csv("/data/conversions.csv", parse_dates=["date"])

s = spend[
    (spend["date"] >= pd.Timestamp("2025-01-01"))
    & (spend["date"] < pd.Timestamp("2026-01-01"))
].merge(campaigns[["campaign_id", "channel"]], on="campaign_id")
v = conversions[
    (conversions["date"] >= pd.Timestamp("2025-01-01"))
    & (conversions["date"] < pd.Timestamp("2026-01-01"))
].merge(campaigns[["campaign_id", "channel"]], on="campaign_id")

s = s.groupby("channel", as_index=False).agg(spend=("spend", "sum"))
v = v.groupby("channel", as_index=False).agg(revenue=("revenue", "sum"))
result = s.merge(v, on="channel")
result["spend"] = result["spend"].round(2)
result["revenue"] = result["revenue"].round(2)
result["roas"] = (result["revenue"] / result["spend"]).round(2)
result = result[["channel", "spend", "revenue", "roas"]].sort_values(
    ["roas", "channel"], ascending=[False, True]
).reset_index(drop=True)""",
            "explanation": "Spend and revenue are aggregated separately, then joined by channel. This avoids multiplying spend by conversion rows. The ratio uses total channel revenue over total channel spend.",
            "readoutPrompt": "Write one sentence naming the best channel by ROAS and one reason ROAS should not be the only budget criterion.",
            "readoutRubric": [
                "Cites ROAS and spend",
                "Distinguishes ROAS from profit",
                "Names a volume or attribution caveat",
            ],
            "chartHint": "Bar chart: channel by roas; include spend as a label so a small-spend channel is not overread.",
            "skills": ["ratios", "aggregation", "comparison"],
            "ordered": True,
        },
        {
            "id": "p5-02",
            "slug": "top-campaign-per-channel",
            "moduleId": "m5",
            "number": 2,
            "title": "The best campaign in each channel",
            "datasetId": "campaign_performance",
            "difficulty": "working",
            "estimatedMinutes": 20,
            "briefMd": """The channel owners want one campaign per channel to feature in the quarterly review. Pick the highest ROAS campaign in each channel, but only campaigns with at least $5,000 in spend.

This is a ranking problem. Do not collapse the channel detail.""",
            "questionMd": "Which campaign has the highest ROAS in each channel among campaigns with at least $5,000 spend?",
            "deliverableMd": "One row per channel with `channel`, `campaign_name`, `spend` (two decimals), `revenue` (two decimals), and `roas` (four decimals), sorted by channel.",
            "constraints": [
                "2025 dates only.",
                "At least $5,000 spend per campaign.",
                "One campaign per channel.",
                "Break ROAS ties by campaign name.",
            ],
            "tablesUsed": ["campaigns", "daily_spend", "conversions"],
            "starter": {
                "sql": """WITH spend AS (
  SELECT campaign_id, SUM(spend) AS spend
  FROM daily_spend GROUP BY campaign_id
), revenue AS (
  SELECT campaign_id, SUM(revenue) AS revenue
  FROM conversions GROUP BY campaign_id
)
SELECT c.channel, c.campaign_name, s.spend, r.revenue,
  ROUND(r.revenue / s.spend, 4) AS roas
FROM spend s
JOIN campaigns c ON c.campaign_id = s.campaign_id
LEFT JOIN revenue r ON r.campaign_id = s.campaign_id
ORDER BY c.channel, roas DESC;""",
                "pandas": """import pandas as pd

campaigns = pd.read_csv("/data/campaigns.csv", parse_dates=["start_date", "end_date"])
spend = pd.read_csv("/data/daily_spend.csv", parse_dates=["date"])
conversions = pd.read_csv("/data/conversions.csv", parse_dates=["date"])

s = spend.groupby("campaign_id", as_index=False).agg(spend=("spend", "sum"))
v = conversions.groupby("campaign_id", as_index=False).agg(revenue=("revenue", "sum"))
camp = s.merge(campaigns[["campaign_id", "channel", "campaign_name"]], on="campaign_id").merge(v, on="campaign_id", how="left")
result = camp.sort_values(["channel", "revenue"], ascending=[True, False])""",
            },
            "hints": [
                "Aggregate spend and revenue to campaign grain first.",
                "Rank within channel, then keep rank 1.",
                "Use ROW_NUMBER in SQL or cumcount in pandas, with a deterministic tie-breaker.",
            ],
            "sql": """WITH spend AS (
  SELECT ds.campaign_id, SUM(ds.spend) AS spend
  FROM daily_spend ds
  WHERE ds.date >= DATE '2025-01-01'
    AND ds.date < DATE '2026-01-01'
  GROUP BY ds.campaign_id
),
revenue AS (
  SELECT cv.campaign_id, SUM(cv.revenue) AS revenue
  FROM conversions cv
  WHERE cv.date >= DATE '2025-01-01'
    AND cv.date < DATE '2026-01-01'
  GROUP BY cv.campaign_id
),
camp AS (
  SELECT
    c.campaign_id,
    c.channel,
    c.campaign_name,
    s.spend,
    COALESCE(r.revenue, 0) AS revenue,
    COALESCE(r.revenue, 0) / s.spend AS roas
  FROM spend s
  JOIN campaigns c ON c.campaign_id = s.campaign_id
  LEFT JOIN revenue r ON r.campaign_id = s.campaign_id
  WHERE s.spend >= 5000
),
ranked AS (
  SELECT *,
         ROW_NUMBER() OVER (
           PARTITION BY channel
           ORDER BY roas DESC, campaign_name
         ) AS rn
  FROM camp
)
SELECT
  channel,
  campaign_name,
  ROUND(spend, 2) AS spend,
  ROUND(revenue, 2) AS revenue,
  ROUND(roas, 4) AS roas
FROM ranked
WHERE rn = 1
ORDER BY channel;""",
            "pandas": """import pandas as pd

campaigns = pd.read_csv("/data/campaigns.csv", parse_dates=["start_date", "end_date"])
spend = pd.read_csv("/data/daily_spend.csv", parse_dates=["date"])
conversions = pd.read_csv("/data/conversions.csv", parse_dates=["date"])

s = spend[
    (spend["date"] >= pd.Timestamp("2025-01-01"))
    & (spend["date"] < pd.Timestamp("2026-01-01"))
].groupby("campaign_id", as_index=False).agg(spend=("spend", "sum"))
v = conversions[
    (conversions["date"] >= pd.Timestamp("2025-01-01"))
    & (conversions["date"] < pd.Timestamp("2026-01-01"))
].groupby("campaign_id", as_index=False).agg(revenue=("revenue", "sum"))

camp = s.merge(
    campaigns[["campaign_id", "channel", "campaign_name"]], on="campaign_id"
).merge(v, on="campaign_id", how="left")
camp["revenue"] = camp["revenue"].fillna(0)
camp["roas"] = camp["revenue"] / camp["spend"]
camp = camp[camp["spend"] >= 5000].copy()
camp = camp.sort_values(
    ["channel", "roas", "campaign_name"], ascending=[True, False, True]
)
camp["rn"] = camp.groupby("channel").cumcount() + 1

result = camp[camp["rn"] == 1].copy()
result["spend"] = result["spend"].round(2)
result["revenue"] = result["revenue"].round(2)
result["roas"] = result["roas"].round(4)
result = result[
    ["channel", "campaign_name", "spend", "revenue", "roas"]
].sort_values("channel").reset_index(drop=True)""",
            "explanation": "Campaign spend and revenue are aggregated to campaign grain, filtered by the minimum spend, then ranked within each channel. The tie-breaker makes the choice reproducible.",
            "readoutPrompt": "Write one sentence naming one featured campaign and one reason a single high-ROAS campaign is not a channel strategy.",
            "readoutRubric": [
                "Cites ROAS and spend",
                "Mentions the minimum-spend rule",
                "Warns about small-sample or single-campaign overreach",
            ],
            "chartHint": "Dot plot or bar chart: channel by roas, one point per featured campaign; label spend.",
            "skills": ["windows", "ranking", "grain"],
            "ordered": True,
        },
        {
            "id": "p5-03",
            "slug": "wow-spend-change",
            "moduleId": "m5",
            "number": 3,
            "title": "The week the spend jumped",
            "datasetId": "campaign_performance",
            "difficulty": "working",
            "estimatedMinutes": 20,
            "briefMd": """The finance team saw a sharp increase in marketing spend and wants to know whether it was a one-week spike or a sustained shift. Build a weekly spend series with the prior week and the week-over-week percentage change.""",
            "questionMd": "What was total weekly spend, the previous week’s spend, and the week-over-week percentage change in 2025?",
            "deliverableMd": "One row per week with `week_start`, `spend` (two decimals), `prev_week_spend` (two decimals, null for the first week), and `wow_pct_change` (two decimals, null for the first week), sorted chronologically.",
            "constraints": [
                "2025 dates only.",
                "Week starts on Monday.",
                "First week has no previous week; keep the null.",
                "Percentage change is (current − previous) / previous × 100.",
            ],
            "tablesUsed": ["daily_spend"],
            "starter": {
                "sql": """WITH weekly AS (
  SELECT DATE_TRUNC('week', date)::DATE AS week_start, SUM(spend) AS spend
  FROM daily_spend
  GROUP BY 1
)
SELECT week_start, ROUND(spend, 2) AS spend,
  0 AS prev_week_spend,
  0 AS wow_pct_change
FROM weekly
ORDER BY week_start;""",
                "pandas": """import pandas as pd

spend = pd.read_csv("/data/daily_spend.csv", parse_dates=["date"])
s = spend.copy()
s["week_start"] = s["date"].dt.to_period("W").dt.start_time
weekly = s.groupby("week_start", as_index=False).agg(spend=("spend", "sum"))
result = weekly""",
            },
            "hints": [
                "Aggregate to weekly spend first, then use LAG or shift.",
                "The first row should be null, not zero.",
                "Multiply the ratio by 100 and round to two decimals.",
            ],
            "sql": """WITH weekly AS (
  SELECT
    DATE_TRUNC('week', date)::DATE AS week_start,
    SUM(spend) AS spend
  FROM daily_spend
  WHERE date >= DATE '2025-01-01'
    AND date < DATE '2026-01-01'
  GROUP BY 1
)
SELECT
  week_start,
  ROUND(spend, 2) AS spend,
  ROUND(LAG(spend) OVER (ORDER BY week_start), 2) AS prev_week_spend,
  ROUND(
    (spend - LAG(spend) OVER (ORDER BY week_start))
    / LAG(spend) OVER (ORDER BY week_start) * 100,
    2
  ) AS wow_pct_change
FROM weekly
ORDER BY week_start;""",
            "pandas": """import pandas as pd

spend = pd.read_csv("/data/daily_spend.csv", parse_dates=["date"])
s = spend[
    (spend["date"] >= pd.Timestamp("2025-01-01"))
    & (spend["date"] < pd.Timestamp("2026-01-01"))
].copy()
s["week_start"] = s["date"].dt.to_period("W").dt.start_time

weekly = s.groupby("week_start", as_index=False).agg(spend=("spend", "sum"))
weekly["spend"] = weekly["spend"].round(2)
weekly["prev_week_spend"] = weekly["spend"].shift(1).round(2)
weekly["wow_pct_change"] = (
    (weekly["spend"] - weekly["prev_week_spend"])
    / weekly["prev_week_spend"] * 100
).round(2)

result = weekly[
    ["week_start", "spend", "prev_week_spend", "wow_pct_change"]
].sort_values("week_start").reset_index(drop=True)""",
            "explanation": "The weekly series is aggregated first. LAG/shift then adds the previous week without collapsing the current row. The first week remains null because there is no prior observation.",
            "readoutPrompt": "Write one sentence identifying the largest week-over-week change and one reason it might be seasonal or operational rather than a strategy shift.",
            "readoutRubric": [
                "Cites a week and a percentage",
                "Names a plausible alternative explanation",
                "Avoids causal overreach",
            ],
            "chartHint": "Column chart of weekly spend with a line for wow_pct_change on a secondary axis only if labeled clearly.",
            "skills": ["windows", "deltas", "trends"],
            "ordered": True,
        },
        {
            "id": "p5-04",
            "slug": "cac-by-channel",
            "moduleId": "m5",
            "number": 4,
            "title": "What does a customer cost?",
            "datasetId": "campaign_performance",
            "difficulty": "working",
            "estimatedMinutes": 16,
            "briefMd": """The growth team is comparing acquisition efficiency. Customer acquisition cost is spend divided by new customers, not spend divided by conversions.

Use 2025 spend and 2025 new-customer counts.""",
            "questionMd": "What is customer acquisition cost (CAC) by channel for 2025?",
            "deliverableMd": "One row per channel with `channel`, `spend` (two decimals), `new_customers`, and `cac` (two decimals), lowest CAC first.",
            "constraints": [
                "2025 dates only.",
                "CAC = spend / new customers.",
                "Do not use total conversions as the denominator.",
            ],
            "tablesUsed": ["campaigns", "daily_spend", "conversions"],
            "starter": {
                "sql": """SELECT c.channel,
  ROUND(SUM(ds.spend), 2) AS spend,
  SUM(cv.new_customers) AS new_customers,
  ROUND(SUM(ds.spend) / SUM(cv.new_customers), 2) AS cac
FROM daily_spend ds
JOIN campaigns c ON c.campaign_id = ds.campaign_id
JOIN conversions cv ON cv.campaign_id = ds.campaign_id
GROUP BY c.channel
ORDER BY cac;""",
                "pandas": """import pandas as pd

campaigns = pd.read_csv("/data/campaigns.csv", parse_dates=["start_date", "end_date"])
spend = pd.read_csv("/data/daily_spend.csv", parse_dates=["date"])
conversions = pd.read_csv("/data/conversions.csv", parse_dates=["date"])

s = spend.merge(campaigns[["campaign_id", "channel"]], on="campaign_id")
v = conversions.merge(campaigns[["campaign_id", "channel"]], on="campaign_id")
result = s.groupby("channel", as_index=False).agg(spend=("spend", "sum"))""",
            },
            "hints": [
                "Aggregate spend and new customers separately before dividing.",
                "Joining spend and conversions on campaign_id alone will fan out rows; add the date if you need a detailed join.",
                "CAC is not cost per conversion.",
            ],
            "sql": """WITH spend AS (
  SELECT c.channel, SUM(ds.spend) AS spend
  FROM daily_spend ds
  JOIN campaigns c ON c.campaign_id = ds.campaign_id
  WHERE ds.date >= DATE '2025-01-01'
    AND ds.date < DATE '2026-01-01'
  GROUP BY c.channel
),
new_customers AS (
  SELECT c.channel, SUM(cv.new_customers) AS new_customers
  FROM conversions cv
  JOIN campaigns c ON c.campaign_id = cv.campaign_id
  WHERE cv.date >= DATE '2025-01-01'
    AND cv.date < DATE '2026-01-01'
  GROUP BY c.channel
)
SELECT
  s.channel,
  ROUND(s.spend, 2) AS spend,
  n.new_customers,
  ROUND(s.spend / n.new_customers, 2) AS cac
FROM spend s
JOIN new_customers n ON n.channel = s.channel
ORDER BY cac ASC, s.channel;""",
            "pandas": """import pandas as pd

campaigns = pd.read_csv("/data/campaigns.csv", parse_dates=["start_date", "end_date"])
spend = pd.read_csv("/data/daily_spend.csv", parse_dates=["date"])
conversions = pd.read_csv("/data/conversions.csv", parse_dates=["date"])

s = spend[
    (spend["date"] >= pd.Timestamp("2025-01-01"))
    & (spend["date"] < pd.Timestamp("2026-01-01"))
].merge(campaigns[["campaign_id", "channel"]], on="campaign_id")
n = conversions[
    (conversions["date"] >= pd.Timestamp("2025-01-01"))
    & (conversions["date"] < pd.Timestamp("2026-01-01"))
].merge(campaigns[["campaign_id", "channel"]], on="campaign_id")

s = s.groupby("channel", as_index=False).agg(spend=("spend", "sum"))
n = n.groupby("channel", as_index=False).agg(new_customers=("new_customers", "sum"))
result = s.merge(n, on="channel")
result["spend"] = result["spend"].round(2)
result["cac"] = (result["spend"] / result["new_customers"]).round(2)
result = result[["channel", "spend", "new_customers", "cac"]].sort_values(
    ["cac", "channel"]
).reset_index(drop=True)""",
            "explanation": "The two metrics are aggregated separately to avoid fan-out, then divided. New customers, not conversions, is the denominator because CAC is a customer-level acquisition metric.",
            "readoutPrompt": "Write one sentence naming the most efficient channel by CAC and one reason CAC alone does not determine where to invest.",
            "readoutRubric": [
                "Cites CAC and new customers",
                "Distinguishes CAC from ROAS",
                "Names a retention or payback caveat",
            ],
            "chartHint": "Bar chart: channel by cac, with new_customers as a label.",
            "skills": ["ratios", "aggregation", "comparison"],
            "ordered": True,
        },
        {
            "id": "p5-05",
            "slug": "weekly-conversion-rate",
            "moduleId": "m5",
            "number": 5,
            "title": "The conversion line",
            "datasetId": "campaign_performance",
            "difficulty": "foundation",
            "estimatedMinutes": 14,
            "briefMd": """The growth team wants a weekly view of conversion rate: total conversions divided by total clicks. Do not average daily rates; aggregate the numerator and denominator first.""",
            "questionMd": "What were weekly clicks, conversions, and conversion rate in 2025?",
            "deliverableMd": "One row per week with `week_start`, `clicks`, `conversions`, and `conversion_rate` (four decimals), sorted chronologically.",
            "constraints": [
                "2025 dates only.",
                "Week starts on Monday.",
                "Conversion rate = conversions / clicks.",
                "Aggregate numerator and denominator before dividing.",
            ],
            "tablesUsed": ["daily_spend", "conversions"],
            "starter": {
                "sql": """SELECT DATE_TRUNC('week', date)::DATE AS week_start,
  SUM(clicks) AS clicks,
  0 AS conversions,
  0 AS conversion_rate
FROM daily_spend
GROUP BY 1
ORDER BY 1;""",
                "pandas": """import pandas as pd

spend = pd.read_csv("/data/daily_spend.csv", parse_dates=["date"])
conversions = pd.read_csv("/data/conversions.csv", parse_dates=["date"])
spend["week_start"] = spend["date"].dt.to_period("W").dt.start_time
clicks = spend.groupby("week_start", as_index=False).agg(clicks=("clicks", "sum"))
result = clicks""",
            },
            "hints": [
                "Aggregate clicks and conversions separately by week.",
                "Left join conversions to clicks so a week with zero conversions is not dropped.",
                "Divide the weekly totals, not the daily rates.",
            ],
            "sql": """WITH clicks AS (
  SELECT
    DATE_TRUNC('week', date)::DATE AS week_start,
    SUM(clicks) AS clicks
  FROM daily_spend
  WHERE date >= DATE '2025-01-01'
    AND date < DATE '2026-01-01'
  GROUP BY 1
),
conv AS (
  SELECT
    DATE_TRUNC('week', date)::DATE AS week_start,
    SUM(conversions) AS conversions
  FROM conversions
  WHERE date >= DATE '2025-01-01'
    AND date < DATE '2026-01-01'
  GROUP BY 1
)
SELECT
  c.week_start,
  c.clicks,
  COALESCE(v.conversions, 0) AS conversions,
  ROUND(COALESCE(v.conversions, 0) * 1.0 / c.clicks, 4) AS conversion_rate
FROM clicks c
LEFT JOIN conv v ON v.week_start = c.week_start
ORDER BY c.week_start;""",
            "pandas": """import pandas as pd

spend = pd.read_csv("/data/daily_spend.csv", parse_dates=["date"])
conversions = pd.read_csv("/data/conversions.csv", parse_dates=["date"])

s = spend[
    (spend["date"] >= pd.Timestamp("2025-01-01"))
    & (spend["date"] < pd.Timestamp("2026-01-01"))
].copy()
s["week_start"] = s["date"].dt.to_period("W").dt.start_time
clicks = s.groupby("week_start", as_index=False).agg(clicks=("clicks", "sum"))

v = conversions[
    (conversions["date"] >= pd.Timestamp("2025-01-01"))
    & (conversions["date"] < pd.Timestamp("2026-01-01"))
].copy()
v["week_start"] = v["date"].dt.to_period("W").dt.start_time
conv = v.groupby("week_start", as_index=False).agg(
    conversions=("conversions", "sum")
)

result = clicks.merge(conv, on="week_start", how="left")
result["conversions"] = result["conversions"].fillna(0).astype(int)
result["conversion_rate"] = (
    result["conversions"] / result["clicks"]
).round(4)
result = result[
    ["week_start", "clicks", "conversions", "conversion_rate"]
].sort_values("week_start").reset_index(drop=True)""",
            "explanation": "The numerator and denominator are aggregated to the same weekly grain before division. A left join preserves weeks with no conversion rows.",
            "readoutPrompt": "Write one sentence about the conversion trend and one reason a weekly rate can move without a change in campaign quality.",
            "readoutRubric": [
                "Cites at least two weeks",
                "Describes direction",
                "Names a mix or seasonality caveat",
            ],
            "chartHint": "Line chart: week_start by conversion_rate, with clicks as a secondary context line.",
            "skills": ["date-buckets", "ratios", "trends"],
            "ordered": True,
        },
        {
            "id": "p5-06",
            "slug": "best-day-per-channel",
            "moduleId": "m5",
            "number": 6,
            "title": "The best day, fairly",
            "datasetId": "campaign_performance",
            "difficulty": "stretch",
            "estimatedMinutes": 24,
            "briefMd": """The channel owners want to know the single best revenue day for each channel in 2025. A day with one huge conversion can dominate, so keep the date and channel grain explicit.

This is a ranking problem with a time dimension. Pick one day per channel.""",
            "questionMd": "Which day generated the most revenue in each channel in 2025?",
            "deliverableMd": "One row per channel with `channel`, `date`, and `revenue` (two decimals), sorted by channel.",
            "constraints": [
                "2025 dates only.",
                "One day per channel.",
                "Revenue is summed across campaigns within the channel and day.",
                "Break ties by earliest date.",
            ],
            "tablesUsed": ["campaigns", "daily_spend", "conversions"],
            "starter": {
                "sql": """SELECT c.channel, ds.date, ROUND(SUM(cv.revenue), 2) AS revenue
FROM daily_spend ds
JOIN campaigns c ON c.campaign_id = ds.campaign_id
LEFT JOIN conversions cv ON cv.campaign_id = ds.campaign_id AND cv.date = ds.date
GROUP BY c.channel, ds.date
ORDER BY c.channel, revenue DESC;""",
                "pandas": """import pandas as pd

campaigns = pd.read_csv("/data/campaigns.csv", parse_dates=["start_date", "end_date"])
spend = pd.read_csv("/data/daily_spend.csv", parse_dates=["date"])
conversions = pd.read_csv("/data/conversions.csv", parse_dates=["date"])

s = spend.merge(campaigns[["campaign_id", "channel"]], on="campaign_id")
v = conversions.groupby(["campaign_id", "date"], as_index=False).agg(
    revenue=("revenue", "sum")
)
daily = s.merge(v, on=["campaign_id", "date"], how="left")
result = daily.groupby(["channel", "date"], as_index=False).agg(
    revenue=("revenue", "sum")
)""",
            },
            "hints": [
                "Aggregate to channel and date before ranking.",
                "Use ROW_NUMBER with revenue descending and date ascending.",
                "A day with no conversions should count as zero revenue, not be dropped.",
            ],
            "sql": """WITH daily AS (
  SELECT
    c.channel,
    ds.date,
    SUM(ds.spend) AS spend,
    COALESCE(SUM(cv.revenue), 0) AS revenue
  FROM daily_spend ds
  JOIN campaigns c ON c.campaign_id = ds.campaign_id
  LEFT JOIN conversions cv
    ON cv.campaign_id = ds.campaign_id
   AND cv.date = ds.date
  WHERE ds.date >= DATE '2025-01-01'
    AND ds.date < DATE '2026-01-01'
  GROUP BY c.channel, ds.date
),
ranked AS (
  SELECT *,
         ROW_NUMBER() OVER (
           PARTITION BY channel
           ORDER BY revenue DESC, date
         ) AS rn
  FROM daily
)
SELECT channel, date, ROUND(revenue, 2) AS revenue
FROM ranked
WHERE rn = 1
ORDER BY channel;""",
            "pandas": """import pandas as pd

campaigns = pd.read_csv("/data/campaigns.csv", parse_dates=["start_date", "end_date"])
spend = pd.read_csv("/data/daily_spend.csv", parse_dates=["date"])
conversions = pd.read_csv("/data/conversions.csv", parse_dates=["date"])

s = spend[
    (spend["date"] >= pd.Timestamp("2025-01-01"))
    & (spend["date"] < pd.Timestamp("2026-01-01"))
].merge(campaigns[["campaign_id", "channel"]], on="campaign_id")

v = conversions[
    (conversions["date"] >= pd.Timestamp("2025-01-01"))
    & (conversions["date"] < pd.Timestamp("2026-01-01"))
].groupby(["campaign_id", "date"], as_index=False).agg(
    revenue=("revenue", "sum")
)

daily = s.merge(v, on=["campaign_id", "date"], how="left")
daily["revenue"] = daily["revenue"].fillna(0)
daily = daily.groupby(["channel", "date"], as_index=False).agg(
    revenue=("revenue", "sum")
)
daily = daily.sort_values(
    ["channel", "revenue", "date"], ascending=[True, False, True]
)
daily["rn"] = daily.groupby("channel").cumcount() + 1

result = daily[daily["rn"] == 1][["channel", "date", "revenue"]].copy()
result["revenue"] = result["revenue"].round(2)
result = result.sort_values("channel").reset_index(drop=True)""",
            "explanation": "Revenue is aggregated to channel and date before ranking. The left join gives zero revenue to campaign-days without conversions, and the tie-breaker chooses the earliest date.",
            "readoutPrompt": "Write one sentence about the best day for one channel and one reason a single-day peak is a weak basis for a budget decision.",
            "readoutRubric": [
                "Cites a date and revenue",
                "Warns about single-day noise",
                "Suggests a follow-up",
            ],
            "chartHint": "Dot plot: channel by date, with revenue as point size; or a small multiple of daily revenue lines with the peak marked.",
            "skills": ["windows", "ranking", "judgment"],
            "ordered": True,
        },
    ],
}
