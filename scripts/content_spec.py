"""Authored curriculum source for Query & Frame v0.1.

This file is intentionally explicit: every problem carries its canonical SQL,
its complete pandas solution, hints, rubric, and chart guidance. The build
script validates that SQL and pandas return the same result before publishing
`content/curriculum.json`.
"""

CONTENT_VERSION = "0.1.0"


MODULES = [
    {
        "id": "m1",
        "slug": "frame-the-question",
        "number": 1,
        "title": "Frame the Question",
        "domain": "SaaS growth",
        "datasetId": "saas_growth",
        "summary": "Before you write a query, decide what one row means, who counts, and which date boundary is honest.",
        "outcomes": [
            "State the grain of a table before analyzing it.",
            "Turn a vague term like active into an explicit definition.",
            "Filter a population without silently dropping or duplicating accounts.",
        ],
        "lessons": [
            {
                "id": "m1-sql-shape",
                "slug": "sql-shape-of-a-table",
                "moduleId": "m1",
                "route": "sql",
                "title": "The shape of a table",
                "estimatedMinutes": 8,
                "objectives": [
                    "Identify the grain, key, and date columns of a table.",
                    "Use COUNT, COUNT(DISTINCT), and LIMIT to profile a table before querying it.",
                ],
                "contentMd": """## The first question is not “what query?”

It is **“what does one row represent?”**

That is the table’s **grain**. If one row is an account, then counting rows counts accounts. If one row is a subscription period, counting rows counts periods — not customers. Most analysis errors start here.

### A work pattern

Before you aggregate anything, answer four questions:

1. **Grain** — one row per what?
2. **Key** — what uniquely identifies a row?
3. **Dates** — which column says when the row became true?
4. **Nulls** — what does an empty value mean: unknown, not applicable, or still open?

### Try it

```sql
SELECT * FROM accounts LIMIT 5;

SELECT
  COUNT(*) AS rows,
  COUNT(DISTINCT account_id) AS accounts,
  MIN(created_at) AS first_created,
  MAX(created_at) AS last_created
FROM accounts;
```

If `rows` and `accounts` differ, you are not looking at one row per account. Stop and find out why.

### The trap

```sql
-- This counts subscription periods, not accounts.
SELECT COUNT(*) FROM subscriptions;
```

An account can have an upgrade, a renewal, or a canceled period. To count accounts, you need `COUNT(DISTINCT account_id)` and a definition of which periods count.

### Checkpoint

What is the grain of `subscriptions`? What would break if you joined `events` directly to `subscriptions` without thinking about that grain?""",
                "codeExample": """-- Profile before you analyze.
SELECT
  COUNT(*) AS rows,
  COUNT(DISTINCT account_id) AS accounts,
  COUNT(*) FILTER (WHERE ended_at IS NULL) AS open_periods
FROM subscriptions;""",
                "checkpoint": "One row is a subscription period. Joining events to subscriptions can duplicate events across periods.",
                "relatedProblemSlug": "active-base",
            },
            {
                "id": "m1-sql-filter",
                "slug": "sql-filtering-with-a-business-definition",
                "moduleId": "m1",
                "route": "sql",
                "title": "Filtering with a business definition",
                "estimatedMinutes": 10,
                "objectives": [
                    "Translate a business term into explicit SQL predicates.",
                    "Handle date boundaries and NULLs deliberately.",
                ],
                "contentMd": """## “Active” is not a column

A stakeholder says “active accounts.” You have `status`, `started_at`, `ended_at`, and `churned_at`. Which one is the truth?

The answer is a **definition**: a population, a time window, and a rule.

### The pattern

Write the definition in words first:

> An account is active on March 31 if it has a subscription that started on or before March 31 and has not ended before March 31.

Then translate it:

```sql
SELECT COUNT(DISTINCT a.account_id) AS active_accounts
FROM accounts a
JOIN subscriptions s
  ON s.account_id = a.account_id
WHERE a.is_internal = FALSE
  AND s.started_at <= DATE '2025-03-31'
  AND (s.ended_at IS NULL OR s.ended_at >= DATE '2025-03-31');
```

### Two boundaries, two bugs

- `ended_at >= date` includes a subscription that ended on the date.
- `ended_at > date` excludes it.
- `ended_at IS NULL` must be handled separately, because `NULL > date` is not true.

### Exclusions are part of the definition

Internal sandboxes, test accounts, duplicate imports, and cancelled orders are not neutral. Name each exclusion and say why it belongs in the analysis.

### Checkpoint

Why is `status = 'active'` alone not enough to answer “how many accounts were active on March 31?”""",
                "codeExample": """-- A definition you can defend.
SELECT COUNT(DISTINCT a.account_id) AS active_accounts
FROM accounts a
JOIN subscriptions s ON s.account_id = a.account_id
WHERE a.is_internal = FALSE
  AND s.started_at <= DATE '2025-03-31'
  AND (s.ended_at IS NULL OR s.ended_at >= DATE '2025-03-31');""",
                "checkpoint": "Current status does not tell you whether coverage existed on a historical date. Date ranges do.",
                "relatedProblemSlug": "trial-conversion",
            },
            {
                "id": "m1-pd-inspect",
                "slug": "pandas-load-inspect-trust",
                "moduleId": "m1",
                "route": "pandas",
                "title": "Load, inspect, trust",
                "estimatedMinutes": 8,
                "objectives": [
                    "Profile a DataFrame for shape, types, nulls, and duplicates.",
                    "Spot grain and quality problems before transforming.",
                ],
                "contentMd": """## Read the data before you reshape it

A pandas analysis starts with three lines of curiosity, not a transformation.

```python
accounts = pd.read_csv("/data/accounts.csv")
accounts.shape
accounts.dtypes
accounts.isna().sum()
```

### The profile

| Question | Method |
|---|---|
| How many rows and columns? | `.shape` |
| What type is each column? | `.dtypes` |
| Where are the nulls? | `.isna().sum()` |
| Are there duplicate keys? | `.duplicated("account_id").sum()` |
| What are the ranges? | `.describe(include="all")` |

### Parse dates on load

If a date column is still a string, every comparison is a string comparison. Parse it once:

```python
accounts = pd.read_csv(
    "/data/accounts.csv",
    parse_dates=["created_at", "converted_at", "trial_started_at", "churned_at"],
)
```

Then check what failed to parse:

```python
accounts["created_at"].isna().sum()
```

### The trap

`.describe()` on a numeric column can hide impossible values. A seat count of `0` is not an outlier that disappears; it is a data-quality question.

### Checkpoint

You load a table with 420 rows and 419 unique `account_id` values. What do you need to find before you aggregate?""",
                "codeExample": """accounts = pd.read_csv(
    "/data/accounts.csv",
    parse_dates=["created_at", "converted_at", "trial_started_at", "churned_at"],
)
print(accounts.shape)
print(accounts.dtypes)
print(accounts.isna().sum().sort_values(ascending=False).head())
print("duplicate account_ids:", accounts["account_id"].duplicated().sum())""",
                "checkpoint": "Find the duplicated account_id and decide whether it is one account with two rows or two accounts with a bad key.",
                "relatedProblemSlug": "data-quality",
            },
            {
                "id": "m1-pd-filter",
                "slug": "pandas-masks-that-mean-something",
                "moduleId": "m1",
                "route": "pandas",
                "title": "Masks that mean something",
                "estimatedMinutes": 10,
                "objectives": [
                    "Build readable boolean masks with correct operator precedence.",
                    "Handle dates and nulls in pandas filters.",
                ],
                "contentMd": """## A mask is a definition

A boolean mask is how pandas expresses a population. If the mask is hard to read, the definition is probably hard to defend.

```python
active = subscriptions[
    (subscriptions["started_at"] <= pd.Timestamp("2025-03-31"))
    & (
        subscriptions["ended_at"].isna()
        | (subscriptions["ended_at"] >= pd.Timestamp("2025-03-31"))
    )
]
```

### Parentheses are not optional

`&` and `|` bind more tightly than comparisons in surprising ways. Wrap every condition.

```python
# Wrong: can raise or mislead
df[df.a > 1 & df.b < 2]

# Right
df[(df["a"] > 1) & (df["b"] < 2)]
```

### Nulls are not false

`subscriptions["ended_at"] > date` is `False` for `NaT`, not `True`. If open periods should count, say so explicitly with `.isna()`.

### Keep the original

Build the mask, inspect the count, then filter:

```python
mask = ...
print(mask.sum(), "of", len(mask), "rows")
active = subscriptions[mask]
```

That one print catches most silent population errors.

### Checkpoint

Why does `df[df["ended_at"] >= "2025-03-31"]` drop accounts with no end date?""",
                "codeExample": """mask = (
    (subscriptions["started_at"] <= pd.Timestamp("2025-03-31"))
    & (
        subscriptions["ended_at"].isna()
        | (subscriptions["ended_at"] >= pd.Timestamp("2025-03-31"))
    )
)
print(mask.sum(), "active subscription periods")
active = subscriptions[mask]""",
                "checkpoint": "NaT comparisons are false. If open periods should count, include .isna() explicitly.",
                "relatedProblemSlug": "march-active",
            },
        ],
        "problems": [
            {
                "id": "p1-01",
                "slug": "active-base",
                "moduleId": "m1",
                "number": 1,
                "title": "The active base",
                "datasetId": "saas_growth",
                "difficulty": "foundation",
                "estimatedMinutes": 12,
                "briefMd": """The CFO is building the quarterly board deck and wants one number she can defend: how many accounts were active on March 31, split by plan.

“Active” means the account had a paid subscription covering that date. Internal sandboxes do not count.""",
                "questionMd": "How many active accounts did we have on 2025-03-31, by plan?",
                "deliverableMd": "One row per plan with `plan` and `active_accounts`, sorted from largest to smallest.",
                "constraints": [
                    "Exclude internal accounts.",
                    "Use subscription coverage, not current status alone.",
                    "An account counts once, even if it has more than one subscription row.",
                ],
                "tablesUsed": ["accounts", "subscriptions"],
                "starter": {
                    "sql": """-- Define an active subscription on 2025-03-31.
SELECT
  a.plan,
  COUNT(DISTINCT a.account_id) AS active_accounts
FROM accounts a
JOIN subscriptions s
  ON s.account_id = a.account_id
WHERE a.is_internal = FALSE
  -- add the date coverage condition
GROUP BY a.plan
ORDER BY active_accounts DESC, a.plan;""",
                    "pandas": """import pandas as pd

accounts = pd.read_csv(
    "/data/accounts.csv",
    parse_dates=["created_at", "converted_at", "trial_started_at", "churned_at"],
)
subscriptions = pd.read_csv(
    "/data/subscriptions.csv",
    parse_dates=["started_at", "ended_at"],
)

# Add the active coverage filter.
result = (
    accounts[~accounts["is_internal"]]
    .merge(subscriptions[["account_id"]], on="account_id")
    .groupby("plan", as_index=False)["account_id"]
    .nunique()
    .rename(columns={"account_id": "active_accounts"})
)
result = result.sort_values(["active_accounts", "plan"], ascending=[False, True])""",
                },
                "hints": [
                    "Start from subscriptions, not accounts. Which rows were live on March 31?",
                    "A subscription covers the date if it started on or before it and has not ended before it. Handle NULL ended_at.",
                    "Filter `started_at <= DATE '2025-03-31' AND (ended_at IS NULL OR ended_at >= DATE '2025-03-31')`, then count distinct accounts.",
                ],
                "sql": """SELECT
  a.plan,
  COUNT(DISTINCT a.account_id) AS active_accounts
FROM accounts a
JOIN subscriptions s
  ON s.account_id = a.account_id
WHERE a.is_internal = FALSE
  AND s.started_at <= DATE '2025-03-31'
  AND (s.ended_at IS NULL OR s.ended_at >= DATE '2025-03-31')
GROUP BY a.plan
ORDER BY active_accounts DESC, a.plan;""",
                "pandas": """import pandas as pd

accounts = pd.read_csv(
    "/data/accounts.csv",
    parse_dates=["created_at", "converted_at", "trial_started_at", "churned_at"],
)
subscriptions = pd.read_csv(
    "/data/subscriptions.csv",
    parse_dates=["started_at", "ended_at"],
)

as_of = pd.Timestamp("2025-03-31")
active_subs = subscriptions[
    (subscriptions["started_at"] <= as_of)
    & (
        subscriptions["ended_at"].isna()
        | (subscriptions["ended_at"] >= as_of)
    )
]

result = (
    accounts[~accounts["is_internal"]]
    .merge(active_subs[["account_id"]].drop_duplicates(), on="account_id")
    .groupby("plan", as_index=False)["account_id"]
    .nunique()
    .rename(columns={"account_id": "active_accounts"})
)
result = result[["plan", "active_accounts"]].sort_values(
    ["active_accounts", "plan"], ascending=[False, True]
).reset_index(drop=True)""",
                "explanation": "The query joins accounts to subscription periods that cover March 31, excludes internal accounts, and counts distinct account IDs. Counting subscriptions instead of accounts would inflate the base.",
                "readoutPrompt": "Write the headline the CFO can use: one sentence with the total and the largest plan, plus one caveat about the definition.",
                "readoutRubric": [
                    "Answers the question with a specific number",
                    "Names the active definition or the date boundary",
                    "Adds a caveat a CFO would care about",
                ],
                "chartHint": "Bar chart: plan on the x-axis, active_accounts on the y-axis, sorted descending.",
                "skills": ["business-definition", "filtering", "aggregation"],
                "ordered": True,
            },
            {
                "id": "p1-02",
                "slug": "trial-conversion",
                "moduleId": "m1",
                "number": 2,
                "title": "Trial conversion by source",
                "datasetId": "saas_growth",
                "difficulty": "working",
                "estimatedMinutes": 18,
                "briefMd": """Growth is blaming paid acquisition for a weak quarter. Before you accept that, check whether trial conversion actually differs by signup source.

The quarterly cutoff is March 31. A conversion that happens after the quarter does not count.""",
                "questionMd": "For accounts created in Q1 2025 that started a trial, what share converted by March 31, by signup source?",
                "deliverableMd": "One row per source with `signup_source`, `trials`, `converted`, and `conversion_rate` (four decimals), sorted by conversion rate descending.",
                "constraints": [
                    "Created between 2025-01-01 and 2025-03-31 inclusive.",
                    "Exclude internal accounts.",
                    "Denominator is trials started, not all accounts created.",
                    "A conversion counts only if it happened on or before 2025-03-31.",
                ],
                "tablesUsed": ["accounts"],
                "starter": {
                    "sql": """-- Count trials and conversions by source for Q1 signups.
SELECT
  signup_source,
  COUNT(*) AS trials,
  COUNT(converted_at) AS converted,
  ROUND(COUNT(converted_at) * 1.0 / COUNT(*), 4) AS conversion_rate
FROM accounts
WHERE is_internal = FALSE
  -- narrow to Q1 signups that started a trial
GROUP BY signup_source
ORDER BY conversion_rate DESC, signup_source;""",
                    "pandas": """import pandas as pd

accounts = pd.read_csv(
    "/data/accounts.csv",
    parse_dates=["created_at", "converted_at", "trial_started_at", "churned_at"],
)

q1 = accounts[~accounts["is_internal"]]
result = q1.groupby("signup_source", as_index=False).agg(
    trials=("account_id", "size")
)""",
                },
                "hints": [
                    "The denominator is not every Q1 account. It is every Q1 account that started a trial.",
                    "Create a boolean conversion flag first: converted_at is not null and is on or before March 31.",
                    "Aggregate trials with COUNT(*) and conversions with a conditional count or a boolean sum.",
                ],
                "sql": """SELECT
  signup_source,
  COUNT(*) AS trials,
  COUNT(CASE WHEN converted_at <= DATE '2025-03-31' THEN 1 END) AS converted,
  ROUND(
    COUNT(CASE WHEN converted_at <= DATE '2025-03-31' THEN 1 END) * 1.0
    / COUNT(*),
    4
  ) AS conversion_rate
FROM accounts
WHERE created_at >= DATE '2025-01-01'
  AND created_at < DATE '2025-04-01'
  AND trial_started_at IS NOT NULL
  AND is_internal = FALSE
GROUP BY signup_source
ORDER BY conversion_rate DESC, signup_source;""",
                "pandas": """import pandas as pd

accounts = pd.read_csv(
    "/data/accounts.csv",
    parse_dates=["created_at", "converted_at", "trial_started_at", "churned_at"],
)

q1 = accounts[
    (accounts["created_at"] >= pd.Timestamp("2025-01-01"))
    & (accounts["created_at"] < pd.Timestamp("2025-04-01"))
    & (accounts["trial_started_at"].notna())
    & (~accounts["is_internal"])
].copy()

q1["converted_flag"] = (
    q1["converted_at"].notna()
    & (q1["converted_at"] <= pd.Timestamp("2025-03-31"))
)

result = q1.groupby("signup_source", as_index=False).agg(
    trials=("account_id", "size"),
    converted=("converted_flag", "sum"),
)
result["conversion_rate"] = (
    result["converted"] / result["trials"]
).round(4)
result = result[["signup_source", "trials", "converted", "conversion_rate"]]
result = result.sort_values(
    ["conversion_rate", "signup_source"], ascending=[False, True]
).reset_index(drop=True)""",
                "explanation": "The denominator is Q1 accounts that started a trial. The numerator counts only conversions on or before March 31. Splitting by source shows whether paid acquisition is actually converting worse.",
                "readoutPrompt": "Write two sentences: what the data says about paid acquisition, and what it does not prove.",
                "readoutRubric": [
                    "Compares at least two sources with numbers",
                    "Does not claim causation from a source label",
                    "Names the denominator or the quarter cutoff",
                ],
                "chartHint": "Bar chart: signup_source on the x-axis, conversion_rate on the y-axis, sorted descending.",
                "skills": ["ratios", "segmentation", "data-quality"],
                "ordered": True,
            },
            {
                "id": "p1-03",
                "slug": "noisy-top-ten",
                "moduleId": "m1",
                "number": 3,
                "title": "The noisy top ten",
                "datasetId": "saas_growth",
                "difficulty": "foundation",
                "estimatedMinutes": 10,
                "briefMd": """Sales wants the ten largest active accounts by seat count for a strategic review. The request sounds simple, which is exactly why it needs a clean population.

Internal sandboxes and churned accounts must stay out.""",
                "questionMd": "Which 10 active, non-internal accounts have the most seats?",
                "deliverableMd": "Ten rows with `account_name`, `plan`, `seats`, and `country`, largest seat count first. Break ties by account name, then account ID.",
                "constraints": [
                    "Only accounts with status active.",
                    "Exclude internal accounts.",
                    "Return exactly 10 rows.",
                ],
                "tablesUsed": ["accounts"],
                "starter": {
                    "sql": """SELECT account_name, plan, seats, country
FROM accounts
WHERE is_internal = FALSE
  -- add the active filter
ORDER BY seats DESC, account_name
LIMIT 10;""",
                    "pandas": """import pandas as pd

accounts = pd.read_csv(
    "/data/accounts.csv",
    parse_dates=["created_at", "converted_at", "trial_started_at", "churned_at"],
)
result = accounts[accounts["status"] == "active"].sort_values(
    ["seats", "account_name"], ascending=[False, True]
).head(10)""",
                },
                "hints": [
                    "The filter has two parts: status and internal/external.",
                    "Add a deterministic tie-breaker so the list does not shift between runs.",
                    "Filter first, sort second, limit last. Do not limit before filtering.",
                ],
                "sql": """SELECT account_name, plan, seats, country
FROM accounts
WHERE status = 'active'
  AND is_internal = FALSE
ORDER BY seats DESC, account_name, account_id
LIMIT 10;""",
                "pandas": """import pandas as pd

accounts = pd.read_csv(
    "/data/accounts.csv",
    parse_dates=["created_at", "converted_at", "trial_started_at", "churned_at"],
)

active = accounts[
    (accounts["status"] == "active")
    & (~accounts["is_internal"])
]

result = (
    active.sort_values(
        ["seats", "account_name", "account_id"],
        ascending=[False, True, True],
    )
    .head(10)[["account_name", "plan", "seats", "country"]]
    .reset_index(drop=True)
)""",
                "explanation": "The population is active and non-internal. Sorting by seats, then account name and ID, makes the top ten deterministic. The account_id tie-breaker is not returned, but it prevents unstable ordering.",
                "readoutPrompt": "Write one sentence a sales leader could use, and one reason the list might still be misleading.",
                "readoutRubric": [
                    "Names the population and the sort",
                    "Flags a limitation such as seats not equaling usage",
                    "Does not overstate what the list means",
                ],
                "chartHint": "Horizontal bar chart of account_name by seats; 10 rows labels cleanly.",
                "skills": ["filtering", "sorting", "profiling"],
                "ordered": True,
            },
            {
                "id": "p1-04",
                "slug": "data-quality",
                "moduleId": "m1",
                "number": 4,
                "title": "The audit before the analysis",
                "datasetId": "saas_growth",
                "difficulty": "working",
                "estimatedMinutes": 16,
                "briefMd": """Before the quarterly analysis, audit the account table. Missing dimensions and impossible seat counts will distort every segment.

The audit is about customer accounts, not internal sandboxes.""",
                "questionMd": "How many non-internal accounts have each of these issues: missing industry, missing country, and invalid seats?",
                "deliverableMd": "Three rows with `issue` and `account_count`, sorted alphabetically by issue. Issue labels: `missing_industry`, `missing_country`, `invalid_seats`.",
                "constraints": [
                    "Exclude internal accounts.",
                    "Missing means NULL or blank.",
                    "Invalid seats means seats less than or equal to zero.",
                ],
                "tablesUsed": ["accounts"],
                "starter": {
                    "sql": """SELECT 'missing_industry' AS issue, COUNT(*) AS account_count
FROM accounts
WHERE is_internal = FALSE
  AND (industry IS NULL OR TRIM(industry) = '')
-- add the other two issues with UNION ALL
ORDER BY issue;""",
                    "pandas": """import pandas as pd

accounts = pd.read_csv(
    "/data/accounts.csv",
    parse_dates=["created_at", "converted_at", "trial_started_at", "churned_at"],
)
clean = accounts[~accounts["is_internal"]]
issues = pd.DataFrame({
    "issue": ["missing_industry"],
    "account_count": [int(clean["industry"].isna().sum())],
})
result = issues.sort_values("issue").reset_index(drop=True)""",
                },
                "hints": [
                    "Each issue is a separate count, then combined into one table.",
                    "In SQL, UNION ALL three SELECT statements. In pandas, build a small DataFrame.",
                    "Blank strings are not NULL. Use TRIM in SQL and str.strip in pandas.",
                ],
                "sql": """SELECT 'missing_industry' AS issue, COUNT(*) AS account_count
FROM accounts
WHERE is_internal = FALSE
  AND (industry IS NULL OR TRIM(industry) = '')
UNION ALL
SELECT 'missing_country' AS issue, COUNT(*) AS account_count
FROM accounts
WHERE is_internal = FALSE
  AND (country IS NULL OR TRIM(country) = '')
UNION ALL
SELECT 'invalid_seats' AS issue, COUNT(*) AS account_count
FROM accounts
WHERE is_internal = FALSE
  AND seats <= 0
ORDER BY issue;""",
                "pandas": """import pandas as pd

accounts = pd.read_csv(
    "/data/accounts.csv",
    parse_dates=["created_at", "converted_at", "trial_started_at", "churned_at"],
)
clean = accounts[~accounts["is_internal"]]

def blank(series):
    return series.isna() | (series.astype(str).str.strip() == "")

issues = pd.DataFrame(
    {
        "issue": ["missing_industry", "missing_country", "invalid_seats"],
        "account_count": [
            int(blank(clean["industry"]).sum()),
            int(blank(clean["country"]).sum()),
            int((clean["seats"] <= 0).sum()),
        ],
    }
)
result = issues.sort_values("issue").reset_index(drop=True)""",
                "explanation": "The audit counts three different quality problems in one table. It separates blanks from nulls and excludes internal accounts so the numbers match the customer base.",
                "readoutPrompt": "Write a one-sentence audit finding and name which issue is most likely to distort a segment analysis.",
                "readoutRubric": [
                    "Cites the counts",
                    "Connects an issue to a specific analysis risk",
                    "Does not claim the data is unusable",
                ],
                "chartHint": "Table is best; a bar chart of three counts is also acceptable.",
                "skills": ["data-quality", "aggregation", "filtering"],
                "ordered": True,
            },
            {
                "id": "p1-05",
                "slug": "march-active",
                "moduleId": "m1",
                "number": 5,
                "title": "Who was actually active in March?",
                "datasetId": "saas_growth",
                "difficulty": "working",
                "estimatedMinutes": 18,
                "briefMd": """A plan is only active if someone uses it. Product wants a March engagement view by plan, not a billing view.

Use product events, not subscription status, to define activity for this question.""",
                "questionMd": "How many distinct non-internal accounts had at least one product event in March 2025, by plan?",
                "deliverableMd": "One row per plan with `plan` and `active_accounts`, sorted from largest to smallest.",
                "constraints": [
                    "Events from 2025-03-01 through 2025-03-31 inclusive.",
                    "Count distinct accounts, not events.",
                    "Exclude internal accounts.",
                ],
                "tablesUsed": ["accounts", "events"],
                "starter": {
                    "sql": """SELECT a.plan, COUNT(DISTINCT a.account_id) AS active_accounts
FROM accounts a
JOIN events e ON e.account_id = a.account_id
WHERE a.is_internal = FALSE
  -- add the March window
GROUP BY a.plan
ORDER BY active_accounts DESC, a.plan;""",
                    "pandas": """import pandas as pd

accounts = pd.read_csv(
    "/data/accounts.csv",
    parse_dates=["created_at", "converted_at", "trial_started_at", "churned_at"],
)
events = pd.read_csv("/data/events.csv", parse_dates=["occurred_at"])

march = events[
    (events["occurred_at"] >= pd.Timestamp("2025-03-01"))
    & (events["occurred_at"] < pd.Timestamp("2025-04-01"))
]
result = (
    accounts[~accounts["is_internal"]]
    .merge(march[["account_id"]], on="account_id")
    .groupby("plan", as_index=False)["account_id"]
    .nunique()
)""",
                },
                "hints": [
                    "The event timestamp is the activity clock. The account table supplies the plan.",
                    "Use a half-open window: greater than or equal to March 1, less than April 1.",
                    "Deduplicate account IDs before counting so ten events do not become ten active accounts.",
                ],
                "sql": """SELECT a.plan, COUNT(DISTINCT a.account_id) AS active_accounts
FROM accounts a
JOIN events e ON e.account_id = a.account_id
WHERE a.is_internal = FALSE
  AND e.occurred_at >= TIMESTAMP '2025-03-01 00:00:00'
  AND e.occurred_at < TIMESTAMP '2025-04-01 00:00:00'
GROUP BY a.plan
ORDER BY active_accounts DESC, a.plan;""",
                "pandas": """import pandas as pd

accounts = pd.read_csv(
    "/data/accounts.csv",
    parse_dates=["created_at", "converted_at", "trial_started_at", "churned_at"],
)
events = pd.read_csv("/data/events.csv", parse_dates=["occurred_at"])

march = events[
    (events["occurred_at"] >= pd.Timestamp("2025-03-01"))
    & (events["occurred_at"] < pd.Timestamp("2025-04-01"))
]

result = (
    accounts[~accounts["is_internal"]]
    .merge(march[["account_id"]].drop_duplicates(), on="account_id")
    .groupby("plan", as_index=False)["account_id"]
    .nunique()
    .rename(columns={"account_id": "active_accounts"})
)
result = result[["plan", "active_accounts"]].sort_values(
    ["active_accounts", "plan"], ascending=[False, True]
).reset_index(drop=True)""",
                "explanation": "The join attaches each event to its account plan, the date filter isolates March, and COUNT(DISTINCT) converts events into accounts. The result is an engagement base, not a billing base.",
                "readoutPrompt": "Write the comparison to the billing base in one sentence. What does the gap suggest?",
                "readoutRubric": [
                    "Cites the engagement counts",
                    "Distinguishes engagement from billing",
                    "Suggests one follow-up question",
                ],
                "chartHint": "Bar chart: plan by active_accounts. A grouped bar with the billing base would be a strong extension.",
                "skills": ["joins", "definitions", "aggregation"],
                "ordered": True,
            },
            {
                "id": "p1-06",
                "slug": "plan-profile",
                "moduleId": "m1",
                "number": 6,
                "title": "The shape of the customer base",
                "datasetId": "saas_growth",
                "difficulty": "foundation",
                "estimatedMinutes": 12,
                "briefMd": """The pricing team knows how many accounts are on each plan. They do not know whether the plans differ in seat size.

Profile the active base by plan, including the zero-seat accounts that are likely data-quality problems.""",
                "questionMd": "For accounts active on 2025-03-31, what are the minimum, median, maximum, and average seat counts by plan?",
                "deliverableMd": "One row per plan with `plan`, `accounts`, `min_seats`, `median_seats` (one decimal), `max_seats`, and `avg_seats` (two decimals), sorted by plan.",
                "constraints": [
                    "Use the same active coverage definition as the first problem.",
                    "Exclude internal accounts.",
                    "Count each account once.",
                    "Keep zero-seat accounts; they are part of the quality picture.",
                ],
                "tablesUsed": ["accounts", "subscriptions"],
                "starter": {
                    "sql": """WITH active AS (
  SELECT DISTINCT a.account_id, a.plan, a.seats
  FROM accounts a
  JOIN subscriptions s ON s.account_id = a.account_id
  WHERE a.is_internal = FALSE
    -- add the date coverage condition
)
SELECT plan, COUNT(*) AS accounts
FROM active
GROUP BY plan
ORDER BY plan;""",
                    "pandas": """import pandas as pd

accounts = pd.read_csv(
    "/data/accounts.csv",
    parse_dates=["created_at", "converted_at", "trial_started_at", "churned_at"],
)
subscriptions = pd.read_csv(
    "/data/subscriptions.csv",
    parse_dates=["started_at", "ended_at"],
)
active = accounts[~accounts["is_internal"]].merge(
    subscriptions[["account_id"]], on="account_id"
).drop_duplicates("account_id")
result = active.groupby("plan", as_index=False).agg(accounts=("account_id", "nunique"))""",
                },
                "hints": [
                    "Build the active account list once, then aggregate it.",
                    "Use MIN, MEDIAN, MAX, and AVG in SQL; use named aggregations in pandas.",
                    "Round the median to one decimal and the average to two.",
                ],
                "sql": """WITH active AS (
  SELECT DISTINCT a.account_id, a.plan, a.seats
  FROM accounts a
  JOIN subscriptions s ON s.account_id = a.account_id
  WHERE a.is_internal = FALSE
    AND s.started_at <= DATE '2025-03-31'
    AND (s.ended_at IS NULL OR s.ended_at >= DATE '2025-03-31')
)
SELECT
  plan,
  COUNT(*) AS accounts,
  MIN(seats) AS min_seats,
  ROUND(MEDIAN(seats), 1) AS median_seats,
  MAX(seats) AS max_seats,
  ROUND(AVG(seats), 2) AS avg_seats
FROM active
GROUP BY plan
ORDER BY plan;""",
                "pandas": """import pandas as pd

accounts = pd.read_csv(
    "/data/accounts.csv",
    parse_dates=["created_at", "converted_at", "trial_started_at", "churned_at"],
)
subscriptions = pd.read_csv(
    "/data/subscriptions.csv",
    parse_dates=["started_at", "ended_at"],
)

as_of = pd.Timestamp("2025-03-31")
active_subs = subscriptions[
    (subscriptions["started_at"] <= as_of)
    & (
        subscriptions["ended_at"].isna()
        | (subscriptions["ended_at"] >= as_of)
    )
]
active = (
    accounts[~accounts["is_internal"]]
    .merge(active_subs[["account_id"]].drop_duplicates(), on="account_id")
    .drop_duplicates("account_id")
)

result = active.groupby("plan", as_index=False).agg(
    accounts=("account_id", "nunique"),
    min_seats=("seats", "min"),
    median_seats=("seats", "median"),
    max_seats=("seats", "max"),
    avg_seats=("seats", "mean"),
)
result["median_seats"] = result["median_seats"].round(1)
result["avg_seats"] = result["avg_seats"].round(2)
result = result[
    ["plan", "accounts", "min_seats", "median_seats", "max_seats", "avg_seats"]
].sort_values("plan").reset_index(drop=True)""",
                "explanation": "The active account list is deduplicated before aggregation, so one account cannot be counted twice. The distribution shows that plan labels alone do not describe account size.",
                "readoutPrompt": "Write one sentence about which plan has the widest spread, and why the average alone is not enough.",
                "readoutRubric": [
                    "Compares at least two plans",
                    "Uses a measure of spread, not just an average",
                    "Notes the zero-seat quality issue",
                ],
                "chartHint": "Range plot or dot plot of plan by seat count; a table is acceptable for the first pass.",
                "skills": ["distributions", "aggregation", "profiling"],
                "ordered": True,
            },
        ],
    },
]

import sys as _sys
from pathlib import Path as _Path

_sys.path.insert(0, str(_Path(__file__).parent))
from m2 import MODULE as _M2  # noqa: E402
from m3 import MODULE as _M3  # noqa: E402
from m4 import MODULE as _M4  # noqa: E402
from m5 import MODULE as _M5  # noqa: E402
from m6 import MODULE as _M6  # noqa: E402

MODULES.append(_M2)
MODULES.append(_M3)
MODULES.append(_M4)
MODULES.append(_M5)
MODULES.append(_M6)


PROJECTS = [
    {
        "id": "proj-retention",
        "slug": "retention-leak",
        "title": "The retention leak",
        "datasetId": "saas_growth",
        "estimatedMinutes": 210,
        "briefMd": """Net revenue retention fell for two consecutive quarters. Leadership believes it is a product problem. You have account, subscription, event, and support data.

Determine where the leak is, whether it is acquisition mix, activation, or churn, and what you would do next.""",
        "tasks": [
            {"id": "t1", "title": "Define the metric", "promptMd": "Write the NRR definition, the population, and the time window. Name what you are excluding."},
            {"id": "t2", "title": "Decompose the change", "promptMd": "Split the change into expansion, contraction, and churn. Which component moved?"},
            {"id": "t3", "title": "Compare cohorts", "promptMd": "Compare cohorts by signup source, plan, and activation. Where is the leak concentrated?"},
            {"id": "t4", "title": "Find a leading indicator", "promptMd": "Identify one early behavior associated with later churn. Show the evidence."},
            {"id": "t5", "title": "Write the readout", "promptMd": "Build one chart and write a one-page recommendation with a caveat."},
        ],
        "rubric": [
            "Metric definition is explicit and defensible.",
            "Decomposition accounts for the whole change.",
            "Cohort comparison does not confuse correlation with causation.",
            "Chart supports a specific claim.",
            "Recommendation is feasible and tied to evidence.",
        ],
    },
    {
        "id": "proj-service",
        "slug": "service-equity",
        "title": "The service equity brief",
        "datasetId": "city_services",
        "estimatedMinutes": 210,
        "briefMd": """The city has a backlog of 311 requests and a new equity mandate. Determine whether response times and backlog are distributed fairly across neighborhoods, and recommend where to allocate the next two crews.""",
        "tasks": [
            {"id": "t1", "title": "Define service level", "promptMd": "Define resolution time, SLA breach, and backlog. State the population and window."},
            {"id": "t2", "title": "Normalize demand", "promptMd": "Compare request volume per 10,000 residents, not raw counts."},
            {"id": "t3", "title": "Compare outcomes", "promptMd": "Compare resolution time and SLA breach by neighborhood and agency."},
            {"id": "t4", "title": "Find the overlap", "promptMd": "Identify neighborhoods with both high need and long waits."},
            {"id": "t5", "title": "Write the readout", "promptMd": "Build one chart and write a one-page recommendation with a caveat."},
        ],
        "rubric": [
            "Service-level definitions are explicit.",
            "Demand is normalized by population.",
            "The analysis distinguishes volume from outcomes.",
            "Chart supports the equity claim without overclaiming.",
            "Recommendation names where the next two crews should go.",
        ],
    },
]
