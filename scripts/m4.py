"""Module 4 — Follow Time."""

MODULE = {
    "id": "m4",
    "slug": "follow-time",
    "number": 4,
    "title": "Follow Time",
    "domain": "City services",
    "datasetId": "city_services",
    "summary": "Time changes the denominator. A trend is a claim about periods, not a line through points.",
    "outcomes": [
        "Aggregate by complete, comparable time periods.",
        "Join service targets and measure breach without hiding open work.",
        "Use medians, rolling windows, and aging to separate signal from noise.",
    ],
    "lessons": [
        {
            "id": "m4-sql-time",
            "slug": "sql-time-buckets-and-trends",
            "moduleId": "m4",
            "route": "sql",
            "title": "Time buckets and trends",
            "estimatedMinutes": 12,
            "objectives": [
                "Use DATE_TRUNC and half-open date ranges.",
                "Build a monthly series that does not drop boundary rows.",
            ],
            "contentMd": """## Time is a dimension with edges

A monthly report is a promise: every row belongs to exactly one month, and every month in the range is represented.

### The half-open window

```sql
WHERE created_at >= DATE '2025-01-01'
  AND created_at < DATE '2026-01-01'
```

The upper bound is exclusive. This avoids the classic `BETWEEN '2025-12-31' AND '2026-01-01'` mistake, which includes the first instant of the next year.

### Truncate, then group

```sql
SELECT
  DATE_TRUNC('month', created_at)::DATE AS month,
  COUNT(*) AS requests
FROM requests
WHERE created_at >= DATE '2025-01-01'
  AND created_at < DATE '2026-01-01'
GROUP BY 1
ORDER BY 1;
```

`DATE_TRUNC` returns a timestamp; cast it to `DATE` so the result is stable and readable.

### Complete periods

A month with no rows disappears from a `GROUP BY`. If the chart needs every month, generate a calendar and left join, or accept the gap and label it. Do not let a missing month look like a zero.

### Checkpoint

Why is `BETWEEN '2025-01-01' AND '2025-12-31'` risky for a timestamp column?""",
            "codeExample": """SELECT
  DATE_TRUNC('month', created_at)::DATE AS month,
  COUNT(*) AS requests,
  COUNT(*) FILTER (WHERE status = 'closed') AS closed_requests
FROM requests
WHERE created_at >= TIMESTAMP '2025-01-01 00:00:00'
  AND created_at < TIMESTAMP '2026-01-01 00:00:00'
GROUP BY 1
ORDER BY 1;""",
            "checkpoint": "It excludes almost all of December 31 because the timestamp is after midnight. Use a half-open range ending at the next day or year.",
            "relatedProblemSlug": "monthly-request-volume",
        },
        {
            "id": "m4-sql-sla",
            "slug": "sql-cohorts-sla-and-aging",
            "moduleId": "m4",
            "route": "sql",
            "title": "Cohorts, SLA, and aging",
            "estimatedMinutes": 14,
            "objectives": [
                "Join a service-level target table without dropping unmatched requests.",
                "Compute breach and age with explicit quality filters.",
            ],
            "contentMd": """## A service level is a definition plus a clock

An SLA breach is not “closed late.” It is:

> resolution hours > target hours for the agency and service type.

That requires a target, a start, an end, and a rule for open work.

### Join the target, keep the population honest

```sql
SELECT r.*, s.target_hours
FROM requests r
JOIN sla_targets s
  ON s.agency = r.agency
 AND s.service_type = r.service_type
WHERE r.status = 'closed';
```

An inner join silently drops requests with no target. That may be correct — but say so. If you need to show missing targets, use a left join and count nulls.

### The quality filter

```sql
AND r.closed_at >= r.created_at
```

A negative duration is a data-quality signal, not a very fast team. Exclude it and report how many rows you excluded.

### Aging open work

Age is measured from creation to a fixed as-of date:

```sql
DATE_DIFF('day', created_at::DATE, DATE '2025-12-31') AS age_days
```

Open work should not be forced into a resolution-time calculation. It has a different clock.

### Checkpoint

Why should open requests be excluded from median resolution time but included in backlog aging?""",
            "codeExample": """WITH closed AS (
  SELECT r.agency, r.created_at, r.closed_at, s.target_hours,
         EXTRACT(EPOCH FROM (r.closed_at - r.created_at)) / 3600.0 AS hours
  FROM requests r
  JOIN sla_targets s
    ON s.agency = r.agency AND s.service_type = r.service_type
  WHERE r.status = 'closed'
    AND r.closed_at >= r.created_at
)
SELECT agency,
       COUNT(*) AS closed_requests,
       COUNT(*) FILTER (WHERE hours > target_hours) AS breaches
FROM closed
GROUP BY agency;""",
            "checkpoint": "Open requests have no resolution time yet. They belong in an aging view, not a completed-work median.",
            "relatedProblemSlug": "sla-breach-rate",
        },
        {
            "id": "m4-pd-datetime",
            "slug": "pandas-datetime-is-a-skill",
            "moduleId": "m4",
            "route": "pandas",
            "title": "Datetime is a skill",
            "estimatedMinutes": 12,
            "objectives": [
                "Parse dates deliberately and check for failures.",
                "Use the .dt accessor to bucket and extract time.",
            ],
            "contentMd": """## A date string is not a date

```python
requests = pd.read_csv(
    "/data/requests.csv",
    parse_dates=["created_at", "closed_at"],
)
```

Parse once, at the boundary. Then check:

```python
requests["created_at"].isna().sum()
```

A parse failure becomes `NaT`. If you do not look, it becomes a silent exclusion.

### The .dt accessor

```python
requests["month"] = requests["created_at"].dt.to_period("M").dt.to_timestamp()
requests["week"] = requests["created_at"].dt.to_period("W").dt.start_time
requests["hour"] = requests["created_at"].dt.hour
```

- `.dt.to_period("M")` makes month buckets.
- `.dt.to_timestamp()` turns the period back into a date for plotting and joining.
- `.dt.normalize()` removes the time component.

### Durations

```python
hours = (requests["closed_at"] - requests["created_at"]).dt.total_seconds() / 3600
```

Subtract timestamps first, then convert. Do not subtract strings.

### Checkpoint

You parse `closed_at` and 12 values become `NaT`. What are the two possible explanations?""",
            "codeExample": """requests["month"] = (
    requests["created_at"].dt.to_period("M").dt.to_timestamp()
)
requests["hours"] = (
    requests["closed_at"] - requests["created_at"]
).dt.total_seconds() / 3600

monthly = requests.groupby("month", as_index=False).agg(
    requests=("request_id", "count")
)""",
            "checkpoint": "The source values are blank or invalid, or they use a format pandas could not infer without an explicit format string.",
            "relatedProblemSlug": "monthly-request-volume",
        },
        {
            "id": "m4-pd-rolling",
            "slug": "pandas-resample-rolling-cohort",
            "moduleId": "m4",
            "route": "pandas",
            "title": "Resample, rolling, cohort",
            "estimatedMinutes": 14,
            "objectives": [
                "Choose between resample and groupby for time series.",
                "Use rolling windows with an explicit minimum period.",
            ],
            "contentMd": """## Three time tools

### groupby on a period

```python
monthly = df.groupby(monthly_period, as_index=False).agg(...)
```

Good when you already have a period column and want a table.

### resample

```python
weekly = (
    df.set_index("created_at")
      .resample("W-MON")
      .agg(requests=("request_id", "count"))
)
```

Good when the datetime index is the organizing dimension and you want every period, including empty ones.

### rolling

```python
weekly["rolling_8w"] = (
    weekly["median_hours"].rolling(8, min_periods=1).mean()
)
```

A rolling window smooths noise. `min_periods=1` lets the first rows exist; without it, the first seven rows are `NaN`.

### The interpretation trap

A rolling average is not a trend test. It shows a smoothed path, not whether the change is statistically meaningful. Label it honestly.

### Checkpoint

Why does `rolling(8)` produce `NaN` for the first seven rows by default?""",
            "codeExample": """weekly = (
    closed.set_index("created_at")
          .resample("W-MON")
          .agg(median_hours=("hours", "median"))
          .reset_index()
)
weekly["rolling_8w"] = (
    weekly["median_hours"].rolling(8, min_periods=1).mean().round(2)
)""",
            "checkpoint": "The window needs eight observations, and the default min_periods equals the window size. Set min_periods=1 to use the available history.",
            "relatedProblemSlug": "resolution-rolling",
        },
    ],
    "problems": [
        {
            "id": "p4-01",
            "slug": "monthly-request-volume",
            "moduleId": "m4",
            "number": 1,
            "title": "The city’s monthly load",
            "datasetId": "city_services",
            "difficulty": "foundation",
            "estimatedMinutes": 12,
            "briefMd": """The city manager wants a monthly view of 311 demand for 2025. For each month, show how many requests were created and how many of those are currently closed.

This is a demand view, not a completion view: a request created in January and closed in March still belongs to January.""",
            "questionMd": "How many requests were created each month in 2025, and how many of those are currently closed?",
            "deliverableMd": "One row per month with `month`, `requests`, and `closed_requests`, sorted chronologically.",
            "constraints": [
                "Requests created in 2025.",
                "Month is the first day of the month.",
                "Closed means the current status is closed.",
            ],
            "tablesUsed": ["requests"],
            "starter": {
                "sql": """SELECT DATE_TRUNC('month', created_at)::DATE AS month,
  COUNT(*) AS requests,
  0 AS closed_requests
FROM requests
WHERE created_at >= TIMESTAMP '2025-01-01 00:00:00'
  AND created_at < TIMESTAMP '2026-01-01 00:00:00'
GROUP BY 1
ORDER BY 1;""",
                "pandas": """import pandas as pd

requests = pd.read_csv("/data/requests.csv", parse_dates=["created_at", "closed_at"])
r = requests[
    (requests["created_at"] >= pd.Timestamp("2025-01-01"))
    & (requests["created_at"] < pd.Timestamp("2026-01-01"))
].copy()
r["month"] = r["created_at"].dt.to_period("M").dt.to_timestamp()

result = r.groupby("month", as_index=False).agg(
    requests=("request_id", "count"),
)""",
            },
            "hints": [
                "Filter to 2025 before grouping.",
                "Count closed requests with a conditional count; do not filter them out of the denominator.",
                "Use a half-open date range and truncate to month.",
            ],
            "sql": """SELECT
  DATE_TRUNC('month', created_at)::DATE AS month,
  COUNT(*) AS requests,
  COUNT(*) FILTER (WHERE status = 'closed') AS closed_requests
FROM requests
WHERE created_at >= TIMESTAMP '2025-01-01 00:00:00'
  AND created_at < TIMESTAMP '2026-01-01 00:00:00'
GROUP BY 1
ORDER BY 1;""",
            "pandas": """import pandas as pd

requests = pd.read_csv("/data/requests.csv", parse_dates=["created_at", "closed_at"])
r = requests[
    (requests["created_at"] >= pd.Timestamp("2025-01-01"))
    & (requests["created_at"] < pd.Timestamp("2026-01-01"))
].copy()
r["month"] = r["created_at"].dt.to_period("M").dt.to_timestamp()

result = r.groupby("month", as_index=False).agg(
    requests=("request_id", "count"),
    closed_requests=("status", lambda s: (s == "closed").sum()),
)
result = result[["month", "requests", "closed_requests"]].sort_values(
    "month"
).reset_index(drop=True)""",
            "explanation": "The filter is half-open, so every 2025 request is counted exactly once. The conditional count keeps all requests in the denominator while counting only currently closed ones.",
            "readoutPrompt": "Write one sentence about the busiest month and one reason the closed count should not be read as a completion rate.",
            "readoutRubric": [
                "Cites monthly volume",
                "Distinguishes demand from completion",
                "Names a limitation of the current status",
            ],
            "chartHint": "Line or bar chart: month by requests; add closed_requests as a second series.",
            "skills": ["date-buckets", "trends"],
            "ordered": True,
        },
        {
            "id": "p4-02",
            "slug": "median-resolution-agency",
            "moduleId": "m4",
            "number": 2,
            "title": "How long does it take?",
            "datasetId": "city_services",
            "difficulty": "working",
            "estimatedMinutes": 18,
            "briefMd": """The public works committee wants a fair comparison of resolution time by agency. Use closed 2025 requests and report the median, not the average: a few very old requests should not define the typical experience.

Exclude rows where the close timestamp is before the create timestamp.""",
            "questionMd": "What is the median resolution time in hours for closed 2025 requests, by agency?",
            "deliverableMd": "One row per agency with `agency`, `closed_requests`, and `median_hours` (two decimals), longest median first.",
            "constraints": [
                "Closed requests created in 2025.",
                "Exclude negative durations.",
                "Median, not average.",
                "One row per agency.",
            ],
            "tablesUsed": ["requests"],
            "starter": {
                "sql": """SELECT agency,
  COUNT(*) AS closed_requests,
  ROUND(AVG(EXTRACT(EPOCH FROM (closed_at - created_at)) / 3600.0), 2) AS median_hours
FROM requests
WHERE status = 'closed'
GROUP BY agency
ORDER BY median_hours DESC;""",
                "pandas": """import pandas as pd

requests = pd.read_csv("/data/requests.csv", parse_dates=["created_at", "closed_at"])
closed = requests[requests["status"] == "closed"].copy()
closed["hours"] = (closed["closed_at"] - closed["created_at"]).dt.total_seconds() / 3600

result = closed.groupby("agency", as_index=False).agg(
    closed_requests=("request_id", "count"),
    median_hours=("hours", "mean"),
)""",
            },
            "hints": [
                "Use MEDIAN in SQL and .median() in pandas.",
                "Filter to 2025 and remove negative durations.",
                "A median is not an average; the function matters.",
            ],
            "sql": """SELECT
  agency,
  COUNT(*) AS closed_requests,
  ROUND(
    MEDIAN(EXTRACT(EPOCH FROM (closed_at - created_at)) / 3600.0),
    2
  ) AS median_hours
FROM requests
WHERE status = 'closed'
  AND created_at >= TIMESTAMP '2025-01-01 00:00:00'
  AND created_at < TIMESTAMP '2026-01-01 00:00:00'
  AND closed_at >= created_at
GROUP BY agency
ORDER BY median_hours DESC, agency;""",
            "pandas": """import pandas as pd

requests = pd.read_csv("/data/requests.csv", parse_dates=["created_at", "closed_at"])
closed = requests[
    (requests["status"] == "closed")
    & (requests["created_at"] >= pd.Timestamp("2025-01-01"))
    & (requests["created_at"] < pd.Timestamp("2026-01-01"))
    & (requests["closed_at"] >= requests["created_at"])
].copy()
closed["hours"] = (
    closed["closed_at"] - closed["created_at"]
).dt.total_seconds() / 3600

result = closed.groupby("agency", as_index=False).agg(
    closed_requests=("request_id", "count"),
    median_hours=("hours", "median"),
)
result["median_hours"] = result["median_hours"].round(2)
result = result[["agency", "closed_requests", "median_hours"]].sort_values(
    ["median_hours", "agency"], ascending=[False, True]
).reset_index(drop=True)""",
            "explanation": "The median is robust to a long tail of old requests. The quality filter removes impossible negative durations before the calculation.",
            "readoutPrompt": "Write one sentence comparing the slowest agency to the next, and one reason median resolution time is not a complete service measure.",
            "readoutRubric": [
                "Cites median hours and counts",
                "Distinguishes median from average",
                "Names a limitation such as complexity mix",
            ],
            "chartHint": "Horizontal bar chart: agency by median_hours, with closed request counts as labels.",
            "skills": ["medians", "filtering", "quality"],
            "ordered": True,
        },
        {
            "id": "p4-03",
            "slug": "sla-breach-rate",
            "moduleId": "m4",
            "number": 3,
            "title": "The SLA breach rate",
            "datasetId": "city_services",
            "difficulty": "working",
            "estimatedMinutes": 20,
            "briefMd": """The city has service-level targets by agency and service type. The deputy manager wants to know which agencies miss their targets most often, using closed 2025 requests.

Only requests with a matching target count. Exclude negative durations.""",
            "questionMd": "For closed 2025 requests with a matching SLA target, what is the breach rate by agency?",
            "deliverableMd": "One row per agency with `agency`, `closed_requests`, `breaches`, and `breach_rate` (four decimals), highest rate first.",
            "constraints": [
                "Closed 2025 requests only.",
                "Join the target on both agency and service type.",
                "Exclude negative durations.",
                "A breach is resolution hours greater than target hours.",
            ],
            "tablesUsed": ["requests", "sla_targets"],
            "starter": {
                "sql": """SELECT r.agency,
  COUNT(*) AS closed_requests,
  0 AS breaches,
  0 AS breach_rate
FROM requests r
JOIN sla_targets s ON s.agency = r.agency AND s.service_type = r.service_type
WHERE r.status = 'closed'
GROUP BY r.agency
ORDER BY breach_rate DESC;""",
                "pandas": """import pandas as pd

requests = pd.read_csv("/data/requests.csv", parse_dates=["created_at", "closed_at"])
sla = pd.read_csv("/data/sla_targets.csv")
closed = requests[requests["status"] == "closed"].merge(
    sla, on=["agency", "service_type"], how="inner"
)
closed["hours"] = (closed["closed_at"] - closed["created_at"]).dt.total_seconds() / 3600

result = closed.groupby("agency", as_index=False).agg(
    closed_requests=("request_id", "count")
)""",
            },
            "hints": [
                "Create a breach flag by comparing resolution hours to target hours.",
                "Sum the flag and divide by the count in the same group.",
                "An inner join is correct only because you want requests with a target; say so in the readout.",
            ],
            "sql": """WITH closed AS (
  SELECT
    r.agency,
    r.created_at,
    r.closed_at,
    s.target_hours,
    EXTRACT(EPOCH FROM (r.closed_at - r.created_at)) / 3600.0 AS hours
  FROM requests r
  JOIN sla_targets s
    ON s.agency = r.agency
   AND s.service_type = r.service_type
  WHERE r.status = 'closed'
    AND r.created_at >= TIMESTAMP '2025-01-01 00:00:00'
    AND r.created_at < TIMESTAMP '2026-01-01 00:00:00'
    AND r.closed_at >= r.created_at
)
SELECT
  agency,
  COUNT(*) AS closed_requests,
  COUNT(*) FILTER (WHERE hours > target_hours) AS breaches,
  ROUND(
    COUNT(*) FILTER (WHERE hours > target_hours) * 1.0 / COUNT(*),
    4
  ) AS breach_rate
FROM closed
GROUP BY agency
ORDER BY breach_rate DESC, agency;""",
            "pandas": """import pandas as pd

requests = pd.read_csv("/data/requests.csv", parse_dates=["created_at", "closed_at"])
sla = pd.read_csv("/data/sla_targets.csv")

closed = requests[
    (requests["status"] == "closed")
    & (requests["created_at"] >= pd.Timestamp("2025-01-01"))
    & (requests["created_at"] < pd.Timestamp("2026-01-01"))
    & (requests["closed_at"] >= requests["created_at"])
].merge(sla, on=["agency", "service_type"], how="inner")

closed["hours"] = (
    closed["closed_at"] - closed["created_at"]
).dt.total_seconds() / 3600
closed["breach"] = closed["hours"] > closed["target_hours"]

result = closed.groupby("agency", as_index=False).agg(
    closed_requests=("request_id", "count"),
    breaches=("breach", "sum"),
)
result["breach_rate"] = (
    result["breaches"] / result["closed_requests"]
).round(4)
result = result[
    ["agency", "closed_requests", "breaches", "breach_rate"]
].sort_values(
    ["breach_rate", "agency"], ascending=[False, True]
).reset_index(drop=True)""",
            "explanation": "The target is joined on the full service key. Breach is a boolean comparison, summed within each agency. The inner join intentionally limits the population to requests with a defined target.",
            "readoutPrompt": "Write one sentence naming the agency with the highest breach rate and one caveat about comparing agencies with different service mixes.",
            "readoutRubric": [
                "Cites a breach rate and denominator",
                "Names a service-mix caveat",
                "Suggests one operational question",
            ],
            "chartHint": "Bar chart: agency by breach_rate, with closed request counts as labels.",
            "skills": ["joins", "rates", "dates"],
            "ordered": True,
        },
        {
            "id": "p4-04",
            "slug": "requests-per-10k",
            "moduleId": "m4",
            "number": 4,
            "title": "Requests per 10,000 residents",
            "datasetId": "city_services",
            "difficulty": "working",
            "estimatedMinutes": 18,
            "briefMd": """Raw request counts favor big neighborhoods. The equity office wants demand normalized by population so small neighborhoods are not invisible.

Use 2025 requests and the neighborhood population table.""",
            "questionMd": "How many 2025 requests per 10,000 residents did each neighborhood generate?",
            "deliverableMd": "One row per neighborhood with `neighborhood`, `population`, `requests`, and `per_10k` (two decimals), highest rate first.",
            "constraints": [
                "Requests created in 2025.",
                "Include neighborhoods with zero requests.",
                "Normalize by population, not by area.",
            ],
            "tablesUsed": ["neighborhoods", "requests"],
            "starter": {
                "sql": """SELECT n.name AS neighborhood,
  n.population,
  COUNT(r.request_id) AS requests,
  ROUND(COUNT(r.request_id) * 10000.0 / n.population, 2) AS per_10k
FROM neighborhoods n
LEFT JOIN requests r ON r.neighborhood_id = n.neighborhood_id
GROUP BY n.neighborhood_id, n.name, n.population
ORDER BY per_10k DESC;""",
                "pandas": """import pandas as pd

neighborhoods = pd.read_csv("/data/neighborhoods.csv")
requests = pd.read_csv("/data/requests.csv", parse_dates=["created_at", "closed_at"])
counts = requests.groupby("neighborhood_id", as_index=False).agg(
    requests=("request_id", "count")
)
result = neighborhoods.merge(counts, on="neighborhood_id", how="left")
result["requests"] = result["requests"].fillna(0)""",
            },
            "hints": [
                "Use a left join from neighborhoods so zero-request areas survive.",
                "Filter requests to 2025 inside the join condition or before aggregating.",
                "Multiply by 10,000 and divide by population; keep the unit in the column name.",
            ],
            "sql": """SELECT
  n.name AS neighborhood,
  n.population,
  COUNT(r.request_id) AS requests,
  ROUND(COUNT(r.request_id) * 10000.0 / n.population, 2) AS per_10k
FROM neighborhoods n
LEFT JOIN requests r
  ON r.neighborhood_id = n.neighborhood_id
 AND r.created_at >= TIMESTAMP '2025-01-01 00:00:00'
 AND r.created_at < TIMESTAMP '2026-01-01 00:00:00'
GROUP BY n.neighborhood_id, n.name, n.population
ORDER BY per_10k DESC, n.name;""",
            "pandas": """import pandas as pd

neighborhoods = pd.read_csv("/data/neighborhoods.csv")
requests = pd.read_csv("/data/requests.csv", parse_dates=["created_at", "closed_at"])

r = requests[
    (requests["created_at"] >= pd.Timestamp("2025-01-01"))
    & (requests["created_at"] < pd.Timestamp("2026-01-01"))
]
counts = r.groupby("neighborhood_id", as_index=False).agg(
    requests=("request_id", "count")
)

result = neighborhoods.merge(counts, on="neighborhood_id", how="left")
result["requests"] = result["requests"].fillna(0).astype(int)
result["per_10k"] = (
    result["requests"] * 10000.0 / result["population"]
).round(2)
result = result[["name", "population", "requests", "per_10k"]].rename(
    columns={"name": "neighborhood"}
).sort_values(
    ["per_10k", "neighborhood"], ascending=[False, True]
).reset_index(drop=True)""",
            "explanation": "The left join keeps every neighborhood, including those with no requests. Normalizing by population turns a count into a comparable rate.",
            "readoutPrompt": "Write one sentence about which neighborhood has the highest demand per resident and one reason this rate does not prove need.",
            "readoutRubric": [
                "Cites per_10k and population",
                "Distinguishes demand from need",
                "Names a reporting-bias possibility",
            ],
            "chartHint": "Bar chart: neighborhood by per_10k, sorted descending; annotate population for context.",
            "skills": ["joins", "normalization", "rates"],
            "ordered": True,
        },
        {
            "id": "p4-05",
            "slug": "backlog-aging",
            "moduleId": "m4",
            "number": 5,
            "title": "The backlog is aging",
            "datasetId": "city_services",
            "difficulty": "stretch",
            "estimatedMinutes": 22,
            "briefMd": """The operations team wants to know how old the open backlog is as of December 31, 2025. Age buckets are 0–7, 8–30, 31–90, and 90+ days.

Open and in-progress requests count. Closed requests do not.""",
            "questionMd": "How many open requests are in each age bucket as of 2025-12-31?",
            "deliverableMd": "One row per bucket with `age_bucket` and `open_requests`, in bucket order.",
            "constraints": [
                "Status is open or in_progress.",
                "Age is measured from creation date to 2025-12-31.",
                "Use the four buckets in order.",
            ],
            "tablesUsed": ["requests"],
            "starter": {
                "sql": """SELECT
  CASE WHEN age_days <= 7 THEN '0-7'
       WHEN age_days <= 30 THEN '8-30'
       WHEN age_days <= 90 THEN '31-90'
       ELSE '90+' END AS age_bucket,
  COUNT(*) AS open_requests
FROM (
  SELECT request_id,
         DATE_DIFF('day', created_at::DATE, DATE '2025-12-31') AS age_days
  FROM requests
  WHERE status IN ('open', 'in_progress')
)
GROUP BY 1
ORDER BY 1;""",
                "pandas": """import pandas as pd

requests = pd.read_csv("/data/requests.csv", parse_dates=["created_at", "closed_at"])
openr = requests[requests["status"].isin(["open", "in_progress"])].copy()
openr["age_days"] = (
    pd.Timestamp("2025-12-31") - openr["created_at"].dt.normalize()
).dt.days

result = openr.groupby("age_days", as_index=False).agg(
    open_requests=("request_id", "count")
)""",
            },
            "hints": [
                "Calculate a numeric age first, then bucket it.",
                "Use CASE in SQL and pd.cut in pandas.",
                "Do not use the current date; use the fixed as-of date so the result is reproducible.",
            ],
            "sql": """WITH open_requests AS (
  SELECT
    request_id,
    DATE_DIFF('day', created_at::DATE, DATE '2025-12-31') AS age_days
  FROM requests
  WHERE status IN ('open', 'in_progress')
)
SELECT
  CASE
    WHEN age_days <= 7 THEN '0-7'
    WHEN age_days <= 30 THEN '8-30'
    WHEN age_days <= 90 THEN '31-90'
    ELSE '90+'
  END AS age_bucket,
  COUNT(*) AS open_requests
FROM open_requests
GROUP BY 1
ORDER BY CASE
  WHEN age_bucket = '0-7' THEN 1
  WHEN age_bucket = '8-30' THEN 2
  WHEN age_bucket = '31-90' THEN 3
  ELSE 4
END;""",
            "pandas": """import pandas as pd

requests = pd.read_csv("/data/requests.csv", parse_dates=["created_at", "closed_at"])
openr = requests[requests["status"].isin(["open", "in_progress"])].copy()
openr["age_days"] = (
    pd.Timestamp("2025-12-31") - openr["created_at"].dt.normalize()
).dt.days

openr["age_bucket"] = pd.cut(
    openr["age_days"],
    bins=[-1, 7, 30, 90, 100000],
    labels=["0-7", "8-30", "31-90", "90+"],
)
result = openr.groupby(
    "age_bucket", as_index=False, observed=True
).agg(open_requests=("request_id", "count"))
result["age_bucket"] = result["age_bucket"].astype(str)
order = {"0-7": 1, "8-30": 2, "31-90": 3, "90+": 4}
result = result[["age_bucket", "open_requests"]].sort_values(
    "age_bucket", key=lambda s: s.map(order)
).reset_index(drop=True)""",
            "explanation": "Age is computed against a fixed as-of date, then bucketed. The bucket boundaries are inclusive at the top, so day 7 is in 0-7 and day 8 is in 8-30.",
            "readoutPrompt": "Write one sentence about the oldest bucket and one operational recommendation that follows from it.",
            "readoutRubric": [
                "Cites at least two buckets",
                "Connects age to an operational action",
                "Names a data limitation",
            ],
            "chartHint": "Bar chart: age_bucket by open_requests, in bucket order.",
            "skills": ["aging", "buckets", "judgment"],
            "ordered": True,
        },
        {
            "id": "p4-06",
            "slug": "resolution-rolling",
            "moduleId": "m4",
            "number": 6,
            "title": "The trend behind the noise",
            "datasetId": "city_services",
            "difficulty": "stretch",
            "estimatedMinutes": 24,
            "briefMd": """Weekly median resolution time jumps around. The deputy manager wants an eight-week rolling average to see whether the service is actually improving or just noisy.

Use closed 2025 requests with valid durations. The rolling window includes the current week and the previous seven.""",
            "questionMd": "What is the weekly median resolution time and its eight-week rolling average in 2025?",
            "deliverableMd": "One row per week with `week_start`, `median_hours` (two decimals), and `rolling_8w` (two decimals), sorted chronologically.",
            "constraints": [
                "Closed 2025 requests only.",
                "Exclude negative durations.",
                "Week starts on Monday.",
                "Rolling window: current week plus seven prior weeks, using available history at the start.",
            ],
            "tablesUsed": ["requests"],
            "starter": {
                "sql": """WITH weekly AS (
  SELECT DATE_TRUNC('week', created_at)::DATE AS week_start,
         MEDIAN(EXTRACT(EPOCH FROM (closed_at - created_at)) / 3600.0) AS median_hours
  FROM requests
  WHERE status = 'closed'
  GROUP BY 1
)
SELECT week_start,
  ROUND(median_hours, 2) AS median_hours,
  ROUND(AVG(median_hours) OVER (ORDER BY week_start), 2) AS rolling_8w
FROM weekly
ORDER BY week_start;""",
                "pandas": """import pandas as pd

requests = pd.read_csv("/data/requests.csv", parse_dates=["created_at", "closed_at"])
closed = requests[requests["status"] == "closed"].copy()
closed["hours"] = (closed["closed_at"] - closed["created_at"]).dt.total_seconds() / 3600
closed["week_start"] = closed["created_at"].dt.to_period("W").dt.start_time

weekly = closed.groupby("week_start", as_index=False).agg(
    median_hours=("hours", "median")
)
weekly["rolling_8w"] = weekly["median_hours"].rolling(8).mean()
result = weekly[["week_start", "median_hours", "rolling_8w"]].sort_values("week_start").reset_index(drop=True)""",
            },
            "hints": [
                "Aggregate to weekly median first, then apply the window.",
                "The SQL window should use ROWS BETWEEN 7 PRECEDING AND CURRENT ROW.",
                "In pandas, use rolling(8, min_periods=1) so early weeks are not dropped.",
            ],
            "sql": """WITH weekly AS (
  SELECT
    DATE_TRUNC('week', created_at)::DATE AS week_start,
    MEDIAN(EXTRACT(EPOCH FROM (closed_at - created_at)) / 3600.0) AS median_hours
  FROM requests
  WHERE status = 'closed'
    AND created_at >= TIMESTAMP '2025-01-01 00:00:00'
    AND created_at < TIMESTAMP '2026-01-01 00:00:00'
    AND closed_at >= created_at
  GROUP BY 1
)
SELECT
  week_start,
  ROUND(median_hours, 2) AS median_hours,
  ROUND(
    AVG(median_hours) OVER (
      ORDER BY week_start
      ROWS BETWEEN 7 PRECEDING AND CURRENT ROW
    ),
    2
  ) AS rolling_8w
FROM weekly
ORDER BY week_start;""",
            "pandas": """import pandas as pd

requests = pd.read_csv("/data/requests.csv", parse_dates=["created_at", "closed_at"])
closed = requests[
    (requests["status"] == "closed")
    & (requests["created_at"] >= pd.Timestamp("2025-01-01"))
    & (requests["created_at"] < pd.Timestamp("2026-01-01"))
    & (requests["closed_at"] >= requests["created_at"])
].copy()
closed["hours"] = (
    closed["closed_at"] - closed["created_at"]
).dt.total_seconds() / 3600
closed["week_start"] = closed["created_at"].dt.to_period("W").dt.start_time

weekly = closed.groupby("week_start", as_index=False).agg(
    median_hours=("hours", "median")
)
weekly["median_hours"] = weekly["median_hours"].round(2)
weekly["rolling_8w"] = (
    weekly["median_hours"].rolling(8, min_periods=1).mean().round(2)
)
result = weekly[["week_start", "median_hours", "rolling_8w"]].sort_values(
    "week_start"
).reset_index(drop=True)""",
            "explanation": "The weekly median is computed first. The rolling average then smooths the weekly series over the current week and seven prior weeks, using available history at the start.",
            "readoutPrompt": "Write one sentence about the direction of the smoothed trend and one reason a rolling average is not proof of improvement.",
            "readoutRubric": [
                "Describes direction, not a single point",
                "Distinguishes smoothing from causation",
                "Names a data or operational caveat",
            ],
            "chartHint": "Line chart: week_start by median_hours with a thicker rolling_8w line; annotate one turning point.",
            "skills": ["rolling", "trends", "time-series"],
            "ordered": True,
            "numericTolerance": 0.02,
        },
    ],
}
